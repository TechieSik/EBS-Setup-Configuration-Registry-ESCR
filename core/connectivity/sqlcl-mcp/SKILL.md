---
name: escr-sqlcl-mcp-handoff
description: Review registry query packets, hand off authorized reads to the host's existing SQLcl MCP connection, and import matching evidence.
---

# SQLcl MCP Handoff

## Procedure contract

These fields describe this agent procedure; the runtime does not parse them as an execution manifest.

```text
skill_id: escr.core.connectivity.sqlcl-mcp
version: 0.1.0
layer: core
execution_mode: assisted
inputs: [project, task_ids, target_context, query_packet]
outputs: [reviewed_packet, imported_result_reference, handoff_limits]
depends_on: []
side_effects: [host_executed_ebs_reads_when_authorized, local_evidence_import]
required_privileges: [authorized_host_sqlcl_mcp_connection, read_access_to_required_metadata_and_setup]
```


This skill coordinates an agent-operated handoff. It is not an Oracle driver, a saved-credential store, or a server-to-server MCP bridge.

1. Resolve exact project, task IDs, target and OU/organization scope from approved inputs. Generate a packet with `prepare-validation --tasks ...` or `registry_prepare_validation`.
2. Review every statement and packet identity. Only the six declared task paths have initial read adapters; some checks retain explicit partial coverage. Missing task support or uncertain metadata blocks that check.
3. In the host's existing SQLcl MCP session, select/prove the intended target and inspect required metadata. A connection failure or target mismatch must not become a missing-setup conclusion.
4. Execute only the reviewed read statements. Preserve query identity, relevant returned columns, timestamps, errors and partial evidence. Do not run a mutation, DDL or session-changing API as a workaround.
5. Import matching sanitized results with `ingest-results PATH` or `registry_ingest_results`. Use the generated `packet_id`, exact query IDs and hashes, actual uppercase result columns, `collector: sqlcl-mcp` and a timezone-qualified `collected_at`; record returned errors instead of inventing rows. Ingestion enforces the exact query set, identity and expiry. Do not fabricate rows or treat generated SQL as collected evidence.
6. Route interpretation to shared validation. Report generated, executed by host, imported and verified stages separately.

Keep passwords, wallet details, tokens, cookies and unnecessary personal records out of packets and logs. A manually supplied result proves only what its provenance and content support; it does not cryptographically authenticate the collector. Any live configuration write remains blocked.

## Collect the result envelope safely

Keep the generated packet available to the host. For each `queries` item, execute its exact `sql` through the selected existing SQLcl MCP connection. Collect every query exactly once into one result envelope; use the emitted `query_id` and `sha256`, not a new digest of formatted or rewritten SQL. Preserve all returned columns and actual JSON nulls. The importer normalizes column names to uppercase.

Successful rows must retain `DB_NAME`, `INSTANCE_NAME`, `SERVICE_NAME`, `SESSION_USER`, `CURRENT_SCHEMA`, `EBS_RELEASE` and `CAPTURED_AT` from the query itself, plus the adapter's assertion columns. Do not synthesize identity/capture columns from a saved environment record. If a query fails, include its exact query identity/hash and an `error` message instead of silently omitting it or inventing a success row. All prepared queries, including errors, belong in the envelope.

Set `collector` to `sqlcl-mcp` and `collected_at` to the actual timezone-qualified collection time. Save sanitized JSON as a new private project evidence file, then invoke `ingest-results PATH` or `registry_ingest_results` with the envelope. The packet expires after one hour, is bound to the catalog/environment at preparation, and cannot be reused after ingestion or invalidation. Prepare a new packet when required; do not alter timestamps or hashes to bypass a rejection.

No query execution command or response is fabricated by this procedure. When SQLcl MCP is unavailable, report the pending host action. A successful import verifies envelope/content checks, not collector authentication or full task coverage.
