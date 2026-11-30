"""Read a Procurement Contracts configuration workbook without executing content.

The workbook is a project input, never an executable task specification.  Its API
labels and historical evidence are declarations, not proof of current support.
Only ``sanitize_catalog`` output is suitable for the reusable registry catalog.
"""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import posixpath
import re
from typing import Any
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_NS = {"m": _MAIN}
_TASK_ID = re.compile(r"^OKC\d+$")
_FIELD_ID = re.compile(r"^(OKC\d+)\.\d+(?:\.\d+)*$")
_REFERENCE = re.compile(r"\bOKC\d+(?:\.\d+)*\b", re.IGNORECASE)
_MAX_XML_BYTES = 20 * 1024 * 1024
_MAX_ARCHIVE_BYTES = 100 * 1024 * 1024
VALUE_STATES = frozenset(
    {"PROVIDED", "PRESERVE_ABSENCE", "NOT_APPLICABLE", "OUT_OF_SCOPE", "NEEDS_INPUT"}
)

# Approved generic descriptions, rather than values copied from a project file.
_GENERIC_TASKS = {
    "OKC02": ("Define automatic document sequences", "Document Sequence Definition", "Foundation"),
    "OKC03": ("Define document sequence categories", "Document Sequence Categories", "Foundation"),
    "OKC04": ("Assign document sequences to categories", "Document Sequence Assignment", "Foundation"),
    "OKC05": ("Set Procurement Contracts profile options", "Profile Options", "Foundation"),
    "OKC40": ("Import employees as CRM resources", "Repository CRM Resources", "Setup"),
    "OKC41": ("Define Repository CRM groups and members", "Repository CRM Groups", "Setup"),
    "OKC46": ("Maintain the Contract Terms request group", "Contract Terms Request Group", "Security"),
    "OKC32": ("Define Contracts responsibilities and exclusions", "Contracts Responsibilities", "Security"),
    "OKC01": ("Assign approved Procurement Contracts responsibilities", "Contract Responsibility Grants", "Security"),
    "OKC14": ("Configure operating-unit Contract Terms", "OU Contract Terms Setup", "Setup"),
    "OKC15": ("Create reusable Terms Library sections", "Reusable Library Sections", "Setup"),
    "OKC16": ("Create standard Buy clauses", "Standard Buy Clauses", "Setup"),
    "OKC21": ("Define Buy Repository contract types", "Repository Contract Types", "Setup"),
    "OKC22": ("Define Repository AME approver groups", "Repository Approver Groups", "Setup"),
    "OKC23": ("Define Repository AME conditions", "Repository AME Conditions", "Setup"),
    "OKC25": ("Run and schedule Contracts concurrent programs", "Run and Schedule Requests", "Readiness"),
    "OKC36": ("Define section and clause numbering schemes", "Terms Numbering Schemes", "Setup"),
    "OKC17": ("Create Buy contract terms templates", "Buy Terms Templates", "Setup"),
    "OKC20": ("Assign seeded PDF layouts to document types", "Seeded Document Layouts", "Setup"),
    "OKC38": ("Import approved clauses from an XML file", "Import Clause XML File", "Setup"),
    "OKC39": ("Define Repository contact roles", "Repository Contact Roles", "Setup"),
    "OKC43": ("Set Repository AME attribute policies", "Repository AME Attributes", "Setup"),
    "OKC24": ("Define Repository AME routing rules", "Repository AME Rules", "Setup"),
    "OKC51": ("Define a Repository Contract DFF segment", "Repository Contract DFF", "Foundation"),
}


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _unique(items: list[str]) -> list[str]:
    return list(dict.fromkeys(item for item in items if item))


def _read_xml(archive: ZipFile, name: str) -> ET.Element:
    info = archive.getinfo(name)
    if info.file_size > _MAX_XML_BYTES:
        raise ValueError(f"Workbook XML part is too large: {name}")
    data = archive.read(info)
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("Workbook XML declarations with entities are not supported")
    return ET.fromstring(data)


def _read_sheets(data: bytes) -> dict[str, dict[int, dict[str, str]]]:
    try:
        archive = ZipFile(BytesIO(data))
    except BadZipFile as exc:
        raise ValueError("Input must be an XLSX ZIP workbook") from exc
    with archive:
        if sum(info.file_size for info in archive.infolist()) > _MAX_ARCHIVE_BYTES:
            raise ValueError("Workbook expands beyond the supported size limit")
        strings: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            strings = [
                "".join(node.text or "" for node in item.findall(".//m:t", _NS))
                for item in _read_xml(archive, "xl/sharedStrings.xml").findall("m:si", _NS)
            ]
        relationships = {
            item.attrib["Id"]: item.attrib["Target"]
            for item in _read_xml(archive, "xl/_rels/workbook.xml.rels")
            if item.attrib.get("TargetMode") != "External"
        }
        result: dict[str, dict[int, dict[str, str]]] = {}
        workbook = _read_xml(archive, "xl/workbook.xml")
        for sheet in workbook.findall("m:sheets/m:sheet", _NS):
            target = relationships.get(sheet.attrib.get(f"{{{_REL}}}id", ""))
            if not target:
                raise ValueError("Worksheet relationship is missing or external")
            part = posixpath.normpath(target.lstrip("/") if target.startswith("/") else "xl/" + target)
            if not part.startswith("xl/"):
                raise ValueError("Worksheet relationship leaves the workbook folder")
            sheet_name = sheet.attrib["name"]
            if sheet_name in result:
                raise ValueError(f"Duplicate worksheet name: {sheet_name}")
            rows: dict[int, dict[str, str]] = {}
            for row in _read_xml(archive, part).findall("m:sheetData/m:row", _NS):
                row_number = int(row.attrib["r"])
                cells: dict[str, str] = {}
                for cell in row.findall("m:c", _NS):
                    coordinate = cell.attrib.get("r", "")
                    match = re.fullmatch(r"([A-Z]+)\d+", coordinate)
                    if not match:
                        continue
                    value_node = cell.find("m:v", _NS)
                    raw = value_node.text or "" if value_node is not None else ""
                    if cell.attrib.get("t") == "s" and raw:
                        raw = strings[int(raw)]
                    elif cell.attrib.get("t") == "inlineStr":
                        raw = "".join(node.text or "" for node in cell.findall("m:is//m:t", _NS))
                    # Formulas are never evaluated.  Only an existing cached value
                    # is read; an uncached formula remains an unresolved input.
                    cells[match.group(1)] = raw
                rows[row_number] = cells
            result[sheet_name] = rows
        return result


def _value_state(value: str | None, applicability: str, status: str, notes: str, evidence: str) -> str:
    if value is not None:
        return "PROVIDED"
    text = " ".join((applicability, status, notes, evidence)).lower()
    if any(phrase in text for phrase in ("not selected", "outside the", "outside selected", "outside this", "out of scope")):
        return "OUT_OF_SCOPE"
    if any(phrase in text for phrase in (
        "preserve absence", "preserve the absence", "no site row", "do not save null",
        "retain absence", "preserve existing absence",
    )):
        return "PRESERVE_ABSENCE"
    if any(phrase in text for phrase in ("not applicable", "not required at", "no responsibility/application/user key")):
        return "NOT_APPLICABLE"
    return "NEEDS_INPUT"


def _support_classification(api_available: bool, routine_text: str, route: str) -> str:
    if not api_available:
        return "MANUAL_ROUTE"
    if re.search(r"internal|restricted|support unconfirmed|route approval|approval.gated", routine_text + " " + route, re.I):
        return "INTERNAL_OR_RESTRICTED_ROUTE"
    return "DECLARED_API_ROUTE_REQUIRES_REVIEW"


def _prerequisite_notes(notes: str) -> list[str]:
    """Retain explicitly labelled dependency clauses, never infer from examples."""
    return [
        match.group(0).strip()
        for match in re.finditer(r"(?:record prerequisites?|prerequisites?|dependencies)\s*:[^\n]+", notes, re.I)
    ]


def _check_value_column(rows: dict[int, dict[str, str]], sheet_name: str) -> None:
    header = next((row for row in rows.values() if _text(row.get("A")).upper() == "ID"), None)
    value_header = _text(header.get("D")).lower() if header else ""
    if not re.search(r"execution value|user input", value_header):
        raise ValueError(f"Unsupported input column in {sheet_name}: column D must identify execution values or user input")


def import_workbook(path: str | Path) -> dict[str, Any]:
    """Import the tracker and its detail tabs as project-private configuration.

    Fields use the POC execution value column D, never illustrative values E.
    Detail prefixes are record identities owned by the tracker-selected tab.
    """
    source_path = Path(path).expanduser().resolve()
    data = source_path.read_bytes()
    sheets = _read_sheets(data)
    if "Setup Tracker" not in sheets:
        raise ValueError("Workbook has no Setup Tracker worksheet")
    tasks: list[dict[str, Any]] = []
    task_ids: set[str] = set()
    record_owners: dict[str, str] = {}
    field_ids: set[str] = set()
    warnings: list[str] = []
    for row_number, row in sorted(sheets["Setup Tracker"].items()):
        task_id = _text(row.get("A")).upper()
        if not _TASK_ID.fullmatch(task_id):
            continue
        if task_id in task_ids:
            raise ValueError(f"Duplicate tracker task ID: {task_id}")
        task_ids.add(task_id)
        detail_tab = _text(row.get("D"))
        if detail_tab not in sheets:
            raise ValueError(f"Missing detail worksheet for {task_id}: {detail_tab}")
        _check_value_column(sheets[detail_tab], detail_tab)
        routine_text = _text(row.get("M"))
        route = _text(row.get("N"))
        api_available = _text(row.get("L")).lower() == "yes"
        records: dict[str, dict[str, Any]] = {}
        prerequisite_clauses: list[dict[str, Any]] = []
        for detail_row, cells in sorted(sheets[detail_tab].items()):
            field_id = _text(cells.get("A")).upper()
            match = _FIELD_ID.fullmatch(field_id)
            if not match:
                continue
            if field_id in field_ids:
                raise ValueError(f"Duplicate detail field ID: {field_id}")
            field_ids.add(field_id)
            record_id = match.group(1)
            if record_id in record_owners and record_owners[record_id] != task_id:
                raise ValueError(f"Record {record_id} is owned by multiple tracker tasks")
            record_owners[record_id] = task_id
            record = records.setdefault(record_id, {
                "record_id": record_id,
                "title": _text(cells.get("B")) or record_id,
                "fields": [],
            })
            raw_value = cells.get("D", "")
            value = raw_value if raw_value.strip() else None
            applicability = _text(cells.get("F"))
            status = _text(cells.get("H"))
            notes = _text(cells.get("J"))
            evidence = _text(cells.get("I"))
            field = {
                "field_id": field_id,
                "name": _text(cells.get("C")),
                "value": value,
                "value_state": _value_state(value, applicability, status, notes, evidence),
                "applicability": applicability,
                "planned_status": status,
                "evidence_note": evidence,
                "notes": notes,
                "source": {"sheet": detail_tab, "row": detail_row, "value_cell": f"D{detail_row}"},
            }
            record["fields"].append(field)
            prerequisite_clauses.extend(
                {"text": text, "source": {"sheet": detail_tab, "row": detail_row, "cell": f"J{detail_row}"}}
                for text in _prerequisite_notes(notes)
            )
        if not records:
            warnings.append(f"{task_id}: detail tab contains no recognized field IDs")
        tasks.append({
            "task_id": task_id,
            "title": _text(row.get("C")),
            "phase": _text(row.get("B")),
            "detail_tab": detail_tab,
            "applicability": _text(row.get("E")),
            "dependency_text": _text(row.get("F")),
            "dependencies": [],
            "external_prerequisites": [],
            "owner": _text(row.get("G")),
            "planned_status": _text(row.get("I")),
            "api_available": api_available,
            "api_routines": _unique([part.strip() for part in re.split(r"[\n;]+", routine_text) if part.strip()]),
            "execution_route": route,
            "evidence_note": _text(row.get("K")),
            "source": {"sheet": "Setup Tracker", "row": row_number},
            "records": list(records.values()),
            "support_classification": _support_classification(api_available, routine_text, route),
            "prerequisite_clauses": prerequisite_clauses,
        })
    if not tasks:
        raise ValueError("Setup Tracker contains no recognized task IDs")
    reference_index: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    for task in tasks:
        clauses = [{"text": task["dependency_text"], "source": task["source"]}, *task["prerequisite_clauses"]]
        dependencies: list[str] = []
        for clause in clauses:
            text = clause["text"]
            if text:
                # Preserve prose because identities, approvals and conditional
                # applicability are not established by resolving an OKC ID.
                task["external_prerequisites"].append(text)
            for ref in _unique([match.upper() for match in _REFERENCE.findall(text)]):
                prefix = ref.split(".")[0]
                owner = record_owners.get(prefix) or (prefix if prefix in task_ids else None)
                resolution = {
                    "task_id": task["task_id"], "reference": ref,
                    "parent_task_id": owner,
                    "record_id": prefix if prefix in record_owners else None,
                    "source": deepcopy(clause["source"]),
                    "text": text,
                    "applicability_requires_review": True,
                }
                reference_index.append(resolution)
                if owner is None:
                    unresolved.append(resolution)
                elif owner != task["task_id"]:
                    dependencies.append(owner)
        task["dependencies"] = _unique(dependencies)
        task["external_prerequisites"] = _unique(task["external_prerequisites"])
    states = Counter(field["value_state"] for task in tasks for rec in task["records"] for field in rec["fields"])
    return {
        "schema_version": "1.0",
        "module_id": "pc",
        "module_name": "Procurement Contracts",
        "catalog_kind": "project_private",
        "source": {"path": str(source_path), "sha256": sha256(data).hexdigest(), "sheet": "Setup Tracker"},
        "tasks": tasks,
        "task_record_index": {task["task_id"]: [record["record_id"] for record in task["records"]] for task in tasks},
        "record_task_index": record_owners,
        "dependency_reference_index": reference_index,
        "unresolved_dependencies": unresolved,
        "warnings": warnings,
        "summary": {
            "task_count": len(tasks),
            "record_count": len(record_owners),
            "field_count": len(field_ids),
            "declared_api_task_count": sum(task["api_available"] for task in tasks),
            "manual_task_count": sum(not task["api_available"] for task in tasks),
            "value_states": dict(sorted(states.items())),
        },
        "limitations": [
            "No EBS instance was contacted; workbook evidence is historical and unverified by this import.",
            "API flags describe workbook declarations, not release-specific support or execution approval.",
            "Resolved dependency IDs do not prove conditional applicability or external prerequisites.",
            "No blank cell is interpreted as an instruction to clear or save NULL.",
        ],
    }


def sanitize_catalog(catalog: dict[str, Any]) -> dict[str, Any]:
    """Return reusable metadata using an explicit whitelist, without private data.

    Do not add source values, evidence, notes, names, routes or paths here.  Field
    descriptions can themselves contain project names, so only identifiers and
    cell coordinates are carried across for records and fields.
    """
    tasks: list[dict[str, Any]] = []
    known_ids = {task.get("task_id") for task in catalog.get("tasks", [])} & _GENERIC_TASKS.keys()
    allowed_support = {"MANUAL_ROUTE", "INTERNAL_OR_RESTRICTED_ROUTE", "DECLARED_API_ROUTE_REQUIRES_REVIEW"}
    for task in catalog.get("tasks", []):
        task_id = task.get("task_id")
        if task_id not in known_ids:
            continue
        title, detail_tab, phase = _GENERIC_TASKS[task_id]
        source_row = task.get("source", {}).get("row")
        safe_task: dict[str, Any] = {
            "task_id": task_id, "title": title, "phase": phase,
            "detail_tab": detail_tab,
            "applicability": "Review applicability for the target project.",
            "dependencies": [value for value in task.get("dependencies", []) if value in known_ids and value != task_id],
            "api_available": task.get("api_available") is True,
            "support_classification": task.get("support_classification") if task.get("support_classification") in allowed_support else "DECLARED_API_ROUTE_REQUIRES_REVIEW",
            "source": {"sheet": "Setup Tracker", "row": source_row if type(source_row) is int else 0},
            "records": [],
        }
        for record in task.get("records", []):
            record_id = record.get("record_id", "")
            if not isinstance(record_id, str) or not _TASK_ID.fullmatch(record_id):
                continue
            fields = []
            for field in record.get("fields", []):
                field_id = field.get("field_id", "")
                match = _FIELD_ID.fullmatch(field_id) if isinstance(field_id, str) else None
                row = field.get("source", {}).get("row")
                if not match or match.group(1) != record_id or type(row) is not int:
                    continue
                fields.append({
                    "field_id": field_id,
                    "source": {"sheet": detail_tab, "row": row, "value_cell": f"D{row}"},
                })
            safe_task["records"].append({"record_id": record_id, "fields": fields})
        tasks.append(safe_task)
    return {
        "schema_version": "1.0", "module_id": "pc", "module_name": "Procurement Contracts",
        "catalog_kind": "reusable_generic",
        "source": {"sheet": "Setup Tracker"},
        "tasks": tasks,
        "task_record_index": {task["task_id"]: [record["record_id"] for record in task["records"]] for task in tasks},
        "limitations": [
            "Generic catalog contains task structure only; import a private workbook for project inputs.",
            "API labels and dependency applicability require target-specific review before execution.",
        ],
    }
