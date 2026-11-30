---
name: reporting
description: "Design EBS SCM operational, KPI and BI Publisher outputs with source-backed data, scope, layout and evidence contracts rather than OTBI subject-area assumptions."
metadata:
  skill-id: escr.shared.reporting
  execution-mode: assisted
---

# EBS reporting and output design

Lifecycle phase: `design`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Approved report/KPI requirements and source process
- Target EBS data/security scope and supported reporting route
- Template, output format and acceptance criteria

## Procedure

1. Distinguish operational status evidence, consulting deliverables, BI Publisher/concurrent reports and analytics requirements. Define grain, source fields, filters, access and freshness.
2. Choose supported EBS data/report definitions and verify joins/columns through source metadata. Fusion OTBI subject areas and security cannot be assumed to exist in EBS.
3. For BI Publisher, separate XML/data extraction from RTF/XSL-FO/layout behavior, document-type associations and output generation. Preserve approved templates and exact rich-text requirements.
4. Fetch existing output through an authorized route and verify bytes/header/content; generating a new request is a separate effect. Use trusted transport and diagnose certificate problems instead of distributing TLS-bypass examples.

## Outputs and checks

Produce `report_catalog`, `data_and_security_mapping`, `layout_design`, `acceptance_and_evidence_plan` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- A server path or HTML error page is not a downloaded PDF.
- An executive evidence index reports recorded scope; it does not rerun live checks or prove complete project readiness.

Example: A PC contract preview design maps header/DFF fields and terms body separately, with current clause-version and output evidence.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/reporting/reporting-strategy-advisor/SKILL.md`
- `shared/reporting/operational-report-catalog/SKILL.md`
- `shared/reporting/bi-publisher-guidance/SKILL.md`
- `shared/reporting/analytics-kpi-guidance/SKILL.md`
- `shared/reporting/otbi-report-guidance/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

