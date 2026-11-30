---
name: implementation-planning
description: "Build requirement-linked EBS SCM implementation waves and object change units with explicit manual work, dependencies and route limitations."
metadata:
  skill-id: escr.shared.implementation-planning
  execution-mode: assisted
---

# EBS implementation planning

Lifecycle phase: `plan`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Scope baseline, requirements and design decisions
- Catalog-resolved task occurrences and source references
- Route assessments, organization scopes and delivery constraints

## Procedure

1. Construct stable occurrences for each module/task/record/scope rather than one row per worksheet field. Preserve repeated occurrences of the same task for different OUs or records.
2. Resolve dependency order using the dedicated dependency procedure, then group work into waves by real prerequisites, environment readiness, business ownership and permitted change windows.
3. Keep manual tasks and unavailable routes in the plan with explicit owner/action. API-declared, supported, implemented, authorized and verified are separate properties.
4. For each proposed change unit, define before/expected state, portable key mapping, exact target, effect class, supported route, validation and recovery. Separate profiles, security assignments, data conversions, concurrent schedules and business transactions.

## Outputs and checks

Produce `ordered_task_plan`, `implementation_waves`, `change_units`, `readiness_checklist` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- Every selected requirement maps to tasks/assertions or an explicit gap.
- Do not infer execution readiness from sequence order or a catalog support flag.

Example: For PC, define responsibilities before grants, and clauses/sections before template bindings; evaluate condition-dependent prerequisites rather than imposing an unreviewed universal sequence.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/implementation-planning/guided-setup-roadmap/SKILL.md`
- `shared/implementation-planning/implementation-wave-planner/SKILL.md`
- `shared/implementation-planning/offering-task-map-builder/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.
