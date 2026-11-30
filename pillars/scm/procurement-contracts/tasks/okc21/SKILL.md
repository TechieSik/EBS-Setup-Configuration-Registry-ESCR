---
name: okc21
description: "Plan and assess Oracle EBS Procurement Contracts task OKC21: define buy repository contract types. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc21
  execution-mode: assisted
---

# OKC21: Define Buy Repository contract types

Use task `OKC21` and its imported record identities `OKC21`. One Repository contract type with intent, dates, workflows, layout, enabled subentities and edit/access controls.

## Inputs

- Approved type name/description and Buy intent
- Numbering/workbench/date decisions
- Workflow/layout keys and enabled-subentity policy

Catalog dependencies: `OKC01`, `OKC05`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed Repository contract-type query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `Oracle EBS Repository contract-type setup UI` | Manual route; no reviewed generic API writer or task read adapter is implemented. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve an existing type by its target business identity before proposing another type.
2. Review approval workflow, signature workflow, layout, autonumbering and workbench visibility as independent policy decisions.
3. Confirm enabled subentities and whether approvers may edit document data; do not inherit a source demo's permissive settings.
4. Record manual before/expected/observed evidence for the full type; availability in a LOV alone is incomplete validation.

## Required completion evidence

- The intended type has approved intent, dates, workflow/layout bindings and controls.
- A scoped functional test uses the correct type without changing unrelated types.

Stop condition: Missing policy decisions, unresolved workflow/layout or evidence limited to a matching display name.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 18.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc21`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Contracts repository setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm) — Repository types, roles and setup reference.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

