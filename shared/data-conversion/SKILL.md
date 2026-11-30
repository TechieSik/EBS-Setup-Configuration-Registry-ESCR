---
name: data-conversion
description: "Design EBS SCM data profiling, mapping, cleansing, object-specific loading and reconciliation while separating setup from business transactions."
metadata:
  skill-id: escr.shared.data-conversion
  execution-mode: assisted
---

# EBS data conversion design and reconciliation

Lifecycle phase: `design`. This procedure applies to the selected EBS SCM module and scope; it does not select unrelated tasks or start a live action by itself.

## Inputs

- Selected source entities, target object and lifecycle boundary
- Approved mapping and cleansing policy
- Reviewed target EBS interface/program contract and reconciliation criteria

## Procedure

1. Profile source completeness, duplicates, business keys, data types, encoding, dates and reference dependencies without altering the source.
2. Create field-level mappings with provenance, transformations, defaults, reject rules and ownership. Treat missing, NULL, empty, not applicable and preserve-existing as separate intentions.
3. Select an EBS-specific interface/API/concurrent-import or manual route for the exact object/release. HDL/HSDL/FBDI files cannot be ported by renaming headers, and generic SQL exports are not executable loaders.
4. Plan staging, validation, commit/chunk behavior, retry keys and recovery; after an authorized load reconcile source counts, accepted/rejected rows, target business keys and business totals/relationships. A normal request or empty incomplete error query is insufficient.

## Outputs and checks

Produce `profiling_findings`, `mapping_contract`, `cleansing_decisions`, `conversion_plan`, `reconciliation_contract` using the [methodology artifact and lifecycle contracts](../../knowledge/methodology/ebs-process-contracts.json). Persist private work products through the actual project/artifact service; do not edit SQLite or generated state projections. Keep proposed, accepted, dispatched, observed and verified claims separate.

- Setup promotion, master-data conversion and transaction import are distinct change units.
- Preserve exact rich-text/CLOB/Word payload integrity for PC clauses when that object is selected.

Example: An item master conversion and its organization assignments require separately evidenced target keys and dependencies; matching input row counts alone is not completion.

## Source and module routing

Use the matching [module scenario pack](../../knowledge/methodology/scenarios/) as an authored acceptance design, then resolve actual document/release/page, expected values and implemented route for this project. Scenario text is not a verified target configuration or an executable adapter.
Read [EBS source and platform substitutions](../../knowledge/methodology/ebs-source-and-platform-map.json) for installed skill routes and their verified review scope. Reference guidance, standard product behavior, current observations and recommendations remain distinct.

FSCR methods reviewed for adaptation:
- `shared/data-conversion/legacy-data-profiling/SKILL.md`
- `shared/data-conversion/mapping-template-generator/SKILL.md`
- `shared/data-conversion/cleansing-rule-advisor/SKILL.md`
- `shared/data-conversion/conversion-strategy-advisor/SKILL.md`
- `shared/data-conversion/reconciliation-guidance/SKILL.md`

Per-file hashes, actual reviewed ranges and full/partial coverage are recorded in [the source review](../../governance/source-review/2026-11-30/review-shared.json). Fusion-specific APIs, roles, IDs, file formats and UI navigation are not inherited by these EBS procedures.

