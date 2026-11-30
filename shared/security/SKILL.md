---
name: security
description: "Review EBS SCM responsibilities, functions, UMX/RBAC, effective data scope and identity boundaries without importing Fusion job/duty-role assumptions."
metadata:
  skill-id: escr.shared.security
  execution-mode: assisted
---

# EBS security design and assessment

Lifecycle phase: `design`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Selected user/business-role and module/task scope
- Approved least-privilege/SoD requirements
- Source-backed responsibility/menu/function/UMX and organizational security evidence

## Procedure

1. Separate account status, responsibility definition, direct grant, inherited UMX/RBAC role, function/menu access and effective data scope. Presence at one layer does not prove the others.
2. Resolve OU/ledger/inventory organization, supplier/site or other module-specific restrictions using the actual source and reviewed read route; do not treat Fusion job/duty/data roles as one-to-one EBS roles.
3. Assess conflicting access and approval ownership against explicit business policies and the GRC source set; a heuristic alone cannot certify SoD compliance.
4. For a requested change, use the reviewed specialized migration/utility/administration procedure with exact user/role/scope authorization. Directory/OAM/OID/SSO and EBS account linkage are separate managed components; never retrieve passwords or directly patch Workflow role tables.

## Outputs and checks

Produce `security_design`, `effective_access_findings`, `role_grant_plan`, `manual_verification_gaps` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- A package suffix, valid object or historical successful assignment is not current support/privilege proof.
- No account provisioning, role grant, debug enablement or SSO repair occurs from an assessment request.

Example: An AME responsibility can have a seeded menu while UMX authorization is missing; test both rather than modifying menus to mask a role gap.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/best-practices/security-role-guidance/SKILL.md`
- `shared/common/security/risk-and-security-checkup/SKILL.md`
- `shared/security-console/SKILL.md`
- `shared/security-console/user-security-common/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

