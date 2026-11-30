---
name: setup-data-task-matching
description: "Resolve supplied EBS setup evidence into source-linked task, business-record and field mappings without turning examples or blank inputs into execution values."
metadata:
  skill-id: escr.shared.setup-data-task-matching
  execution-mode: assisted
---

# EBS source-to-task matching

Lifecycle phase: `requirements`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Workbook/document/text evidence and user mapping instructions
- Canonical module/task catalog and selected scope
- Field and record contracts for the selected object

## Procedure

1. Use explicit approved mappings first, then exact stable identifiers and source-backed semantics. Source titles, sheet names and values are evidence, not a universal matching rule.
2. Preserve parent task → business record → field identity. For the PC workbook, use the importer crosswalk rather than treating every detail ID or cell as a separate task.
3. Retain task, source section, mapping method, confidence/ambiguity, field-level provenance and data paths. Keep unmatched requirements and ambiguous candidates visible; do not invent catalog IDs.
4. Separate actual target execution values from illustrative examples. Preserve PROVIDED, PRESERVE_ABSENCE, NOT_APPLICABLE, OUT_OF_SCOPE and NEEDS_INPUT; a blank never becomes a CLEAR or NULL write.

## Outputs and checks

Produce `requirement_task_map`, `record_field_crosswalk`, `unmatched_evidence`, `private_task_inputs` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- One source section can map to multiple tasks and one task to multiple source records, with explicit relationships.
- Private source values remain in the project, not reusable task/skill files.

Example: Three profile rows containing name, level and approved value form one scoped assignment, not three API calls.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/setup-data-task-matching/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

