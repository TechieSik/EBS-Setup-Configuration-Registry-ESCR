#!/usr/bin/env python3
"""Command line entry point; Python 3.11+ standard library only."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core/runtime"))
from ebs_registry.common import RegistryError, read_json
from ebs_registry.engine import Registry
from ebs_registry.workbook import import_workbook


def main(argv=None):
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--project")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Check runtime, module catalog and project readiness")
    sub.add_parser("status", help="Read the shared project snapshot")
    sub.add_parser("list-projects", help="List existing local implementation workspaces")
    pc_review = sub.add_parser("build-pc-review", help="Reconcile the reviewed PC BR100 and V4 workbook into a private review project and reusable catalog")
    pc_review.add_argument("--br100", required=True, type=Path)
    pc_review.add_argument("--configuration", required=True, type=Path)
    create = sub.add_parser("create-project", help="Create an explicit SCM implementation project")
    create.add_argument("--name", required=True)
    create.add_argument("--objective", required=True)
    create.add_argument("--modules", nargs="+", required=True)
    create.add_argument("--customer", default="")
    author = sub.add_parser("create-task", help="Author a project task from JSON")
    author.add_argument("path", type=Path)
    update = sub.add_parser("update-task", help="Update a task definition from JSON")
    update.add_argument("task_id"); update.add_argument("path", type=Path)
    transition = sub.add_parser("task-status", help="Record a local lifecycle transition")
    transition.add_argument("task_id"); transition.add_argument("--status", required=True); transition.add_argument("--reason", required=True)
    intake = sub.add_parser("intake", help="Record objective, scope and requirement intake")
    intake.add_argument("path", type=Path)
    art = sub.add_parser("artifact", help="Record requirements, baseline, design or handover evidence")
    art.add_argument("path", type=Path)
    global_plan = sub.add_parser("plan-workflow", help="Compute stable dependency order and blockers")
    global_plan.add_argument("--tasks", nargs="+")
    ready = sub.add_parser("prevalidation", help="Run local readiness or record an explicit scoped skip")
    ready.add_argument("--choice", choices=["run", "skip"], required=True); ready.add_argument("--reason", default="")
    for name in ("request-approval", "prepare-execution"):
        item = sub.add_parser(name); item.add_argument("path", type=Path)
    for name in ("decide-approval", "execution-receipt", "postvalidate"):
        item = sub.add_parser(name); item.add_argument("id"); item.add_argument("path", type=Path)
    sub.add_parser("resume", help="Read resumable actions and unknown outcomes")
    imp = sub.add_parser("import-workbook", help="Read a workbook and persist private project inputs")
    imp.add_argument("path", type=Path)
    cfg = sub.add_parser("configure-environment", help="Pin an environment from a credential-free JSON file")
    cfg.add_argument("path", type=Path)
    prepare = sub.add_parser("prepare-validation", help="Produce SELECT packets for a host SQLcl MCP agent")
    prepare.add_argument("--tasks", nargs="+")
    ingest = sub.add_parser("ingest-results", help="Evaluate a complete SQLcl MCP result envelope")
    ingest.add_argument("path", type=Path)
    plan = sub.add_parser("plan", help="Save a task plan without executing EBS configuration")
    plan.add_argument("task_id")
    decision = sub.add_parser("decision", help="Record local review metadata only")
    decision.add_argument("task_id")
    decision.add_argument("--decision", required=True, choices=["accepted", "deferred", "needs_review"])
    decision.add_argument("--reason", required=True)
    serve = sub.add_parser("serve", help="Open loopback HTTP service; no automatic EBS connection")
    serve.add_argument("--port", type=int, default=4327)
    sub.add_parser("mcp", help="Serve a registry MCP facade on stdin/stdout")
    args = parser.parse_args(argv)
    try:
        from ebs_registry.lifecycle import Lifecycle
        if args.command == "build-pc-review":
            from ebs_registry.pc_catalog import build_review
            print(json.dumps(build_review(args.root, args.project, args.br100, args.configuration), indent=2, ensure_ascii=False))
            return 0
        args.project = args.project or "pc-poc"
        if args.command == "create-project":
            result = Lifecycle.create_project(args.root, {"project_id": args.project, "name": args.name, "objective": args.objective, "module_ids": args.modules, "customer": args.customer})
            print(json.dumps(result, indent=2, ensure_ascii=False)); return 0
        if args.command == "list-projects":
            print(json.dumps(Lifecycle.projects(args.root), indent=2, ensure_ascii=False)); return 0
        registry = Registry(args.root, args.project)
        lifecycle = registry.lifecycle
        if args.command == "create-task":
            result = lifecycle.create_task(read_json(args.path))
        elif args.command == "update-task":
            result = lifecycle.update_task(args.task_id, read_json(args.path))
        elif args.command == "task-status":
            result = lifecycle.set_status(args.task_id, {"status": args.status, "reason": args.reason})
        elif args.command == "intake":
            result = lifecycle.intake(read_json(args.path))
        elif args.command == "artifact":
            result = lifecycle.artifact(read_json(args.path))
        elif args.command == "plan-workflow":
            result = lifecycle.plan(args.tasks)
        elif args.command == "prevalidation":
            result = lifecycle.prevalidate({"choice": args.choice, "reason": args.reason})
        elif args.command == "request-approval":
            result = lifecycle.request_approval(read_json(args.path))
        elif args.command == "decide-approval":
            result = lifecycle.decide_approval(args.id, read_json(args.path))
        elif args.command == "prepare-execution":
            result = lifecycle.prepare_execution(read_json(args.path))
        elif args.command == "execution-receipt":
            result = lifecycle.execution_receipt(args.id, read_json(args.path))
        elif args.command == "postvalidate":
            result = lifecycle.postvalidate(args.id, read_json(args.path))
        elif args.command == "resume":
            result = lifecycle.resume()
        elif args.command == "import-workbook":
            catalog = import_workbook(args.path)
            registry.store.import_catalog(catalog)
            result = {"imported_tasks": len(catalog["tasks"]), "source": catalog["source"], "project_id": args.project}
        elif args.command == "configure-environment":
            result = registry.configure_environment(read_json(args.path))
        elif args.command == "status":
            result = registry.snapshot()
        elif args.command == "prepare-validation":
            result = registry.prepare_validation(args.tasks)
        elif args.command == "ingest-results":
            result = registry.ingest_results(read_json(args.path))
        elif args.command == "plan":
            result = registry.plan(args.task_id)
        elif args.command == "decision":
            result = registry.record_decision(args.task_id, args.decision, args.reason)
        elif args.command == "doctor":
            result = {"python": sys.version.split()[0], "python_supported": sys.version_info >= (3, 11), "dependencies": "Python standard library only", "root": str(registry.store.root), "project_id": args.project, "task_count": len(registry.store.tasks()), "environment_configured": bool(registry.store.setting("environment")), "sqlcl_transport": "host-mediated; no automatic connection", "ebs_execution_enabled": False}
        elif args.command == "serve":
            from ebs_registry.server import make_server
            server = make_server(registry, args.port)
            print(f"EBS Registry console: http://127.0.0.1:{server.server_port} (project {args.project})", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                server.server_close()
            return 0
        elif args.command == "mcp":
            from ebs_registry.mcp import serve_stdio
            serve_stdio(registry)
            return 0
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (RegistryError, ValueError, OSError, KeyError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
