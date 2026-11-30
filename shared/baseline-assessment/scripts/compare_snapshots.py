"""Compare explicitly keyed, normalized EBS snapshots locally; no EBS execution."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path


def _digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _validate(snapshot):
    required = ("snapshot_id", "object_type", "logical_scope", "key_fields", "rows", "complete", "source_refs")
    if not isinstance(snapshot, dict) or any(key not in snapshot for key in required):
        raise ValueError("Snapshot requires identity, object/scope, keys, rows, completeness and source references")
    keys = snapshot["key_fields"]
    if not isinstance(keys, list) or not keys or any(not isinstance(key, str) or not key for key in keys) or len(set(keys)) != len(keys):
        raise ValueError("key_fields must be a nonempty unique list")
    if not isinstance(snapshot["rows"], list) or any(not isinstance(row, dict) for row in snapshot["rows"]):
        raise ValueError("Snapshot rows must be objects")
    if type(snapshot["complete"]) is not bool or not isinstance(snapshot["source_refs"], list) or not snapshot["source_refs"]:
        raise ValueError("Completeness must be explicit and source references must be present")


def _index(snapshot):
    result = defaultdict(list)
    invalid = []
    for index, row in enumerate(snapshot["rows"], 1):
        if any(key not in row or row[key] is None or row[key] == "" for key in snapshot["key_fields"]):
            invalid.append(index)
            continue
        key = json.dumps([row[name] for name in snapshot["key_fields"]], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        result[key].append((index, row))
    return result, invalid


def compare_snapshots(expected, observed, *, ignored_fields=(), ignore_reason=None):
    """Return private comparison evidence; absence is conclusive only if complete.

    Inputs must already use an explicitly approved logical business-key mapping.
    No ID stripping, fuzzy matching, null coercion or value normalization occurs.
    """
    _validate(expected)
    _validate(observed)
    for key in ("object_type", "logical_scope", "key_fields"):
        if expected[key] != observed[key]:
            raise ValueError(f"Incompatible comparison context: {key}; supply an explicit reviewed mapping first")
    ignored_fields = list(ignored_fields)
    if ignored_fields and not ignore_reason:
        raise ValueError("An explicit reason is required for ignored fields")
    if set(ignored_fields) & set(expected["key_fields"]):
        raise ValueError("Business-key fields cannot be ignored")
    left, invalid_left = _index(expected)
    right, invalid_right = _index(observed)
    findings = []
    for key in sorted(set(left) | set(right)):
        a, b = left.get(key, []), right.get(key, [])
        finding = {"business_key": json.loads(key), "expected_rows": [row for row, _ in a], "observed_rows": [row for row, _ in b], "differences": []}
        if len(a) > 1 or len(b) > 1:
            finding["status"] = "AMBIGUOUS"
        elif not b:
            finding["status"] = "MISSING_IN_TARGET" if observed["complete"] and not invalid_right else "UNVERIFIED_ABSENCE"
        elif not a:
            finding["status"] = "EXTRA_IN_TARGET" if expected["complete"] and not invalid_left else "UNVERIFIED_EXTRA"
        else:
            arow, brow = a[0][1], b[0][1]
            for name in sorted((set(arow) | set(brow)) - set(ignored_fields)):
                av, bv = arow.get(name), brow.get(name)
                # Missing field and explicit null are different observations.
                if (name in arow) != (name in brow) or type(av) is not type(bv) or av != bv:
                    finding["differences"].append({"field": name, "expected_present": name in arow, "observed_present": name in brow, "expected": av, "observed": bv})
            finding["status"] = "DIFFERENT" if finding["differences"] else "EQUAL"
        findings.append(finding)
    incomplete = not expected["complete"] or not observed["complete"] or bool(invalid_left or invalid_right)
    return {
        "schema_version": "1.0", "kind": "offline_baseline_comparison",
        "object_type": expected["object_type"], "logical_scope": expected["logical_scope"],
        "expected_snapshot_ref": expected["snapshot_id"], "observed_snapshot_ref": observed["snapshot_id"],
        "expected_sha256": _digest(expected), "observed_sha256": _digest(observed),
        "source_refs": {"expected": expected["source_refs"], "observed": observed["source_refs"]},
        "counts": dict(sorted(Counter(item["status"] for item in findings).items())),
        "findings": findings, "invalid_key_rows": {"expected": invalid_left, "observed": invalid_right},
        "coverage": "INCOMPLETE" if incomplete else "COMPLETE_SUPPLIED_SNAPSHOTS",
        "ignored_fields": ignored_fields, "ignore_reason": ignore_reason,
        "limitations": ["Local comparison of supplied normalized snapshots only; no EBS instance was contacted.", "EXTRA_IN_TARGET does not authorize deletion; differences do not create an execution plan or approval.", "Matching supplied snapshots does not establish complete module coverage or current live state."],
    }


def private_output(project_root, relative_path, payload):
    repo_root = Path(__file__).resolve().parents[3]
    project_root = Path(project_root).resolve()
    project_base = (repo_root / "project").resolve()
    if not project_root.is_relative_to(project_base) or project_root == project_base or not project_root.is_dir():
        raise ValueError("Use an existing private project folder under this repository's project directory")
    destination = (project_root / relative_path).resolve()
    if not destination.is_relative_to(project_root) or destination == project_root or destination.suffix != ".json":
        raise ValueError("Output must be a project-relative JSON artifact")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", required=True)
    parser.add_argument("--observed", required=True)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--output", required=True, help="New project-relative JSON artifact path")
    parser.add_argument("--ignore-field", action="append", default=[])
    parser.add_argument("--ignore-reason")
    args = parser.parse_args()
    expected = json.loads(Path(args.expected).read_text(encoding="utf-8-sig"))
    observed = json.loads(Path(args.observed).read_text(encoding="utf-8-sig"))
    result = compare_snapshots(expected, observed, ignored_fields=args.ignore_field, ignore_reason=args.ignore_reason)
    path = private_output(args.project_root, args.output, result)
    print(json.dumps({"artifact": str(path), "counts": result["counts"], "coverage": result["coverage"], "registration_required": True}))


if __name__ == "__main__":
    main()
