---
name: okc17
description: "Plan and assess Oracle EBS Procurement Contracts task OKC17: create buy contract terms templates. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc17
  execution-mode: assisted
---

# OKC17: Create Buy contract terms templates

Use task `OKC17` and its imported record identities `OKC17`. One versioned terms template header plus ordered sections, exact clause versions and document-type usages; multiline lists require explicit bindings.

## Inputs

- Target OU, name, intent/language/dates and global flag
- Approved layout and numbering scheme
- Ordered sections, exact approved clause versions and document-type/default usage

Catalog dependencies: no explicit parent-task IDs in the imported tracker. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

Implemented reader compares selected header/approval and structural counts; exact bindings, order, layout, numbering and usage mapping remain gaps. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.OKC_IMP_TERMS_TEMPLATES_PUB.CREATE_TEMPLATE` | Workbook-declared template header route; inspect installed signature/support and distinguish new creation from revision. | Workbook-declared metadata; see sources below |
| `APPS.OKC_IMP_TERMS_TEMPLATES_PUB.CREATE_SECTION` | Workbook-declared template section route; section instance/order differs from reusable section lookup. | Workbook-declared metadata; see sources below |
| `APPS.OKC_IMP_TERMS_TEMPLATES_PUB.CREATE_ARTICLE` | Workbook-declared clause assignment route; bind target version identity explicitly. | Workbook-declared metadata; see sources below |
| `APPS.OKC_IMP_TERMS_TEMPLATES_PUB.CREATE_TMPL_USAGE` | Workbook-declared document-usage route; usage/default attributes are independent of template header creation. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve layout, numbering scheme, active reusable sections and exact approved target clause versions before proposing a template.
2. Translate multiline section/clause inputs into explicit ordered assignments, preserving duplicate checks and one-to-many relationships.
3. For existing Approved templates, use a separately reviewed revision path through the installed clause/template skill; QA, submission and notification responses are distinct authorized stages.
4. Current reads inspect approval/header fields and structural counts. Verify identity/order/version bindings, usage mapping and rendered content separately; equal counts cannot certify them.

## Required completion evidence

- Intended template/revision has exact ordered sections and clause-version bindings plus approved layout/numbering/usage.
- Required QA, publication/approval and fresh preview evidence are complete for the requested stage.

Stop condition: Ambiguous clause version, unbound multiline list, QA failure or existing approval state requiring an unreviewed revision path.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 23.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc17`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- Host route `$CODEX_HOME/skills/oracle-ebs-clause-migrator/SKILL.md` — Optional host skill; historical examples and customer IDs must not become generic payloads.
- Host route `$CODEX_HOME/skills/oracle-ebs-okc-contract-preview/SKILL.md` — Fetching existing output differs from generating a PDF or submitting a request.
- Host route `$CODEX_HOME/skills/oracle-ebs-br100-setup-validator/SKILL.md` — Optional host validation procedure, not a universal automated adapter.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

