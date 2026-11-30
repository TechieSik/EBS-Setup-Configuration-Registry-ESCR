"""Reviewed SELECT builders. They return SQL packets, never execute a connection.

Partial coverage is explicit. A successful query cannot certify an entire setup
activity when some selected workbook fields have no reviewed assertion yet.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta

from .common import RegistryError, digest

READ_TASKS = frozenset({"OKC01", "OKC05", "OKC14", "OKC15", "OKC16", "OKC17"})
IDENTITY_KEYS = ("db_name", "instance_name", "service_name", "session_user", "current_schema", "ebs_release")
IDENTITY_SQL = """SYS_CONTEXT('USERENV','DB_NAME') DB_NAME,
 SYS_CONTEXT('USERENV','INSTANCE_NAME') INSTANCE_NAME,
 SYS_CONTEXT('USERENV','SERVICE_NAME') SERVICE_NAME,
 SYS_CONTEXT('USERENV','SESSION_USER') SESSION_USER,
 SYS_CONTEXT('USERENV','CURRENT_SCHEMA') CURRENT_SCHEMA,
 (SELECT RELEASE_NAME FROM APPS.FND_PRODUCT_GROUPS WHERE ROWNUM=1) EBS_RELEASE,
 TO_CHAR(SYSTIMESTAMP AT TIME ZONE 'UTC','YYYY-MM-DD"T"HH24:MI:SS"Z"') CAPTURED_AT"""


def literal(value):
    if value is None:
        return "NULL"
    value = str(value)
    if len(value.encode("utf-8")) > 3500 or "\x00" in value:
        raise RegistryError("Query value exceeds supported literal size")
    return "'" + value.replace("'", "''") + "'"


def excel_date(value):
    if not value:
        return None
    try:
        return (datetime(1899, 12, 30) + timedelta(days=float(value))).strftime("%Y-%m-%d")
    except (ValueError, OverflowError):
        return str(value)[:10]


def find_field(record, name):
    return next((field for field in record.get("fields", []) if field.get("name", "").strip().casefold() == name.casefold()), None)


def field_value(record, name):
    field = find_field(record, name)
    return field.get("value") if field else None


def normalized_null(value):
    return None if value in (None, "", "null", "NULL") else str(value)


def _query(task, suffix, body, assertions, covered=(), coverage="partial", purpose="Compare selected configuration"):
    sql = f"SELECT q.*, {IDENTITY_SQL}\nFROM (\n{body}\n) q"
    return {"query_id": f"{task['task_id']}-{suffix}", "task_id": task["task_id"], "sql": sql, "sha256": digest(sql), "purpose": purpose, "assertions": assertions, "covered_field_ids": list(covered), "coverage": coverage}


def assertion(column, expected, label, source=None):
    return {"column": column, "expected": expected, "comparison": "equal", "label": label, "source": source or {}}


def count_assertion(label="Exactly one unambiguous matching record"):
    return assertion("MATCH_COUNT", "1", label)


def _profile_queries(task):
    result = []
    # Native keys are explicit reviewed mappings, not inferred from screen labels.
    names = {"OKC08": "POC_ENABLED", "OKC10": "OKC_ARTICLE_DOC_SEQ_CATEGORY", "OKC11": "OKC_DOC_SEQUENCE_NAME", "OKC12": "OKC_REP_AUTO_CON_NUMBER", "OKC13": "OKC_GLOBAL_ORG_ID", "OKC05": "OKC_REP_INTENTS", "OKC34": "OKC_CONCAT_ART_NO", "OKC35": "OKC_WORD_SYNC_ART_EDIT", "OKC18": "PO_AUTO_APPLY_TEMPLATE"}
    for record in task.get("records", []):
        key = record["record_id"]
        if key not in names:
            continue
        fields = record.get("fields", [])
        profile = find_field(record, "Profile - Profile")
        level = next((f for f in fields if "level" in f.get("name", "").lower()), None)
        expected = next((f for f in fields if f.get("name", "").lower() in {"profile assignment - approved value", "profile - value"}), None)
        if not profile or not level or not expected or str(level.get("value", "")).casefold() != "site":
            continue
        if expected.get("value_state") not in {"PROVIDED", "PRESERVE_ABSENCE"}:
            continue
        expected_rows = "0" if expected["value_state"] == "PRESERVE_ABSENCE" else "1"
        body = f"""SELECT COUNT(DISTINCT o.PROFILE_OPTION_ID || ':' || o.APPLICATION_ID) DEFINITION_COUNT,
 COUNT(v.PROFILE_OPTION_ID) STORED_ROW_COUNT,
 MIN(v.PROFILE_OPTION_VALUE) RAW_VALUE
FROM APPS.FND_PROFILE_OPTIONS_VL o
LEFT JOIN APPS.FND_PROFILE_OPTION_VALUES v ON v.APPLICATION_ID=o.APPLICATION_ID
 AND v.PROFILE_OPTION_ID=o.PROFILE_OPTION_ID AND v.LEVEL_ID=10001 AND v.LEVEL_VALUE=0
WHERE o.PROFILE_OPTION_NAME={literal(names[key])}"""
        assertions = [assertion("DEFINITION_COUNT", "1", "Native profile definition is unique"), assertion("STORED_ROW_COUNT", expected_rows, "Raw SITE assignment presence", expected["source"]), assertion("RAW_VALUE", expected.get("value"), "Raw stored value (not inherited effective value)", expected["source"])]
        result.append(_query(task, key, body, assertions, [f["field_id"] for f in fields if f.get("value_state") != "OUT_OF_SCOPE"], "selected-record", f"Read raw SITE profile {names[key]}"))
    return result


def build_queries(task, environment):
    """Return reviewed queries and explicit coverage gaps for one task."""
    task_id = task["task_id"]
    gaps = []
    if task_id not in READ_TASKS:
        return [], ["No reviewed read adapter implemented for this task yet"]
    if task_id == "OKC05":
        queries = _profile_queries(task)
        covered = {field for query in queries for field in query["covered_field_ids"]}
        if any(field.get("value_state") == "PROVIDED" and field["field_id"] not in covered for record in task.get("records", []) for field in record.get("fields", [])):
            gaps.append("Some supplied profile fields are outside the current reviewed SITE adapter")
        return queries, gaps
    records = task.get("records", [])
    if len(records) != 1:
        return [], ["This adapter currently requires exactly one selected record"]
    record = records[0]
    required = lambda name: field_value(record, name)
    if task_id == "OKC01":
        user, responsibility, group = required("User Name"), required("Responsibility"), required("Security Group")
        if not all((user, responsibility, group)):
            return [], ["User, responsibility and security group must be supplied"]
        body = f"""SELECT COUNT(*) MATCH_COUNT,
 MIN(TO_CHAR(g.START_DATE,'YYYY-MM-DD')) START_DATE,
 MIN(TO_CHAR(g.END_DATE,'YYYY-MM-DD')) END_DATE
FROM APPS.FND_USER u
JOIN APPS.FND_USER_RESP_GROUPS_DIRECT g ON g.USER_ID=u.USER_ID
JOIN APPS.FND_RESPONSIBILITY_VL r ON r.RESPONSIBILITY_ID=g.RESPONSIBILITY_ID AND r.APPLICATION_ID=g.RESPONSIBILITY_APPLICATION_ID
JOIN APPS.FND_SECURITY_GROUPS_VL s ON s.SECURITY_GROUP_ID=g.SECURITY_GROUP_ID
WHERE u.USER_NAME={literal(user)} AND r.RESPONSIBILITY_NAME={literal(responsibility)}
 AND s.SECURITY_GROUP_KEY={literal(group)}
 AND (u.START_DATE IS NULL OR u.START_DATE<=SYSDATE) AND (u.END_DATE IS NULL OR u.END_DATE>=SYSDATE)
 AND (r.START_DATE IS NULL OR r.START_DATE<=SYSDATE) AND (r.END_DATE IS NULL OR r.END_DATE>=SYSDATE)
 AND (g.START_DATE IS NULL OR g.START_DATE<=SYSDATE) AND (g.END_DATE IS NULL OR g.END_DATE>=SYSDATE)"""
        assertions = [count_assertion(), assertion("START_DATE", excel_date(required("From Date")), "Grant start date"), assertion("END_DATE", excel_date(required("To Date")), "Grant end date")]
        return [_query(task, "grant", body, assertions, [f["field_id"] for f in record["fields"]], "selected-record", "Compare an active direct responsibility grant")], []
    if task_id == "OKC14":
        unit = required("Organization Name") or environment.get("scope", {}).get("operating_unit_name")
        if not unit:
            return [], ["Operating-unit name and manual Contract Terms inputs are missing"]
        body = f"""SELECT COUNT(DISTINCT u.ORGANIZATION_ID) UNIT_COUNT,
 COUNT(i.ORGANIZATION_ID) TERMS_CONTEXT_ROWS
FROM APPS.HR_OPERATING_UNITS u LEFT JOIN APPS.HR_ORGANIZATION_INFORMATION i
 ON i.ORGANIZATION_ID=u.ORGANIZATION_ID AND i.ORG_INFORMATION_CONTEXT='OKC_TERMS_LIBRARY_DETAILS'
WHERE u.NAME={literal(unit)}"""
        return [_query(task, "ou-readiness", body, [assertion("UNIT_COUNT", "1", "Operating unit resolves uniquely")], purpose="Read-only prerequisite discovery; not full manual setup verification")], ["Manual OU field inputs are not populated; context-row existence cannot verify administrator, approver, adoption or layout values"]
    if task_id == "OKC15":
        code = required("Code")
        if not code:
            return [], ["Reusable section code is required"]
        body = f"""SELECT COUNT(*) MATCH_COUNT, MIN(MEANING) MEANING, MIN(DESCRIPTION) DESCRIPTION,
 MIN(TO_CHAR(START_DATE_ACTIVE,'YYYY-MM-DD')) START_DATE,
 MIN(TO_CHAR(END_DATE_ACTIVE,'YYYY-MM-DD')) END_DATE, MIN(ENABLED_FLAG) ENABLED_FLAG
FROM APPS.FND_LOOKUP_VALUES_VL WHERE LOOKUP_TYPE='OKC_ARTICLE_SECTION'
 AND VIEW_APPLICATION_ID=0 AND SECURITY_GROUP_ID=0 AND LOOKUP_CODE={literal(code)}"""
        assertions = [count_assertion(), assertion("MEANING", required("Name"), "Section name"), assertion("DESCRIPTION", required("Description"), "Section description"), assertion("START_DATE", excel_date(required("Effective From")), "Section start date"), assertion("END_DATE", excel_date(required("Effective To")), "Section end date"), assertion("ENABLED_FLAG", "Y", "Section enabled")]
        return [_query(task, "section", body, assertions, [f["field_id"] for f in record["fields"]], "selected-record", "Compare reusable section lookup fields")], []
    if task_id == "OKC16":
        title, number, unit = required("Clause Title"), required("Number"), required("Operating Unit")
        if not all((title, number, unit)):
            return [], ["Clause title, number and operating unit are required"]
        body = f"""SELECT COUNT(*) MATCH_COUNT, MIN(v.ARTICLE_STATUS) ARTICLE_STATUS,
 MIN(a.ARTICLE_NUMBER) ARTICLE_NUMBER, MIN(a.ARTICLE_TITLE) ARTICLE_TITLE,
 MIN(TO_CHAR(v.START_DATE,'YYYY-MM-DD')) START_DATE, MIN(TO_CHAR(v.END_DATE,'YYYY-MM-DD')) END_DATE,
 MIN(DBMS_LOB.SUBSTR(v.ARTICLE_TEXT,3500,1)) ARTICLE_TEXT,
 MIN(DBMS_LOB.GETLENGTH(v.ARTICLE_TEXT)) TEXT_LENGTH,
 MIN(v.ARTICLE_VERSION_NUMBER) ARTICLE_VERSION_NUMBER
FROM APPS.OKC_ARTICLES_ALL a JOIN APPS.OKC_ARTICLE_VERSIONS v ON v.ARTICLE_ID=a.ARTICLE_ID
JOIN APPS.HR_OPERATING_UNITS u ON u.ORGANIZATION_ID=a.ORG_ID
WHERE a.ARTICLE_NUMBER={literal(number)} AND a.ARTICLE_TITLE={literal(title)} AND u.NAME={literal(unit)}
 AND v.ARTICLE_VERSION_NUMBER=(SELECT MAX(v2.ARTICLE_VERSION_NUMBER) FROM APPS.OKC_ARTICLE_VERSIONS v2 WHERE v2.ARTICLE_ID=a.ARTICLE_ID)"""
        assertions = [count_assertion(), assertion("ARTICLE_STATUS", "APPROVED", "Latest clause version approved"), assertion("ARTICLE_NUMBER", number, "Clause number"), assertion("ARTICLE_TITLE", title, "Clause title"), assertion("START_DATE", excel_date(required("Start Date")), "Clause start date"), assertion("END_DATE", excel_date(required("End Date")), "Clause end date"), assertion("ARTICLE_TEXT", required("Text"), "Exact selected clause body"), assertion("TEXT_LENGTH", str(len(required("Text") or "")), "Full clause body character length")]
        return [_query(task, "clause", body, assertions, coverage="partial", purpose="Compare latest clause identity, approval, dates and exact bounded text")], ["Intent, type, default section, display/protection/global controls and description need additional reviewed assertions; migration-control fields are workflow metadata"]
    if task_id == "OKC17":
        name, unit = required("Name"), required("Operating Unit")
        if not all((name, unit)):
            return [], ["Template name and operating unit are required"]
        body = f"""SELECT COUNT(*) MATCH_COUNT, MIN(t.STATUS_CODE) STATUS_CODE,
 MIN(TO_CHAR(t.START_DATE,'YYYY-MM-DD')) START_DATE, MIN(t.GLOBAL_FLAG) GLOBAL_FLAG,
 MIN((SELECT COUNT(*) FROM APPS.OKC_SECTIONS_B s WHERE s.DOCUMENT_TYPE='TEMPLATE' AND s.DOCUMENT_ID=t.TEMPLATE_ID)) SECTION_COUNT,
 MIN((SELECT COUNT(*) FROM APPS.OKC_K_ARTICLES_B k WHERE k.DOCUMENT_TYPE='TEMPLATE' AND k.DOCUMENT_ID=t.TEMPLATE_ID)) CLAUSE_COUNT,
 MIN((SELECT COUNT(*) FROM APPS.OKC_ALLOWED_TMPL_USAGES x JOIN APPS.OKC_BUS_DOC_TYPES_VL d ON d.DOCUMENT_TYPE=x.DOCUMENT_TYPE WHERE x.TEMPLATE_ID=t.TEMPLATE_ID AND d.NAME={literal(required('Document Type'))})) SELECTED_USAGE_COUNT,
 MIN((SELECT MIN(x.DEFAULT_YN) FROM APPS.OKC_ALLOWED_TMPL_USAGES x JOIN APPS.OKC_BUS_DOC_TYPES_VL d ON d.DOCUMENT_TYPE=x.DOCUMENT_TYPE WHERE x.TEMPLATE_ID=t.TEMPLATE_ID AND d.NAME={literal(required('Document Type'))})) SELECTED_DEFAULT_YN
FROM APPS.OKC_TERMS_TEMPLATES_ALL t JOIN APPS.HR_OPERATING_UNITS u ON u.ORGANIZATION_ID=t.ORG_ID
WHERE t.TEMPLATE_NAME={literal(name)} AND u.NAME={literal(unit)}"""
        sections = [x for x in str(required("Section") or "").splitlines() if x.strip()]
        clauses = [x for x in str(required("Clause") or "").splitlines() if x.strip()]
        assertions = [count_assertion(), assertion("STATUS_CODE", "APPROVED", "Template approved"), assertion("START_DATE", excel_date(required("Start Date")), "Template start date"), assertion("GLOBAL_FLAG", "Y" if str(required("Global")).lower() == "yes" else "N", "Template sharing"), assertion("SECTION_COUNT", str(len(sections)), "Section count (not identity/order)"), assertion("CLAUSE_COUNT", str(len(clauses)), "Clause count (not identity/version)"), assertion("SELECTED_USAGE_COUNT", "1", "Selected document-type usage resolves uniquely; other usages are permitted"), assertion("SELECTED_DEFAULT_YN", "Y" if str(required("Default Template")).lower() == "yes" else "N", "Selected usage default flag")]
        return [_query(task, "template", body, assertions, coverage="partial", purpose="Inspect selected approved template and structural counts")], ["Exact section/clauses/order/version bindings, layout, numbering, language, description and document usage still require reviewed assertions"]
    return [], ["No adapter selected"]
