"""SQLite is authoritative. JSON state/run files are portable projections."""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from .common import RegistryError, canonical, digest, identifier, now, write_json


class Store:
    def __init__(self, root, project_id="pc-poc"):
        self.root = Path(root).resolve()
        self.project_id = identifier(project_id)
        self.directory = self.root / "project" / self.project_id
        self.directory.mkdir(parents=True, exist_ok=True)
        self.state = self.directory / "state"
        self.state.mkdir(exist_ok=True)
        self.db_path = self.state / "registry.sqlite3"
        with self.db() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS tasks (task_id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS packets (packet_id TEXT PRIMARY KEY, body TEXT NOT NULL, status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS observations (task_id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS decisions (decision_id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS workflow_events (event_id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL, body TEXT NOT NULL);
            """)
            if db.execute("SELECT 1 FROM settings WHERE key='project'").fetchone() is None:
                project = {"project_id": self.project_id, "name": "Procurement Contracts pilot", "module_id": "pc", "environment_id": "unconfigured", "created_at": now()}
                db.execute("INSERT INTO settings VALUES (?,?)", ("project", canonical(project)))

    @contextmanager
    def db(self):
        connection = sqlite3.connect(self.db_path, timeout=15)
        try:
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def setting(self, key, default=None):
        with self.db() as db:
            row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
            return json.loads(row[0]) if row else default

    def set_setting(self, key, value):
        with self.db() as db:
            db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (key, canonical(value)))

    def tasks(self):
        with self.db() as db:
            rows = db.execute("SELECT body FROM tasks ORDER BY rowid").fetchall()
        return [json.loads(row[0]) for row in rows]

    def task(self, task_id):
        identifier(task_id)
        with self.db() as db:
            row = db.execute("SELECT body FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        if not row:
            raise RegistryError(f"Unknown task: {task_id}")
        return json.loads(row[0])

    def import_catalog(self, catalog):
        import copy
        incoming = copy.deepcopy(catalog.get("tasks", []))
        module_id = identifier(catalog["module_id"])
        for task in incoming:
            task.setdefault("module_id", module_id)
        existing = self.tasks()
        incoming_ids = {task["task_id"] for task in incoming}
        retained = [task for task in existing if task.get("module_id", self.setting("project")["module_id"]) != module_id or task.get("source", {}).get("kind") == "project_authored"]
        if incoming_ids & {task["task_id"] for task in retained}:
            raise RegistryError("Imported task IDs conflict with another module or project-authored task")
        tasks = retained + incoming
        ids = [identifier(task["task_id"]) for task in tasks]
        if not tasks or len(set(ids)) != len(ids):
            raise RegistryError("Catalog must contain unique task IDs")
        previous = self.setting("catalog_source", {})
        changed = previous.get("sha256") != catalog.get("source", {}).get("sha256") or digest(self.tasks()) != digest(tasks)
        with self.db() as db:
            workflow_row = db.execute("SELECT value FROM settings WHERE key='workflow'").fetchone()
            if changed and workflow_row:
                workflow = json.loads(workflow_row[0])
                if any(item["status"] in {"prepared", "submitted", "running", "unknown"} for item in workflow.get("executions", [])):
                    raise RegistryError("Reconcile issued/unknown executions before changing imported task inputs")
                workflow.update(prevalidation=None, plan=None, project_status="intake")
                for approval in workflow.get("approvals", []):
                    if approval["status"] in {"requested", "approved"}:
                        approval.update(status="stale", stale_reason="Imported task definitions changed")
                for task_state in workflow.get("tasks", {}).values():
                    if task_state.get("status") == "completed":
                        task_state.update(status="not_started", stale_reason="Imported task definitions changed")
                db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", ("workflow", canonical(workflow)))
            db.execute("DELETE FROM tasks")
            db.executemany("INSERT INTO tasks VALUES (?,?)", [(task["task_id"], canonical(task)) for task in tasks])
            if changed:
                db.execute("DELETE FROM observations")
                db.execute("UPDATE packets SET status='superseded' WHERE status='pending_agent'")
            db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", ("catalog_source", canonical(catalog.get("source", {}))))
            project = self.setting("project")
            project.update(module_id=catalog["module_id"], updated_at=now())
            db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", ("project", canonical(project)))
        write_json(self.directory / "artifacts/intake/workbook-catalog.json", catalog)
        self.export()

    def observations(self):
        with self.db() as db:
            return {row[0]: json.loads(row[1]) for row in db.execute("SELECT task_id,body FROM observations")}

    def runs(self):
        with self.db() as db:
            rows = db.execute("SELECT r.body,p.body FROM runs r LEFT JOIN packets p ON p.packet_id=r.run_id ORDER BY r.rowid DESC LIMIT 100").fetchall()
        current_catalog = digest(self.tasks())
        current_adapter = self.setting("adapter_revision")
        runs = []
        for body, packet_body in rows:
            run = json.loads(body)
            packet = json.loads(packet_body) if packet_body else {}
            run["evaluation_current"] = packet.get("adapter_revision") == current_adapter and packet.get("catalog_sha256") == current_catalog
            if not run["evaluation_current"]:
                run["original_status"] = run["status"]
                run["status"] = "superseded"
                run["superseded_reason"] = "Catalog or read-adapter revision changed; original evidence retained for audit only"
            runs.append(run)
        return runs

    def decisions(self):
        with self.db() as db:
            return [json.loads(row[0]) for row in db.execute("SELECT body FROM decisions ORDER BY decision_id DESC LIMIT 100")]

    def packet(self, packet_id):
        identifier(packet_id)
        with self.db() as db:
            row = db.execute("SELECT body,status FROM packets WHERE packet_id=?", (packet_id,)).fetchone()
        if not row:
            raise RegistryError("Unknown validation packet")
        value = json.loads(row[0])
        value["state"] = row[1]
        return value

    def export(self):
        project = self.setting("project")
        write_json(self.state / "project-state.json", {**project, "updated_at": now(), "state_version": "0.2.0", "authority": "registry.sqlite3", "catalog_source": self.setting("catalog_source", {}), "environment": self.setting("environment", {}), "observations": self.observations(), "workflow": self.setting("workflow", {})})
        artifacts = []
        for path in sorted((self.directory / "artifacts").rglob("*.json")):
            if path == self.directory / "artifacts/artifact-index.json":
                continue
            artifacts.append({"path": path.relative_to(self.directory).as_posix(), "size_bytes": path.stat().st_size})
        write_json(self.directory / "artifacts/artifact-index.json", {"project_id": self.project_id, "generated_at": now(), "artifacts": artifacts})
