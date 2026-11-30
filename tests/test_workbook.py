"""Meaningful importer checks using small synthetic XLSX archives only."""

from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core" / "runtime"))
from ebs_registry.workbook import import_workbook, sanitize_catalog


M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def _xlsx(path: Path, sheets: dict[str, list[dict[str, str]]]) -> None:
    workbook = ET.Element(f"{{{M}}}workbook")
    sheet_nodes = ET.SubElement(workbook, f"{{{M}}}sheets")
    relationships = ET.Element("Relationships")
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        for index, (name, rows) in enumerate(sheets.items(), 1):
            ET.SubElement(sheet_nodes, f"{{{M}}}sheet", {"name": name, "sheetId": str(index), f"{{{R}}}id": f"rId{index}"})
            ET.SubElement(relationships, "Relationship", {"Id": f"rId{index}", "Target": f"worksheets/sheet{index}.xml"})
            worksheet = ET.Element(f"{{{M}}}worksheet")
            sheet_data = ET.SubElement(worksheet, f"{{{M}}}sheetData")
            for row_number, values in enumerate(rows, 1):
                row = ET.SubElement(sheet_data, f"{{{M}}}row", {"r": str(row_number)})
                for column, value in values.items():
                    cell = ET.SubElement(row, f"{{{M}}}c", {"r": f"{column}{row_number}", "t": "inlineStr"})
                    inline = ET.SubElement(cell, f"{{{M}}}is")
                    ET.SubElement(inline, f"{{{M}}}t").text = value
            archive.writestr(f"xl/worksheets/sheet{index}.xml", ET.tostring(worksheet))
        archive.writestr("xl/workbook.xml", ET.tostring(workbook))
        archive.writestr("xl/_rels/workbook.xml.rels", ET.tostring(relationships))


def _source() -> dict[str, list[dict[str, str]]]:
    return {
        "Setup Tracker": [
            {"A": "ID", "C": "Work package", "D": "Detail tab"},
            {"A": "OKC05", "B": "Foundation", "C": "Set profiles", "D": "Profile Options", "I": "Not Started", "L": "Yes", "M": "APPS.FND_PROFILE.SAVE", "K": "Historical check only"},
            {"A": "OKC14", "B": "Setup", "C": "Configure OU", "D": "OU Contract Terms Setup", "F": "OKC05; approved active recipients", "I": "Not Started", "L": "NO"},
        ],
        "Profile Options": [
            {"A": "ID", "B": "Setup area", "C": "Parameter / decision", "D": "User input"},
            {"A": "OKC08.01", "B": "PO contracts", "C": "Profile", "D": "PO: Contracts Enabled"},
            {"A": "OKC08.02", "B": "PO contracts", "C": "Assignment level", "D": "Site"},
            {"A": "OKC08.03", "B": "PO contracts", "C": "Value", "D": "Y"},
            {"A": "OKC13.01", "B": "Global OU", "C": "Value", "E": "ILLUSTRATION_NEVER_INPUT", "J": "SKIP. Preserve absence of this override; do not save NULL."},
            {"A": "OKC13.02", "B": "Global OU", "C": "Responsibility", "J": "Not applicable at Site level."},
            {"A": "OKC06.01", "B": "Other profile", "C": "Profile", "H": "Not Applicable", "I": "Not selected for this single-record demo."},
            {"A": "OKC06.02", "B": "Other profile", "C": "Unresolved value", "F": "Optional / no value supplied"},
        ],
        "OU Contract Terms Setup": [
            {"A": "ID", "B": "Setup area", "C": "Parameter / decision", "D": "Fresh POC execution value"},
            {"A": "OKC14.01", "B": "Operating unit", "C": "Name", "J": "Record prerequisites: OKC06 and OKC08; OKC13 for a global library; active workflow recipients"},
            {"A": "OKC14.02", "B": "Buy intent", "C": "Approver", "E": "EXAMPLE_PERSON"},
        ],
    }


class WorkbookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "input.xlsx"

    def load(self, sheets: dict[str, list[dict[str, str]]] | None = None):
        _xlsx(self.path, sheets or _source())
        return import_workbook(self.path)

    def test_crosswalk_groups_fields_into_records_and_resolves_legacy_references(self):
        catalog = self.load()
        profiles, ou = catalog["tasks"]
        self.assertEqual(catalog["summary"]["task_count"], 2)
        self.assertEqual(catalog["summary"]["record_count"], 4)
        self.assertEqual(catalog["summary"]["field_count"], 9)
        self.assertEqual(profiles["task_id"], "OKC05")
        self.assertEqual(len(profiles["records"][0]["fields"]), 3)
        self.assertEqual(catalog["record_task_index"]["OKC08"], "OKC05")
        self.assertEqual(ou["dependencies"], ["OKC05"])
        self.assertEqual(catalog["unresolved_dependencies"], [])
        self.assertEqual(catalog["source"]["sha256"], sha256(self.path.read_bytes()).hexdigest())

    def test_blank_semantics_never_use_illustrations_or_imply_clear(self):
        catalog = self.load()
        fields = {field["field_id"]: field for task in catalog["tasks"] for rec in task["records"] for field in rec["fields"]}
        self.assertEqual(fields["OKC08.03"]["value_state"], "PROVIDED")
        self.assertEqual(fields["OKC13.01"]["value_state"], "PRESERVE_ABSENCE")
        self.assertEqual(fields["OKC13.02"]["value_state"], "NOT_APPLICABLE")
        self.assertEqual(fields["OKC06.01"]["value_state"], "OUT_OF_SCOPE")
        self.assertEqual(fields["OKC06.02"]["value_state"], "NEEDS_INPUT")
        self.assertIsNone(fields["OKC14.02"]["value"])
        self.assertNotIn("ILLUSTRATION_NEVER_INPUT", json.dumps(catalog))
        self.assertNotIn("CLEAR_VALUE", json.dumps(catalog))

    def test_preserves_planned_status_and_does_not_promote_historical_evidence(self):
        catalog = self.load()
        self.assertEqual(catalog["tasks"][0]["planned_status"], "Not Started")
        self.assertEqual(catalog["tasks"][0]["evidence_note"], "Historical check only")
        self.assertEqual(catalog["tasks"][0]["support_classification"], "DECLARED_API_ROUTE_REQUIRES_REVIEW")
        self.assertEqual(catalog["tasks"][1]["support_classification"], "MANUAL_ROUTE")

    def test_unresolved_reference_is_retained_without_fabricating_task(self):
        source = _source()
        source["Setup Tracker"][2]["F"] = "OKC99; approved policy"
        catalog = self.load(source)
        self.assertEqual(catalog["unresolved_dependencies"][0]["reference"], "OKC99")
        self.assertNotIn("OKC99", catalog["tasks"][1]["dependencies"])

    def test_sanitizer_whitelists_structure_and_rejects_private_canaries(self):
        catalog = self.load()
        private = "PRIVATE_CANARY_7f3be"
        catalog["source"]["path"] = private
        catalog["source"]["sha256"] = private
        for task in catalog["tasks"]:
            for key in ("title", "phase", "owner", "evidence_note", "execution_route", "dependency_text", "applicability"):
                task[key] = private
            task["external_prerequisites"] = [private]
            for record in task["records"]:
                record["title"] = private
                for field in record["fields"]:
                    for key in ("name", "value", "evidence_note", "notes", "applicability"):
                        field[key] = private
                    field["source"]["sheet"] = private
        generic = sanitize_catalog(catalog)
        rendered = json.dumps(generic)
        self.assertNotIn(private, rendered)
        self.assertNotIn("sha256", generic["source"])
        self.assertNotIn("path", generic["source"])
        self.assertEqual(generic["catalog_kind"], "reusable_generic")
        self.assertEqual(generic["tasks"][0]["title"], "Set Procurement Contracts profile options")
        self.assertNotIn("value", generic["tasks"][0]["records"][0]["fields"][0])

    def test_duplicate_task_or_field_is_rejected(self):
        for kind in ("task", "field"):
            source = deepcopy(_source())
            if kind == "task":
                source["Setup Tracker"].append(deepcopy(source["Setup Tracker"][1]))
            else:
                source["Profile Options"].append(deepcopy(source["Profile Options"][1]))
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "Duplicate"):
                self.load(source)

    def test_missing_detail_tab_is_a_hard_error(self):
        source = _source()
        del source["OU Contract Terms Setup"]
        with self.assertRaisesRegex(ValueError, "Missing detail"):
            self.load(source)

    def test_unsupported_value_column_is_a_hard_error(self):
        source = _source()
        source["Profile Options"][0]["D"] = "Illustrative example"
        with self.assertRaisesRegex(ValueError, "Unsupported input column"):
            self.load(source)

    def test_shared_strings_rich_text_and_uncached_formulas(self):
        self.load()
        with ZipFile(self.path) as archive:
            contents = {name: archive.read(name) for name in archive.namelist()}
        root = ET.fromstring(contents["xl/worksheets/sheet2.xml"])
        cell = root.find(f".//{{{M}}}c[@r='D2']")
        cell.clear()
        cell.attrib.update({"r": "D2", "t": "s"})
        ET.SubElement(cell, f"{{{M}}}v").text = "0"
        formula_cell = root.find(f".//{{{M}}}c[@r='D3']")
        formula_cell.clear()
        formula_cell.attrib.update({"r": "D3"})
        ET.SubElement(formula_cell, f"{{{M}}}f").text = 'DANGEROUS("never evaluated")'
        contents["xl/worksheets/sheet2.xml"] = ET.tostring(root)
        contents["xl/sharedStrings.xml"] = f'<sst xmlns="{M}"><si><r><t>Rich </t></r><r><t>text</t></r></si></sst>'.encode()
        with ZipFile(self.path, "w", ZIP_DEFLATED) as archive:
            for name, data in contents.items():
                archive.writestr(name, data)
        catalog = import_workbook(self.path)
        fields = catalog["tasks"][0]["records"][0]["fields"]
        self.assertEqual(fields[0]["value"], "Rich text")
        self.assertIsNone(fields[1]["value"])
        self.assertEqual(fields[1]["value_state"], "NEEDS_INPUT")

    @unittest.skipUnless(os.environ.get("EBS_REGISTRY_WORKBOOK_TEST_INPUT"), "Private workbook integration input not configured")
    def test_actual_workbook_has_24_tasks_and_complete_crosswalk(self):
        catalog = import_workbook(os.environ["EBS_REGISTRY_WORKBOOK_TEST_INPUT"])
        expected = {
            "OKC02", "OKC03", "OKC04", "OKC05", "OKC40", "OKC41", "OKC46", "OKC32", "OKC01", "OKC14", "OKC15", "OKC16",
            "OKC21", "OKC22", "OKC23", "OKC25", "OKC36", "OKC17", "OKC20", "OKC38", "OKC39", "OKC43", "OKC24", "OKC51",
        }
        self.assertEqual({task["task_id"] for task in catalog["tasks"]}, expected)
        self.assertEqual(catalog["summary"]["record_count"], 50)
        self.assertEqual(catalog["summary"]["field_count"], 298)
        for record_id in ("OKC06", "OKC07", "OKC08", "OKC10", "OKC13"):
            self.assertEqual(catalog["record_task_index"][record_id], "OKC05")
        self.assertEqual(catalog["unresolved_dependencies"], [])
        generic = sanitize_catalog(catalog)
        self.assertEqual({task["task_id"] for task in generic["tasks"]}, expected)
        self.assertNotIn("path", generic["source"])
        self.assertNotIn("sha256", generic["source"])


if __name__ == "__main__":
    unittest.main()
