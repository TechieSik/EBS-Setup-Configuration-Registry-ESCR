---
name: okc05
description: "Plan and assess Oracle EBS Procurement Contracts task OKC05: set procurement contracts profile options. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc05
  execution-mode: assisted
---

# OKC05: Set Procurement Contracts profile options

Use task `OKC05` and its imported record identities `OKC08`, `OKC10`, `OKC11`, `OKC12`, `OKC13`, `OKC05`, `OKC06`, `OKC07`, `OKC09`, `OKC34`, `OKC35`, `OKC18`, `OKC37`. Thirteen profile record prefixes belong to parent OKC05. Profile name, assignment scope/context and value form one assignment; field rows are not separate saves.

## Inputs

- Native profile definition and allowed assignment levels
- Target level and applicable application/responsibility/user context
- Approved raw assignment or explicit PRESERVE_ABSENCE decision

Catalog dependencies: no explicit parent-task IDs in the imported tracker. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

Implemented reader compares selected mapped raw SITE definitions, assignment presence and values; it does not certify every profile or inherited effective value. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_PROFILE.SAVE` | Workbook-declared save function, not executed by this runtime. Verify its installed signature and supported level/context. The linked profile documentation establishes hierarchy, not this function's support status. | Workbook-declared metadata; see sources below |

## Procedure

1. Use the record-to-task crosswalk for OKC06/07/08/10/11/12/13 and other profile prefixes; do not invent missing parent tasks.
2. Separate stored SITE rows from inherited effective values. Preserve a missing override when the field state is PRESERVE_ABSENCE; an empty cell never authorizes SAVE with NULL.
3. For the current reader, prepare only explicitly mapped native profiles with SITE scope and supplied values or preserved absence. Report unsupported scopes and omitted records.
4. Compare before/expected values and keep REUSE, SKIP and a proposed SAVE separate from workbook planned status.

## Required completion evidence

- Each selected assignment has the approved native option, scope and raw stored value or verified absence.
- Effective-value behavior is checked separately if needed; SITE checks alone do not certify all contexts.

Stop condition: Unresolved native option/context, unsupported assignment level, or blank value without an explicit disposition.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 9.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc05`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [EBS Developer Guide: user profiles, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e22961/T302934T457084.htm) — Profile hierarchy and scope; this page does not establish FND_PROFILE.SAVE support.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/oracle-ebs-br100-setup-validator/SKILL.md` — Optional host validation procedure, not a universal automated adapter.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

