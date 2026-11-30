---
name: okc20
description: "Plan and assess Oracle EBS Procurement Contracts task OKC20: assign seeded pdf layouts to document types. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc20
  execution-mode: assisted
---

# OKC20: Assign seeded PDF layouts to document types

Use task `OKC20` and its imported record identities `OKC20`. One operating-unit/document-type layout association with separate document layout and contract-terms layout choices.

## Inputs

- Target OU and intended business document type
- Active compatible document layout
- Active compatible terms layout and language/output requirements

Catalog dependencies: `OKC17`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed document-type/layout association adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `Oracle EBS document-type/layout setup UI` | Manual route; no reviewed API writer or field-level reader is implemented. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve the document type and OU before choosing layouts; do not substitute a similarly named template from another application or language.
2. Keep document body layout and contract-terms layout as separate associations.
3. Confirm selected layouts are active and support the intended document/output combination.
4. Use a fresh authorized document/preview to assess the resulting association. Fetching existing output and submitting a new generation request have different side effects.

## Required completion evidence

- Both layout associations match the approved document type and operating-unit scope.
- A representative fresh output renders the expected terms and document structure.

Stop condition: Inactive/incompatible layout, unresolved OU/type or old output presented as proof of a changed association.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 24.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc20`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.
- Host route `$CODEX_HOME/skills/oracle-ebs-okc-contract-preview/SKILL.md` — Fetching existing output differs from generating a PDF or submitting a request.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

