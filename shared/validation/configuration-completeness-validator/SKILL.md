---
name: validation-configuration-completeness-validator
description: "Review EBS requirements against task coverage, setup assertions, request/row evidence and attributed manual results while preserving missing verification."
metadata:
  skill-id: escr.shared.validation.configuration-completeness-validator
  execution-mode: assisted
---

# EBS implementation review

Lifecycle phase: `validate`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Approved requirement/design baseline and full selected task occurrence list
- Current scoped setup/read results and execution/request/row evidence
- Manual evidence, source versions and known limitations

## Procedure

1. Map requirements to planned tasks and assertions in both directions; keep missing tasks, unmatched requirements and unsupported checks visible.
2. Compare approved expected values and relationships with current supported observations. Do not derive expected values from the target just to obtain a match.
3. Assess task status, submitted/terminal requests, row reconciliation, actual setup correctness and effective access separately. Preserve genuine completion time rather than replacing it with capture/report time.
4. Record every mismatch or coverage gap with requirement/task, expected/observed evidence, scope/time, impact, owner and corrective action. Pass the sanitized review to the summary workflow without changing configuration or clearing findings.

## Outputs and checks

Produce `implementation_review`, `requirement_assertion_coverage`, `findings`, `corrective_actions` using the [methodology artifact and lifecycle contracts](../../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- A manually completed task needs attributed evidence; attestation alone retains its weaker classification.
- A later successful unrelated transaction does not close an earlier setup finding.

Example: A responsibility definition, a user grant and effective module/OU access are different assertions.

## Source and module routing

Use the matching [module scenario pack](../../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/validation/configuration-completeness-validator/SKILL.md`
- `shared/validation/references/validation-workflow.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

