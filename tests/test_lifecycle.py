"""Offline lifecycle gates using synthetic projects, routes and evidence.

No Oracle connection, installed skill, SQLcl call or remote operation is involved.
A stored actor or fixture receipt is deliberately not treated as authentication.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import hashlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core/runtime"))
from ebs_registry.common import RegistryError, canonical, digest, now, write_json
from ebs_registry.engine import Registry
from ebs_registry.lifecycle import Lifecycle


def timestamp(seconds=0):
    return (datetime.now(timezone.utc) + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z")


def environment():
    return {"environment_id": "fixture-test", "connection_name": "FIXTURE_ONLY_NOT_A_CONNECTION", "expected_identity": {"db_name": "FIXTURE_DB", "instance_name": "FIXTURE_INSTANCE", "service_name": "FIXTURE_SERVICE", "session_user": "FIXTURE_READER", "current_schema": "FIXTURE_SCHEMA", "ebs_release": "12.2.fixture"}}


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix="escr-lifecycle-offline-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        Lifecycle.create_project(self.root, {"project_id": "fixture-project", "name": "Synthetic SCM project", "objective": "Review synthetic scope", "module_ids": ["pc", "po"], "scope": {"included": ["fixture only"]}})
        self.registry = Registry(self.root, "fixture-project")
        self.life = self.registry.lifecycle
        self.registry.configure_environment(environment())
        self.life.create_task({"task_id": "TASK_A", "title": "Synthetic first activity", "module_id": "pc", "records": [], "source_refs": ["fixture-source#A"]})
        self.life.create_task({"task_id": "TASK_B", "title": "Synthetic second activity", "module_id": "po", "dependencies": ["TASK_A"], "records": [], "source_refs": ["fixture-source#B"]})
        self.write_capability()
        self.script = self.registry.store.directory / "artifacts/reviewed/fixture.sql"
        self.script.parent.mkdir(parents=True)
        self.script.write_text("-- SYNTHETIC fixture only; never executed\nbegin null; end;\n/\n", encoding="utf-8")

    def write_capability(self, effective_route="sqlcl_supported_api", manual_route_override=False):
        path = self.root / "knowledge/capabilities/pc-capabilities.json"
        write_json(path, {"capabilities": [{
            "task_id": "TASK_A",
            "skill_path": "synthetic-not-installed/SKILL.md",
            "effective_route": effective_route,
            "manual_route_override": manual_route_override,
            "declared_interfaces": [{"name": "FIXTURE_ONLY_API"}],
        }]})

    def readiness(self, choice="run", task_ids=None):
        self.life.plan(task_ids)
        return self.life.prevalidate({"choice": choice, "reason": "Synthetic explicit skip" if choice == "skip" else ""})

    def manual_request(self, task_ids=None):
        return {"task_ids": task_ids or ["TASK_A"], "operation": "manual", "reason": "Synthetic authored checklist", "payload": {"route": "manual", "checklist": ["Review the synthetic expected value and capture evidence"]}}

    def configuration_request(self):
        return {"task_ids": ["TASK_A"], "operation": "configure", "reason": "Synthetic immutable handoff fixture", "payload": {"route": "sqlcl_supported_api", "source_refs": ["fixture-only#interface"], "task_routes": [{"task_id": "TASK_A", "interface_name": "FIXTURE_ONLY_API", "support_classification": "synthetic_fixture_not_Oracle_support", "source_ref": "fixture-only#interface"}], "script_ref": self.script.relative_to(self.registry.store.directory).as_posix(), "script_sha256": hashlib.sha256(self.script.read_bytes()).hexdigest()}}

    def approve(self, request=None):
        approval = self.life.request_approval(request or self.manual_request())
        return self.life.decide_approval(approval["approval_id"], {"decision": "approve", "actor": "Synthetic declared reviewer", "reason": "Fixture consent, not identity proof", "reviewed_binding_sha256": approval["binding_sha256"]})

    def prepare(self, request=None):
        approval = self.approve(request)
        return self.life.prepare_execution({"approval_id": approval["approval_id"]})

    def receipt(self, execution, status="succeeded", **extra):
        return {"status": status, "environment_identity": deepcopy(environment()["expected_identity"]), "dispatched_at": execution["created_at"], "completed_at": timestamp(), "evidence_refs": ["fixture-receipt#synthetic"], **extra}

    def manual_accept(self, task_id="TASK_A"):
        return self.life.postvalidate(task_id, {"kind": "manual_review", "reviewer": "Synthetic reviewer", "reason": "Explicit fixture manual attestation", "evidence_refs": ["fixture-evidence#manual"], "checks": [{"name": "Synthetic observed acceptance", "status": "pass", "evidence_refs": ["fixture-evidence#manual"]}]})

    def mark_fixture_target_verified(self, seconds=0):
        # Simulates accepted host evidence only to exercise the handoff gate.
        env = self.registry.store.setting("environment")
        env["verification"] = {"status": "VERIFIED", "checked_at": timestamp(seconds)}
        self.registry.store.set_setting("environment", env)

    def test_explicit_project_preserves_scope_and_does_not_recreate(self):
        project = self.registry.store.setting("project")
        self.assertEqual(project["module_ids"], ["pc", "po"])
        self.assertEqual(project["objective"], "Review synthetic scope")
        with self.assertRaises(RegistryError):
            Lifecycle.create_project(self.root, {"project_id": "fixture-project", "name": "Overwrite", "objective": "Overwrite", "module_ids": ["pc"]})
        self.assertEqual(self.registry.store.setting("project"), project)

    def test_dependency_closure_orders_prerequisites_and_retains_external_review(self):
        plan = self.life.plan(["TASK_B"])
        self.assertEqual([row["task_id"] for row in plan["ordered_tasks"]], ["TASK_A", "TASK_B"])
        self.assertEqual(plan["status"], "planned")
        self.assertIn("external_prerequisites", plan)

    def test_missing_dependency_or_cycle_blocks_even_after_readiness_skip(self):
        for dependencies in (["MISSING_TASK"], ["TASK_B"]):
            with self.subTest(dependencies=dependencies):
                self.life.update_task("TASK_A", {"dependencies": dependencies})
                plan = self.life.plan()
                self.assertEqual(plan["status"], "blocked")
                self.life.prevalidate({"choice": "skip", "reason": "Skip local assessment only"})
                with self.assertRaises(RegistryError):
                    self.life.request_approval(self.manual_request())

    def test_prevalidation_is_explicit_and_saved_not_live_certification(self):
        self.life.plan()
        with self.assertRaises(RegistryError):
            self.life.prevalidate({"choice": ""})
        with self.assertRaises(RegistryError):
            self.life.prevalidate({"choice": "skip", "reason": ""})
        result = self.life.prevalidate({"choice": "run"})
        self.assertEqual(result["status"], "passed")
        self.assertIn("current_target_identity", result["does_not_waive"])
        self.assertNotEqual(self.registry.store.setting("environment").get("verification", {}).get("status"), "VERIFIED")

    def test_manual_route_rejects_configuration_handoff(self):
        for effective_route, override in (("manual", True), ("MANUAL_UI", True), ("MANUAL_UI", False)):
            with self.subTest(effective_route=effective_route, override=override):
                self.write_capability(effective_route, override)
                self.readiness()
                with self.assertRaisesRegex(RegistryError, "explicit manual route"):
                    self.life.request_approval(self.configuration_request())
        self.assertEqual(self.life.snapshot()["approvals"], [])
        self.assertEqual(self.life.request_approval(self.manual_request())["operation"], "manual")

    def test_approved_configuration_cannot_issue_handoff_after_manual_route_change(self):
        self.readiness()
        self.mark_fixture_target_verified()
        approval = self.approve(self.configuration_request())
        self.write_capability("MANUAL_UI")
        with self.assertRaisesRegex(RegistryError, "explicit manual route"):
            self.life.prepare_execution({"approval_id": approval["approval_id"]})
        self.assertEqual(self.life.snapshot()["executions"], [])

    def test_declared_interface_mismatch_and_required_input_gap_rejected(self):
        self.readiness()
        request = self.configuration_request()
        request["payload"]["task_routes"][0]["interface_name"] = "UNDECLARED_FIXTURE_API"
        with self.assertRaises(RegistryError):
            self.life.request_approval(request)
        self.life.update_task("TASK_A", {"records": [{"record_id": "R1", "fields": [{"field_id": "R1.CODE", "name": "Code", "value": None, "value_state": "NEEDS_INPUT", "applicability": "Required"}]}]})
        self.readiness(choice="skip")
        with self.assertRaises(RegistryError):
            self.life.request_approval(self.configuration_request())

    def test_handoff_script_must_be_contained_and_credential_free(self):
        self.readiness()
        for script_ref in ("../../outside.sql", str(self.script.resolve())):
            request = self.configuration_request()
            request["payload"]["script_ref"] = script_ref
            with self.assertRaises(RegistryError):
                self.life.request_approval(request)
        self.script.write_text("connect FIXTURE_USER/FIXTURE_PASSWORD\n", encoding="utf-8")
        with self.assertRaises(RegistryError):
            self.life.request_approval(self.configuration_request())

    def test_approval_hash_expiry_and_declared_actor(self):
        self.readiness()
        request = self.life.request_approval(self.manual_request())
        with self.assertRaises(RegistryError):
            self.life.decide_approval(request["approval_id"], {"decision": "approve", "actor": "Fixture", "reason": "Fixture", "reviewed_binding_sha256": "0" * 64})
        approved = self.life.decide_approval(request["approval_id"], {"decision": "approve", "actor": "Fixture", "reason": "Fixture", "reviewed_binding_sha256": request["binding_sha256"]})
        self.assertEqual(approved["decision"]["identity_basis"], "declared_local_consent_not_authentication")
        workflow = self.registry.store.setting("workflow")
        workflow["approvals"][0]["expires_at"] = timestamp(-60)
        self.registry.store.set_setting("workflow", workflow)
        with self.assertRaises(RegistryError):
            self.life.prepare_execution({"approval_id": approved["approval_id"]})

    def test_scope_or_catalog_change_invalidates_plan_readiness_and_approval(self):
        self.readiness()
        approval = self.approve()
        self.life.update_task("TASK_A", {"owner": "New declared owner"})
        state = self.life.snapshot()
        self.assertIsNone(state["plan"])
        self.assertIsNone(state["prevalidation"])
        self.assertEqual(state["approvals"][0]["status"], "stale")
        with self.assertRaises(RegistryError):
            self.life.prepare_execution({"approval_id": approval["approval_id"]})

    def test_configuration_requires_fresh_target_and_unchanged_script(self):
        self.readiness()
        approval = self.approve(self.configuration_request())
        with self.assertRaises(RegistryError):
            self.life.prepare_execution({"approval_id": approval["approval_id"]})
        self.mark_fixture_target_verified(seconds=-7200)
        with self.assertRaises(RegistryError):
            self.life.prepare_execution({"approval_id": approval["approval_id"]})
        self.mark_fixture_target_verified()
        self.script.write_text("-- changed after approval\n", encoding="utf-8")
        with self.assertRaises(RegistryError):
            self.life.prepare_execution({"approval_id": approval["approval_id"]})

    def test_request_must_be_in_plan_and_dependency_complete_or_included(self):
        self.readiness(task_ids=["TASK_A"])
        with self.assertRaises(RegistryError):
            self.life.request_approval(self.manual_request(["TASK_B"]))
        self.readiness(task_ids=["TASK_B"])
        with self.assertRaises(RegistryError):
            self.life.request_approval(self.manual_request(["TASK_B"]))
        request = self.life.request_approval(self.manual_request(["TASK_B", "TASK_A"]))
        self.assertEqual(request["task_ids"], ["TASK_A", "TASK_B"])

    def test_one_use_handoff_is_not_remote_execution_and_blocks_duplicate(self):
        self.readiness()
        execution = self.prepare()
        self.assertEqual(execution["status"], "prepared")
        self.assertNotIn("receipt", execution)
        with self.assertRaises(RegistryError):
            self.life.prepare_execution({"approval_id": execution["approval_id"]})
        with self.assertRaises(RegistryError):
            self.life.request_approval(self.manual_request())
        with self.assertRaises(RegistryError):
            self.life.intake({"objective": "Destroying issued context is blocked"})
        with self.assertRaises(RegistryError):
            self.manual_accept()

    def test_receipt_requires_matching_target_and_current_dispatch_time(self):
        self.readiness()
        execution = self.prepare()
        receipt = self.receipt(execution)
        receipt["environment_identity"]["db_name"] = "WRONG_FIXTURE_TARGET"
        with self.assertRaises(RegistryError):
            self.life.execution_receipt(execution["execution_id"], receipt)
        receipt = self.receipt(execution, dispatched_at=timestamp(-7200))
        with self.assertRaises(RegistryError):
            self.life.execution_receipt(execution["execution_id"], receipt)
        self.assertEqual(self.life.snapshot()["executions"][0]["status"], "prepared")

    def test_unknown_requires_reconciliation_not_retry_and_remains_resumable(self):
        self.readiness()
        execution = self.prepare()
        self.life.execution_receipt(execution["execution_id"], self.receipt(execution, "unknown"))
        self.assertEqual(self.life.resume()["unknown_executions"][0]["execution_id"], execution["execution_id"])
        with self.assertRaises(RegistryError):
            self.life.execution_receipt(execution["execution_id"], self.receipt(execution))
        with self.assertRaises(RegistryError):
            self.life.update_task("TASK_A", {"title": "Conceal previous action"})
        reconciled = self.life.execution_receipt(execution["execution_id"], self.receipt(execution, reconciliation={"record_ref": "fixture#matched-original"}))
        self.assertEqual(reconciled["status"], "succeeded")
        self.assertEqual(self.life.snapshot()["tasks"]["TASK_A"]["status"], "validation_pending")

    def test_async_receipts_require_request_id_and_keep_context_until_terminal(self):
        self.readiness()
        execution = self.prepare()
        with self.assertRaises(RegistryError):
            self.life.execution_receipt(execution["execution_id"], self.receipt(execution, "submitted"))
        submitted = self.life.execution_receipt(execution["execution_id"], self.receipt(execution, "submitted", request_ids=["FIXTURE-REQUEST-1"]))
        self.assertEqual(submitted["status"], "submitted")
        with self.assertRaises(RegistryError):
            self.life.update_task("TASK_A", {"title": "Change while submitted"})
        running = self.life.execution_receipt(execution["execution_id"], self.receipt(execution, "running", request_ids=["FIXTURE-REQUEST-1"]))
        self.assertEqual(running["status"], "running")
        with self.assertRaises(RegistryError):
            self.manual_accept()
        terminal = self.life.execution_receipt(execution["execution_id"], self.receipt(execution))
        self.assertEqual(terminal["status"], "succeeded")
        self.assertEqual(len(terminal["receipt_history"]), 3)

    def test_postvalidation_rejects_superseded_adapter_and_stale_observation(self):
        binding = self.life.snapshot()["binding"]
        packet = {"packet_id": "FIXTURE_RUN", "catalog_sha256": binding["catalog_sha256"], "adapter_revision": "superseded-fixture-adapter", "environment": environment()}
        run = {"run_id": "FIXTURE_RUN", "observations": {"TASK_A": {"status": "PASS", "checked_at": timestamp()}}}
        with self.registry.store.db() as db:
            db.execute("INSERT INTO packets VALUES (?,?,?)", ("FIXTURE_RUN", canonical(packet), "consumed"))
            db.execute("INSERT INTO runs VALUES (?,?)", ("FIXTURE_RUN", canonical(run)))
        payload = {"kind": "validation_run", "run_id": "FIXTURE_RUN", "evidence_refs": ["fixture#evaluated"]}
        with self.assertRaises(RegistryError):
            self.life.postvalidate("TASK_A", payload)
        packet["adapter_revision"] = self.registry.adapter_revision
        run["observations"]["TASK_A"]["checked_at"] = timestamp(-7200)
        with self.registry.store.db() as db:
            db.execute("UPDATE packets SET body=? WHERE packet_id=?", (canonical(packet), "FIXTURE_RUN"))
            db.execute("UPDATE runs SET body=? WHERE run_id=?", (canonical(run), "FIXTURE_RUN"))
        with self.assertRaises(RegistryError):
            self.life.postvalidate("TASK_A", payload)
        run["observations"]["TASK_A"]["checked_at"] = timestamp()
        with self.registry.store.db() as db:
            db.execute("UPDATE runs SET body=? WHERE run_id=?", (canonical(run), "FIXTURE_RUN"))
        self.assertEqual(self.life.postvalidate("TASK_A", payload)["postvalidation"]["basis"], "evaluated_database_assertions")

    def test_successful_receipt_needs_separate_postvalidation_and_labels_attestation(self):
        self.readiness()
        execution = self.prepare()
        self.life.execution_receipt(execution["execution_id"], self.receipt(execution))
        self.assertEqual(self.life.snapshot()["tasks"]["TASK_A"]["status"], "validation_pending")
        with self.assertRaises(RegistryError):
            self.life.set_status("TASK_A", {"status": "completed", "reason": "API said success"})
        with self.assertRaises(RegistryError):
            self.life.postvalidate("TASK_A", {"kind": "manual_review", "reviewer": "Fixture", "reason": "No checks", "evidence_refs": ["fixture#claim"], "checks": []})
        completed = self.manual_accept()
        self.assertEqual(completed["status"], "completed")
        self.assertEqual(completed["postvalidation"]["basis"], "manual_attestation")

    def test_project_completion_requires_sourced_handover_and_no_unused_approval(self):
        self.readiness()
        approval = self.approve()
        self.manual_accept("TASK_A")
        self.life.set_status("TASK_B", {"status": "cancelled", "reason": "Explicit fixture exclusion"})
        handover = self.life.artifact({"kind": "handover", "content": {"summary": "Synthetic reviewed scope"}, "source_refs": ["fixture#evidence"]})
        with self.assertRaises(RegistryError):
            self.life.complete_project({"reviewer": "Fixture", "reason": "Active grant remains", "handover_id": handover["artifact_id"]})
        workflow = self.registry.store.setting("workflow")
        workflow["approvals"][0]["expires_at"] = timestamp(-60)
        self.registry.store.set_setting("workflow", workflow)
        result = self.life.complete_project({"reviewer": "Fixture", "reason": "Reviewed fixture only", "handover_id": handover["artifact_id"]})
        self.assertEqual(result["cancelled_tasks"], ["TASK_B"])
        self.assertEqual(self.life.snapshot()["project_status"], "completed")

    def test_task_change_requires_a_new_handover_not_old_scope_hash_only(self):
        self.manual_accept("TASK_A")
        self.manual_accept("TASK_B")
        old = self.life.artifact({"kind": "handover", "content": {"summary": "Old task definitions"}, "source_refs": ["fixture#old"]})
        self.life.update_task("TASK_A", {"title": "Revised approved requirement"})
        self.manual_accept("TASK_A")
        self.manual_accept("TASK_B")
        with self.assertRaises(RegistryError):
            self.life.complete_project({"reviewer": "Fixture", "reason": "Old catalog is not current handover", "handover_id": old["artifact_id"]})


if __name__ == "__main__":
    unittest.main()
