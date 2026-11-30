---
name: okc23
description: "Plan and assess Oracle EBS Procurement Contracts task OKC23: define repository ame conditions. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc23
  execution-mode: assisted
---

# OKC23: Define Repository AME conditions

Use task `OKC23` and its imported record identities `OKC23`. One condition defined by transaction-type applicability, condition type/item class, attribute and allowed values/range/currency.

## Inputs

- Approved transaction type, condition type and item class
- Existing attribute and its datatype/usage
- Exact range boundaries, inclusivity and currency policy

Catalog dependencies: `OKC21`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

Manual route override is retained; no reviewed condition query adapter or writer is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.
The workbook declares an API, but the selected route is **manual UI**. Preserve that override; do not switch to automation from the API flag.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.AME_CONDITION_API.CREATE_AME_CONDITION` | API is declared in the workbook, but the selected effective route remains MANUAL_UI. Do not promote APIYes into an enabled automated path. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve the attribute's use for the chosen transaction type before defining a condition.
2. Translate policy into datatype-correct values/ranges, making boundary inclusion and currency handling explicit.
3. Review whether an equivalent condition is shared by other rules or transaction types before editing it.
4. Use the approved AME UI/manual workflow for this registry task. Treat the migration skill as supporting evidence/guidance unless a separately reviewed adapter and exact operation are authorized.

## Required completion evidence

- The condition's attribute, type, values/ranges and scope match the approved policy.
- Boundary and representative cases demonstrate expected true/false behavior.

Stop condition: Undefined attribute usage, ambiguous range/currency or a request to infer automation from the API flag.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 20.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc23`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [AME Implementation Guide: conditions, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405162.htm) — Functional condition scope and shared-use semantics.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

