"""One workflow service consumed by the CLI, console and MCP facade."""
from __future__ import annotations

import json
import secrets
from datetime import datetime, timedelta, timezone

from . import adapters
from .adapters import IDENTITY_KEYS, READ_TASKS, build_queries, normalized_null
from .common import RegistryError, canonical, digest, identifier, now, parse_time, read_json, write_json
from .store import Store


class Registry:
    def __init__(self, root, project_id="pc-poc"):
        self.store = Store(root, project_id)
        from pathlib import Path
        self.adapter_revision = digest(Path(adapters.__file__).read_text(encoding="utf-8"))
        if self.store.setting("adapter_revision") != self.adapter_revision:
            with self.store.db() as db:
                db.execute("DELETE FROM observations")
                db.execute("UPDATE packets SET status='superseded' WHERE status='pending_agent'")
            self.store.set_setting("adapter_revision", self.adapter_revision)
            self.store.export()

    @property
    def lifecycle(self):
        from .lifecycle import Lifecycle
        return Lifecycle(self)

    def configure_environment(self, environment):
        identifier(environment.get("environment_id"))
        expected = environment.get("expected_identity", {})
        if any(not isinstance(expected.get(key), str) or not expected[key].strip() or expected[key] == "REQUIRED" for key in IDENTITY_KEYS):
            raise RegistryError("Pin db_name, instance_name, service_name, session_user, current_schema and ebs_release")
        if not environment.get("connection_name"):
            raise RegistryError("A saved SQLcl connection alias is required; never put credentials here")
        if any(word in canonical(environment).lower() for word in ('"password"', '"access_token"', '"private_key"', '"connect_string"')):
            raise RegistryError("Environment configuration cannot contain credentials or connect strings")
        self.lifecycle.invalidate_for_change("Expected EBS target changed")
        environment = dict(environment)
        environment["verification"] = {"status": "REFERENCE_ONLY", "checked_at": None}
        environment["execution_enabled"] = False
        environment["transport"] = "host-mediated-sqlcl-mcp"
        self.store.set_setting("environment", environment)
        project = self.store.setting("project")
        project["environment_id"] = environment["environment_id"]
        self.store.set_setting("project", project)
        with self.store.db() as db:
            db.execute("DELETE FROM observations")
            db.execute("UPDATE packets SET status='superseded' WHERE status='pending_agent'")
        self.store.export()
        return environment

    def _decorate(self, task, observations):
        task = dict(task)
        task_id = task["task_id"]
        task["observation"] = observations.get(task_id, {"status": "UNKNOWN", "checked_at": None, "message": "No current query evidence imported", "checks": []})
        task["capability"] = {"read_only": task_id in READ_TASKS, "execution": False, "transport": "host-mediated-sqlcl-mcp"}
        module_id = identifier(task.get("module_id") or self.store.setting("project")["module_id"])
        path = self.store.root / f"knowledge/capabilities/{module_id}-capabilities.json"
        if path.exists():
            descriptor = next((item for item in read_json(path).get("capabilities", []) if item.get("task_id") == task_id), None)
            if descriptor:
                task["capability"].update(skill_path=descriptor.get("skill_path"), effective_route=descriptor.get("effective_route"), manual_route_override=descriptor.get("manual_route_override", False), detail=descriptor.get("runtime_capability", {}).get("detail"))
                task["effective_route"] = descriptor.get("effective_route")
                task["declared_interfaces"] = descriptor.get("declared_interfaces", [])
                task["procedure"] = descriptor.get("procedure", [])
                task["postconditions"] = descriptor.get("postconditions", [])
        blockers = []
        if task_id not in READ_TASKS:
            blockers.append("Read adapter not implemented; documented route remains visible")
        for dependency in task.get("dependencies", []):
            status = observations.get(dependency, {}).get("status", "UNKNOWN")
            if status != "PASS":
                blockers.append(f"Dependency {dependency}: {status}. Review applicability and record-level prerequisites.")
        required = [field["field_id"] for record in task.get("records", []) for field in record.get("fields", []) if field.get("value_state") == "NEEDS_INPUT" and str(field.get("applicability", "")).lower().startswith("required")]
        if required:
            blockers.append(f"{len(required)} required fields need scope/input review")
        task["blockers"] = blockers
        return task

    def snapshot(self):
        observations = self.store.observations()
        tasks = [self._decorate(task, observations) for task in self.store.tasks()]
        runs = self.store.runs()
        counts = {status: sum(task["observation"]["status"] == status for task in tasks) for status in ("PASS", "PARTIAL", "DIFFERENT", "MISSING", "UNKNOWN", "ERROR")}
        environment = self.store.setting("environment", {"environment_id": "unconfigured", "label": "No environment configured", "expected_identity": {}, "verification": {"status": "REFERENCE_ONLY", "checked_at": None}})
        verification = environment.get("verification", {})
        if verification.get("checked_at"):
            verification["age_seconds"] = max(0, int((datetime.now(timezone.utc) - parse_time(verification["checked_at"])).total_seconds()))
            verification["fresh"] = verification["age_seconds"] <= 3600
        workflow = self.lifecycle.snapshot()
        for task in tasks:
            task["workflow"] = workflow["tasks"].get(task["task_id"], {"status": "not_started"})
        return {"version": "0.2.0", "project": self.store.setting("project"), "environment": environment, "workflow": workflow,
                "summary": {"tasks_total": len(tasks), "validated": counts["PASS"], "needs_attention": counts["DIFFERENT"] + counts["MISSING"] + counts["ERROR"], "unknown": counts["UNKNOWN"], "partial": counts["PARTIAL"], "runs": len(runs), "by_status": counts},
                "tasks": tasks, "runs": runs, "decisions": self.store.decisions(),
                "capabilities": [{"name": "Project/task authoring and lifecycle", "status": "implemented"}, {"name": "Dependency sequencing and scoped prevalidation", "status": "implemented"}, {"name": "Single-use approval-bound EBS execution handoff", "status": "implemented; external host performs approved operation"}, {"name": "Workbook task/record/field import", "status": "implemented"}, {"name": "Six PC read-adapter paths", "status": "implemented; see per-field coverage"}, {"name": "SQLcl MCP transport", "status": "host-agent handoff; no automatic remote execution"}, {"name": "Shared SQLite state and evidence", "status": "implemented"}],
                "limitations": ["Workbook API availability is a source declaration, not a support certification", "Imported evidence is supplied by the host agent; not independently signed by Oracle", "PASS applies only to the selected records/assertions; dependency and scope review remains separate", "No configuration mutation is performed by this runtime"]}

    def task(self, task_id):
        task = self._decorate(self.store.task(task_id), self.store.observations())
        task["workflow"] = self.lifecycle.snapshot()["tasks"].get(task_id, {"status": "not_started"})
        return task

    def prepare_validation(self, task_ids=None):
        environment = self.store.setting("environment")
        if not environment:
            raise RegistryError("Configure and pin the exact EBS environment first")
        if task_ids is None:
            project = self.store.setting("project")
            selected_modules = project.get("module_ids", [project["module_id"]])
            task_ids = [task["task_id"] for task in self.store.tasks() if task["task_id"] in READ_TASKS and task.get("module_id", project["module_id"]) in selected_modules]
        if not isinstance(task_ids, list) or not task_ids or len(set(task_ids)) != len(task_ids):
            raise RegistryError("Select a nonempty list of unique task IDs")
        queries, task_gaps = [], {}
        for task_id in task_ids:
            task = self.store.task(task_id)
            project = self.store.setting("project")
            if task.get("module_id", project["module_id"]) not in project.get("module_ids", [project["module_id"]]):
                raise RegistryError("Task is outside the project's selected module scope")
            built, gaps = build_queries(task, environment)
            unresolved = [field["field_id"] for record in task.get("records", []) for field in record.get("fields", []) if field.get("value_state") == "NEEDS_INPUT" and str(field.get("applicability", "")).lower().startswith("required")]
            if unresolved:
                gaps.append("Required selected inputs need review: " + ", ".join(unresolved))
            queries.extend(built)
            task_gaps[task_id] = gaps
        if not queries:
            raise RegistryError("Selected tasks have no runnable reviewed read queries; review their input/adapter gaps")
        created = datetime.now(timezone.utc)
        packet = {"schema_version": "1.0", "packet_id": "val_" + secrets.token_hex(12), "project_id": self.store.project_id,
                  "environment_id": environment["environment_id"], "environment": environment,
                  "created_at": created.isoformat().replace("+00:00", "Z"), "expires_at": (created + timedelta(hours=1)).isoformat().replace("+00:00", "Z"),
                  "state": "pending_agent", "task_ids": task_ids, "task_gaps": task_gaps,
                  "catalog_sha256": digest(self.store.tasks()), "adapter_revision": self.adapter_revision, "queries": queries,
                  "instructions": "Host agent: verify the authorized SQLcl MCP connection; execute these SELECT queries unchanged; collect every query result/error with the exact query_id and sha256; import one complete results envelope. Never use a rollback rehearsal as a read query."}
        with self.store.db() as db:
            db.execute("INSERT INTO packets VALUES (?,?,?)", (packet["packet_id"], canonical(packet), "pending_agent"))
        write_json(self.store.directory / f"artifacts/validation/{packet['packet_id']}/packet.json", packet)
        return packet

    @staticmethod
    def _compare(query, rows):
        if len(rows) != 1:
            return {"query_id": query["query_id"], "status": "ERROR", "checks": [], "message": "Aggregate query must return exactly one evidence row"}
        row = rows[0]
        checks = []
        for expected in query["assertions"]:
            column = expected["column"]
            if column not in row:
                raise RegistryError(f"Missing assertion column {column} in {query['query_id']}")
            observed = normalized_null(row[column])
            wanted = normalized_null(expected.get("expected"))
            checks.append({"query_id": query["query_id"], "label": expected["label"], "column": column, "expected": wanted, "observed": observed, "status": "PASS" if observed == wanted else "DIFFERENT", "source": expected.get("source", {})})
        count = normalized_null(row.get("MATCH_COUNT"))
        status = "MISSING" if count == "0" else "DIFFERENT" if any(check["status"] != "PASS" for check in checks) else "PASS"
        if count and count not in ("0", "1"):
            status = "DIFFERENT"
        return {"query_id": query["query_id"], "status": status, "checks": checks, "message": query["purpose"]}

    def ingest_results(self, envelope):
        packet = self.store.packet(envelope.get("packet_id", ""))
        if packet["state"] != "pending_agent":
            raise RegistryError("Packet was already consumed or superseded; prepare a new validation")
        timestamp = datetime.now(timezone.utc)
        if timestamp > parse_time(packet["expires_at"]):
            raise RegistryError("Validation packet expired; prepare fresh queries")
        if envelope.get("collector") != "sqlcl-mcp":
            raise RegistryError("Collector must identify the host SQLcl MCP route")
        collected = parse_time(envelope.get("collected_at"))
        if collected < parse_time(packet["created_at"]) - timedelta(seconds=30) or collected > timestamp + timedelta(minutes=2):
            raise RegistryError("Evidence timestamp is outside this validation run")
        if packet["catalog_sha256"] != digest(self.store.tasks()):
            raise RegistryError("Workbook/catalog changed after the packet was prepared")
        if packet.get("adapter_revision") != self.adapter_revision:
            raise RegistryError("Read-adapter implementation changed after packet preparation")
        environment = self.store.setting("environment")
        if environment["expected_identity"] != packet["environment"]["expected_identity"] or environment["environment_id"] != packet["environment_id"]:
            raise RegistryError("Environment binding changed after validation preparation")
        results = envelope.get("results")
        if not isinstance(results, list):
            raise RegistryError("Results must be a list")
        ids = [item.get("query_id") for item in results]
        expected_ids = [item["query_id"] for item in packet["queries"]]
        if len(set(ids)) != len(ids) or set(ids) != set(expected_ids):
            raise RegistryError("Result set must contain every prepared query exactly once, including errors")
        by_id = {item["query_id"]: item for item in results}
        query_results, identities = [], []
        for query in packet["queries"]:
            result = by_id[query["query_id"]]
            if result.get("sha256") != query["sha256"]:
                raise RegistryError(f"Query hash mismatch: {query['query_id']}")
            if result.get("error"):
                query_results.append({"query_id": query["query_id"], "task_id": query["task_id"], "status": "ERROR", "checks": [], "message": str(result["error"])[:2000]})
                continue
            raw_rows = result.get("rows")
            if not isinstance(raw_rows, list) or not raw_rows or len(raw_rows) > 1000 or not all(isinstance(row, dict) for row in raw_rows):
                raise RegistryError(f"Missing or invalid rows: {query['query_id']}")
            rows = [{str(key).upper(): value for key, value in row.items()} for row in raw_rows]
            for row in rows:
                identity = {key: str(row.get(key.upper(), "")) for key in IDENTITY_KEYS}
                if any(identity[key].casefold() != environment["expected_identity"][key].casefold() for key in IDENTITY_KEYS):
                    raise RegistryError(f"Wrong or missing EBS identity in {query['query_id']}")
                captured = parse_time(row.get("CAPTURED_AT"))
                if captured < parse_time(packet["created_at"]) - timedelta(seconds=30) or captured > timestamp + timedelta(minutes=2):
                    raise RegistryError("Database capture timestamp is outside the prepared validation run")
                identities.append(identity)
            compared = self._compare(query, rows)
            query_results.append({**compared, "task_id": query["task_id"]})
        observations = {}
        priority = ("ERROR", "MISSING", "DIFFERENT")
        for task_id in packet["task_ids"]:
            pieces = [result for result in query_results if result["task_id"] == task_id]
            gaps = packet["task_gaps"].get(task_id, [])
            if not pieces:
                status = "UNKNOWN"
            else:
                status = next((candidate for candidate in priority if any(piece["status"] == candidate for piece in pieces)), "PARTIAL" if gaps else "PASS")
            observations[task_id] = {"status": status, "checked_at": envelope["collected_at"], "packet_id": packet["packet_id"], "message": "; ".join(gaps) if gaps else "Selected record assertions evaluated against supplied SQLcl MCP evidence", "checks": [check for piece in pieces for check in piece["checks"]], "query_results": pieces, "coverage_gaps": gaps, "evidence_trust": "host-agent-supplied"}
        run = {"run_id": packet["packet_id"], "kind": "read_only_validation", "status": "ERROR" if any(result["status"] == "ERROR" for result in query_results) else "evaluated", "started_at": packet["created_at"], "completed_at": now(), "task_ids": packet["task_ids"], "observations": observations, "query_count": len(query_results), "result_sha256": digest(envelope), "artifact_ref": f"artifacts/validation/{packet['packet_id']}/results.json", "collector": "sqlcl-mcp"}
        folder = self.store.directory / f"artifacts/validation/{packet['packet_id']}"
        write_json(folder / "results.json", envelope)
        write_json(folder / "evaluation.json", run)
        write_json(self.store.state / f"runs/{run['run_id']}.json", run)
        # Complete validation occurs before any state is updated.
        with self.store.db() as db:
            current = db.execute("SELECT status FROM packets WHERE packet_id=?", (packet["packet_id"],)).fetchone()
            if current[0] != "pending_agent":
                raise RegistryError("Packet has already been consumed")
            db.executemany("INSERT OR REPLACE INTO observations VALUES (?,?)", [(key, canonical(value)) for key, value in observations.items()])
            db.execute("INSERT INTO runs VALUES (?,?)", (run["run_id"], canonical(run)))
            db.execute("UPDATE packets SET status='consumed' WHERE packet_id=?", (packet["packet_id"],))
            if identities:
                environment["verification"] = {"status": "VERIFIED", "checked_at": envelope["collected_at"], "identity": identities[0], "source": "sqlcl-mcp supplied query results", "packet_id": packet["packet_id"]}
                db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", ("environment", canonical(environment)))
        self.store.export()
        return run

    def plan(self, task_id):
        task = self.task(task_id)
        plan = {"task_id": task_id, "title": task["title"], "environment": self.store.setting("environment", {}), "catalog_sha256": digest(self.store.tasks()), "created_at": now(), "source": task.get("source"), "dependencies": task.get("dependencies", []), "dependency_text": task.get("dependency_text", ""), "external_prerequisites": task.get("external_prerequisites", []), "blockers": task["blockers"], "records": task.get("records", []), "documented_api_routines": task.get("api_routines", []), "declared_interfaces": task.get("declared_interfaces", []), "procedure": task.get("procedure", []), "postconditions": task.get("postconditions", []), "capability": task["capability"], "support_classification": task.get("support_classification"), "execution_route": task.get("execution_route"), "observation": task["observation"], "execution_enabled": False, "next_action": "Review selected records, fresh target evidence, supported route and exact payload. Configuration writes require a separately implemented and approved adapter. This plan does not authorize EBS execution."}
        plan["effective_route"] = task.get("effective_route", "REVIEW_REQUIRED")
        for key in ("operational_baseline", "sequence", "tracker_order", "br100", "mapping_relationship", "mapping_basis", "prerequisite_sources", "host_skill_routes", "review_notes", "field_groups"):
            if key in task:
                plan[key] = task[key]
        # The canonical route is included in the immutable review hash.
        plan["plan_sha256"] = digest(plan)
        write_json(self.store.directory / f"artifacts/plans/{task_id}-{plan['plan_sha256'][:12]}.json", plan)
        return {"plan": plan}

    def record_decision(self, task_id, decision, reason):
        self.store.task(task_id)
        if decision not in {"accepted", "deferred", "needs_review"} or not isinstance(reason, str) or not reason.strip() or len(reason) > 4000:
            raise RegistryError("Decision must be accepted/deferred/needs_review with a reason")
        entry = {"task_id": task_id, "decision": decision, "reason": reason.strip(), "recorded_at": now(), "scope": "local_review_only", "authorizes_ebs_execution": False}
        with self.store.db() as db:
            cursor = db.execute("INSERT INTO decisions(body) VALUES (?)", (canonical(entry),))
            entry["decision_id"] = cursor.lastrowid
            db.execute("UPDATE decisions SET body=? WHERE decision_id=?", (canonical(entry), cursor.lastrowid))
        write_json(self.store.directory / f"decisions/decision-{entry['decision_id']}.json", entry)
        self.store.export()
        return entry
