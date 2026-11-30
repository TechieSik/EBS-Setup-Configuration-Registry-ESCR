---
name: validation-transactional-validation-coordinator
description: "Coordinate one explicitly selected EBS SCM transaction check with bounded effects, exact authorization, read-back assertions and separate cleanup."
metadata:
  skill-id: escr.shared.validation.transactional-validation-coordinator
  execution-mode: assisted
---

# EBS single-scenario validation

Lifecycle phase: `validate`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- One selected reviewed module scenario/check and lifecycle boundary
- Existing reference data and approved synthetic test inputs
- Implemented route, payload/effect limits, authorization and recovery contract

## Procedure

1. Select exactly one relevant scenario from the module pack and resolve its actual procedure/source/release. A scenario description is not an executable adapter; absent reviewed routes remain blocked.
2. Prove prerequisites and current target, inspect existing attempts by stable test key, and reconcile unknown outcomes before any new action. Do not create independent prerequisite records implicitly.
3. Preview the exact bounded primary transaction and intrinsic children, downstream effects and cleanup. Dispatch only through the owning reviewed route after exact operation/target/payload authorization.
4. Capture read-back assertions, actual record/request identity, side effects and counts; unknown counts stay unknown. Cleanup/cancellation/deletion has a separately approved exact-record route, and its outcome stays separate from the business test.

## Outputs and checks

Produce `selected_check`, `transaction_assertions`, `attempt_evidence`, `cleanup_or_retention_record` using the [methodology artifact and lifecycle contracts](../../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- No batch loops, repeat-until-pass, implicit supplier emails or automatic downstream fulfillment.
- Source input validity and job success do not substitute for business assertions.

Example: An OM booking check stops at its agreed boundary; it does not authorize hold removal, pick release or ship confirm.

## Source and module routing

Use the matching [module scenario pack](../../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/validation/transactional-validation-coordinator/SKILL.md`
- `shared/validation/references/pillar-check-contract.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

