"""Validate portable module/capability/skill references without an EBS connection."""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def check(root=ROOT):
    errors = []
    checked = {"json_files": 0, "python_files": 0, "skills": 0, "modules": 0, "tasks": 0}
    def load(relative):
        try:
            path = (root / relative).resolve()
            path.relative_to(root.resolve())
            return json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as exc:
            errors.append(f"{relative}: {exc}")
            return {}
    for folder in ("knowledge", "schemas", "project/_template"):
        for path in (root / folder).rglob("*.json"):
            load(path.relative_to(root)); checked["json_files"] += 1
    for path in root.rglob("*.py"):
        if "project" in path.relative_to(root).parts:
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
            checked["python_files"] += 1
        except (OSError, SyntaxError) as exc:
            errors.append(f"{path}: {exc}")
    for module in load("knowledge/modules.json").get("modules", []):
        checked["modules"] += 1
        catalog = load(module["task_catalog"])
        descriptors = load(module["capabilities"]).get("capabilities", [])
        tasks = catalog.get("tasks", [])
        ids = [task["task_id"] for task in tasks]
        if len(ids) != len(set(ids)) or set(ids) != {cap["task_id"] for cap in descriptors}:
            errors.append("Task/capability IDs must be unique and have identical coverage")
        checked["tasks"] += len(ids)
        if catalog.get("review_revision") == "pc-v4":
            sequence = load(module["setup_task_sequence"])
            hierarchy = load(module["task_hierarchy"])
            mapping = load(module["source_mapping"])
            catalog_digest = hashlib.sha256(
                json.dumps(catalog, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
            if any(doc.get("catalog_sha256") != catalog_digest for doc in (sequence, hierarchy)):
                errors.append("PC sequence and hierarchy must identify the same V4 task catalog")
            sequence_ids = [task["task_id"] for task in sequence.get("tasks", [])]
            if ids != sequence_ids or ids != catalog.get("effective_task_ids"):
                errors.append("PC task sequence and catalog must have identical order and coverage")
            by_id = {task["task_id"]: task for task in tasks}
            for position, task in enumerate(sequence.get("tasks", []), 1):
                task_id = task["task_id"]
                if task["sequence"] != position or any(
                    dependency not in by_id or by_id[dependency]["sequence"] >= position
                    for dependency in task["dependencies"]
                ):
                    errors.append(f"PC task appears ahead of a prerequisite: {task_id}")
                if task_id in by_id and any(value != by_id[task_id].get(key) for key, value in task.items()):
                    errors.append(f"PC sequence entry differs from the catalog: {task_id}")
                tracker_row = task["source"]["row"]
                if task["operational_baseline"]["api_columns"] != f"Setup Tracker!L{tracker_row}:N{tracker_row}":
                    errors.append(f"PC API route must trace to the V4 tracker row: {task_id}")
            hierarchy_ids = [
                task_id
                for pillar in hierarchy.get("pillars", [])
                for item in pillar["modules"]
                for area in item["functional_areas"]
                for task_id in area["task_ids"]
            ]
            if sorted(hierarchy_ids) != sorted(ids) or set(ids) != mapping.get("mappings", {}).keys():
                errors.append("PC hierarchy and BR100 crosswalk must cover each V4 task exactly once")
            if any(
                set(field) != {"field_id", "source"}
                for task in tasks for record in task["records"] for field in record["fields"]
            ):
                errors.append("Reusable PC catalog must exclude private workbook values")
            for key in ("baseline_review", "product_guidance", "script_routing"):
                if not (root / module[key]).is_file():
                    errors.append(f"Missing PC pillar reference: {module[key]}")
        for cap in descriptors:
            path = root / cap["skill_path"]
            if not path.is_file():
                errors.append(f"Missing task skill: {cap['skill_path']}")
            if cap.get("manual_route_override") and cap["effective_route"] != "MANUAL_UI":
                errors.append(f"Manual route override was lost: {cap['task_id']}")
            if cap.get("runtime_capability", {}).get("write_execution"):
                errors.append(f"Unexpected enabled writer: {cap['task_id']}")
    for path in root.rglob("SKILL.md"):
        text = path.read_text(encoding="utf-8-sig")
        checked["skills"] += 1
        frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
        if not frontmatter or any(
            not re.search(rf"(?m)^{key}:[ \t]*\S+", frontmatter.group(1))
            for key in ("name", "description")
        ):
            errors.append(f"Skill name/description frontmatter missing: {path.relative_to(root)}")
        if "TODO" in text or "PLACEHOLDER" in text:
            errors.append(f"Unfinished skill: {path.relative_to(root)}")
    return {"status": "PASS" if not errors else "ERROR", **checked, "errors": errors, "live_ebs_calls": 0}


if __name__ == "__main__":
    result = check()
    print(json.dumps(result, indent=2))
    sys.exit(bool(result["errors"]))
