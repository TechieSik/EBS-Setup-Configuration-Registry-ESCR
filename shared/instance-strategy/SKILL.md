---
name: instance-strategy
description: "Design EBS development/test/UAT/production, refresh and release-readiness boundaries from actual application/database topology and module scope."
metadata:
  skill-id: escr.shared.instance-strategy
  execution-mode: assisted
---

# EBS environment and promotion strategy

Lifecycle phase: `design`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Named EBS environments and verified release/patch context
- Selected source/target migration objects and change windows
- DBA-owned refresh, notification and recovery constraints

## Procedure

1. Describe actual DB/service/application-tier/environment boundaries and supported access routes. Do not replace Fusion pod labels with assumed EBS topology or infer readiness from a reachable URL.
2. Select promotion routes by object and target release. Keep setup migration distinct from a database clone, code deployment, patching and transactional data movement.
3. For a refresh, identify evidence invalidation, integration endpoints, jobs/notifications, credentials and external references requiring DBA-owned post-refresh review; this skill does not clone or reconfigure an instance.
4. For release/patch readiness, map affected source procedures, package/interface signatures, custom extensions and regression cases using actual EBS release content guidance. Rebaseline after relevant changes.

## Outputs and checks

Produce `environment_strategy`, `promotion_matrix`, `refresh_impact_plan`, `release_readiness_plan` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- Source and target are freshly proven before any later action.
- A clone or patch does not carry forward old approvals or current-evidence claims.

Example: Use the local RCD source collection to scope release impact; never assume an API signature is unchanged because both instances report EBS 12.2.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/instance-strategy/environment-refresh-guidance/SKILL.md`
- `shared/instance-strategy/fusion-instance-strategy/SKILL.md`
- `shared/instance-strategy/migration-path-planner/SKILL.md`
- `shared/instance-strategy/pod-strategy-advisor/SKILL.md`
- `shared/instance-strategy/release-update-readiness/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

