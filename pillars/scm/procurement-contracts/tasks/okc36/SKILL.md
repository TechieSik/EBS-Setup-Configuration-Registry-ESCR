---
name: okc36
description: "Plan and assess Oracle EBS Procurement Contracts task OKC36: define section and clause numbering schemes. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc36
  execution-mode: assisted
---

# OKC36: Define section and clause numbering schemes

Use task `OKC36` and its imported record identities `OKC36`. One printed terms numbering scheme with ordered level definitions; it is distinct from document sequence setup.

## Inputs

- Scheme name, description and clause-numbering choice
- Per-level sequence style and ending character
- Parent/child concatenation rules and representative structure

Catalog dependencies: `OKC14`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed numbering-scheme query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `Oracle EBS Terms Library numbering-scheme UI` | Manual setup route; no API or writer is declared by this registry task. | Workbook-declared metadata; see sources below |

## Procedure

1. Model the scheme header separately from its ordered level definitions, preserving level order rather than field-row order alone.
2. Distinguish printed section/clause numbering from the document/category sequences owned by OKC02-04.
3. Review sequence style, separator/end character and child concatenation on a representative multilevel structure.
4. Capture the approved rendered outcome and scheme configuration; a name match does not prove formatting.

## Required completion evidence

- Scheme header and every requested level match the approved numbering model.
- A scoped preview displays the expected parent/child numbering without ambiguity.

Stop condition: Incomplete level definitions, conflicting scheme name or document-sequence settings mistaken for a printed numbering scheme.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 22.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc36`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

