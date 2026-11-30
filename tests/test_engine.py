"""Offline workflow regressions using synthetic catalogs and temporary stores.

These fixtures are host-supplied evidence, not live Oracle test results.  Tests
exercise rejection, identity and state boundaries without opening a connection.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core" / "runtime"))

from ebs_registry.adapters import IDENTITY_KEYS
from ebs_registry.common import RegistryError, canonical, digest
from ebs_registry.engine import Registry


def _timestamp(offset_seconds=0):
    return (datetime.now(timezone.utc) + timedelta(seconds=offset_seconds)).isoformat().replace("+00:00", "Z")


def _environment():
    return {
        "environment_id": "synthetic-test",
        "label": "Synthetic offline fixture",
        "connection_name": "SYNTHETIC_ALIAS",
        "expected_identity": {
            "db_name": "SYNTHETIC_DB",
            "instance_name": "SYNTHETIC_INSTANCE",
            "service_name": "SYNTHETIC_SERVICE",
            "session_user": "FIXTURE_READER",
            "current_schema": "FIXTURE_SCHEMA",
            "ebs_release": "12.2.fixture",
        },
        "scope": {"operating_unit_name": "Synthetic operating unit"},
    }


def _field(record_id, index, name, value, state="PROVIDED", applicability="Required"):
    return {
        "field_id": f"{record_id}.{index:02d}",
        "name": name,
        "value": value,
        "value_state": state,
        "applicability": applicability,
        "source": {"sheet": "Synthetic input", "row": index + 1, "cell": f"D{index + 1}"},
    }


def _task(task_id="OKC15", name="Synthetic section", dependencies=()):
    if task_id == "OKC15":
        values = [("Code", "SYNTHETIC_SECTION"), ("Name", name), ("Description", "Synthetic description"), ("Effective From", None), ("Effective To", None)]
    elif task_id == "OKC14":
        values = [("Organization Name", "Synthetic operating unit")]
    elif task_id == "OKC01":
        values = [("User Name", "SYNTHETIC_USER"), ("Responsibility", "Synthetic responsibility"), ("Security Group", "STANDARD"), ("From Date", None), ("To Date", None)]
    else:
        values = [("Name", name)]
    return {
        "task_id": task_id,
        "title": f"Synthetic {task_id}",
        "source": {"sheet": "Synthetic tracker", "row": 2},
        "dependencies": list(dependencies),
        "records": [{"record_id": task_id, "fields": [_field(task_id, i, label, value) for i, (label, value) in enumerate(values, 1)]}],
        "api_routines": [],
        "support_classification": "synthetic read-only fixture",
        "execution_route": "read_only_validation",
    }


def _catalog(tasks, source_hash=None):
    return {
        "module_id": "pc",
        "source": {"name": "synthetic.xlsx", "sha256": source_hash or digest(tasks)},
        "tasks": deepcopy(tasks),
    }


def _envelope(packet):
    identity = packet["environment"]["expected_identity"]
    results = []
    for query in packet["queries"]:
        row = {key.upper(): value for key, value in identity.items()}
        row["CAPTURED_AT"] = packet["created_at"]
        row.update({assertion["column"]: assertion.get("expected") for assertion in query["assertions"]})
        results.append({"query_id": query["query_id"], "sha256": query["sha256"], "rows": [row]})
    return {"packet_id": packet["packet_id"], "collector": "sqlcl-mcp", "collected_at": packet["created_at"], "results": results}


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory(prefix="ebs-registry-engine-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.registry = Registry(self.root, "fixture-project")
        self.catalog = _catalog([_task()])
        self.registry.store.import_catalog(self.catalog)
        self.registry.configure_environment(_environment())

    def prepare(self, task_ids=None):
        return self.registry.prepare_validation(task_ids or ["OKC15"])

    def assert_rejected_atomically(self, packet, envelope):
        before = (deepcopy(self.registry.store.observations()), deepcopy(self.registry.store.runs()), deepcopy(self.registry.store.setting("environment")))
        with self.assertRaises(RegistryError):
            self.registry.ingest_results(envelope)
        after = (self.registry.store.observations(), self.registry.store.runs(), self.registry.store.setting("environment"))
        self.assertEqual(before, after)
        self.assertEqual(self.registry.store.packet(packet["packet_id"])["state"], "pending_agent")
        folder = self.registry.store.directory / "artifacts" / "validation" / packet["packet_id"]
        self.assertFalse((folder / "results.json").exists())
        self.assertFalse((folder / "evaluation.json").exists())

    def test_exact_selected_record_is_pass_with_evidence_and_run(self):
        packet = self.prepare()
        run = self.registry.ingest_results(_envelope(packet))
        observation = run["observations"]["OKC15"]
        self.assertEqual(observation["status"], "PASS")
        self.assertTrue(observation["checks"])
        self.assertTrue(all(check["status"] == "PASS" for check in observation["checks"]))
        self.assertEqual(observation["evidence_trust"], "host-agent-supplied")
        self.assertEqual(self.registry.store.packet(packet["packet_id"])["state"], "consumed")
        self.assertEqual(self.registry.snapshot()["summary"]["validated"], 1)
        self.assertEqual(self.registry.store.setting("environment")["verification"]["status"], "VERIFIED")

    def test_each_identity_component_mismatch_is_atomic_rejection(self):
        packet = self.prepare()
        for key in IDENTITY_KEYS:
            with self.subTest(key=key):
                envelope = _envelope(packet)
                envelope["results"][0]["rows"][0][key.upper()] = "WRONG_FIXTURE_IDENTITY"
                self.assert_rejected_atomically(packet, envelope)

    def test_missing_identity_component_is_rejected(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        del envelope["results"][0]["rows"][0]["CURRENT_SCHEMA"]
        self.assert_rejected_atomically(packet, envelope)

    def test_identity_case_and_result_column_case_are_normalized(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        row = envelope["results"][0]["rows"][0]
        for key in IDENTITY_KEYS:
            row[key.upper()] = row[key.upper()].lower()
        envelope["results"][0]["rows"] = [{key.lower(): value for key, value in row.items()}]
        self.assertEqual(self.registry.ingest_results(envelope)["observations"]["OKC15"]["status"], "PASS")

    def test_incomplete_extra_and_duplicate_query_coverage_rejected(self):
        packet = self.prepare()
        for mutation in ("missing", "duplicate", "extra"):
            with self.subTest(mutation=mutation):
                envelope = _envelope(packet)
                if mutation == "missing":
                    envelope["results"] = []
                elif mutation == "duplicate":
                    envelope["results"].append(deepcopy(envelope["results"][0]))
                else:
                    item = deepcopy(envelope["results"][0])
                    item["query_id"] = "UNPREPARED_QUERY"
                    envelope["results"].append(item)
                self.assert_rejected_atomically(packet, envelope)

    def test_missing_empty_and_nonobject_rows_rejected(self):
        packet = self.prepare()
        for rows in (None, [], ["not-an-object"], {}):
            with self.subTest(rows=rows):
                envelope = _envelope(packet)
                envelope["results"][0]["rows"] = rows
                self.assert_rejected_atomically(packet, envelope)
        envelope = _envelope(packet)
        del envelope["results"][0]["rows"]
        self.assert_rejected_atomically(packet, envelope)

    def test_missing_assertion_column_rejected(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        del envelope["results"][0]["rows"][0]["MEANING"]
        self.assert_rejected_atomically(packet, envelope)

    def test_wrong_query_hash_rejected(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        envelope["results"][0]["sha256"] = "0" * 64
        self.assert_rejected_atomically(packet, envelope)

    def test_duplicate_aggregate_rows_are_error_not_pass(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        envelope["results"][0]["rows"] *= 2
        run = self.registry.ingest_results(envelope)
        self.assertEqual(run["status"], "ERROR")
        self.assertEqual(run["observations"]["OKC15"]["status"], "ERROR")
        self.assertEqual(self.registry.snapshot()["summary"]["validated"], 0)

    def test_ambiguous_database_match_count_is_different(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        envelope["results"][0]["rows"][0]["MATCH_COUNT"] = 2
        self.assertEqual(self.registry.ingest_results(envelope)["observations"]["OKC15"]["status"], "DIFFERENT")

    def test_expired_packet_rejected_without_consumption(self):
        packet = self.prepare()
        stored = deepcopy(packet)
        stored["expires_at"] = _timestamp(-1)
        with self.registry.store.db() as db:
            db.execute("UPDATE packets SET body=? WHERE packet_id=?", (canonical(stored), packet["packet_id"]))
        self.assert_rejected_atomically(packet, _envelope(packet))

    def test_replayed_result_cannot_create_second_run(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        self.registry.ingest_results(envelope)
        observations = deepcopy(self.registry.store.observations())
        with self.assertRaises(RegistryError):
            self.registry.ingest_results(envelope)
        self.assertEqual(len(self.registry.store.runs()), 1)
        self.assertEqual(observations, self.registry.store.observations())

    def test_stale_and_future_collector_times_rejected(self):
        packet = self.prepare()
        for value in (_timestamp(-120), _timestamp(600), "2026-01-01T00:00:00", "invalid"):
            with self.subTest(timestamp=value):
                envelope = _envelope(packet)
                envelope["collected_at"] = value
                self.assert_rejected_atomically(packet, envelope)

    def test_stale_future_missing_database_capture_times_rejected(self):
        packet = self.prepare()
        for value in (_timestamp(-120), _timestamp(600), None):
            with self.subTest(timestamp=value):
                envelope = _envelope(packet)
                envelope["results"][0]["rows"][0]["CAPTURED_AT"] = value
                self.assert_rejected_atomically(packet, envelope)

    def test_wrong_collector_rejected(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        envelope["collector"] = "mock-oracle-certification"
        self.assert_rejected_atomically(packet, envelope)

    def test_catalog_changed_after_preparation_rejects_old_result(self):
        packet = self.prepare()
        self.registry.store.import_catalog(_catalog([_task(name="Changed expected value")]))
        with self.assertRaises(RegistryError):
            self.registry.ingest_results(_envelope(packet))
        self.assertFalse(self.registry.store.observations())
        self.assertFalse(self.registry.store.runs())

    def test_task_content_change_with_same_source_hash_rejects_old_result(self):
        packet = self.prepare()
        changed = _catalog([_task(name="Changed expected value")], self.catalog["source"]["sha256"])
        self.registry.store.import_catalog(changed)
        with self.assertRaises(RegistryError):
            self.registry.ingest_results(_envelope(packet))
        self.assertFalse(self.registry.store.runs())

    def test_catalog_content_change_invalidates_existing_observation_even_same_source_hash(self):
        packet = self.prepare()
        self.registry.ingest_results(_envelope(packet))
        self.registry.store.import_catalog(_catalog([_task(name="Changed expected value")], self.catalog["source"]["sha256"]))
        self.assertEqual(self.registry.task("OKC15")["observation"]["status"], "UNKNOWN")

    def test_environment_change_supersedes_packet_and_old_observations(self):
        packet = self.prepare()
        changed = _environment()
        changed["expected_identity"]["service_name"] = "OTHER_SYNTHETIC_SERVICE"
        self.registry.configure_environment(changed)
        with self.assertRaises(RegistryError):
            self.registry.ingest_results(_envelope(packet))
        self.assertEqual(self.registry.store.packet(packet["packet_id"])["state"], "superseded")
        self.assertFalse(self.registry.store.observations())

    def test_scope_or_connection_reconfiguration_supersedes_existing_packet(self):
        for key in ("scope", "connection_name"):
            with self.subTest(key=key):
                packet = self.prepare()
                changed = _environment()
                changed[key] = {"operating_unit_name": "Other synthetic unit"} if key == "scope" else "OTHER_SYNTHETIC_ALIAS"
                self.registry.configure_environment(changed)
                with self.assertRaises(RegistryError):
                    self.registry.ingest_results(_envelope(packet))

    def test_late_invalid_query_rejects_whole_batch(self):
        self.registry.store.import_catalog(_catalog([_task(), _task("OKC01")]))
        packet = self.prepare(["OKC15", "OKC01"])
        envelope = _envelope(packet)
        envelope["results"][-1]["rows"][0]["DB_NAME"] = "WRONG_SYNTHETIC_DB"
        self.assert_rejected_atomically(packet, envelope)

    def test_invalid_later_result_preserves_preexisting_observations(self):
        first = self.prepare()
        self.registry.ingest_results(_envelope(first))
        packet = self.prepare()
        envelope = _envelope(packet)
        envelope["results"][0]["sha256"] = "incorrect"
        self.assert_rejected_atomically(packet, envelope)
        self.assertEqual(len(self.registry.store.runs()), 1)
        self.assertEqual(self.registry.task("OKC15")["observation"]["status"], "PASS")

    def test_successful_prerequisite_query_with_coverage_gap_is_partial(self):
        self.registry.store.import_catalog(_catalog([_task("OKC14")]))
        packet = self.prepare(["OKC14"])
        run = self.registry.ingest_results(_envelope(packet))
        self.assertEqual(run["observations"]["OKC14"]["status"], "PARTIAL")
        self.assertTrue(run["observations"]["OKC14"]["coverage_gaps"])
        self.assertEqual(self.registry.snapshot()["summary"]["validated"], 0)

    def test_unresolved_required_input_cannot_be_certified_pass(self):
        task = _task()
        name = next(field for field in task["records"][0]["fields"] if field["name"] == "Name")
        name.update(value=None, value_state="NEEDS_INPUT", applicability="Required")
        self.registry.store.import_catalog(_catalog([task]))
        packet = self.prepare()
        run = self.registry.ingest_results(_envelope(packet))
        self.assertNotEqual(run["observations"]["OKC15"]["status"], "PASS")

    def test_missing_setup_and_transport_failure_are_distinct(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        envelope["results"][0]["rows"][0]["MATCH_COUNT"] = "0"
        self.assertEqual(self.registry.ingest_results(envelope)["observations"]["OKC15"]["status"], "MISSING")
        packet = self.prepare()
        envelope = _envelope(packet)
        envelope["results"][0] = {"query_id": packet["queries"][0]["query_id"], "sha256": packet["queries"][0]["sha256"], "error": "Synthetic transport failure"}
        self.assertEqual(self.registry.ingest_results(envelope)["observations"]["OKC15"]["status"], "ERROR")

    def test_error_only_evidence_does_not_verify_environment(self):
        packet = self.prepare()
        envelope = _envelope(packet)
        envelope["results"][0] = {"query_id": packet["queries"][0]["query_id"], "sha256": packet["queries"][0]["sha256"], "error": "Synthetic access failure"}
        self.registry.ingest_results(envelope)
        self.assertEqual(self.registry.store.setting("environment")["verification"]["status"], "REFERENCE_ONLY")

    def test_review_decision_is_not_execution_authorization(self):
        entry = self.registry.record_decision("OKC15", "accepted", "Synthetic local review")
        self.assertFalse(entry["authorizes_ebs_execution"])
        self.assertEqual(entry["scope"], "local_review_only")
        self.assertFalse(self.registry.plan("OKC15")["plan"]["execution_enabled"])
        self.assertFalse(self.registry.task("OKC15")["capability"]["execution"])
        self.assertFalse(self.registry.store.setting("environment")["execution_enabled"])
        self.assertFalse(self.registry.store.runs())

    def test_execution_style_decision_is_rejected(self):
        with self.assertRaises(RegistryError):
            self.registry.record_decision("OKC15", "execute", "Cannot grant execution")
        self.assertFalse(self.registry.store.decisions())

    def test_project_path_traversal_and_absolute_paths_rejected(self):
        invalid = ["../escape", "..\\escape", "/absolute", "C:\\absolute", ".", "", "space project", "name/child", "name\\child"]
        for project_id in invalid:
            with self.subTest(project_id=project_id):
                with self.assertRaises(RegistryError):
                    Registry(self.root, project_id)
        self.assertFalse((self.root / "escape").exists())

    def test_task_and_packet_path_traversal_rejected(self):
        for value in ("../outside", "..\\outside", "/absolute"):
            with self.subTest(value=value):
                with self.assertRaises(RegistryError):
                    self.registry.task(value)
                with self.assertRaises(RegistryError):
                    self.registry.store.packet(value)

    def test_projects_have_independent_catalogs_packets_runs_and_decisions(self):
        second = Registry(self.root, "independent-project")
        second.store.import_catalog(_catalog([_task(name="Other project section")]))
        second.configure_environment(_environment())
        packet = self.prepare()
        self.registry.ingest_results(_envelope(packet))
        self.registry.record_decision("OKC15", "accepted", "Only first project")
        self.assertFalse(second.store.observations())
        self.assertFalse(second.store.runs())
        self.assertFalse(second.store.decisions())
        self.assertEqual(second.task("OKC15")["records"][0]["fields"][1]["value"], "Other project section")
        with self.assertRaises(RegistryError):
            second.ingest_results(_envelope(packet))
        self.assertNotEqual(self.registry.store.db_path, second.store.db_path)

    def test_invalid_catalog_rejection_preserves_existing_catalog(self):
        prior = self.registry.store.tasks()
        with self.assertRaises(RegistryError):
            self.registry.store.import_catalog(_catalog([_task(), _task()]))
        self.assertEqual(self.registry.store.tasks(), prior)

    def test_queries_and_full_local_workflow_never_execute_remote_actions(self):
        with patch("socket.create_connection", side_effect=AssertionError("Network is forbidden in offline validation")), patch("socket.socket", side_effect=AssertionError("Socket is forbidden")), patch("subprocess.run", side_effect=AssertionError("External commands are forbidden")), patch("subprocess.Popen", side_effect=AssertionError("External processes are forbidden")):
            packet = self.prepare()
            for query in packet["queries"]:
                sql = re.sub(r"'(?:''|[^'])*'", "''", query["sql"])
                self.assertRegex(sql.lstrip(), r"\ASELECT\b")
                self.assertNotRegex(sql, r"(?i)\b(?:INSERT|UPDATE|DELETE|MERGE|COMMIT|ROLLBACK|ALTER|CREATE|DROP|BEGIN|EXECUTE)\b")
            self.registry.ingest_results(_envelope(packet))
            self.registry.record_decision("OKC15", "accepted", "Read-only fixture reviewed")
            self.assertFalse(self.registry.plan("OKC15")["plan"]["execution_enabled"])
            self.assertFalse(self.registry.snapshot()["environment"]["execution_enabled"])


if __name__ == "__main__":
    unittest.main()
