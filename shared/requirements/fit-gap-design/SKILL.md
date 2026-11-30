---
name: requirements-fit-gap-design
description: "Map EBS SCM requirements to standard setup, manual process, reporting, conversion, integration or extension designs and acceptance assertions."
metadata:
  skill-id: escr.shared.requirements.fit-gap-design
  execution-mode: assisted
---

# EBS requirement fit-gap and design

Lifecycle phase: `fit_gap`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Approved requirement/scope baseline
- Scoped observed baseline and known coverage gaps
- Verified EBS module/release guidance

## Procedure

1. Compare each expected business outcome with evidenced standard EBS behavior. Classify fit or gap as standard setup, configuration change, manual process, reporting, conversion, integration, extension or unresolved.
2. Keep evidence of a product capability separate from proof it is configured in this target. Missing access or a missing adapter is a verification gap, not automatically a functional gap.
3. Create a design decision for every material choice, with alternatives, process/security impact, source authority, owner, requirement links and measurable acceptance assertions.
4. Prepare FDD from approved functional intent, TDD only from the approved FDD, BR100 from actual scoped configuration evidence, and TE050 from explicit test scope. Use the installed document factory when available; templates or module keywords alone do not prove extraction completeness.

## Outputs and checks

Produce `fit_gap_register`, `design_decisions`, `configuration_blueprint`, `acceptance_assertions`, `deliverable_handoff` using the [methodology artifact and lifecycle contracts](../../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- Expected values come from approved requirements/design, not copied observations.
- Each gap has an owner, next action and exact missing evidence or implementation route.

Example: For a PC printed field absent from standard header evidence, evaluate an approved DFF/report design rather than mapping it to an unrelated standard column.

## Source and module routing

Use the matching [module scenario pack](../../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/baseline-assessment/fit-gap-analyzer/SKILL.md`
- `shared/best-practices/oracle-process-alignment/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

