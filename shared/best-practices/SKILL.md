---
name: best-practices
description: "Review EBS SCM process alignment, approval ownership, localization applicability and implementation risk against source-backed business decisions."
metadata:
  skill-id: escr.shared.best-practices
  execution-mode: assisted
---

# EBS process, approval, localization and risk review

Lifecycle phase: `design`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Requirements/process design and selected module/country scope
- Approval/security owners and relevant Oracle/source guidance
- Known unsupported routes, operational constraints and residual risks

## Procedure

1. Map business requirements to actual EBS process stages and module boundaries before recommending automation. Standard functionality, customer policy and consultant recommendation remain separate.
2. For approvals, distinguish EBS Workflow/AME configuration from a live notification response; policy design never authorizes approving a contract, supplier or purchase document.
3. Resolve country/localization, effective dates and release applicability from approved requirements and relevant source guides; a locale name or catalog entry is not provisioning/licensing evidence.
4. Record risk, business impact, evidence/confidence, owner, proposed mitigation and acceptance decision. Missing framework coverage and confirmed implementation defects have different owners and remedies.

## Outputs and checks

Produce `process_alignment_review`, `approval_design_review`, `localization_decisions`, `risk_register` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- Do not weaken a required check or rename a failure merely to improve a dashboard.
- Risk acceptance preserves unverified scope and cannot create execution permission or an unavailable route.

Example: Treat a legal approval decision, AME routing setup and an actual open Workflow notification response as three separate responsibilities.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/best-practices/approval-workflow-guidance/SKILL.md`
- `shared/best-practices/implementation-risk-advisor/SKILL.md`
- `shared/best-practices/localization-guidance/SKILL.md`
- `shared/best-practices/oracle-process-alignment/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

