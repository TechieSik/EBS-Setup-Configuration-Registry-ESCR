# Registry contracts

These JSON Schema 2020-12 documents describe EBS registry data shapes. Current runtime semantic validation is implemented in Python; no claim is made that every runtime input is automatically validated against all schemas. Source metadata, hashes and declared reviewers do not prove evidence truth or authenticated approval.

| Contract | Implemented use |
| --- | --- |
| `project-metadata` | Explicit project objective, scope and module registration |
| `project-workflow` | Mutable local lifecycle projected from SQLite |
| `setup-task` | Project task definitions and declared dependency IDs |
| `dependency-plan` | Stable topological plan, unresolved nodes and external prerequisites |
| `prevalidation` | Local completeness assessment or explicit scoped skip |
| `lifecycle-artifact` | Immutable structured requirements/design/baseline/handover envelope |
| `approval` | Exact expiring one-use host handoff consent record |
| `execution` | Prepared host packet and attributable supplied receipt |
| `postvalidation` | Fresh evaluated database run or explicit manual review |
| `project-completion` | Declared project acceptance linked to current scope/catalog handover |
| `design-decision` | Optional content convention for a blueprint/fit-gap artifact; no separate decision engine is implied |
| `workbook-catalog` | Original Procurement Contracts workbook importer output |
| `validation-packet`, `validation-results` | Host SQLcl SELECT handoff and evaluated result envelope |

Schemas allow additive producer fields where the runtime has evolving enriched records. Semantic controls still bind the exact scope/catalog/target, compare expected and observed values, reject stale evidence and preserve unknown outcomes. A dependency plan is not a scheduler. A local readiness pass is not a live environment certificate.

New contracts are authored for EBS from the FSCR design review; Fusion FSM/HDL/FBDI/ESS/VBCS enums and remote Run Book identities were not copied into them. See `governance/source-review/2026-11-30/review-methodology.json` for source decisions and exclusions.
