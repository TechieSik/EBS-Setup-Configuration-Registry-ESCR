---
name: okc16
description: "Plan and assess Oracle EBS Procurement Contracts task OKC16: create standard buy clauses. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc16
  execution-mode: assisted
---

# OKC16: Create standard Buy clauses

Use task `OKC16` and its imported record identities `OKC16`. One clause business identity per OU/number/title, with versioned text and controls. Migration status/message/manual flags are workflow metadata, not clause columns.

## Inputs

- OU, legal-approved clause number/title and intent/type
- Approved text and any rich-text/Word payloads
- Section, dates, protection/global controls and intended version operation

Catalog dependencies: `OKC14`, `OKC15`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

Implemented reader covers selected latest identity, approval, dates and bounded exact text; other controls and rich-text integrity remain gaps. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `OKC_ART_INTERFACE_ALL` | Workbook-declared staging interface for eligible clause imports; interface insertion is a mutation, even in validation-first processing. | Workbook-declared metadata; see sources below |
| `OKC/OKCARTICLEIMPORT via APPS.FND_REQUEST.SUBMIT_REQUEST` | Concurrent clause-import route. Confirm installed parameters and validation/import modes; request completion alone does not prove row success. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve the target business key and latest version before classifying CREATE, compatible draft update, approved-version revision or conflict.
2. Keep interface imports distinct from supported fresh-version procedures for existing Approved clauses. Do not update base text/version tables directly.
3. Use the installed clause procedure for payload preservation, version-specific recovery and validation-first handling; migration-control fields remain local workflow state.
4. Current reads compare selected latest identity, approval, dates and bounded exact text. Review all omitted clause controls and full rich-text/Word integrity separately.

## Required completion evidence

- Approved intended clause version has exact identity, content and required controls.
- Import request result and every expected interface/error row reconcile; payload/version recovery evidence is retained.

Stop condition: Duplicate business key, ambiguous version, content mismatch or unknown import outcome; do not blindly resubmit.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 17.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc16`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- [EBS Developer Guide: concurrent processing APIs, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e22961/T302934T458258.htm) — FND_PROGRAM.ADD_TO_GROUP; FND_REQUEST.SUBMIT_REQUEST and SET_REPEAT_OPTIONS.
- Host route `$CODEX_HOME/skills/oracle-ebs-clause-migrator/SKILL.md` — Optional host skill; historical examples and customer IDs must not become generic payloads.
- Host route `$CODEX_HOME/skills/oracle-ebs-br100-setup-validator/SKILL.md` — Optional host validation procedure, not a universal automated adapter.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

