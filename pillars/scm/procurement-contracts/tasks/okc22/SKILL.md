---
name: okc22
description: "Plan and assess Oracle EBS Procurement Contracts task OKC22: define repository ame approver groups. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc22
  execution-mode: assisted
---

# OKC22: Define Repository AME approver groups

Use task `OKC22` and its imported record identities `OKC22`. One AME group plus transaction-type usage/configuration and ordered member records. Group order and member order are different fields.

## Inputs

- Exact Repository AME transaction type
- Group name, description, voting/order/usage policy
- Target approver types, business keys and member ordering

Catalog dependencies: `OKC21`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed AME group/configuration/member query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.AME_APPROVER_GROUP_API.CREATE_AME_APPROVER_GROUP` | Workbook-declared creation routine; verify installed signature and target support. | Workbook-declared metadata; see sources below |
| `APPS.AME_APPROVER_GROUP_API.CREATE_APPROVER_GROUP_ITEM` | Workbook-declared member routine; resolve target approver role keys rather than copying IDs. | Workbook-declared metadata; see sources below |
| `APPS.AME_APPROVER_GROUP_API.CREATE_APPROVER_GROUP_CONFIG` | Workbook-declared group configuration/usage routine; group creation alone does not establish transaction-type availability. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve transaction type and active approver identities first, preserving the difference between HR people, FND users and other allowed approver types.
2. Compare group definition, applicable usage/configuration and exact ordered membership; do not collapse the two Order Number fields.
3. Review sharing and existing references before changing an existing group; a similarly named group may serve another approval policy.
4. Plan only the selected group/member/configuration scope through the installed AME migration procedure, with target-key resolution and post-change reconciliation.

## Required completion evidence

- The correct group is available to the intended transaction type with approved voting/configuration.
- Exact active members and their order match policy; other shared-group uses remain preserved.

Stop condition: Ambiguous approver keys, active pending UI edits or unsupported shared-group effects.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 19.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc22`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [AME Implementation Guide: approver groups, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405164.htm) — Functional group semantics, not certification of AME package signatures.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

