---
name: okc14
description: "Plan and assess Oracle EBS Procurement Contracts task OKC14: configure operating-unit contract terms. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc14
  execution-mode: assisted
---

# OKC14: Configure operating-unit Contract Terms

Use task `OKC14` and its imported record identities `OKC14`. One Contract Terms setup record per operating unit; rows for Buy/Sell recipients, adoption, numbering and layouts belong to that OU.

## Inputs

- Unique target operating unit and scope
- Approved adoption/local/global decisions and recipient identities
- Applicable clause numbering category and Buy/Sell layout choices

Catalog dependencies: `OKC01`, `OKC05`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

Implemented reader only discovers OU identity/context presence; complete Contract Terms field verification remains manual. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `Oracle EBS organization Contract Terms setup UI` | Manual route in this registry. No reviewed writer or complete field-level read adapter is implemented. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve one operating unit per record. Do not reuse a source OU ID or turn blank target inputs into seeded defaults.
2. Crosswalk OKC06/07/10/13 prerequisite references to profile records under OKC05; evaluate numbering/global-library applicability separately.
3. Review Buy and Sell library administrator/approver recipients and required layout/adoption choices using the release-specific organization setup guidance.
4. The implemented query checks unique OU resolution and discovers context-row presence only. Obtain field-specific evidence for the remaining manual setup.

## Required completion evidence

- Every applicable OU field has approved expected and observed values with scope identified.
- Workflow recipients and layout/numbering choices are verified individually; a context row is not full setup completion.

Stop condition: Unfilled OU inputs, ambiguous recipients or context existence offered as proof of all field values.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 15.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc14`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.
- Host route `$CODEX_HOME/skills/oracle-ebs-br100-setup-validator/SKILL.md` — Optional host validation procedure, not a universal automated adapter.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

