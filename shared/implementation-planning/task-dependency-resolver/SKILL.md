---
name: implementation-planning-task-dependency-resolver
description: "Resolve sourced EBS task-occurrence dependencies while preserving repeated tasks, conditional applicability, cycles and external prerequisites."
metadata:
  skill-id: escr.shared.implementation-planning.task-dependency-resolver
  execution-mode: assisted
---

# EBS task-occurrence dependency resolution

Lifecycle phase: `plan`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Selected task occurrences with canonical module and catalog IDs
- Sourced depends_on edges and explicit applicability results
- Existing approved source order and external business prerequisites

## Procedure

1. Use occurrence_id for identity and preserve task_id separately. Resolve workbook field/record prefixes through the imported crosswalk before diagnosing a missing parent task.
2. Add only supported dependencies with provenance; do not infer an entire graph from foreign keys or task labels. A missing optional graph overlay alone does not block planning.
3. Use the local plan_dependencies.py helper for stable ordering and diagnostics. False conditions are explicitly skipped; unknown conditions and unresolved prerequisites stay visible and block affected dependency readiness.
4. Keep cyclic or cycle-dependent tasks unsequenced rather than inventing a positive order. Persist original sequence and dependency evidence alongside the proposed order through the project service.

## Outputs and checks

Produce `dependency_analysis`, `ordered_task_occurrences`, `unresolved_prerequisites`, `cycle_diagnostics` using the [methodology artifact and lifecycle contracts](../../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- No selected occurrence disappears through task-code de-duplication.
- dependency_order_ready is limited to supplied graph analysis and does not establish target, route, data or approval readiness.

Example: PC profile record OKC13 is owned by parent OKC05; a global-library prerequisite references that record and is conditional, rather than a missing tracker task.

Local helper: [scripts/plan_dependencies.py](scripts/plan_dependencies.py). Inspect `--help` and its input contract before use. This helper performs no EBS call and does not register or approve a live action.

## Source and module routing

Use the matching [module scenario pack](../../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/implementation-planning/task-dependency-resolver/SKILL.md`
- `shared/implementation-planning/task-dependency-resolver/references/dependency-graph-enrichment.md`
- `shared/implementation-planning/offering-task-map-builder/scripts/task_to_skill_mapping.py`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

