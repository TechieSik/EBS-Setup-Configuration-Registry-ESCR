"""Analyze EBS task-occurrence dependencies offline without changing project state."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


MODULE_IDS = frozenset({"pc", "po", "icx", "slm", "isp", "pon", "inv", "om", "svcproc"})


def analyze_plan(plan):
    tasks = plan.get("tasks") if isinstance(plan, dict) else None
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("A plan needs selected task occurrences; an empty charter is not an execution plan")
    by_id, order = {}, {}
    for index, task in enumerate(tasks):
        occurrence = task.get("occurrence_id") if isinstance(task, dict) else None
        if not isinstance(occurrence, str) or not occurrence.strip() or occurrence in by_id:
            raise ValueError("Every occurrence must have a unique nonempty occurrence_id")
        if task.get("module_id") not in MODULE_IDS or not task.get("task_id"):
            raise ValueError("Each occurrence requires a canonical SCM module_id and catalog task_id")
        by_id[occurrence], order[occurrence] = task, index
    edges = plan.get("edges", [])
    if not isinstance(edges, list):
        raise ValueError("edges must be a list")
    dependencies = {key: set() for key in by_id}
    findings, skipped_edges = [], []
    for index, edge in enumerate(edges):
        if not isinstance(edge, dict):
            raise ValueError("Each edge must be an object")
        a, b = edge.get("from_occurrence_id"), edge.get("to_occurrence_id")
        condition = edge.get("condition_result", "true")
        source = edge.get("source_ref")
        if edge.get("relationship", "depends_on") != "depends_on":
            findings.append({"kind": "unsupported_relationship", "edge_index": index, "from_occurrence_id": a, "to_occurrence_id": b, "source_ref": source})
            continue
        if condition not in {"true", "false", "unknown"}:
            raise ValueError("condition_result must be true, false or unknown")
        if condition == "false":
            skipped_edges.append({"edge_index": index, "reason": "explicitly_not_applicable", "source_ref": source})
            continue
        if a not in by_id or b not in by_id:
            findings.append({"kind": "unresolved_prerequisite", "from_occurrence_id": a, "to_occurrence_id": b, "source_ref": source})
            continue
        if not source:
            findings.append({"kind": "missing_dependency_provenance", "from_occurrence_id": a, "to_occurrence_id": b})
        if condition == "unknown":
            findings.append({"kind": "applicability_unresolved", "from_occurrence_id": a, "to_occurrence_id": b, "source_ref": source})
        dependencies[a].add(b)
    pending = {key: set(value) for key, value in dependencies.items()}
    sequence = []
    while pending:
        ready = sorted((key for key, value in pending.items() if not value), key=order.get)
        if not ready:
            break
        # One-at-a-time selection preserves supplied order for newly ready tasks.
        key = ready[0]
        sequence.append(key)
        pending.pop(key)
        for value in pending.values():
            value.discard(key)
    if pending:
        findings.append({"kind": "cycle_or_cycle_dependent", "occurrence_ids": sorted(pending, key=order.get)})
    blocked = {finding.get("from_occurrence_id") for finding in findings if finding.get("from_occurrence_id") in by_id}
    blocked.update(pending)
    # A downstream task cannot be execution-ready while its prerequisite is unresolved.
    changed = True
    while changed:
        changed = False
        for key, values in dependencies.items():
            if key not in blocked and values & blocked:
                blocked.add(key)
                changed = True
    return {
        "schema_version": "1.0", "kind": "offline_dependency_analysis",
        "ordered_tasks": [{**by_id[key], "sequence": index, "dependency_order_ready": key not in blocked} for index, key in enumerate(sequence, 1)],
        "unsequenced_tasks": [{**by_id[key], "dependency_order_ready": False} for key in sorted(pending, key=order.get)],
        "findings": findings, "skipped_edges": skipped_edges,
        "selected_occurrence_count": len(tasks), "sequenced_occurrence_count": len(sequence),
        "limitations": ["This analysis does not verify live prerequisites, approve changes or mutate authoritative project state.", "Absence of graph edges is not proof of readiness; source/target, route, payload and authorization gates remain required."],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    args = parser.parse_args()
    result = analyze_plan(json.loads(Path(args.input).read_text(encoding="utf-8-sig")))
    # The caller owns private persistence/registration through the project service.
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
