---
name: integrations
description: "Design EBS SCM API, interface, event and file integration contracts with actual deployment/grant evidence and explicit side effects."
metadata:
  skill-id: escr.shared.integrations
  execution-mode: assisted
---

# EBS integration strategy and interface contract

Lifecycle phase: `design`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Business flow, direction, event/batch needs and external parties
- Actual target release, Integration Repository/interface evidence
- Security, idempotency, error, monitoring and reconciliation requirements

## Procedure

1. Classify inbound/outbound request, business event, concurrent import, open interface, file or supported API needs; select only an object-specific documented interface.
2. If ISG REST/SOAP is proposed, verify supported interface type, deployment/enablement, grants and target authentication. An Integration Repository listing or PL/SQL package does not establish a deployed endpoint.
3. Define business-key mappings, message schema/version, bounded payload, duplicate/idempotency strategy, transactions, timeout, unknown-outcome reconciliation and safe diagnostics.
4. Select OIC or other middleware only when it fits the project topology and required adapter; it is not a mandatory dependency. Outbound supplier messages and workflow notifications remain explicitly authorized effects.

## Outputs and checks

Produce `integration_landscape`, `interface_contract`, `security_and_error_design`, `reconciliation_plan` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- No guessed REST paths or claim that all EBS interfaces are public/service-enabled.
- A read-semantic POST requires an explicitly verified contract; arbitrary POST requests are not treated as reads.

Example: A supplier invitation has mail/account effects even when invoked through PL/SQL; transport choice does not make it a read-only activity.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/integrations/integration-strategy-advisor/SKILL.md`
- `shared/integrations/api-led-integration-guidance/SKILL.md`
- `shared/integrations/event-driven-integration-guidance/SKILL.md`
- `shared/integrations/legacy-system-integration-patterns/SKILL.md`
- `shared/integrations/oic-design-advisor/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

