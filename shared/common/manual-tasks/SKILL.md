---
name: common-manual-tasks
description: "Guide a selected EBS setup task through its verified application procedure and capture attributed evidence when no reviewed automated route applies."
metadata:
  skill-id: escr.shared.common.manual-tasks
  execution-mode: assisted
---

# EBS manual setup procedure

Lifecycle phase: `approved_handoff`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Exact task, target/release and approved expected change
- Source-backed manual procedure and required responsibility/context
- Manual owner and acceptance evidence requirements

## Procedure

1. Use supplied approved task documentation and applicable EBS source guides first; verify current release/navigation where needed. Do not copy Fusion Setup and Maintenance task codes or navigation.
2. Explain exact inputs, existing-state checks and expected outcome. If the source gives an area but no menu path, preserve that limitation instead of inventing controls.
3. Preserve a task's explicit manual override even if an API name exists in the workbook. This skill gives guidance; it does not open the application, dispatch SQL or silently substitute browser automation.
4. Record performer, target, changed business identifiers, observation time and validation evidence through the project workflow. Keep awaiting action, attested completion and evidence-verified completion separate.

## Outputs and checks

Produce `manual_guidance`, `manual_checklist`, `attributed_manual_evidence`, `remaining_actions` using the [methodology artifact and lifecycle contracts](../../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- Task existence or an API support label cannot override the selected manual procedure.
- Currencies, messages, language/territory and help setup need actual EBS task identity; Fusion codes are not reused.

Example: PC OU Contract Terms setup remains a manual field-verification task even when a prerequisite query can discover its organization context.

## Source and module routing

Use the matching [module scenario pack](../../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/common/manual-tasks/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

