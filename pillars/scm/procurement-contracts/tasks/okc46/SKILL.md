---
name: okc46
description: "Plan and assess Oracle EBS Procurement Contracts task OKC46: maintain the contract terms request group. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc46
  execution-mode: assisted
---

# OKC46: Maintain the Contract Terms request group

Use task `OKC46` and its imported record identities `OKC46`. One request-group definition and its selected program membership. Repeated Name/Application labels identify different objects and must retain their field IDs.

## Inputs

- Request-group name and owning application
- Concurrent program short name and program application
- Membership type and approved access list

Catalog dependencies: no explicit parent-task IDs in the imported tracker. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed request-group membership adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_PROGRAM.ADD_TO_GROUP` | Documented concurrent-processing API for program membership. It does not by itself create or validate the request-group definition. | Workbook-declared metadata; see sources below |

## Procedure

1. Disambiguate the group's Name/Application from the program's Name/Application using field identity and setup area.
2. Resolve an existing group and enabled seeded program in the target; compare exact membership before proposing ADD_TO_GROUP.
3. Distinguish missing group creation from missing membership: the declared API covers only the latter.
4. Review the resulting responsibility/request access scope rather than granting every Contracts program for convenience.

## Required completion evidence

- The intended program is a member of the correct request group exactly once.
- Request-group ownership and approved access scope are preserved.

Stop condition: Missing group definition, ambiguous program application, or membership type outside the reviewed API scope.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 12.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc46`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [EBS Developer Guide: concurrent processing APIs, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e22961/T302934T458258.htm) — FND_PROGRAM.ADD_TO_GROUP; FND_REQUEST.SUBMIT_REQUEST and SET_REPEAT_OPTIONS.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

