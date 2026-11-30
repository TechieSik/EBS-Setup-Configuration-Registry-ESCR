---
name: project-intake-scope-definition
description: "Resolve and baseline EBS SCM module, organization, process and delivery scope without silently selecting every library task."
metadata:
  skill-id: escr.shared.project-intake.scope-definition
  execution-mode: assisted
---

# EBS project scope baseline

Lifecycle phase: `requirements`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Intake requirements and source register
- Requested modules, environments and delivery waves
- Explicit scope exclusions and known project decisions

## Procedure

1. Resolve canonical module IDs pc, po, icx, slm, isp, pon, inv, om and svcproc using the methodology module map. PC is the primary reference module, not an automatic limit on an explicitly broader request.
2. Distinguish library coverage from selected project scope. Select only required tasks and prerequisite occurrences; retain requirements needing manual, integration, conversion or design work even when no catalog task matches.
3. Record inclusions, exclusions, assumptions, owner decisions and required organization/security scopes; preserve ambiguous mappings for review rather than choosing by display-name similarity.
4. Baseline scope through the project service. A changed source, module, target or organizational scope invalidates dependent plan/evidence/approval bindings; retain the superseded baseline.

## Outputs and checks

Produce `scope_baseline`, `selected_module_scope`, `requirement_task_candidates`, `scope_exclusions` using the [methodology artifact and lifecycle contracts](../../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- No project is selected merely because it is newest or has a similar customer name.
- Source count, selected requirement count and mapped task count are different measures.

Example: An Inventory period-close readiness request selects the organization/period and diagnostic scope; it does not authorize period closure or full Inventory implementation.

## Source and module routing

Use the matching [module scenario pack](../../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/project-intake/implementation-scope-intake/SKILL.md`
- `shared/project-intake/scope-definition/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

