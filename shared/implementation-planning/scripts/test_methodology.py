from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


compare = _load("snapshot_compare", HERE.parents[1] / "baseline-assessment/scripts/compare_snapshots.py").compare_snapshots
analyze = _load("dependency_plan", HERE / "plan_dependencies.py").analyze_plan


def snapshot(rows, complete=True):
    return {"snapshot_id": "synthetic", "object_type": "example_config", "logical_scope": "approved-example", "key_fields": ["code"], "rows": rows, "complete": complete, "source_refs": ["synthetic-fixture"]}


class MethodologyTests(unittest.TestCase):
    def test_duplicate_keys_are_ambiguous_not_silently_overwritten(self):
        result = compare(snapshot([{"code": "A"}, {"code": "A"}]), snapshot([{"code": "A"}]))
        self.assertEqual(result["counts"], {"AMBIGUOUS": 1})

    def test_incomplete_target_cannot_prove_missing_setup(self):
        result = compare(snapshot([{"code": "A"}]), snapshot([], False))
        self.assertEqual(result["findings"][0]["status"], "UNVERIFIED_ABSENCE")
        self.assertEqual(result["coverage"], "INCOMPLETE")

    def test_absence_null_empty_string_and_types_remain_distinct(self):
        for left, right in [({}, {"value": None}), ({"value": None}, {"value": ""}), ({"value": 1}, {"value": "1"})]:
            with self.subTest(left=left, right=right):
                result = compare(snapshot([{"code": "A", **left}]), snapshot([{"code": "A", **right}]))
                self.assertEqual(result["findings"][0]["status"], "DIFFERENT")

    def test_cross_scope_comparison_requires_reviewed_mapping(self):
        a, b = snapshot([]), snapshot([])
        b["logical_scope"] = "other"
        with self.assertRaisesRegex(ValueError, "context"):
            compare(a, b)

    def test_invalid_keys_prevent_false_absence(self):
        result = compare(snapshot([{"code": "A"}]), snapshot([{"code": None}]))
        self.assertEqual(result["findings"][0]["status"], "UNVERIFIED_ABSENCE")

    def test_ignored_fields_require_reason_and_cannot_hide_keys(self):
        a = snapshot([{"code": "A"}])
        with self.assertRaises(ValueError):
            compare(a, a, ignored_fields=["stamp"])
        with self.assertRaises(ValueError):
            compare(a, a, ignored_fields=["code"], ignore_reason="not allowed")

    def plan(self):
        return {"tasks": [
            {"occurrence_id": "pc:profiles:ou-a", "module_id": "pc", "task_id": "OKC05"},
            {"occurrence_id": "pc:profiles:ou-b", "module_id": "pc", "task_id": "OKC05"},
            {"occurrence_id": "pc:terms:ou-a", "module_id": "pc", "task_id": "OKC14"},
        ], "edges": [{"from_occurrence_id": "pc:terms:ou-a", "to_occurrence_id": "pc:profiles:ou-a", "source_ref": "synthetic-policy"}]}

    def test_repeated_catalog_tasks_keep_distinct_occurrences(self):
        result = analyze(self.plan())
        self.assertEqual(len(result["ordered_tasks"]), 3)
        self.assertEqual([row["occurrence_id"] for row in result["ordered_tasks"]][:2], ["pc:profiles:ou-a", "pc:profiles:ou-b"])

    def test_unknown_external_prerequisite_is_retained_and_blocks_dependent(self):
        plan = self.plan()
        plan["edges"].append({"from_occurrence_id": "pc:profiles:ou-a", "to_occurrence_id": "external-approval", "source_ref": "policy"})
        result = analyze(plan)
        states = {row["occurrence_id"]: row["dependency_order_ready"] for row in result["ordered_tasks"]}
        self.assertFalse(states["pc:profiles:ou-a"])
        self.assertFalse(states["pc:terms:ou-a"])
        self.assertTrue(states["pc:profiles:ou-b"])

    def test_cycle_remains_unsequenced_instead_of_fabricating_order(self):
        plan = self.plan()
        plan["edges"].append({"from_occurrence_id": "pc:profiles:ou-a", "to_occurrence_id": "pc:terms:ou-a", "source_ref": "policy"})
        result = analyze(plan)
        self.assertEqual(len(result["unsequenced_tasks"]), 2)
        self.assertEqual(result["sequenced_occurrence_count"], 1)

    def test_explicit_false_condition_is_skipped_unknown_is_not(self):
        for condition, blocked in [("false", False), ("unknown", True)]:
            plan = self.plan()
            plan["edges"][0]["condition_result"] = condition
            result = analyze(plan)
            target = next(row for row in result["ordered_tasks"] if row["task_id"] == "OKC14")
            self.assertEqual(not target["dependency_order_ready"], blocked)


if __name__ == "__main__":
    unittest.main()
