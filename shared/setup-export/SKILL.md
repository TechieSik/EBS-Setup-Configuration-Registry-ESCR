---
name: setup-export
description: "Select and govern EBS setup extraction through reviewed SQL, Oracle-provided FNDLOAD definitions, supported iSetup objects or documented manual export."
metadata:
  skill-id: escr.shared.setup-export
  execution-mode: assisted
---

# EBS object-specific setup export

Lifecycle phase: `baseline`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Selected object/business keys and required record/field scope
- Actual source release, route and privileges
- Private artifact destination and completeness requirements

## Procedure

1. Choose the exact object export mechanism: reviewed SELECT evidence, Oracle-provided FNDLOAD control file/entity, supported iSetup selection set or a documented application export.
2. For FNDLOAD, verify the real app-tier environment and readable Oracle-provided .lct plus entity/filters. Do not invent a universal control file, modify Oracle loader controls or confuse responsibility definitions with user grants.
3. For iSetup, verify object support, update capability, filters and load sequence for the actual release; a broad extract may contain more than an apparent exact-name filter implies.
4. Capture manifest, source identity, object keys, filters, completeness, file checksums and private provenance. Never describe an arbitrary CSV/JSON snapshot as an EBS importable setup package.

## Outputs and checks

Produce `export_plan`, `private_export_manifest`, `extraction_evidence`, `coverage_limitations` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- No credentials appear in commands, artifacts or logs.
- A local file path on the application server is not a verified downloaded artifact.

Example: FNDLOAD may cover a specific responsibility definition via its supplied entity; user assignment still has a separate reviewed route.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/setup-export/fsm-csv-export/SKILL.md`
- `shared/setup-export/task-level-export/SKILL.md`
- `shared/setup-export/functional-area-export/SKILL.md`
- `shared/setup-export/offering-export/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

