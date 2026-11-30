---
name: extensibility
description: "Assess source-backed EBS SCM personalization, flexfield, reporting and custom-extension options without assuming Fusion VB Studio, Groovy or sandbox compatibility."
metadata:
  skill-id: escr.shared.extensibility
  execution-mode: assisted
---

# EBS extension and personalization design

Lifecycle phase: `design`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Approved functional gap and affected application component
- Actual EBS/technology release and supported extension guidance
- Security, deployment, regression and recovery requirements

## Procedure

1. Try standard configuration first, then distinguish DFF/KFF, supported Forms/OAF personalization, report/layout changes, integration and custom-code requirements using the actual component's source.
2. Fusion Page Composer, VB Studio Express/Redwood artifacts, SaaS sandboxes and Groovy business rules have no generic direct EBS execution equivalent. Preserve the business rule, not their file layout or endpoints.
3. Document field/object evidence, effective behavior, design choice, supported migration route, privileges and test cases. An observed label or UI field is not proof of an updateable backend attribute.
4. For custom deployment, require the applicable EBS release/online-patching and DBA development standards; do not modify seeded packages or bypass supported deployment for a quick fix. Keep build, deploy, activation and functional verification distinct.

## Outputs and checks

Produce `extension_feasibility`, `functional_design`, `technical_handoff`, `deployment_and_regression_plan` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- No source code or platform endpoints are copied from the Fusion Express implementation.
- A DFF segment's application column must be proven free, including reservations by disabled definitions.

Example: Preserve a rule requiring a service field, then assess the actual EBS form/OAF/DFF capability; do not translate it into a guessed Groovy trigger.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/extensibility/extensibility-strategy-advisor/SKILL.md`
- `shared/extensibility/groovy-extension-guidance/SKILL.md`
- `shared/extensibility/page-composer-guidance/SKILL.md`
- `shared/extensibility/low-code-extension-guidance/SKILL.md`
- `shared/extensibility/sandbox-and-migration-guidance/SKILL.md`
- `shared/extensibility/vblens-express-mode/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

