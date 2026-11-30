---
name: okc41
description: "Plan and assess Oracle EBS Procurement Contracts task OKC41: define repository crm groups and members. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc41
  execution-mode: assisted
---

# OKC41: Define Repository CRM groups and members

Use task `OKC41` and its imported record identities `OKC41`, `OKC42`. OKC41 describes a CRM group/usage; OKC42 describes membership of that group. Group, usage, member and optional group role are distinct objects.

## Inputs

- Group name, description and effective dates
- Approved Contracts usage and selected resource member keys
- Separate authorization and support review if a group role is requested

Catalog dependencies: no explicit parent-task IDs in the imported tracker. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed CRM group/usage/member query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.JTF_RS_GROUPS_PUB.CREATE_RESOURCE_GROUP` | Documented public Resource Manager group API; installed signature and target applicability still require inspection. | Workbook-declared metadata; see sources below |
| `APPS.JTF_RS_GROUP_USAGES_PUB.CREATE_GROUP_USAGE` | Selected usage routine carries internal/support qualifications; do not infer public customer support from package naming. | Workbook-declared metadata; see sources below |
| `APPS.JTF_RS_GROUP_MEMBERS_PUB.CREATE_RESOURCE_GROUP_MEMBERS` | Selected membership routine carries internal/support qualifications; no group-role writer is declared by this scope. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve the target group and each resource by logical key; never copy generated group/member IDs.
2. Compare group definition, Contracts usage and exact membership separately, including dates and duplicate detection.
3. Keep the role field explicit: no requested role means no role mutation; a group/member rehearsal does not establish a separate role writer.
4. Plan only the reviewed group-plus-usage-plus-member scope and retain individual return statuses and before/after identity checks for any later approved route.

## Required completion evidence

- Approved group definition, intended usage and exact selected members are present.
- No unrelated members/usages were changed; any requested group role has its own verified route and evidence.

Stop condition: Ambiguous group/resource, internally restricted route without approval, or an unimplemented requested role operation.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 11.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc41`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [TCA Technical Implementation Guide: Resource Manager public APIs, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48943/T358453T120189.htm) — Documents CREATE_RESOURCE and CREATE_RESOURCE_GROUP, not all selected role/usage/member calls.
- [Oracle Contracts repository setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm) — Repository types, roles and setup reference.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

