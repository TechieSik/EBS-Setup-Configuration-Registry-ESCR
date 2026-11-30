---
name: okc15
description: "Plan and assess Oracle EBS Procurement Contracts task OKC15: create reusable terms library sections. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc15
  execution-mode: assisted
---

# OKC15: Create reusable Terms Library sections

Use task `OKC15` and its imported record identities `OKC15`. One reusable library section lookup code, display meaning/description and effective dates; template section instances are separate objects.

## Inputs

- Approved reusable section code/name
- Description and effective dates
- Lookup application/security/language applicability

Catalog dependencies: `OKC14`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

Implemented reader compares selected section code, meaning, description, enabled flag and dates in its explicit lookup scope. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_LOOKUP_VALUES_PKG.INSERT_ROW` | Workbook-declared lookup table-handler route; public customer API support is not established by the PKG name. Prefer verified seeded setup UI unless the exact alternative is approved. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve the intended reusable-section lookup type and target code; do not confuse it with an individual section attached to a template.
2. Compare meaning, description, enabled flag and effective dates, including relevant translation/scope assumptions.
3. Use the current selected-record reader only for its explicit lookup application/security scope; another scope needs a reviewed query.
4. Plan a change to the reusable definition separately from assigning or ordering sections on templates.

## Required completion evidence

- The intended reusable code is unique and enabled with approved meaning, description and dates.
- Template bindings are assessed separately where required.

Stop condition: Duplicate code, incompatible lookup scope or a requested write lacking a reviewed supported route.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 16.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc15`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.
- Host route `$CODEX_HOME/skills/oracle-ebs-br100-setup-validator/SKILL.md` — Optional host validation procedure, not a universal automated adapter.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

