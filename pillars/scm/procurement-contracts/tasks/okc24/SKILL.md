---
name: okc24
description: "Plan and assess Oracle EBS Procurement Contracts task OKC24: define repository ame routing rules. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc24
  execution-mode: assisted
---

# OKC24: Define Repository AME routing rules

Use task `OKC24` and its imported record identities `OKC24`. One AME rule plus transaction-type use, selected conditions and action bindings; a header row is not the complete rule.

## Inputs

- Approved transaction type, rule type/name and effective dates
- Item class/approver category where applicable
- Exact conditions, action type/action and expected approval cases

Catalog dependencies: `OKC21`, `OKC22`, `OKC23`, `OKC43`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

Manual route override is retained; no reviewed rule/binding query adapter or writer is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.
The workbook declares an API, but the selected route is **manual UI**. Preserve that override; do not switch to automation from the API flag.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.AME_RULE_API.CREATE_AME_RULE` | API is declared in the workbook, but the selected current route remains MANUAL_UI. Header creation does not establish condition/action/use bindings or an enabled writer. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve approved group, condition and attribute-policy prerequisites under OKC22/23/43 before proposing rule bindings.
2. Preserve exact condition and action identities; check effective dates, item class and rule type against approved policy.
3. Use the approved AME UI/manual route for this task despite APIYes metadata. A separate future API route needs its own reviewed binding and support contract.
4. Use AME Test Workbench or equivalent authorized functional evidence for representative and boundary cases; do not submit business approvals as an implicit test.

## Required completion evidence

- Rule definition, transaction-type use, condition set and action bindings match the approved design.
- Expected approver order/outcomes are demonstrated for positive, negative and boundary cases.

Stop condition: Missing bindings, conflicting active rule use or treating API availability as approval to automate.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 28.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc24`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [AME Implementation Guide: rules, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405165.htm) — Functional rule dependencies and types.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

