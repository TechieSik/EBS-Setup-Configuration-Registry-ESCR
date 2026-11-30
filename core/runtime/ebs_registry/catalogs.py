"""EBS module catalog composition; Fusion task codes and flags are never reused.

Base definitions come from reviewed EBS workbooks/guides. Optional override files
must carry evidence and explicit task IDs. Project-authored tasks remain private.
"""
from __future__ import annotations

import copy
import re
from pathlib import Path

from .common import RegistryError, digest, identifier, read_json
from .workbook import _read_sheets


def load_module_catalog(root, module_id):
    identifier(module_id)
    root = Path(root)
    candidates = [root / f"knowledge/setup-task-catalog/modules/{module_id}-tasks.json", root / f"knowledge/setup-task-catalog/{module_id}-tasks.json"]
    base = next((path for path in candidates if path.is_file()), None)
    if base is None:
        raise RegistryError(f"No reviewed catalog is registered for module {module_id}")
    catalog = read_json(base)
    tasks = {task["task_id"]: copy.deepcopy(task) for task in catalog.get("tasks", [])}
    if len(tasks) != len(catalog.get("tasks", [])):
        raise RegistryError("Base catalog contains duplicate task IDs")
    override = root / f"knowledge/setup-task-catalog/overrides/{module_id}.json"
    provenance = [{"path": base.relative_to(root).as_posix(), "sha256": digest(catalog)}]
    if override.is_file():
        changes = read_json(override)
        if changes.get("module_id") != module_id or not changes.get("source_refs"):
            raise RegistryError("Catalog overrides require a matching module and source evidence")
        for task_id in changes.get("remove_task_ids", []):
            if task_id not in tasks:
                raise RegistryError("An override cannot remove an unknown task")
            del tasks[task_id]
        for task in changes.get("upsert_tasks", []):
            identifier(task.get("task_id"))
            if task.get("module_id", module_id) != module_id or not task.get("title") or not task.get("source_refs"):
                raise RegistryError("Override task needs correct module, title and evidence")
            tasks[task["task_id"]] = task
        provenance.append({"path": override.relative_to(root).as_posix(), "sha256": digest(changes)})
    for task in tasks.values():
        task["module_id"] = module_id
    return {**catalog, "tasks": list(tasks.values()), "composition": {"method": "reviewed EBS base plus evidence-backed overrides; project custom tasks stay separate", "sources": provenance, "sha256": digest(list(tasks.values()))}}


def workbook_catalog(path, module_id, module_name, source_refs, include_values=False):
    """Read the actual tracker/record structure; public mode never copies values.

    C/D/E meaning comes from the supplied workbook contract. Only D is an input;
    illustrative examples in E, evidence strings, reviewer names and owners are
    intentionally absent from the reusable output.
    """
    import hashlib
    path = Path(path)
    sheets = _read_sheets(path.read_bytes())
    tracker = sheets.get("Setup Tracker")
    if not tracker:
        raise RegistryError("Setup Tracker is required")
    tasks = []
    references = {}
    for row_no, row in tracker.items():
        task_id, tab = row.get("A", ""), row.get("D", "")
        if row_no <= 5 or not task_id or task_id == "ID":
            continue
        identifier(task_id)
        if tab not in sheets:
            raise RegistryError(f"Missing detail tab for {task_id}: {tab}")
        records = {}
        for index, cells in sheets[tab].items():
            field_id = cells.get("A", "")
            if index <= 5 or not re.fullmatch(r"[A-Z][A-Z0-9_-]*\d+\.\d+(?:\.\d+)*", field_id):
                continue
            record_id = field_id.split(".")[0]
            if record_id in references and references[record_id] != task_id:
                raise RegistryError(f"Ambiguous record ownership: {record_id}")
            references[record_id] = task_id
            record = records.setdefault(record_id, {"record_id": record_id, "title": f"Setup record {record_id}", "fields": []})
            raw = cells.get("D") or None
            field = {"field_id": field_id, "name": cells.get("C", field_id), "value": raw if include_values else None, "value_state": "PROVIDED" if include_values and raw is not None else "NEEDS_INPUT", "applicability": cells.get("F", "Review applicability"), "source": {"sheet": tab, "row": index, "value_cell": f"D{index}"}}
            record["fields"].append(field)
        routine_names = sorted(set(re.findall(r"APPS\.[A-Z][A-Z0-9_]*\.[A-Z][A-Z0-9_]*", row.get("M", "").upper())))
        task = {"task_id": task_id, "module_id": module_id, "title": row.get("C", task_id), "phase": row.get("B", "Setup"), "detail_tab": tab, "applicability": row.get("E", "Review applicability"), "dependencies": [], "external_prerequisites": [], "records": list(records.values()), "planned_status": "Not Started", "api_available": row.get("L", "").strip().casefold() == "yes", "api_routines": routine_names, "support_classification": "DECLARED_API_ROUTE_REQUIRES_REVIEW" if routine_names else "MANUAL_ROUTE", "execution_mode": "assisted", "source": {"sheet": "Setup Tracker", "row": row_no}, "source_refs": source_refs, "_dependency_text": row.get("F", "")}
        tasks.append(task)
    by_id = {task["task_id"]: task for task in tasks}
    if len(by_id) != len(tasks):
        raise RegistryError("Duplicate tracker tasks")
    for task in tasks:
        raw = task.pop("_dependency_text")
        dependencies = []
        for match in re.findall(r"\b[A-Z][A-Z0-9_]*\d+(?:\.\d+)*\b", raw):
            owner = match if match in by_id else references.get(match.split(".")[0])
            if owner and owner != task["task_id"] and owner not in dependencies:
                dependencies.append(owner)
        task["dependencies"] = dependencies
        # Preserve business prerequisites as text only in private project intake.
        if include_values and raw:
            task["dependency_text"] = raw
        task["external_prerequisites"] = ["Confirm approved business policy, target context and record-specific prerequisites against the cited EBS guide"]
    return {"schema_version": "1.0", "module_id": module_id, "module_name": module_name, "catalog_kind": "private_project" if include_values else "reusable_generic", "source": {"workbook_name": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "sheet": "Setup Tracker", **({"path": str(path)} if include_values else {})}, "tasks": tasks, "task_record_index": references}
