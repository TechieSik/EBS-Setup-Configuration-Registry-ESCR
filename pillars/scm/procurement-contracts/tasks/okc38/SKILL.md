---
name: okc38
description: "Plan and assess Oracle EBS Procurement Contracts task OKC38: import approved clauses from an xml file. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc38
  execution-mode: assisted
---

# OKC38: Import approved clauses from an XML file

Use task `OKC38` and its imported record identities `OKC38`. One approved XML file/import request with explicit default OU, global flag, default status and Validate Only choice.

## Inputs

- Approved XML payload, format and checksum
- Target OU and explicit default global/status settings
- Validation-only/import mode and reconciliation scope

Catalog dependencies: `OKC14`, `OKC15`, `OKC05`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed XML import read adapter or executable loader is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `OKCCLAUSEIMPORTXML via APPS.FND_REQUEST.SUBMIT_REQUEST` | Workbook-declared XML-file clause-import program. Confirm installed file acquisition/parameter contract; it is not interchangeable with the OKCARTICLEIMPORT interface route. | Workbook-declared metadata; see sources below |

## Procedure

1. Validate the XML structure and intended target scope before planning an application import.
2. Resolve how the installed program obtains the file; a local filename alone does not prove server-side accessibility or accepted upload format.
3. Keep default OU/global/status and Validate Only explicit. Validation programs may stage data or create requests, so they are not read-only SELECT checks.
4. Reconcile the request's terminal result and every expected clause/error. Do not retry an uncertain import until existing request and target state are established.

## Required completion evidence

- The exact approved file and defaults are associated with the intended request/mode.
- Validation/import results reconcile expected rows, errors and final clause identities without duplicate creation.

Stop condition: Unverified file handoff/format, default scope ambiguity or unknown prior import outcome.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 25.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc38`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- [EBS Developer Guide: concurrent processing APIs, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e22961/T302934T458258.htm) — FND_PROGRAM.ADD_TO_GROUP; FND_REQUEST.SUBMIT_REQUEST and SET_REPEAT_OPTIONS.
- Host route `$CODEX_HOME/skills/oracle-ebs-clause-migrator/SKILL.md` — Optional host skill; historical examples and customer IDs must not become generic payloads.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

