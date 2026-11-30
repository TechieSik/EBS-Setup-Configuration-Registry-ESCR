---
name: okc04
description: "Plan and assess Oracle EBS Procurement Contracts task OKC04: assign document sequences to categories. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc04
  execution-mode: assisted
---

# OKC04: Assign document sequences to categories

Use task `OKC04` and its imported record identities `OKC04`. One sequence assignment for an application/category, optional ledger scope, method and effective interval.

## Inputs

- Resolved sequence definition and category
- Ledger applicability, assignment method and effective dates
- Approved overlap and numbering policy

Catalog dependencies: `OKC02`, `OKC03`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed sequence-assignment query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_SEQNUM.ASSIGN_DOC_SEQ` | Internally annotated Product Team utility in the reviewed installed procedure. Resolve target identifiers and obtain explicit route approval; do not label it a universal public API. | Workbook-declared metadata; see sources below |

## Procedure

1. Require the approved OKC02 definition and OKC03 category to resolve in the same target.
2. Resolve the ledger only when required by the assignment; distinguish no ledger scope from an unresolved input.
3. Compare method, scope and effective intervals and identify duplicate or overlapping assignments before proposing a change.
4. Keep assignment creation independent of sequence creation and never copy a source ledger, sequence or assignment ID.

## Required completion evidence

- The intended category/method/scope resolves to the approved sequence for the effective interval.
- No unintended overlapping or duplicate assignment was created.

Stop condition: Missing upstream definition/category, ambiguous ledger or conflicting effective assignment.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 8.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc04`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

