---
name: okc51
description: "Plan and assess Oracle EBS Procurement Contracts task OKC51: define a repository contract dff segment. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc51
  execution-mode: assisted
---

# OKC51: Define a Repository Contract DFF segment

Use task `OKC51` and its imported record identities `OKC51`. One selected DFF segment in a resolved application/flexfield/context; preserve every existing segment and reserved application column.

## Inputs

- Application, flexfield, title and context logical keys
- Segment sequence/name, unused application column and window prompt
- Enabled/displayed/required flags, value set, display size and reviewed metadata backup

Catalog dependencies: no explicit parent-task IDs in the imported tracker. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed DFF metadata query adapter or executable segment writer is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_FLEX_DSC_API.CREATE_SEGMENT` | Workbook-declared segment metadata route; inspect installed signature/support and context applicability. | Workbook-declared metadata; see sources below |
| `APPS.FND_FLEX_DSC_API.FREEZE` | Workbook-declared freeze operation with metadata side effects; it is not a read-only validation call. Resolve any required compilation separately for the installed release. | Workbook-declared metadata; see sources below |

## Procedure

1. Capture complete target DFF metadata and resolve the intended context before choosing a segment/column.
2. Prove the application column is unused across relevant contexts, including disabled segments; resolve the approved value set by target logical key.
3. Generate a one-segment diff only. Do not execute the installed full multi-segment migration master or delete existing definitions to fit this task.
4. Treat unfreeze/create/freeze and any separately required compilation as mutating procedures requiring a reviewed target-specific route, recovery plan and exact authorization.

## Required completion evidence

- Exactly the selected segment has the approved context, column, prompt, flags and value-set binding.
- Existing definitions/data remain intact and required compiled/runtime behavior is verified after the requested stage.

Stop condition: Column conflict, missing metadata backup, unreviewed compile effect or payload expanding beyond one segment.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 29.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc51`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Contracts repository setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm) — Repository types, roles and setup reference.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

