---
name: okc32
description: "Plan and assess Oracle EBS Procurement Contracts task OKC32: define contracts responsibilities and exclusions. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc32
  execution-mode: assisted
---

# OKC32: Define Contracts responsibilities and exclusions

Use task `OKC32` and its imported record identities `OKC32`, `OKC33`. OKC32 describes a responsibility definition; OKC33 supplies menu exclusions. Exclusions are child records, not another responsibility.

## Inputs

- Responsibility application/key/name and active dates
- Menu, data group and request-group logical keys
- Explicit exclusion type/name pairs

Catalog dependencies: `OKC46`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed responsibility-definition/exclusion adapter is implemented; OKC01 reads grants only. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_RESPONSIBILITY_PKG.INSERT_ROW` | Workbook-declared table-handler route; an installed package is not evidence of a documented public customer API. | Workbook-declared metadata; see sources below |
| `APPS.FND_RESP_FUNCTIONS_PKG.INSERT_ROW` | Workbook-declared exclusion table-handler route; independently review support and alternative seeded UI/loader routes. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve menu, data group and OKC46 request group before planning a responsibility definition.
2. Compare an existing responsibility by application/key, not just translated display name.
3. Bind each OKC33 exclusion to the intended responsibility and distinguish menu exclusions from function exclusions.
4. Keep the two table-handler names qualified. Evaluate only an Oracle-supported target route with exact object coverage; do not execute the row handlers from this scaffold.

## Required completion evidence

- Responsibility definition matches approved menu/data/request groups and dates.
- Exact authorized exclusions exist without broadening access or removing unrelated exclusions.

Stop condition: Ambiguous responsibility key, unresolved seeded objects or unapproved table-handler route.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 13.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc32`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Contracts repository setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm) — Repository types, roles and setup reference.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

