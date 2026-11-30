---
name: validation
description: "Route EBS SCM preflight, setup assertions, implementation review, single transactional checks and report-only requests to distinct evidence workflows."
metadata:
  skill-id: escr.shared.validation
  execution-mode: assisted
---

# EBS validation routing and evidence

Lifecycle phase: `validate`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Exact project/target/scope and requested validation mode
- Approved expectations, selected assertions and available evidence
- Current module capability/adapter contracts

## Procedure

1. Use prevalidation for environment/readiness checks, configuration-completeness-validator for requirements/setup review, transactional-validation-coordinator for one explicitly requested business check, and implementation-summary-and-evidence for saved reports.
2. For live setup reads, resolve the implemented module reader and its exact field coverage, prove target identity/metadata, prepare a packet and use the authorized host SQLcl route. The shared skill is not a generic SQL executor.
3. Keep supplied result import distinct from independently collected live evidence. Enforce query/packet/source identity and required result coverage through the existing runtime.
4. Preserve errors, partial scopes, manual attribution and stale or conflicting observations; unsupported assertions cannot pass merely because a nearby query succeeds.

## Outputs and checks

Produce `selected_validation_route`, `assertion_results`, `coverage_gaps`, `next_actions` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- No unselected transaction, import, approval, profile/debug change or cleanup is initiated.
- A local task state, request ID or absent error list is not a passing business assertion.

Example: Reading an OU and finding a Terms context row does not verify all administrators, approvers, adoption and layout values.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/validation/setup-data-validator/SKILL.md`
- `shared/validation/cross-pillar-dependency-validator/SKILL.md`
- `shared/validation/reference-data-validator/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.
