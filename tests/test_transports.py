"""Offline HTTP-boundary and newline-delimited MCP transport regressions.

HTTP tests use a real loopback listener and temporary, synthetic project state.
MCP tests exercise this implementation's stdio framing and shared service routes;
they are not certification against every optional MCP protocol capability.
"""
from __future__ import annotations

from contextlib import redirect_stdout
import http.client
import io
import json
from pathlib import Path
import socket
import sys
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core" / "runtime"))

from ebs_registry.common import digest
from ebs_registry.engine import Registry
from ebs_registry.mcp import serve_stdio
from ebs_registry.server import make_server


def _setup_registry(directory):
    """No workbook, customer scope or actual database connection is involved."""
    registry = Registry(directory, "transport-fixture")
    values = [("Code", "SYNTHETIC"), ("Name", "Synthetic section"), ("Description", "Fixture only"), ("Effective From", None), ("Effective To", None)]
    fields = [{"field_id": f"OKC15.{index:02d}", "name": name, "value": value, "value_state": "PROVIDED", "applicability": "Required", "source": {"sheet": "Synthetic", "row": index + 1}} for index, (name, value) in enumerate(values, 1)]
    task = {"task_id": "OKC15", "title": "Synthetic section setup", "records": [{"record_id": "OKC15", "fields": fields}], "dependencies": [], "source": {"sheet": "Synthetic", "row": 2}}
    registry.store.import_catalog({"module_id": "pc", "source": {"name": "synthetic.xlsx", "sha256": digest(task)}, "tasks": [task]})
    registry.configure_environment({"environment_id": "synthetic-test", "connection_name": "SYNTHETIC_NOT_A_REAL_CONNECTION", "expected_identity": {"db_name": "SYNTHETIC_DB", "instance_name": "SYNTHETIC_INSTANCE", "service_name": "SYNTHETIC_SERVICE", "session_user": "FIXTURE_READER", "current_schema": "FIXTURE_SCHEMA", "ebs_release": "12.2.fixture"}})
    return registry


class HttpTransportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory(prefix="ebs-registry-http-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.registry = _setup_registry(self.root)
        assets = self.root / "core" / "console" / "static"
        assets.mkdir(parents=True)
        (assets / "index.html").write_text("<!doctype html><title>Fixture console</title>", encoding="utf-8")
        (assets / "app.js").write_text("console.log('synthetic asset');", encoding="utf-8")
        (assets / "styles.css").write_text("body { color: black; }", encoding="utf-8")
        self.secret = "SYNTHETIC_SECRET_MUST_NOT_BE_SERVED"
        (self.root / "secret.txt").write_text(self.secret, encoding="utf-8")
        # make_server intentionally requires an unprivileged explicit port.
        # Reserve a candidate then let the real listener bind; retry a local race.
        for _ in range(10):
            with socket.socket() as candidate:
                candidate.bind(("127.0.0.1", 0))
                port = candidate.getsockname()[1]
            try:
                self.server = make_server(self.registry, port)
                break
            except OSError:
                continue
        else:
            self.fail("Could not bind a temporary loopback HTTP test listener")
        self.port = self.server.server_port
        self.host = f"127.0.0.1:{self.port}"
        self.origin = f"http://{self.host}"
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def post(self, path, body, headers=None):
        combined = {"Content-Type": "application/json", "Origin": self.origin}
        combined.update(headers or {})
        return self.request("POST", path, json.dumps(body).encode("utf-8"), combined)

    def test_snapshot_and_health_are_fixed_project_readonly_views(self):
        status, headers, raw = self.request("GET", "/api/snapshot")
        snapshot = json.loads(raw)
        self.assertEqual(status, 200)
        self.assertEqual(snapshot["project"]["project_id"], "transport-fixture")
        self.assertEqual(snapshot["summary"]["tasks_total"], 1)
        self.assertFalse(snapshot["environment"]["execution_enabled"])
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        self.assertNotIn("Access-Control-Allow-Origin", headers)
        status, _, raw = self.request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertFalse(json.loads(raw)["remote_execution"])
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_task_and_static_asset_routes_return_only_allowlisted_content(self):
        status, _, raw = self.request("GET", "/api/tasks/OKC15")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["task_id"], "OKC15")
        for path, expected_type in (("/", "text/html"), ("/app.js", "text/javascript"), ("/styles.css", "text/css")):
            with self.subTest(path=path):
                status, headers, _ = self.request("GET", path)
                self.assertEqual(status, 200)
                self.assertTrue(headers["Content-Type"].startswith(expected_type))

    def test_dns_rebinding_and_foreign_host_headers_are_blocked(self):
        for host in (f"attacker.invalid:{self.port}", "attacker.invalid", f"127.0.0.1:{self.port + 1}", f"127.0.0.1.attacker.invalid:{self.port}", f"127.0.0.1:{self.port}@attacker.invalid"):
            with self.subTest(host=host):
                status, _, _ = self.request("GET", "/api/snapshot", headers={"Host": host})
                self.assertEqual(status, 403)

    def test_missing_host_header_is_blocked(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            connection.putrequest("GET", "/api/snapshot", skip_host=True)
            connection.endheaders()
            response = connection.getresponse()
            self.assertEqual(response.status, 403)
            response.read()
        finally:
            connection.close()

    def test_cross_origin_reads_and_writes_are_rejected(self):
        decision = {"task_id": "OKC15", "decision": "accepted", "reason": "Must not persist"}
        for origin in ("https://attacker.invalid", "null", f"https://{self.host}", self.origin + ".attacker.invalid"):
            with self.subTest(origin=origin):
                self.assertEqual(self.request("GET", "/api/snapshot", headers={"Origin": origin})[0], 403)
                self.assertEqual(self.post("/api/decisions", decision, {"Origin": origin})[0], 403)
        self.assertFalse(self.registry.store.decisions())

    def test_cross_site_and_same_site_fetch_metadata_are_rejected(self):
        for fetch_site in ("cross-site", "same-site"):
            with self.subTest(fetch_site=fetch_site):
                self.assertEqual(self.request("GET", "/api/snapshot", headers={"Sec-Fetch-Site": fetch_site})[0], 403)
        self.assertEqual(self.request("GET", "/api/snapshot", headers={"Origin": self.origin, "Sec-Fetch-Site": "same-origin"})[0], 200)

    def test_top_level_index_navigation_from_another_site_is_allowed(self):
        # Opening a console link from chat or an extension is a navigation,
        # not an API request.  Browsers normally omit Origin for this GET.
        for path in ("/", "/index.html"):
            for fetch_site in ("cross-site", "same-site"):
                with self.subTest(path=path, fetch_site=fetch_site):
                    headers = {"Sec-Fetch-Site": fetch_site, "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}
                    status, response_headers, raw = self.request("GET", path, headers=headers)
                    self.assertEqual(status, 200)
                    self.assertTrue(response_headers["Content-Type"].startswith("text/html"))
                    self.assertIn(b"Fixture console", raw)

    def test_cross_site_navigation_exception_does_not_expose_api_or_other_assets(self):
        headers = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}
        for path in ("/api/snapshot", "/api/health", "/api/tasks/OKC15", "/app.js", "/styles.css"):
            with self.subTest(path=path):
                self.assertEqual(self.request("GET", path, headers=headers)[0], 403)
        self.assertEqual(self.post("/api/decisions", {"task_id": "OKC15", "decision": "accepted", "reason": "Must remain blocked"}, headers)[0], 403)
        self.assertEqual(self.post("/index.html", {}, headers)[0], 403)
        self.assertFalse(self.registry.store.decisions())

    def test_cross_site_index_fetch_requires_both_navigation_mode_and_document_destination(self):
        for mode, destination in (("cors", "document"), ("no-cors", "document"), ("navigate", "iframe"), ("navigate", "empty"), ("navigate", None), (None, "document"), (None, None)):
            with self.subTest(mode=mode, destination=destination):
                headers = {"Sec-Fetch-Site": "cross-site"}
                if mode is not None:
                    headers["Sec-Fetch-Mode"] = mode
                if destination is not None:
                    headers["Sec-Fetch-Dest"] = destination
                for path in ("/", "/index.html"):
                    self.assertEqual(self.request("GET", path, headers=headers)[0], 403)

    def test_index_navigation_still_enforces_host_and_explicit_origin_guards(self):
        headers = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}
        self.assertEqual(self.request("GET", "/", headers={**headers, "Host": f"attacker.invalid:{self.port}"})[0], 403)
        self.assertEqual(self.request("GET", "/index.html", headers={**headers, "Origin": "https://attacker.invalid"})[0], 403)

    def test_traversal_and_private_state_paths_cannot_be_served(self):
        paths = ["/secret.txt", "/../secret.txt", "/%2e%2e/secret.txt", "/core/runtime/ebs_registry/server.py", "/.env", "/project/transport-fixture/state/registry.sqlite3", "/project/transport-fixture/state/project-state.json", "/api/tasks/../../secret.txt", "/api/tasks/%2e%2e%2fsecret.txt"]
        for path in paths:
            with self.subTest(path=path):
                status, _, raw = self.request("GET", path)
                self.assertIn(status, (400, 404))
                self.assertNotIn(self.secret.encode(), raw)
                self.assertNotIn(b"SQLite format", raw)

    def test_decision_post_requires_json_object_and_persists_review_only(self):
        value = {"task_id": "OKC15", "decision": "accepted", "reason": "Synthetic review"}
        for content_type in ("text/plain", "application/x-www-form-urlencoded", "text/html"):
            with self.subTest(content_type=content_type):
                self.assertEqual(self.request("POST", "/api/decisions", json.dumps(value), {"Content-Type": content_type})[0], 415)
        self.assertEqual(self.request("POST", "/api/decisions", json.dumps(value))[0], 415)
        for body in ([], "invalid object", None):
            with self.subTest(body=body):
                self.assertEqual(self.post("/api/decisions", body)[0], 400)
        self.assertFalse(self.registry.store.decisions())
        status, _, raw = self.post("/api/decisions", value, {"Content-Type": "application/json; charset=utf-8"})
        self.assertEqual(status, 200)
        entry = json.loads(raw)
        self.assertFalse(entry["authorizes_ebs_execution"])
        self.assertEqual(entry["scope"], "local_review_only")
        self.assertEqual(len(self.registry.store.decisions()), 1)
        self.assertFalse(self.registry.store.runs())

    def test_malformed_json_and_invalid_decision_do_not_mutate_state(self):
        self.assertEqual(self.request("POST", "/api/decisions", b"{broken", {"Content-Type": "application/json"})[0], 400)
        self.assertEqual(self.post("/api/decisions", {"task_id": "OKC15", "decision": "execute", "reason": "Invalid action"})[0], 400)
        self.assertFalse(self.registry.store.decisions())

    def test_request_body_limits_reject_before_reading_oversized_payload(self):
        for content_length in ("0", "-1", str(2 * 1024 * 1024 + 1)):
            with self.subTest(content_length=content_length):
                status, _, _ = self.request("POST", "/api/decisions", b"", {"Content-Type": "application/json", "Content-Length": content_length})
                self.assertEqual(status, 413)
        self.assertEqual(self.request("POST", "/api/decisions", b"{}", {"Content-Type": "application/json", "Content-Length": "invalid"})[0], 400)
        self.assertFalse(self.registry.store.decisions())

    def test_execute_and_browser_evidence_import_endpoints_are_absent(self):
        for endpoint in ("/api/execute", "/api/tasks/OKC15/execute", "/api/validation/execute", "/api/validation/ingest", "/api/validation/results", "/api/upload"):
            with self.subTest(endpoint=endpoint):
                self.assertEqual(self.post(endpoint, {})[0], 404)
        self.assertFalse(self.registry.store.runs())
        self.assertFalse(self.registry.store.observations())

    def test_prepare_post_creates_select_packet_without_oracle_or_process_call(self):
        original_create_connection = socket.create_connection

        def only_test_listener(address, *args, **kwargs):
            if address != ("127.0.0.1", self.port):
                raise AssertionError(f"Unexpected outbound connection: {address}")
            return original_create_connection(address, *args, **kwargs)

        with patch("socket.create_connection", side_effect=only_test_listener), patch("subprocess.run", side_effect=AssertionError("SQL client process forbidden")), patch("subprocess.Popen", side_effect=AssertionError("SQL client process forbidden")):
            status, _, raw = self.post("/api/validation/prepare", {"task_ids": ["OKC15"]})
        packet = json.loads(raw)
        self.assertEqual(status, 200)
        self.assertEqual(packet["state"], "pending_agent")
        self.assertEqual(packet["project_id"], "transport-fixture")
        self.assertTrue(packet["queries"])
        self.assertTrue(all(item["sql"].lstrip().startswith("SELECT") for item in packet["queries"]))
        self.assertFalse(self.registry.store.runs())
        self.assertFalse(self.registry.store.observations())
        self.assertEqual(self.registry.store.setting("environment")["verification"]["status"], "REFERENCE_ONLY")

    def test_plan_post_cannot_enable_configuration_execution(self):
        status, _, raw = self.post("/api/tasks/OKC15/plan", {})
        self.assertEqual(status, 200)
        self.assertFalse(json.loads(raw)["plan"]["execution_enabled"])
        self.assertFalse(self.registry.store.runs())


class McpTransportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory(prefix="ebs-registry-mcp-test-")
        self.addCleanup(self.temporary.cleanup)
        self.registry = _setup_registry(Path(self.temporary.name))

    def exchange(self, messages):
        source = io.StringIO("".join(json.dumps(message) + "\n" for message in messages))
        destination, noise = io.StringIO(), io.StringIO()
        with redirect_stdout(noise):
            serve_stdio(self.registry, source, destination)
        self.assertEqual(noise.getvalue(), "", "MCP must not mix logs with protocol stdout")
        return [json.loads(line) for line in destination.getvalue().splitlines()]

    def call(self, name, arguments=None, request_id=1):
        return self.exchange([{"jsonrpc": "2.0", "id": request_id, "method": "tools/call", "params": {"name": name, "arguments": arguments or {}}}])[0]

    def test_initialize_echoes_supported_version_and_declares_tools_only(self):
        response = self.exchange([{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "offline-test", "version": "1"}}}])[0]
        result = response["result"]
        self.assertEqual(response["id"], 1)
        self.assertEqual(result["protocolVersion"], "2025-03-26")
        self.assertIn("tools", result["capabilities"])
        self.assertNotIn("resources", result["capabilities"])
        self.assertIn("no remote writes", result["instructions"])

    def test_unknown_protocol_version_returns_documented_fallback(self):
        response = self.exchange([{"jsonrpc": "2.0", "id": 2, "method": "initialize", "params": {"protocolVersion": "9999-01-01"}}])[0]
        self.assertEqual(response["result"]["protocolVersion"], "2024-11-05")

    def test_tools_list_has_schemas_and_no_ebs_execute_tool(self):
        response = self.exchange([{"jsonrpc": "2.0", "id": 3, "method": "tools/list"}])[0]
        tools = response["result"]["tools"]
        names = {tool["name"] for tool in tools}
        self.assertEqual(len(names), len(tools))
        self.assertTrue({"registry_snapshot", "registry_task", "registry_prepare_validation", "registry_ingest_results", "registry_plan", "registry_record_decision"}.issubset(names))
        self.assertFalse(any("execute" in name for name in names))
        self.assertTrue(all(tool["inputSchema"]["type"] == "object" for tool in tools))
        self.assertTrue(all(tool["inputSchema"]["additionalProperties"] is False for tool in tools))

    def test_ping_notifications_and_request_order_have_no_stdout_noise(self):
        responses = self.exchange([{"jsonrpc": "2.0", "method": "notifications/initialized"}, {"jsonrpc": "2.0", "id": "ping-one", "method": "ping"}, {"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 0}}, {"jsonrpc": "2.0", "id": "ping-two", "method": "ping"}])
        self.assertEqual([item["id"] for item in responses], ["ping-one", "ping-two"])
        self.assertEqual([item["result"] for item in responses], [{}, {}])

    def test_snapshot_tool_result_is_json_text_over_same_project(self):
        result = self.call("registry_snapshot")["result"]
        self.assertFalse(result["isError"])
        self.assertEqual(result["content"][0]["type"], "text")
        snapshot = json.loads(result["content"][0]["text"])
        self.assertEqual(snapshot["project"]["project_id"], "transport-fixture")
        self.assertFalse(snapshot["environment"]["execution_enabled"])

    def test_tool_data_errors_are_iserror_not_success_or_fabricated_results(self):
        cases = [("registry_task", {"task_id": "UNKNOWN_TASK"}), ("registry_task", {}), ("registry_snapshot", {"unexpected": "argument"}), ("registry_record_decision", {"task_id": "OKC15", "decision": "execute", "reason": "Invalid"}), ("registry_ingest_results", {"envelope": {}}), ("missing_tool", {})]
        for name, arguments in cases:
            with self.subTest(name=name, arguments=arguments):
                response = self.call(name, arguments)
                self.assertIn("result", response)
                self.assertTrue(response["result"]["isError"])
                self.assertTrue(response["result"]["content"][0]["text"])
        self.assertFalse(self.registry.store.decisions())
        self.assertFalse(self.registry.store.runs())

    def test_local_review_and_plan_tools_never_grant_execution(self):
        decision = self.call("registry_record_decision", {"task_id": "OKC15", "decision": "accepted", "reason": "Synthetic review"})["result"]
        self.assertFalse(decision["isError"])
        self.assertFalse(json.loads(decision["content"][0]["text"])["authorizes_ebs_execution"])
        plan = self.call("registry_plan", {"task_id": "OKC15"})["result"]
        self.assertFalse(json.loads(plan["content"][0]["text"])["plan"]["execution_enabled"])
        self.assertFalse(self.registry.store.runs())

    def test_plan_tool_includes_canonical_route_override_and_procedure(self):
        path = self.registry.store.root / "knowledge" / "capabilities" / "pc-capabilities.json"
        path.parent.mkdir(parents=True)
        descriptor = {"task_id": "OKC15", "effective_route": "SYNTHETIC_MANUAL_ROUTE", "manual_route_override": True, "skill_path": "synthetic/procedure", "runtime_capability": {"detail": "Synthetic manual procedure"}, "declared_interfaces": ["SYNTHETIC_REVIEW_ONLY"], "procedure": ["Review synthetic values in the application"], "postconditions": ["Retain independent verification evidence"]}
        path.write_text(json.dumps({"capabilities": [descriptor]}), encoding="utf-8")
        result = self.call("registry_plan", {"task_id": "OKC15"})["result"]
        self.assertFalse(result["isError"])
        plan = json.loads(result["content"][0]["text"])["plan"]
        self.assertEqual(plan["effective_route"], descriptor["effective_route"])
        self.assertTrue(plan["capability"]["manual_route_override"])
        for key in ("declared_interfaces", "procedure", "postconditions"):
            self.assertEqual(plan[key], descriptor[key])
        self.assertFalse(plan["execution_enabled"])
        self.assertFalse(plan["capability"]["execution"])

    def test_reopened_registry_invalidates_prior_adapter_observations_and_packets(self):
        packet = self.registry.prepare_validation(["OKC15"])
        identity = {key.upper(): value for key, value in packet["environment"]["expected_identity"].items()}
        results = []
        for query in packet["queries"]:
            row = {**identity, "CAPTURED_AT": packet["created_at"], **{item["column"]: item.get("expected") for item in query["assertions"]}}
            results.append({"query_id": query["query_id"], "sha256": query["sha256"], "rows": [row]})
        self.registry.ingest_results({"packet_id": packet["packet_id"], "collector": "sqlcl-mcp", "collected_at": packet["created_at"], "results": results})
        pending = self.registry.prepare_validation(["OKC15"])
        self.assertEqual(self.registry.task("OKC15")["observation"]["status"], "PASS")
        self.registry.store.set_setting("adapter_revision", "synthetic-prior-code-revision")
        self.registry = Registry(self.registry.store.root, self.registry.store.project_id)
        result = self.call("registry_snapshot")["result"]
        snapshot = json.loads(result["content"][0]["text"])
        self.assertEqual(snapshot["tasks"][0]["observation"]["status"], "UNKNOWN")
        self.assertEqual(self.registry.store.packet(pending["packet_id"])["state"], "superseded")
        self.assertEqual(len(self.registry.store.runs()), 1, "Historical run evidence must be retained")

    def test_prepare_tool_does_not_open_socket_or_spawn_sql_client(self):
        with patch("socket.create_connection", side_effect=AssertionError("Network forbidden")), patch("socket.socket", side_effect=AssertionError("Socket forbidden")), patch("subprocess.run", side_effect=AssertionError("Process forbidden")), patch("subprocess.Popen", side_effect=AssertionError("Process forbidden")):
            result = self.call("registry_prepare_validation", {"task_ids": ["OKC15"]})["result"]
        self.assertFalse(result["isError"])
        packet = json.loads(result["content"][0]["text"])
        self.assertEqual(packet["state"], "pending_agent")
        self.assertTrue(all(query["sql"].lstrip().startswith("SELECT") for query in packet["queries"]))
        self.assertFalse(self.registry.store.runs())
        self.assertFalse(self.registry.store.observations())

    def test_malformed_json_and_nonobjects_do_not_break_subsequent_ping(self):
        source = io.StringIO('{broken\n[]\n{"jsonrpc":"2.0","id":7,"method":"ping"}\n')
        destination, noise = io.StringIO(), io.StringIO()
        with redirect_stdout(noise):
            serve_stdio(self.registry, source, destination)
        responses = [json.loads(line) for line in destination.getvalue().splitlines()]
        self.assertEqual(noise.getvalue(), "")
        self.assertEqual(len(responses), 3)
        self.assertTrue(all("error" in response for response in responses[:2]))
        self.assertEqual(responses[2], {"jsonrpc": "2.0", "id": 7, "result": {}})

    def test_invalid_params_are_protocol_error_and_next_request_recovers(self):
        responses = self.exchange([{"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": []}, {"jsonrpc": "2.0", "id": 9, "method": "ping"}])
        self.assertIn("error", responses[0])
        self.assertEqual(responses[0]["error"]["code"], -32602)
        self.assertEqual(responses[1]["result"], {})

    def test_unknown_method_is_protocol_error(self):
        response = self.exchange([{"jsonrpc": "2.0", "id": 10, "method": "not/implemented"}])[0]
        self.assertEqual(response["error"]["code"], -32601)

    def test_oversized_stdio_line_stops_without_dispatching_following_action(self):
        source = io.StringIO("x" * (2 * 1024 * 1024 + 1) + '\n{"jsonrpc":"2.0","id":11,"method":"tools/call","params":{"name":"registry_record_decision","arguments":{"task_id":"OKC15","decision":"accepted","reason":"Must not run"}}}\n')
        destination = io.StringIO()
        serve_stdio(self.registry, source, destination)
        self.assertEqual(destination.getvalue(), "")
        self.assertFalse(self.registry.store.decisions())


if __name__ == "__main__":
    unittest.main()
