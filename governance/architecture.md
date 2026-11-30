# Architecture

## Ownership

The registry adapts FSCR's separation of router, core services, shared methods, domain skills, knowledge, schemas and project evidence. It replaces Fusion-specific OAuth, Run Book and Data Loader assumptions with an EBS query-packet handoff. The upstream source and reuse record are in `THIRD_PARTY_NOTICES.txt`.

| Component | Owns | Does not establish |
| --- | --- | --- |
| Router | Objective, module, task and requested mode | Permission or target connectivity |
| Module catalog/skill | Source-backed task meaning, prerequisites and setup/API guidance | Executable support for every task |
| Shared planner | Task selection, dependency diagnostics and next actions | Proof that a prerequisite exists in EBS |
| SQLite-backed service | Shared local project/workflow state and imported observations | Current remote EBS truth |
| CLI / local HTTP console / MCP stdio facade | Constrained interfaces to the same registry service | A direct server-to-SQLcl-MCP connection |
| Host agent and existing SQLcl MCP | Authorized target access and execution of reviewed read packets | Approval to mutate business configuration |
| Validation adapters | Scoped assertions over matching imported evidence | Complete functional or production sign-off |

## Runtime contract

The runtime provides `scripts/escr.py`, a loopback HTTP console, a shared SQLite store and an MCP stdio facade using Python's standard library. The CLI supports `doctor`, `status`, `import-workbook`, `configure-environment`, `prepare-validation`, `ingest-results`, `plan`, `decision`, `serve` and `mcp`; use `--help` for argument definitions.

MCP tools are `registry_snapshot`, `registry_task`, `registry_prepare_validation`, `registry_ingest_results`, `registry_plan` and `registry_record_decision`. They call the same local service as the CLI and console, with different exposed operations. HTTP GET routes are `/api/health`, `/api/snapshot` and `/api/tasks/{task_id}`. HTTP POST routes are `/api/validation/prepare`, `/api/tasks/{task_id}/plan` and `/api/decisions`. Evidence import is intentionally CLI/MCP-only. There is no browser upload or EBS execution endpoint.

Mutable local authority is `project/{project_id}/state/registry.sqlite3`. `project-state.json` and `artifact-index.json` are generated portable projections, not separately editable sources of truth. Immutable run/evidence artifacts are retained under the project's `state/runs` and `artifacts/validation` paths. Environment metadata is stored without credentials.

### Host-mediated query contract

Preparation creates a one-hour packet with `packet_id`, `project_id`, `environment_id`, `created_at`, `expires_at`, a `queries` array and `state: pending_agent`. Each query includes `query_id`, `task_id`, `sql`, `sha256` and `purpose`. SQL queries include database identity columns as well as their task observations.

An authorized host agent reviews and executes those reads through its existing SQLcl MCP connection. It returns:

```json
{
  "packet_id": "EXACT_GENERATED_PACKET_ID",
  "results": [
    {
      "query_id": "EXACT_QUERY_ID",
      "sha256": "EXACT_QUERY_SHA256",
      "rows": [{"UPPERCASE_RETURNED_COLUMN": "OBSERVED_VALUE"}]
    }
  ],
  "collector": "sqlcl-mcp",
  "collected_at": "ISO_8601_TIMESTAMP_WITH_TIMEZONE"
}
```

This example shows the envelope shape, not a valid task result. Return actual columns from each query and an `error` string when applicable. Ingestion checks the exact query set, packet/hash, current catalog binding, unchanged environment, identity columns and expiry. Database `CAPTURED_AT` and envelope `collected_at` must fall within the prepared-run bounds. Consumed or superseded packets cannot be reused. It does not manufacture PASS from missing results. Packet hashes bind query/result correspondence; they do not independently authenticate the collector or prove observations truthful.

The cycle is: resolve catalog task and target -> build packet -> review SQL and scope -> execute through host SQLcl MCP -> import matching results -> derive assertions -> display outcome and provenance. The registry HTTP/MCP service neither calls SQLcl MCP itself nor authenticates a remote EBS session.

## State and provenance

Local workflow status records what the registry knows. Workbook status records the imported source. Validation outcome records what assertions are supported by collected evidence. Keep these identities visible and never silently collapse them into one green completion flag.

Project workbooks and environment-specific settings belong in private project storage. Reusable catalogs and schemas should describe task contracts without embedding customer values. State changes use the service layer so the UI and agent view the same project. Evidence should retain project/task, packet/query identity, target, scope, collection time and source/result provenance as the implemented contract permits. Missing fields remain limitations rather than invented values.

## Current read coverage

The catalog retains 24 tasks and their documented setup/API routes. Six task-level read paths are implemented; that is narrower than complete task or module validation.

| Task ID | Read path | Boundary |
| --- | --- | --- |
| `OKC01` | Selected active direct responsibility grant, security group and dates | Does not prove all effective/inherited responsibilities or successful application login |
| `OKC05` | Nine selected raw SITE profile definition/assignment/value checks | Does not compute inherited effective values at application/responsibility/user levels |
| `OKC14` | Named OU uniqueness and Contract Terms context discovery | Manual OU inputs are blank; administrator, approver, adoption and layout fields remain unverified |
| `OKC15` | Selected reusable section lookup fields and dates | Checks the selected record, not every section or downstream usage |
| `OKC16` | Selected latest clause identity, approval, dates and bounded text/length | Text read is bounded to 3,500 characters; additional clause controls remain uncovered |
| `OKC17` | Selected template approval/date/sharing and structural counts | Counts do not prove section/clause identities, order, versions, layout, numbering, language or exact usage |

The engine retains explicit gaps as `PARTIAL` when selected assertions otherwise pass. It does not return task `PASS` with unresolved coverage gaps. `DIFFERENT`, `MISSING` and `ERROR` remain distinct. A task without evaluated evidence stays `UNKNOWN`. These labels describe the selected evidence, not full FSCR feature parity, production readiness or business sign-off.

## Extending coverage

Procurement Contracts is the first module. Reuse target verification, planning, persistence, packet/result validation and reporting for future modules. Add object-specific adapters and tests; do not copy all installed EBS scripts into a generic executor. Distinguish read-only, supported mutation and exceptional data-fix routes. This release exposes no authorized configuration writer.
