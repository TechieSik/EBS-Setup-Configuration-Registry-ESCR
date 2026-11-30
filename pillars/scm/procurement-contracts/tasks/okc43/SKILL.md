---
name: okc43
description: "Plan and assess Oracle EBS Procurement Contracts task OKC43: set repository ame attribute policies. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc43
  execution-mode: assisted
---

# OKC43: Set Repository AME attribute policies

Use task `OKC43` and its imported record identities `OKC43`, `OKC44`, `OKC45`. Three attribute-usage policy records (OKC43/44/45) belong to one parent task; attribute definitions and transaction-type usages are distinct.

## Inputs

- Exact AME transaction type
- Seeded or separately approved attribute identity
- Static/dynamic usage and approved value/expression

Catalog dependencies: `OKC21`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed AME attribute/usage query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `Oracle EBS AME attribute/usage UI` | Manual route. This task declares no generic attribute writer; do not infer one from the AME condition/rule APIs. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve each attribute and its usage for the selected transaction type without treating OKC44/45 as missing parent tasks.
2. Distinguish a usage override from changing a shared attribute definition; identify downstream conditions/rules before editing.
3. Review policy effects such as empty-group handling with representative cases, rather than copying a prior project's defaults.
4. Keep dynamic expressions subject to a separate supported technical review; do not execute workbook text as SQL.

## Required completion evidence

- Each selected attribute usage has the approved type/value in the intended transaction scope.
- Representative approval cases demonstrate the expected policy behavior and preserve other transaction types.

Stop condition: Unresolved shared-use impact, unreviewed dynamic expression or missing attribute policy approval.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 27.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc43`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [AME Implementation Guide: attributes, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405161.htm) — Functional attribute usage and policy reference.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

