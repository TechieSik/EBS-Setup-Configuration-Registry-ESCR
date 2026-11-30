---
name: validation-implementation-summary-and-evidence
description: "Publish a source-linked EBS stage review or historical evidence index without rerunning checks or turning report counts into current readiness."
metadata:
  skill-id: escr.shared.validation.implementation-summary-and-evidence
  execution-mode: assisted
---

# EBS implementation evidence summary

Lifecycle phase: `handover`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Explicitly selected sanitized project/run/report sources
- Requirement/scope/target/source baseline identities and hashes
- Open findings, decisions, manual attribution and cleanup records

## Procedure

1. Resolve whether the request is a new stage report or an index over existing reports. Report-only work performs no live refresh or tests.
2. Verify source existence/hash, project/environment/scope/baseline compatibility and observation times. Retain mixed or stale sources as disclosed limitations rather than merging them into a false current snapshot.
3. Show task observations, actual completion times, expected/observed assertions, required/optional coverage, missing stages, findings/owners and cleanup separately. Keep accepted gaps visible.
4. Create immutable stage/index artifacts and register them through the public project service. Successful rendering/indexing does not mark a project complete or establish release readiness.

## Outputs and checks

Produce `stage_report`, `delivery_index`, `open_action_register`, `support_handoff` using the [methodology artifact and lifecycle contracts](../../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- Counts describe selected recorded evidence; do not invent a readiness percentage.
- Keep sensitive input values private and use safe summaries in distributable output.

Example: A new report can index both an earlier blocked PC review and a later passing preview check without erasing either scope or conclusion.

## Source and module routing

Use the matching [module scenario pack](../../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/validation/implementation-summary-and-evidence/SKILL.md`
- `shared/validation/references/validation-workflow.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

