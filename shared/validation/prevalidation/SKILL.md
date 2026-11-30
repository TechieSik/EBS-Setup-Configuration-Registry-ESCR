---
name: validation-prevalidation
description: "Assess named EBS project readiness checks or preserve an explicit scoped skip before an implementation handoff, without creating test transactions."
metadata:
  skill-id: escr.shared.validation.prevalidation
  execution-mode: assisted
---

# EBS scoped prevalidation

Lifecycle phase: `preflight`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Prepared local project, current scope/task mapping and target context
- Explicit run or scoped-skip choice, reusing an already applicable instruction
- Named required/applicable readiness checks

## Procedure

1. Prepare local charter/scope/task mapping from plain language or source artifacts without requiring an existing workbook or creating any external run book. Resolve ambiguity before live calls.
2. Honor an existing explicit run/skip decision for this exact context. Otherwise ask once; silence is not skip. A skip records unverified checks and invokes no prevalidation probe.
3. For run, select the applicable named scope/source, target identity, actor/data scope, object route, metadata, business-prerequisite and evidence-destination checks from the process contract. Use only reviewed bounded reads and declare coverage/freshness.
4. Report PASS, REVIEW_NEEDED, NOT_APPLICABLE with evidence, SKIPPED or NOT_RUN. An accepted finding preserves its original status and cannot bypass execution identity, supported-route, payload or action authorization.

## Outputs and checks

Produce `readiness_assessment`, `readiness_decision`, `coverage_findings`, `recommended_actions` using the [methodology artifact and lifecycle contracts](../../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- No test request, setup change, data load or business transaction is used as a connectivity probe.
- Distinguish confirmed target issues from missing framework coverage, incomplete verification and denied access; do not invent a missing role from one error.

Example: An unavailable column in the reader is a metadata/verification issue until the target release and actual dictionary evidence establish the cause.

## Source and module routing

Use the matching [module scenario pack](../../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/validation/prevalidation/SKILL.md`
- `shared/validation/prevalidation/references/execution-contract.md`
- `shared/validation/prevalidation/references/report-contract.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

