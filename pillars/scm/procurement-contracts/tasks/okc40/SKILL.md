---
name: okc40
description: "Plan and assess Oracle EBS Procurement Contracts task OKC40: import employees as crm resources. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc40
  execution-mode: assisted
---

# OKC40: Import employees as CRM resources

Use task `OKC40` and its imported record identities `OKC40`. One selected target employee/resource plus its explicitly requested Contracts role relation; matching a display name alone is insufficient.

## Inputs

- Employee identity/business key and active dates
- Resource category, organization and target resource mapping
- Requested role type/role and authorized administrator context

Catalog dependencies: no explicit parent-task IDs in the imported tracker. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed resource-and-role query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.JTF_RS_RESOURCE_PUB.CREATE_RESOURCE` | Documented Resource Manager public API for creation. Verify the actual installed signature and applicable employee category; the composite local route remains approval-gated. | Workbook-declared metadata; see sources below |
| `APPS.JTF_RS_ROLE_RELATE_PUB.CREATE_RESOURCE_ROLE_RELATE` | Selected local role-assignment route has additional internal/support qualifications; public documentation for CREATE_RESOURCE does not certify this companion routine. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve the active target employee uniquely and look for an existing resource before proposing import.
2. Treat resource creation and Contracts role assignment as distinct postconditions; a resource row does not establish role access.
3. Resolve target role/context and inspect both installed signatures. Preserve the restricted companion-route qualification instead of relying on the PUB suffix.
4. For any future approved composite action, define transaction boundaries and verify both outputs before declaring completion.

## Required completion evidence

- Exactly one intended employee resource exists with approved identity/category/dates.
- The requested active role relation exists without duplicate or unrelated assignments.

Stop condition: Employee ambiguity, incompatible existing resource or unsupported role-assignment route.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 10.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc40`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [TCA Technical Implementation Guide: Resource Manager public APIs, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48943/T358453T120189.htm) — Documents CREATE_RESOURCE and CREATE_RESOURCE_GROUP, not all selected role/usage/member calls.
- [Oracle Contracts repository setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm) — Repository types, roles and setup reference.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

