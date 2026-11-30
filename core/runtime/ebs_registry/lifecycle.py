"""Implementation lifecycle adapted from FSCR for EBS host-mediated operations.

This service manages projects, requirements, task plans, scoped readiness choices,
approvals and execution evidence. It never opens a database connection or dispatches
SQL. An issued handoff is explicitly different from a dispatched or successful EBS
operation. Actor strings record consent; they do not authenticate a person.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .adapters import IDENTITY_KEYS
from .common import RegistryError, canonical, digest, identifier, now, parse_time, read_json, write_json
from .store import Store

MODULE_IDS = frozenset({"pc", "po", "icx", "slm", "isp", "pon", "inv", "om", "svcproc"})
TASK_STATUSES = frozenset({"not_started", "ready", "in_progress", "awaiting_approval", "executing", "validation_pending", "completed", "blocked", "failed", "cancelled"})
ARTIFACT_KINDS = frozenset({"intake", "requirements", "baseline", "fit_gap", "blueprint", "test_plan", "handover", "task_mapping", "execution_script"})
ROUTES = frozenset({"manual", "sqlcl_supported_api", "concurrent_request", "fndload", "open_interface"})
INFLIGHT = frozenset({"prepared", "submitted", "running", "unknown"})


def _id(prefix):
    return prefix + "_" + secrets.token_hex(12)


def _text(value, label, limit=4000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise RegistryError(f"{label} must be a nonempty string of at most {limit} characters")
    return value.strip()


def _private_values(value):
    """Reject credential-shaped content before it reaches project artifacts."""
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).casefold() in {"password", "passwd", "access_token", "refresh_token", "private_key", "client_secret", "cookie", "authorization"}:
                raise RegistryError("Credentials cannot be persisted in project artifacts")
            _private_values(child)
    elif isinstance(value, list):
        for child in value:
            _private_values(child)
    elif isinstance(value, str) and re.search(r"(?im)^\s*(?:connect|conn)\s+\S+/\S+|-----BEGIN .*PRIVATE KEY-----|\bBearer\s+[A-Za-z0-9._~-]{12,}", value):
        raise RegistryError("Use the host's saved connection; remove embedded credentials")


def _module_ids(values):
    if not isinstance(values, list) or not values or any(value not in MODULE_IDS for value in values) or len(set(values)) != len(values):
        raise RegistryError("Select unique supported SCM module IDs")
    return values


def _workflow():
    return {"schema_version": "2.0", "project_status": "draft", "revision": 0, "tasks": {}, "artifacts": [], "prevalidation": None, "plan": None, "approvals": [], "executions": [], "next_actions": []}


class Lifecycle:
    def __init__(self, registry):
        self.registry = registry
        self.store = registry.store

    @staticmethod
    def projects(root):
        import sqlite3
        projects = []
        for db_path in sorted((Path(root).resolve() / "project").glob("*/state/registry.sqlite3")):
            try:
                with sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True) as db:
                    row = db.execute("SELECT value FROM settings WHERE key='project'").fetchone()
                if row:
                    projects.append(json.loads(row[0]))
            except (OSError, ValueError, sqlite3.Error):
                continue
        return {"projects": projects}

    @staticmethod
    def create_project(root, payload):
        project_id = identifier(payload.get("project_id"))
        name = _text(payload.get("name"), "Project name", 120)
        objective = _text(payload.get("objective"), "Implementation objective", 8000)
        modules = _module_ids(payload.get("module_ids"))
        _private_values(payload)
        path = Path(root).resolve() / "project" / project_id
        if (path / "state/registry.sqlite3").exists():
            raise RegistryError("Project already exists; select it or choose a new project ID")
        store = Store(root, project_id)
        project = {"project_id": project_id, "name": name, "objective": objective, "customer": payload.get("customer", ""), "module_ids": modules, "module_id": modules[0], "scope": payload.get("scope", {}), "environment_id": "unconfigured", "status": "intake", "created_at": now(), "revision": 1}
        state = _workflow()
        state.update(project_status="intake", revision=1)
        store.set_setting("project", project)
        store.set_setting("workflow", state)
        # Seed reusable catalog task definitions, never another project's values.
        tasks = []
        for module_id in modules:
            candidates = [Path(root) / f"knowledge/setup-task-catalog/modules/{module_id}-tasks.json", Path(root) / f"knowledge/setup-task-catalog/{module_id}-tasks.json"]
            catalog_path = next((candidate for candidate in candidates if candidate.is_file()), None)
            if catalog_path:
                from .catalogs import load_module_catalog
                catalog = load_module_catalog(root, module_id)
                for source in catalog.get("tasks", []):
                    task = copy.deepcopy(source)
                    task["module_id"] = module_id
                    task.setdefault("planned_status", "Not Started")
                    task.setdefault("records", [])
                    for record in task["records"]:
                        for field in record.get("fields", []):
                            field.setdefault("name", field["field_id"])
                            field.setdefault("value", None)
                            field.setdefault("value_state", "NEEDS_INPUT")
                            field.setdefault("applicability", "Review applicability")
                    tasks.append(task)
        if tasks:
            store.import_catalog({"module_id": modules[0], "source": {"kind": "reusable_module_catalogs", "sha256": digest(tasks)}, "tasks": tasks})
        # The source template contains no business values, actors or target IDs.
        write_json(path / "artifacts/intake/objective.json", {"project_id": project_id, "objective": objective, "module_ids": modules, "created_at": now()})
        store.export()
        return project

    def _load(self, db, key, default=None):
        row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else copy.deepcopy(default)

    def _tasks(self, db):
        return [json.loads(row[0]) for row in db.execute("SELECT body FROM tasks ORDER BY rowid")]

    def _binding(self, db):
        project = self._load(db, "project")
        environment = self._load(db, "environment", {})
        tasks = self._tasks(db)
        scope = {key: project.get(key) for key in ("project_id", "objective", "module_ids", "module_id", "scope")}
        scope["environment"] = {key: environment.get(key) for key in ("environment_id", "expected_identity", "scope")}
        return {"scope_hash": digest(scope), "catalog_sha256": digest(tasks), "environment": environment}

    def _persist(self, db, state, event, details):
        state["revision"] += 1
        state["updated_at"] = now()
        project = self._load(db, "project")
        project.update(status=state["project_status"], revision=state["revision"], updated_at=state["updated_at"])
        db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", ("project", canonical(project)))
        db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", ("workflow", canonical(state)))
        db.execute("INSERT INTO workflow_events(created_at,body) VALUES (?,?)", (now(), canonical({"event": event, "details": details, "revision": state["revision"]})))

    def _invalidate(self, db, state, reason):
        if any(item["status"] in INFLIGHT for item in state["executions"]):
            raise RegistryError("An issued/unknown execution must be reconciled before changing bound scope or inputs")
        state["prevalidation"] = None
        state["plan"] = None
        state["project_status"] = "intake"
        for item in state["approvals"]:
            if item["status"] in {"requested", "approved"}:
                item.update(status="stale", stale_reason=reason)
        for task in state["tasks"].values():
            if task.get("status") == "completed":
                task.update(status="not_started", stale_reason=reason)
        db.execute("DELETE FROM observations")
        db.execute("UPDATE packets SET status='superseded' WHERE status='pending_agent'")

    def snapshot(self):
        with self.store.db() as db:
            state = self._load(db, "workflow", _workflow())
            tasks = self._tasks(db)
            binding = self._binding(db)
        for task in tasks:
            state["tasks"].setdefault(task["task_id"], {"status": "not_started", "owner": task.get("owner", "")})
        state["binding"] = binding
        state["next_actions"] = self._next_actions(state, tasks)
        return state

    def invalidate_for_change(self, reason):
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow())
            self._invalidate(db, state, reason)
            self._persist(db, state, "bound_context_changed", {"reason": reason})
        self.store.export()

    def _next_actions(self, state, tasks):
        result = []
        for execution in state["executions"]:
            if execution["status"] == "unknown":
                result.append({"kind": "reconcile", "execution_id": execution["execution_id"], "message": "Reconcile the unknown outcome before retrying any affected operation"})
            elif execution["status"] == "prepared":
                result.append({"kind": "host_handoff", "execution_id": execution["execution_id"], "message": "Review the issued packet and exact authorization before external execution"})
            elif execution["status"] in {"submitted", "running"}:
                result.append({"kind": "monitor", "execution_id": execution["execution_id"], "request_ids": execution.get("receipt", {}).get("request_ids", []), "message": "Read actual concurrent/interface status through the approved host route; submission is not completion"})
        if not state["plan"]:
            result.append({"kind": "plan", "message": "Resolve task scope, dependencies and source/target context"})
        if not state["prevalidation"]:
            result.append({"kind": "prevalidation", "message": "Choose run or explicitly skip readiness for the current scope"})
        for approval in state["approvals"]:
            if approval["status"] == "requested":
                result.append({"kind": "approval", "approval_id": approval["approval_id"], "message": "Exact target/payload review is pending"})
        for task in tasks:
            current = state["tasks"].get(task["task_id"], {}).get("status", "not_started")
            if current == "validation_pending":
                result.append({"kind": "postvalidate", "task_id": task["task_id"], "message": "Verify persisted setup and functional outcomes before completing the task"})
            elif current in {"not_started", "ready", "in_progress", "blocked", "failed"}:
                result.append({"kind": "review_task", "task_id": task["task_id"], "status": current})
        return result

    def create_task(self, payload):
        task_id = identifier(payload.get("task_id"))
        title = _text(payload.get("title"), "Task title", 240)
        module_id = payload.get("module_id")
        if module_id not in MODULE_IDS:
            raise RegistryError("Unsupported SCM module")
        _private_values(payload)
        dependencies = payload.get("dependencies", [])
        if not isinstance(dependencies, list) or any(identifier(value) == task_id for value in dependencies) or len(set(dependencies)) != len(dependencies):
            raise RegistryError("Dependencies must be unique task IDs and cannot reference the task itself")
        task = {"task_id": task_id, "title": title, "module_id": module_id, "phase": payload.get("phase", "Setup"), "owner": payload.get("owner", ""), "dependencies": dependencies, "external_prerequisites": payload.get("external_prerequisites", []), "records": payload.get("records", []), "applicability": payload.get("applicability", "Review approved scope"), "execution_mode": payload.get("execution_mode", "assisted"), "source_refs": payload.get("source_refs", []), "planned_status": "Not Started", "source": {"kind": "project_authored"}, "api_available": False, "support_classification": "PROJECT_ROUTE_REVIEW_REQUIRED", "detail_tab": "Project-authored task"}
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow())
            project = self._load(db, "project")
            if module_id not in project.get("module_ids", [project["module_id"]]):
                raise RegistryError("Task module is outside the project's selected scope")
            if db.execute("SELECT 1 FROM tasks WHERE task_id=?", (task_id,)).fetchone():
                raise RegistryError("Task already exists")
            self._invalidate(db, state, "Task catalog changed")
            db.execute("INSERT INTO tasks VALUES (?,?)", (task_id, canonical(task)))
            state["tasks"][task_id] = {"status": "not_started", "owner": task["owner"]}
            self._persist(db, state, "task_created", {"task_id": task_id})
        self.store.export()
        return task

    def update_task(self, task_id, payload):
        identifier(task_id)
        allowed = {"title", "owner", "dependencies", "external_prerequisites", "records", "applicability", "execution_mode", "source_refs"}
        if not isinstance(payload, dict) or not payload or set(payload) - allowed:
            raise RegistryError("Only task title, owner, dependencies, records, scope, mode and source references are editable")
        _private_values(payload)
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT body FROM tasks WHERE task_id=?", (task_id,)).fetchone()
            if not row:
                raise RegistryError("Unknown task")
            state = self._load(db, "workflow", _workflow())
            self._invalidate(db, state, "Task definition changed")
            task = json.loads(row[0]); task.update(payload)
            _text(task["title"], "Task title", 240)
            if not isinstance(task["dependencies"], list) or len(set(task["dependencies"])) != len(task["dependencies"]) or any(identifier(value) == task_id for value in task["dependencies"]):
                raise RegistryError("Invalid task dependencies")
            db.execute("UPDATE tasks SET body=? WHERE task_id=?", (canonical(task), task_id))
            state["tasks"].setdefault(task_id, {"status": "not_started"})["owner"] = task.get("owner", "")
            self._persist(db, state, "task_updated", {"task_id": task_id, "fields": list(payload)})
        self.store.export()
        return task

    def set_status(self, task_id, payload):
        self.store.task(task_id)
        status = payload.get("status")
        if status not in TASK_STATUSES:
            raise RegistryError("Invalid task lifecycle status")
        if status in {"completed", "executing", "validation_pending", "awaiting_approval"}:
            raise RegistryError("Use postvalidation, approved handoff or execution receipts for this lifecycle transition")
        reason = _text(payload.get("reason"), "Transition reason")
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow())
            old = state["tasks"].get(task_id, {})
            if old.get("status") == "executing" or any(task_id in item["task_ids"] and item["status"] in INFLIGHT for item in state["executions"]):
                raise RegistryError("Reconcile the issued/unknown execution before changing its task status")
            state["tasks"][task_id] = {**old, "status": status, "reason": reason, "updated_at": now(), "evidence_refs": payload.get("evidence_refs", [])}
            self._persist(db, state, "task_status", {"task_id": task_id, "status": status, "reason": reason})
        self.store.export()
        return state["tasks"][task_id]

    def intake(self, payload):
        _private_values(payload)
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow())
            self._invalidate(db, state, "Implementation scope changed")
            project = self._load(db, "project")
            if "module_ids" in payload:
                project["module_ids"] = _module_ids(payload["module_ids"])
                project["module_id"] = project["module_ids"][0]
            if "objective" in payload:
                project["objective"] = _text(payload["objective"], "Objective", 8000)
            if "scope" in payload:
                if not isinstance(payload["scope"], dict):
                    raise RegistryError("Scope must be an object")
                project["scope"] = payload["scope"]
            db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", ("project", canonical(project)))
            self._persist(db, state, "intake_updated", {"fields": list(payload)})
        return self.artifact({"kind": "intake", "content": payload, "source_refs": payload.get("source_refs", [])})

    def artifact(self, payload):
        kind = payload.get("kind")
        if kind not in ARTIFACT_KINDS or not isinstance(payload.get("content"), dict):
            raise RegistryError("Select a supported artifact kind and object content")
        _private_values(payload)
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow())
            binding = self._binding(db)
            artifact = {"artifact_id": _id("artifact"), "kind": kind, "project_id": self.store.project_id, "created_at": now(), "scope_hash": binding["scope_hash"], "catalog_sha256": binding["catalog_sha256"], "content": payload["content"], "source_refs": payload.get("source_refs", [])}
            artifact["sha256"] = digest(artifact)
            artifact["path"] = f"artifacts/lifecycle/{kind}/{artifact['artifact_id']}.json"
            write_json(self.store.directory / artifact["path"], artifact)
            state["artifacts"].append({key: value for key, value in artifact.items() if key != "content"})
            self._persist(db, state, "artifact_recorded", {"artifact_id": artifact["artifact_id"], "kind": kind})
        self.store.export()
        return artifact

    def plan(self, task_ids=None):
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow())
            project = self._load(db, "project")
            modules = project.get("module_ids", [project["module_id"]])
            tasks = [task for task in self._tasks(db) if task.get("module_id", project["module_id"]) in modules]
            by_id = {task["task_id"]: task for task in tasks}
            selected = list(by_id) if task_ids is None else task_ids
            if not isinstance(selected, list) or not selected or len(set(selected)) != len(selected) or set(selected) - set(by_id):
                raise RegistryError("Select unique existing tasks")
            # Prerequisites join the plan; the source order is retained for stable ties.
            needed = set(selected); missing = set(); pending = list(selected)
            while pending:
                task_id = pending.pop()
                for dependency in by_id[task_id].get("dependencies", []):
                    if dependency not in by_id:
                        missing.add(dependency)
                    elif dependency not in needed:
                        needed.add(dependency); pending.append(dependency)
            indegree = {key: sum(dep in needed for dep in by_id[key].get("dependencies", [])) for key in needed}
            ordered = []; ready = [key for key in by_id if key in needed and indegree[key] == 0]
            source_order = {key: index for index, key in enumerate(by_id)}
            while ready:
                ready.sort(key=source_order.__getitem__)
                key = ready.pop(0); ordered.append(key)
                for child in by_id:
                    if child in needed and key in by_id[child].get("dependencies", []):
                        indegree[child] -= 1
                        if indegree[child] == 0:
                            ready.append(child)
            cycles = [key for key in by_id if key in needed and key not in ordered]
            binding = self._binding(db)
            plan = {"plan_id": _id("plan"), "created_at": now(), "task_ids": [key for key in by_id if key in needed], "ordered_tasks": [{"task_id": key, "sequence": i + 1, "dependencies": by_id[key].get("dependencies", [])} for i, key in enumerate(ordered)], "cycles": cycles, "missing_dependencies": sorted(missing), "external_prerequisites": {key: by_id[key].get("external_prerequisites", []) for key in ordered}, "scope_hash": binding["scope_hash"], "catalog_sha256": binding["catalog_sha256"], "status": "blocked" if cycles or missing else "planned", "sequence_provenance": "Stable topological ordering of declared task dependencies; external/conditional prerequisites still require review"}
            plan["sha256"] = digest(plan)
            state["plan"] = plan; state["project_status"] = "blocked" if cycles or missing else "planned"
            write_json(self.store.directory / f"artifacts/planning/{plan['plan_id']}.json", plan)
            self._persist(db, state, "dependency_plan", {"plan_id": plan["plan_id"], "status": plan["status"]})
        self.store.export()
        return plan

    def prevalidate(self, payload):
        choice = payload.get("choice")
        if choice not in {"run", "skip"}:
            raise RegistryError("Explicitly choose run or skip readiness")
        if choice == "skip":
            _text(payload.get("reason"), "Readiness skip reason")
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow()); project = self._load(db, "project"); binding = self._binding(db)
            tasks = self._tasks(db)
            plan = state.get("plan")
            checks = []
            if choice == "run":
                conditions = [("objective", bool(project.get("objective")), "Implementation objective is recorded"), ("scope", bool(project.get("scope")), "Project scope is explicit"), ("task_catalog", bool(tasks), "Task mapping is nonempty"), ("dependency_plan", bool(plan and plan["status"] == "planned" and plan["catalog_sha256"] == binding["catalog_sha256"] and plan["scope_hash"] == binding["scope_hash"]), "Current dependency plan has no unresolved task IDs/cycles"), ("environment", bool(binding["environment"].get("expected_identity")), "Expected EBS target is pinned")]
                checks = [{"check_id": key, "status": "pass" if valid else "fail", "message": message, "evidence_refs": []} for key, valid, message in conditions]
                input_gaps = [field.get("field_id") for task in tasks for record in task.get("records", []) for field in record.get("fields", []) if field.get("value_state") == "NEEDS_INPUT" and str(field.get("applicability", "")).lower().startswith("required")]
                checks.append({"check_id": "input_completeness", "status": "unknown" if input_gaps else "pass", "message": f"{len(input_gaps)} required fields still need applicability/value review", "evidence_refs": input_gaps})
            status = "skipped" if choice == "skip" else "passed" if all(item["status"] == "pass" for item in checks) else "blocked"
            assessment = {"assessment_id": _id("readiness"), "choice": choice, "reason": payload.get("reason", ""), "status": status, "checks": checks, "scope_hash": binding["scope_hash"], "catalog_sha256": binding["catalog_sha256"], "created_at": now(), "does_not_waive": ["current_target_identity", "task_specific_support", "payload_review", "exact_execution_authorization", "postvalidation"]}
            state["prevalidation"] = assessment; state["project_status"] = "ready" if status in {"passed", "skipped"} else "blocked"
            write_json(self.store.directory / f"artifacts/readiness/{assessment['assessment_id']}.json", assessment)
            self._persist(db, state, "prevalidation_choice", {"choice": choice, "status": status})
        self.store.export()
        return assessment

    def _check_bound_readiness(self, state, binding):
        readiness = state.get("prevalidation")
        plan = state.get("plan")
        if not readiness or readiness["status"] not in {"passed", "skipped"} or readiness["scope_hash"] != binding["scope_hash"] or readiness["catalog_sha256"] != binding["catalog_sha256"]:
            raise RegistryError("Current scope needs accepted readiness or an explicit scoped skip")
        if not plan or plan["status"] != "planned" or plan["scope_hash"] != binding["scope_hash"] or plan["catalog_sha256"] != binding["catalog_sha256"]:
            raise RegistryError("A current resolved task plan is required")

    @staticmethod
    def _check_configuration_route(task):
        capability = task.get("capability", {})
        if capability.get("effective_route") == "MANUAL_UI" or capability.get("manual_route_override"):
            raise RegistryError(f"{task['task_id']} has an explicit manual route; use a manual handoff")

    def request_approval(self, payload):
        if self.store.setting("project", {}).get("scope", {}).get("review_kind") == "pc-v4-workbook-review":
            raise RegistryError("This project is for reviewing the PC V4 catalog and sequence. Resolve its source decisions before planning a target change.")
        _private_values(payload)
        task_ids = payload.get("task_ids")
        operation = payload.get("operation")
        change = payload.get("payload")
        if operation not in {"configure", "manual"} or not isinstance(change, dict) or change.get("route") not in ROUTES:
            raise RegistryError("Choose configure/manual with an explicit supported handoff route")
        if operation == "manual" and change["route"] != "manual":
            raise RegistryError("Manual operations must use the manual route")
        if operation == "configure" and change["route"] == "manual":
            raise RegistryError("Use the manual operation for a manual route")
        _text(payload.get("reason"), "Change purpose")
        if not isinstance(task_ids, list) or not task_ids or len(set(task_ids)) != len(task_ids):
            raise RegistryError("Select unique existing task IDs")
        for task_id in task_ids:
            task = self.registry.task(task_id)
            if operation == "configure":
                self._check_configuration_route(task)
                unresolved = [field.get("field_id") for record in task.get("records", []) for field in record.get("fields", []) if field.get("value_state") == "NEEDS_INPUT" and str(field.get("applicability", "")).lower().startswith("required")]
                if unresolved:
                    raise RegistryError(f"{task_id} has unresolved selected inputs: {', '.join(unresolved)}")
        if operation == "configure":
            routes = change.get("task_routes", [])
            if {item.get("task_id") for item in routes if isinstance(item, dict)} != set(task_ids) or not change.get("source_refs"):
                raise RegistryError("Every configured task needs a reviewed interface/support/source route")
            for item in routes:
                if not all(item.get(key) for key in ("interface_name", "support_classification", "source_ref")):
                    raise RegistryError("Interface support qualifications and source evidence are required")
                task = self.registry.task(item["task_id"])
                declared = task.get("declared_interfaces", [])
                if declared and item["interface_name"] not in {entry.get("name") for entry in declared}:
                    raise RegistryError("Requested interface conflicts with the reviewed task capability")
                if task.get("support_classification") == "INTERNAL_OR_RESTRICTED_ROUTE" and (item["support_classification"] != "internal_route_approved" or not item.get("route_exception")):
                    raise RegistryError("Internal/restricted routes require an explicit qualified route exception in the reviewed payload")
            script = self._artifact_path(change.get("script_ref", ""))
            if not script.is_file() or hashlib.sha256(script.read_bytes()).hexdigest() != change.get("script_sha256"):
                raise RegistryError("Execution handoff requires an existing immutable reviewed UTF-8 script artifact and its SHA-256")
            _private_values(script.read_text(encoding="utf-8-sig"))
        elif not change.get("checklist"):
            raise RegistryError("A manual handoff requires an explicit checklist")
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow()); binding = self._binding(db)
            self._check_bound_readiness(state, binding)
            project = self._load(db, "project")
            modules = project.get("module_ids", [project["module_id"]])
            if any(task.get("module_id", project["module_id"]) not in modules for task in self._tasks(db) if task["task_id"] in task_ids):
                raise RegistryError("Requested task belongs to an excluded module")
            plan_order = {item["task_id"]: item["sequence"] for item in state["plan"]["ordered_tasks"]}
            if set(task_ids) - set(plan_order):
                raise RegistryError("Every requested task must belong to the current resolved plan")
            task_ids = sorted(task_ids, key=plan_order.__getitem__)
            if not binding["environment"].get("expected_identity"):
                raise RegistryError("Pin the exact EBS environment before requesting authorization")
            for task_id in task_ids:
                task = next(task for task in self._tasks(db) if task["task_id"] == task_id)
                for dependency in task.get("dependencies", []):
                    if dependency not in task_ids and state["tasks"].get(dependency, {}).get("status") != "completed":
                        raise RegistryError(f"Complete or include prerequisite {dependency} before authorizing {task_id}")
                if any(task_id in item["task_ids"] and item["status"] in INFLIGHT for item in state["executions"]):
                    raise RegistryError("Reconcile the existing handoff before issuing another")
            approval = {"approval_id": _id("approval"), "task_ids": task_ids, "operation": operation, "payload": change, "reason": payload["reason"], "created_at": now(), "expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat().replace("+00:00", "Z"), "status": "requested", **binding}
            approval["binding_sha256"] = digest(approval)
            state["approvals"].append(approval)
            for task_id in task_ids:
                state["tasks"].setdefault(task_id, {})["status"] = "awaiting_approval"
            self._persist(db, state, "approval_requested", {"approval_id": approval["approval_id"]})
        write_json(self.store.directory / f"artifacts/approvals/{approval['approval_id']}.json", approval)
        self.store.export()
        return approval

    def _artifact_path(self, value):
        if not isinstance(value, str) or not value or Path(value).is_absolute():
            raise RegistryError("Use a relative immutable artifact inside this project")
        path = (self.store.directory / value).resolve()
        try:
            path.relative_to((self.store.directory / "artifacts").resolve())
        except ValueError as exc:
            raise RegistryError("Execution artifacts must stay inside this project's artifacts directory") from exc
        return path

    def decide_approval(self, approval_id, payload):
        actor = _text(payload.get("actor"), "Declared reviewer", 160)
        reason = _text(payload.get("reason"), "Approval reason")
        if payload.get("decision") not in {"approve", "reject"}:
            raise RegistryError("Choose approve or reject")
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow()); binding = self._binding(db)
            approval = next((item for item in state["approvals"] if item["approval_id"] == approval_id), None)
            if not approval or approval["status"] not in ({"requested", "approved"} if payload["decision"] == "reject" else {"requested"}):
                raise RegistryError("Approval is missing or no longer pending")
            if approval["binding_sha256"] != payload.get("reviewed_binding_sha256"):
                raise RegistryError("Review and provide the exact immutable approval binding hash")
            if any(approval[key] != binding[key] for key in ("scope_hash", "catalog_sha256")) or datetime.now(timezone.utc) > parse_time(approval["expires_at"]):
                raise RegistryError("Approval target, task inputs or validity period changed; request a new approval")
            decision = {"actor": actor, "reason": reason, "recorded_at": now(), "identity_basis": "declared_local_consent_not_authentication"}
            approval.setdefault("decision_history", []).append(decision)
            approval.update(status="approved" if payload["decision"] == "approve" else "rejected", decision=decision)
            self._persist(db, state, "approval_decided", {"approval_id": approval_id, "status": approval["status"]})
        self.store.export()
        return approval

    def prepare_execution(self, payload):
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow()); binding = self._binding(db)
            approval = next((item for item in state["approvals"] if item["approval_id"] == payload.get("approval_id")), None)
            if not approval or approval["status"] != "approved":
                raise RegistryError("A fresh, exact approved change is required; grants are one-use")
            self._check_bound_readiness(state, binding)
            if any(approval[key] != binding[key] for key in ("scope_hash", "catalog_sha256")) or datetime.now(timezone.utc) > parse_time(approval["expires_at"]):
                raise RegistryError("Approved scope/inputs changed or grant expired")
            if approval["operation"] == "configure":
                for task_id in approval["task_ids"]:
                    self._check_configuration_route(self.registry.task(task_id))
                verification = binding["environment"].get("verification", {})
                if verification.get("status") != "VERIFIED" or not verification.get("checked_at") or datetime.now(timezone.utc) - parse_time(verification["checked_at"]) > timedelta(hours=1):
                    raise RegistryError("Fresh SQLcl target evidence is required before a configuration handoff")
                script = self._artifact_path(approval["payload"]["script_ref"])
                if hashlib.sha256(script.read_bytes()).hexdigest() != approval["payload"]["script_sha256"]:
                    raise RegistryError("Approved execution artifact changed")
            if any(set(approval["task_ids"]) & set(item["task_ids"]) and item["status"] in INFLIGHT for item in state["executions"]):
                raise RegistryError("An existing/unknown handoff blocks duplicate dispatch")
            execution = {"execution_id": _id("execution"), "approval_id": approval["approval_id"], "task_ids": approval["task_ids"], "created_at": now(), "status": "prepared", "scope_hash": binding["scope_hash"], "catalog_sha256": binding["catalog_sha256"], "packet": {"target": binding["environment"], "task_ids": approval["task_ids"], "payload": approval["payload"], "route": approval["payload"]["route"], "approval_binding_sha256": approval["binding_sha256"], "instructions": "Host agent: independently confirm the user's exact authorization, active EBS identity, support classification, current prerequisites and immutable artifact. Use only the declared installed EBS skill/route. Record dispatch/result evidence. Do not retry an uncertain write; reconcile it. Issuing this packet does not execute EBS."}}
            approval["status"] = "consumed"
            state["executions"].append(execution); state["project_status"] = "in_progress"
            for task_id in execution["task_ids"]:
                state["tasks"].setdefault(task_id, {})["status"] = "executing"
            write_json(self.store.directory / f"artifacts/executions/{execution['execution_id']}/packet.json", execution)
            self._persist(db, state, "execution_handoff_issued", {"execution_id": execution["execution_id"], "no_external_dispatch": True})
        self.store.export()
        return execution

    def execution_receipt(self, execution_id, payload):
        status = payload.get("status")
        if status not in {"submitted", "running", "succeeded", "failed", "unknown"}:
            raise RegistryError("Receipt status must be submitted, running, succeeded, failed or unknown")
        if not payload.get("evidence_refs"):
            raise RegistryError("A dispatched outcome requires traceable evidence references")
        _private_values(payload)
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow()); binding = self._binding(db)
            execution = next((item for item in state["executions"] if item["execution_id"] == execution_id), None)
            if not execution or execution["status"] not in INFLIGHT:
                raise RegistryError("Execution is missing or already has a terminal receipt")
            if execution["status"] == "unknown" and not payload.get("reconciliation"):
                raise RegistryError("Unknown outcomes need explicit reconciliation evidence, not a retry receipt")
            identity = payload.get("environment_identity", {})
            expected = execution["packet"]["target"].get("expected_identity", {})
            if any(str(identity.get(key, "")).casefold() != str(expected.get(key, "")).casefold() or not expected.get(key) for key in IDENTITY_KEYS):
                raise RegistryError("Execution receipt has a missing or wrong EBS target identity")
            dispatched = parse_time(payload.get("dispatched_at"))
            if dispatched < parse_time(execution["created_at"]) - timedelta(seconds=30) or dispatched > datetime.now(timezone.utc) + timedelta(minutes=2):
                raise RegistryError("Dispatch time is outside this issued execution")
            if status in {"submitted", "running"} and not payload.get("request_ids"):
                raise RegistryError("Asynchronous status requires the actual external request IDs")
            if status in {"succeeded", "failed"}:
                completed = parse_time(payload.get("completed_at"))
                if completed < dispatched or completed > datetime.now(timezone.utc) + timedelta(minutes=2):
                    raise RegistryError("Terminal receipt completion time must follow dispatch and cannot be in the future")
            execution.setdefault("receipt_history", []).append({**payload, "recorded_at": now()})
            execution.update(status=status, receipt={**payload, "recorded_at": now(), "evidence_basis": "host_supplied_execution_evidence"})
            for task_id in execution["task_ids"]:
                state["tasks"].setdefault(task_id, {}).update(status="validation_pending" if status == "succeeded" else "failed" if status == "failed" else "executing" if status in {"submitted", "running"} else "blocked", execution_id=execution_id)
            state["project_status"] = "blocked" if status in {"failed", "unknown"} else "in_progress"
            write_json(self.store.directory / f"artifacts/executions/{execution_id}/receipt-{_id('r')}.json", execution["receipt"])
            self._persist(db, state, "execution_receipt", {"execution_id": execution_id, "status": status})
        self.store.export()
        return execution

    def postvalidate(self, task_id, payload):
        self.store.task(task_id)
        kind = payload.get("kind")
        evidence = payload.get("evidence_refs", [])
        if kind not in {"validation_run", "manual_review"} or not evidence:
            raise RegistryError("Postvalidation requires a validation_run/manual_review and evidence references")
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow()); binding = self._binding(db)
            task_state = state["tasks"].setdefault(task_id, {"status": "not_started"})
            if any(task_id in item["task_ids"] and item["status"] in INFLIGHT for item in state["executions"]):
                raise RegistryError("Resolve issued/unknown execution outcomes before postvalidation")
            if kind == "validation_run":
                row = db.execute("SELECT body FROM runs WHERE run_id=?", (payload.get("run_id"),)).fetchone()
                if not row:
                    raise RegistryError("Select an existing evaluated validation run")
                run = json.loads(row[0]); observation = run.get("observations", {}).get(task_id)
                packet_row = db.execute("SELECT body FROM packets WHERE packet_id=?", (run["run_id"],)).fetchone()
                packet = json.loads(packet_row[0]) if packet_row else {}
                if not observation or observation["status"] != "PASS" or packet.get("catalog_sha256") != binding["catalog_sha256"] or packet.get("adapter_revision") != self.registry.adapter_revision or packet.get("environment", {}).get("expected_identity") != binding["environment"].get("expected_identity"):
                    raise RegistryError("Task needs complete passing evidence for its current inputs and environment")
                if datetime.now(timezone.utc) - parse_time(observation["checked_at"]) > timedelta(hours=1):
                    raise RegistryError("Refresh stale postvalidation evidence")
                last_execution = next((item for item in reversed(state["executions"]) if task_id in item["task_ids"]), None)
                if last_execution and parse_time(observation["checked_at"]) < parse_time(last_execution["receipt"].get("completed_at") or last_execution["receipt"]["dispatched_at"]):
                    raise RegistryError("Postvalidation must occur after the execution")
            else:
                _text(payload.get("reviewer"), "Declared postvalidation reviewer", 160)
                _text(payload.get("reason"), "Manual review basis")
                checks = payload.get("checks")
                if not isinstance(checks, list) or not checks or any(not check.get("name") or check.get("status") != "pass" or not check.get("evidence_refs") for check in checks):
                    raise RegistryError("Every manual acceptance check needs a name, passing result and evidence")
            task_state.update(status="completed", completed_at=now(), postvalidation={**payload, "scope_hash": binding["scope_hash"], "catalog_sha256": binding["catalog_sha256"], "basis": "manual_attestation" if kind == "manual_review" else "evaluated_database_assertions"})
            all_tasks = self._tasks(db)
            state["project_status"] = "ready_for_review" if all(state["tasks"].get(task["task_id"], {}).get("status") in {"completed", "cancelled"} for task in all_tasks) else "in_progress"
            self._persist(db, state, "task_postvalidated", {"task_id": task_id, "basis": task_state["postvalidation"]["basis"]})
        self.store.export()
        return task_state

    def resume(self):
        state = self.snapshot()
        return {"project": self.store.setting("project"), "project_status": state["project_status"], "revision": state["revision"], "next_actions": state["next_actions"], "unknown_executions": [item for item in state["executions"] if item["status"] == "unknown"], "pending_approvals": [item for item in state["approvals"] if item["status"] == "requested"]}

    def complete_project(self, payload):
        reviewer = _text(payload.get("reviewer"), "Declared project reviewer", 160)
        reason = _text(payload.get("reason"), "Project completion basis")
        with self.store.db() as db:
            db.execute("BEGIN IMMEDIATE")
            state = self._load(db, "workflow", _workflow()); binding = self._binding(db)
            project = self._load(db, "project")
            modules = project.get("module_ids", [project["module_id"]])
            tasks = [task for task in self._tasks(db) if task.get("module_id", project["module_id"]) in modules]
            if not tasks or any(state["tasks"].get(task["task_id"], {}).get("status") not in {"completed", "cancelled"} for task in tasks):
                raise RegistryError("Every scoped task needs postvalidated completion or an explicit cancellation")
            if any(item["status"] in INFLIGHT for item in state["executions"]):
                raise RegistryError("Resolve all issued or unknown execution outcomes before handover")
            if any(item["status"] in {"requested", "approved"} and parse_time(item["expires_at"]) > datetime.now(timezone.utc) for item in state["approvals"]):
                raise RegistryError("Reject unused active approvals before completing the project")
            artifact = next((item for item in state["artifacts"] if item["artifact_id"] == payload.get("handover_id") and item["kind"] == "handover"), None)
            if not artifact or artifact["scope_hash"] != binding["scope_hash"] or artifact.get("catalog_sha256") != binding["catalog_sha256"] or not artifact.get("source_refs"):
                raise RegistryError("Record a current-scope handover artifact with source/evidence references")
            state["project_status"] = "completed"
            state["completion"] = {"reviewer": reviewer, "reason": reason, "handover_id": artifact["artifact_id"], "recorded_at": now(), "scope_hash": binding["scope_hash"], "catalog_sha256": binding["catalog_sha256"], "cancelled_tasks": [task["task_id"] for task in tasks if state["tasks"][task["task_id"]]["status"] == "cancelled"], "basis": "declared_project_acceptance_not_Oracle_certification"}
            self._persist(db, state, "project_completed", state["completion"])
        self.store.export()
        return state["completion"]
