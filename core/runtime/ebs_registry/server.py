"""Loopback-only console; serves static assets and the shared registry service."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from .common import RegistryError, identifier, read_json


def make_server(registry, port=4327):
    if not 1024 <= port <= 65535:
        raise RegistryError("Choose an unprivileged local port between 1024 and 65535")
    assets = registry.store.root / "core/console/static"

    class Handler(BaseHTTPRequestHandler):
        server_version = "EBSRegistry/0.1"

        def log_message(self, format, *args):
            # Do not log request payloads, credentials or private task input values.
            pass

        def _allowed(self):
            host = self.headers.get("Host", "")
            allowed_hosts = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
            if host not in allowed_hosts:
                self._json({"error": "Invalid Host; console is loopback-only"}, 403)
                return False
            origin = self.headers.get("Origin")
            if origin and origin not in {f"http://{item}" for item in allowed_hosts}:
                self._json({"error": "Cross-origin console request rejected"}, 403)
                return False
            top_level_navigation = self.command == "GET" and urlparse(self.path).path in {"/", "/index.html"} and self.headers.get("Sec-Fetch-Mode") == "navigate" and self.headers.get("Sec-Fetch-Dest") == "document"
            if self.headers.get("Sec-Fetch-Site") in {"cross-site", "same-site"} and not top_level_navigation:
                self._json({"error": "Use this console's own origin"}, 403)
                return False
            return True

        def _send(self, data, content_type, status=200):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def _json(self, value, status=200):
            self._send(json.dumps(value, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", status)

        def _registry(self):
            project_id = parse_qs(urlparse(self.path).query).get("project_id", [registry.store.project_id])[0]
            identifier(project_id)
            if project_id == registry.store.project_id:
                return registry
            if not (registry.store.root / "project" / project_id / "state/registry.sqlite3").is_file():
                raise RegistryError("Unknown project; create it explicitly first")
            from .engine import Registry
            return Registry(registry.store.root, project_id)

        def do_GET(self):
            if not self._allowed():
                return
            path = urlparse(self.path).path
            try:
                if path == "/api/health":
                    return self._json({"status": "ok", "version": "0.2.0", "project_id": registry.store.project_id, "remote_execution": False})
                if path == "/api/projects":
                    from .lifecycle import Lifecycle
                    return self._json(Lifecycle.projects(registry.store.root))
                if path == "/api/modules":
                    return self._json(read_json(registry.store.root / "knowledge/modules.json"))
                if path == "/api/snapshot":
                    return self._json(self._registry().snapshot())
                if path == "/api/resume":
                    return self._json(self._registry().lifecycle.resume())
                if path.startswith("/api/tasks/"):
                    return self._json(self._registry().task(path.removeprefix("/api/tasks/")))
                files = {"/": ("index.html", "text/html; charset=utf-8"), "/index.html": ("index.html", "text/html; charset=utf-8"), "/styles.css": ("styles.css", "text/css; charset=utf-8"), "/app.js": ("app.js", "text/javascript; charset=utf-8")}
                if path in files:
                    name, content_type = files[path]
                    return self._send((assets / name).read_bytes(), content_type)
                self._json({"error": "Not found"}, 404)
            except (RegistryError, OSError) as exc:
                self._json({"error": str(exc)}, 400)

        def do_POST(self):
            if not self._allowed():
                return
            try:
                if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
                    return self._json({"error": "application/json required"}, 415)
                size = int(self.headers.get("Content-Length", "0"))
                if size <= 0 or size > 2 * 1024 * 1024:
                    return self._json({"error": "Invalid request size"}, 413)
                body = json.loads(self.rfile.read(size))
                if not isinstance(body, dict):
                    raise RegistryError("JSON body must be an object")
                path = urlparse(self.path).path
                if path == "/api/projects":
                    from .lifecycle import Lifecycle
                    return self._json(Lifecycle.create_project(registry.store.root, body))
                selected = self._registry()
                lifecycle = selected.lifecycle
                if path == "/api/environment":
                    return self._json(selected.configure_environment(body))
                if path == "/api/projects/complete":
                    return self._json(lifecycle.complete_project(body))
                if path == "/api/tasks":
                    return self._json(lifecycle.create_task(body))
                if path == "/api/intake":
                    return self._json(lifecycle.intake(body))
                if path == "/api/artifacts":
                    return self._json(lifecycle.artifact(body))
                if path == "/api/prevalidation":
                    return self._json(lifecycle.prevalidate(body))
                if path == "/api/plan":
                    return self._json(lifecycle.plan(body.get("task_ids")))
                if path == "/api/approvals/request":
                    return self._json(lifecycle.request_approval(body))
                if path.startswith("/api/approvals/") and path.endswith("/decide"):
                    return self._json(lifecycle.decide_approval(path[len("/api/approvals/"):-len("/decide")], body))
                if path == "/api/executions/prepare":
                    return self._json(lifecycle.prepare_execution(body))
                if path.startswith("/api/executions/") and path.endswith("/receipt"):
                    return self._json(lifecycle.execution_receipt(path[len("/api/executions/"):-len("/receipt")], body))
                if path == "/api/validation/prepare":
                    return self._json(selected.prepare_validation(body.get("task_ids")))
                for suffix, operation in (("/update", lifecycle.update_task), ("/status", lifecycle.set_status), ("/postvalidate", lifecycle.postvalidate)):
                    if path.startswith("/api/tasks/") and path.endswith(suffix):
                        return self._json(operation(path[len("/api/tasks/"):-len(suffix)], body))
                if path.startswith("/api/tasks/") and path.endswith("/plan"):
                    return self._json(selected.plan(path[len("/api/tasks/"):-len("/plan")]))
                if path == "/api/decisions":
                    return self._json(selected.record_decision(body.get("task_id"), body.get("decision"), body.get("reason")))
                # Evidence import is intentionally CLI/MCP only, not a generic browser upload.
                self._json({"error": "No enabled EBS execution or upload endpoint"}, 404)
            except (RegistryError, ValueError, TypeError, KeyError) as exc:
                self._json({"error": str(exc)}, 400)

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
