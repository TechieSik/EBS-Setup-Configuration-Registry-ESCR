"""Reconcile the reviewed BR100 and V4 workbook into the EBS PC catalog."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .common import RegistryError, digest, read_json, write_json
from .engine import Registry
from .lifecycle import Lifecycle
from .workbook import _read_sheets, import_workbook, sanitize_catalog

CATALOG_DIR = "knowledge/setup-task-catalog"
DEFAULT_PROJECT = "pc-v4-review"


def _br100_steps(data):
    sheets = _read_sheets(data)
    rows = sheets.get("Contract Setups", {})
    steps = {}
    for number, row in sorted(rows.items()):
        step = row.get("A", "").strip()
        if not re.fullmatch(r"PC-[0-9]+", step):
            continue
        if step in steps or row.get("B", "").strip() != step or step not in sheets or not row.get("C"):
            raise RegistryError(f"Ambiguous or missing BR100 definition for {step}")
        steps[step] = {
            "step_id": step,
            "title": row["C"].strip(),
            "br100_order": len(steps) + 1,
            "br100_route": row.get("F", "").strip(),
            "source": {"sheet": "Contract Setups", "row": number, "range": f"A{number}:F{number}"},
        }
    if list(steps) != [f"PC-{n}" for n in range(1, 18)]:
        raise RegistryError("BR100 must contain the reviewed PC-1 through PC-17 design steps")
    return steps


def _resolve_sequence(tasks):
    """Apply V4 dependencies while preserving V4 row order for unrelated tasks."""
    by_id = {task["task_id"]: task for task in tasks}
    rank = {}
    remaining = {}
    for task_id, task in by_id.items():
        rank[task_id] = (task["source"]["row"], task_id)
        prerequisites = set(task["dependencies"])
        if task_id in prerequisites or prerequisites - by_id.keys():
            raise RegistryError(f"Unknown or self-referencing dependency for {task_id}")
        remaining[task_id] = prerequisites
    sequence = []
    while remaining:
        ready = [task_id for task_id, prerequisites in remaining.items() if not prerequisites]
        if not ready:
            raise RegistryError("Unresolved cycle in Procurement Contracts dependencies: " + ", ".join(sorted(remaining)))
        task_id = min(ready, key=rank.__getitem__)
        sequence.append(task_id)
        remaining.pop(task_id)
        for prerequisites in remaining.values():
            prerequisites.discard(task_id)
    return sequence


def _redact_legacy_narrative(catalog):
    """Redact the client label in three narrative cells, preserving all inputs."""
    for task in catalog["tasks"]:
        if task["task_id"] in {"OKC46", "OKC15"}:
            task["execution_route"] = re.sub(
                r"(?i)\b[\w-]+-project\s*\+\s*migration assistance\b",
                "oracle-ebs-migration-assistance",
                task["execution_route"],
            )
        if task["task_id"] == "OKC51":
            for record in task["records"]:
                for field in record["fields"]:
                    if field["field_id"] == "OKC51.01":
                        field["notes"] = re.sub(
                            r"(?i)\beight-segment\s+\w+\s+master\b",
                            "eight-segment historical payload",
                            field["notes"],
                        )


def _nested_field_groups(task):
    """Keep V4 nested records visible without changing field or lookup keys."""
    groups = {}
    for record in task["records"]:
        for field in record["fields"]:
            parts = field["field_id"].split(".")
            group_id = ".".join(parts[:-1])
            groups.setdefault(group_id, []).append(field["field_id"])
    return [{"group_id": group_id, "field_ids": field_ids} for group_id, field_ids in groups.items()]


def reconcile(root, br100, configuration):
    root = Path(root)
    br100, configuration = Path(br100).resolve(), Path(configuration).resolve()
    mapping = read_json(root / CATALOG_DIR / "pc-source-mapping.json")
    br100_data = br100.read_bytes()
    source_hashes = {"br100": hashlib.sha256(br100_data).hexdigest(), "configuration": hashlib.sha256(configuration.read_bytes()).hexdigest()}
    if source_hashes != mapping["reviewed_workbooks"]:
        raise RegistryError("Workbook revision differs from the reviewed PC crosswalk. Reconcile the new source before generating a catalog.")
    steps = _br100_steps(br100_data)
    private = import_workbook(configuration)
    if private["source"]["sha256"] != source_hashes["configuration"]:
        raise RegistryError("Configuration workbook changed during import")
    tasks = private["tasks"]
    mappings = mapping["mappings"]
    capabilities = {cap["task_id"]: cap for cap in read_json(root / "knowledge/capabilities/pc-capabilities.json")["capabilities"]}
    task_ids = {task["task_id"] for task in tasks}
    if task_ids != mappings.keys() or task_ids != capabilities.keys() or private["warnings"] or private["unresolved_dependencies"]:
        raise RegistryError("V4 tracker, reviewed mappings, capabilities and dependency resolution must agree")
    if {item["step"] for item in mappings.values() if item["step"]} != steps.keys():
        raise RegistryError("Every BR100 design step requires a reconciled catalog mapping")
    sequence = _resolve_sequence(tasks)
    _redact_legacy_narrative(private)
    private_map = {task["task_id"]: task for task in tasks}
    public = sanitize_catalog(private)
    public_map = {task["task_id"]: task for task in public["tasks"]}
    if public_map.keys() != private_map.keys():
        raise RegistryError("Reusable catalog and private catalog differ in task coverage")

    dependency_sources = {}
    for entry in private["dependency_reference_index"]:
        parent = entry["parent_task_id"]
        if parent and entry["task_id"] != parent:
            source = entry["source"]
            address = source.get("cell") or f"F{source['row']}"
            dependency_sources.setdefault(entry["task_id"], []).append({
                "requires_task_id": parent,
                "reference": entry["reference"],
                "source": {"sheet": source["sheet"], "cell": address},
                "applicability_requires_review": True,
            })

    for position, task_id in enumerate(sequence, 1):
        row = private_map[task_id]
        matched = mappings[task_id]
        step = steps.get(matched["step"])
        capability = capabilities[task_id]
        skill_path = capability["skill_path"]
        if not (root / skill_path).is_file():
            raise RegistryError(f"Missing task procedure for {task_id}")
        metadata = {
            "functional_area": matched["area"],
            "sequence": position,
            "tracker_order": row["source"]["row"] - 5,
            "br100": {**step, "detail_reference": matched.get("detail")} if step else None,
            "review_anchor": matched.get("review_anchor"),
            "mapping_relationship": matched["relationship"],
            "mapping_basis": matched["basis"],
            "prerequisite_sources": dependency_sources.get(task_id, []),
            "skill_path": skill_path,
            "effective_route": capability["effective_route"],
            "manual_route_override": capability.get("manual_route_override", False),
            "review_notes": [item for item in mapping["review_items"] if task_id in item["task_ids"]],
            "field_groups": _nested_field_groups(row),
            "operational_baseline": {"role": "configuration_v4", "dependency_column": "F", "api_columns": f"Setup Tracker!L{row['source']['row']}:N{row['source']['row']}", "input_column": "D"},
            "host_skill_routes": mapping["host_skill_routes"][task_id],
        }
        if task_id in {"OKC02", "OKC03", "OKC04", "OKC40", "OKC41"}:
            # Preserve the reviewed qualification even if the tracker route cell
            # names only an installed skill or an APPS package.
            for item in (row, public_map[task_id]):
                item["support_classification"] = "INTERNAL_OR_RESTRICTED_ROUTE"
        for item in (row, public_map[task_id]):
            item.update(metadata)

    public["tasks"] = [public_map[task_id] for task_id in sequence]
    private["tasks"] = [private_map[task_id] for task_id in sequence]
    # File paths and execution values stay in the private project.
    private["reference_sources"] = {
        "br100": {"source_role": "design_reference", "sha256": source_hashes["br100"], "sheet": "Contract Setups"},
        "configuration": private["source"],
    }
    public["review_revision"] = "pc-v4"
    public["br100_steps"] = list(steps.values())
    public["review_items"] = mapping["review_items"]
    public["functional_areas"] = mapping["functional_areas"]
    public["effective_task_ids"] = sequence
    fields = ("sequence", "task_id", "title", "functional_area", "br100", "tracker_order", "dependencies", "prerequisite_sources", "mapping_relationship", "mapping_basis", "source", "detail_tab", "effective_route", "review_notes", "skill_path", "host_skill_routes", "operational_baseline")
    ordered = {
        "schema_version": "1.0",
        "module_id": "pc",
        "review_revision": "pc-v4",
        "catalog_sha256": digest(public),
        "sequence_method": "V4 task dependencies with V4 tracker row order for ties. BR100 step order is retained for design traceability.",
        "tasks": [{key: row[key] for key in fields} for row in public["tasks"]],
        "review_items": mapping["review_items"],
    }
    hierarchy = {
        "schema_version": "1.0",
        "catalog_sha256": ordered["catalog_sha256"],
        "pillars": [{"pillar_id": "scm", "name": "Supply Chain Management", "modules": [{
            "module_id": "pc", "name": "Procurement Contracts",
            "functional_areas": [{"area_id": key, "name": title, "task_ids": [task["task_id"] for task in public["tasks"] if task["functional_area"] == key]} for key, title in mapping["functional_areas"].items()],
        }]}],
    }
    return public, private, ordered, hierarchy


def build_review(root, project_id, br100, configuration):
    root = Path(root).resolve()
    reusable, private, sequence, hierarchy = reconcile(root, br100, configuration)
    project_id = project_id or DEFAULT_PROJECT
    prior = next((p for p in Lifecycle.projects(root)["projects"] if p["project_id"] == project_id), None)
    if prior:
        existing = Registry(root, project_id)
        existing_catalog = read_json(existing.store.directory / "artifacts/intake/workbook-catalog.json")
        if prior.get("scope", {}).get("review_kind") != "pc-v4-workbook-review" or existing_catalog.get("reference_sources") != private["reference_sources"] or existing.store.tasks() != [{**task, "module_id": "pc"} for task in private["tasks"]]:
            raise RegistryError("Existing project differs from this workbook review. Choose a new project ID to preserve its work.")
        registry = existing
        plan = registry.lifecycle.snapshot()["plan"]
        if not plan or [row["task_id"] for row in plan["ordered_tasks"]] != reusable["effective_task_ids"]:
            plan = registry.lifecycle.plan()
    else:
        Lifecycle.create_project(root, {"project_id": project_id, "name": "Procurement Contracts V4 review", "objective": "Review the Procurement Contracts setup catalog and dependency sequence against BR100 and V4", "module_ids": ["pc"], "scope": {"review_kind": "pc-v4-workbook-review", "mode": "catalog_and_sequence_review"}})
        registry = Registry(root, project_id)
        registry.store.import_catalog(private)
        plan = registry.lifecycle.plan()
    if [row["task_id"] for row in plan["ordered_tasks"]] != reusable["effective_task_ids"]:
        raise RegistryError("Runtime task plan and reconciled setup sequence differ")
    write_json(root / CATALOG_DIR / "pc-tasks.json", reusable)
    write_json(root / CATALOG_DIR / "effective/pc-hierarchy.json", hierarchy)
    write_json(root / CATALOG_DIR / "effective/pc-task-sequence.json", sequence)
    write_json(registry.store.directory / "artifacts/planning/setup-task-sequence.json", sequence)
    registry.store.export()
    summary = dict(private["summary"])
    summary["api_flag_no_task_count"] = summary.pop("manual_task_count")
    return {
        "project_id": project_id,
        "scope": "Procurement Contracts only",
        **summary,
        "effective_manual_task_count": sum(task["effective_route"] == "MANUAL_UI" for task in reusable["tasks"]),
        "br100_step_count": len(reusable["br100_steps"]),
        "functional_area_count": len(reusable["functional_areas"]),
        "plan_status": plan["status"],
        "dependency_count": sum(len(task["dependencies"]) for task in private["tasks"]),
        "review_item_count": len(reusable["review_items"]),
        "live_ebs_calls": 0,
    }
