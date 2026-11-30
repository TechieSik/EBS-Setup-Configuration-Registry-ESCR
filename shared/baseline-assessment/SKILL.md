---
name: baseline-assessment
description: "Plan scoped EBS baseline extraction and compare supplied normalized snapshots using explicit logical keys and completeness evidence."
metadata:
  skill-id: escr.shared.baseline-assessment
  execution-mode: assisted
---

# EBS baseline, comparison and drift

Lifecycle phase: `baseline`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Selected object/task occurrences, scope and approved expected keys
- Current source/target identity and read-route evidence
- Snapshot manifests with object_type, logical_scope, key_fields, rows, complete and source_refs

## Procedure

1. Choose the selected task's reviewed read or export route. Prove the actual DB/instance/service/schema/release and organizational scope; a saved connection label is insufficient.
2. Preserve extraction time, source/query or loader version, filters, row coverage and scope. A SQL snapshot, FNDLOAD artifact and iSetup extract have different schemas and coverage.
3. Normalize source/target business keys only through an explicit reviewed mapping. Do not copy generated IDs or globally strip ID/version fields; preserve null, missing field and empty-string distinctions.
4. Run the local compare_snapshots.py helper on compatible supplied snapshots. Duplicate keys remain ambiguous; incomplete target extraction cannot prove missing setup. EXTRA_IN_TARGET never authorizes deletion.

## Outputs and checks

Produce `baseline_manifest`, `comparison_findings`, `drift_findings`, `coverage_gaps` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- Compare only matching object/logical-scope/key contracts.
- A matching snapshot is not current live verification, full module completeness or authorization to import.

Example: Compare raw profile assignments by native option and scope; do not equate absent SITE override with explicit NULL or an inherited effective value.

Local helper: [scripts/compare_snapshots.py](scripts/compare_snapshots.py). Inspect `--help` and its input contract before use. This helper performs no EBS call and does not register or approve a live action.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/baseline-assessment/setup-baseline-extractor/SKILL.md`
- `shared/baseline-assessment/environment-comparison/SKILL.md`
- `shared/baseline-assessment/configuration-drift-analyzer/SKILL.md`
- `shared/baseline-assessment/setup-compare/export-and-compare/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

