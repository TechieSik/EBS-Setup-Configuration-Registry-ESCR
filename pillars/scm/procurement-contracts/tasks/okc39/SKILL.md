---
name: okc39
description: "Plan and assess Oracle EBS Procurement Contracts task OKC39: define repository contact roles. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc39
  execution-mode: assisted
---

# OKC39: Define Repository contact roles

Use task `OKC39` and its imported record identities `OKC39`. One Repository contact-role definition keyed by approved role name and effective interval.

## Inputs

- Approved role name and description
- Start/end dates
- Required Repository contact-role applicability

Catalog dependencies: `OKC21`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed Repository contact-role query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `Oracle EBS Repository contact-role setup UI` | Manual route; do not substitute CRM resource roles or a similarly named JTF routine. | Workbook-declared metadata; see sources below |

## Procedure

1. Confirm the business object is a Repository contact role, distinct from CRM resource roles and AME approver identities.
2. Compare existing role name, meaning and effective dates before proposing a new definition.
3. Record the approved manual change and verify the role in the relevant Repository contact context.
4. Preserve unrelated seeded roles and avoid using display-name similarity as an identifier.

## Required completion evidence

- The intended contact role is unique, active for the approved dates and available in its required context.
- Description and scope match policy without unintended seeded-role changes.

Stop condition: Role type ambiguity, conflicting existing name or incomplete effective-date policy.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 26.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc39`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Contracts repository setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm) — Repository types, roles and setup reference.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

