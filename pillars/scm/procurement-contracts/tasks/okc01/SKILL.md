---
name: okc01
description: "Plan and assess Oracle EBS Procurement Contracts task OKC01: assign approved procurement contracts responsibilities. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc01
  execution-mode: assisted
---

# OKC01: Assign approved Procurement Contracts responsibilities

Use task `OKC01` and its imported record identities `OKC01`. One direct responsibility grant keyed by user, responsibility/application and security group, with grant dates.

## Inputs

- Active target username and responsibility
- Security-group key and start/end dates
- Explicit access approval and actor scope

Catalog dependencies: `OKC32`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

Implemented reader compares a selected active direct responsibility grant and dates; it is not a complete access audit. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_USER_PKG.ADDRESP` | Workbook-declared assignment routine; inspect the installed signature and approved administrator context. It is reference metadata, not an enabled writer. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve the active user, responsibility and security group in the named target; dependency OKC32 establishes the responsibility definition.
2. Compare only direct grants in the current reader. Inherited role-based access is a separate question and must not be reported absent from this query alone.
3. Evaluate grant start/end dates and distinguish an expired grant from no matching record.
4. For a later approved assignment, review the exact account/access diff and verify the persisted direct grant after the supported route completes.

## Required completion evidence

- One intended active direct grant has the approved security group and effective dates.
- Any requested inherited-access assessment has separate role evidence.

Stop condition: Unresolved user/application/security group, inactive target or access approval missing.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 14.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc01`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Contracts repository setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm) — Repository types, roles and setup reference.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/oracle-ebs-br100-setup-validator/SKILL.md` — Optional host validation procedure, not a universal automated adapter.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

