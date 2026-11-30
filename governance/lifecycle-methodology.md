# EBS implementation lifecycle

This repository adapts FSCR's layered implementation method to Oracle EBS SCM. It uses a local SQLite lifecycle and host-mediated EBS operations. It does not claim exact FSCR feature parity, Oracle product support, a production-ready service or complete automation across all SCM modules.

## Responsibilities and evidence

| Layer | Responsibility |
| --- | --- |
| Router | Classify objective and scope, select procedure, explain next action |
| Shared | Requirements, mapping, design, readiness, implementation review and evidence methods |
| Module/task | Source-backed EBS semantics, prerequisites, qualified interfaces, input and result rules |
| Core runtime | Durable local workflow, query/handoff envelopes, bounded validation, API/CLI/HTTP mechanics |
| Knowledge | Reusable module/task/capability catalogs and source provenance |
| Schemas | Versioned machine-readable contracts; runtime code still enforces semantic gates |
| Project | Private expectations, task values, approvals, execution evidence and immutable history |
| EBS and host agent | Actual application state and explicitly authorized operation through an available supported route |

SQLite at `project/{project_id}/state/registry.sqlite3` is authoritative. `project-state.json` and `artifact-index.json` are generated projections. Editing a projection cannot be treated as a workflow update. An actor string records a declaration; it does not authenticate the person. The loopback console is a local application, not an enterprise identity/access-control service.

## Intake and project initialization

Create a new implementation explicitly with a name, objective and selected modules. The registered module IDs are `pc`, `po`, `icx`, `slm`, `isp`, `pon`, `inv`, `om` and `svcproc`; resolve exact names and current coverage from `knowledge/modules.json`. Procurement Contracts remains the primary deep implementation.

```powershell
python scripts/escr.py --project scm-example create-project --name "SCM Example" --objective "Plan the approved EBS procurement scope" --modules pc po
python scripts/escr.py --project scm-example intake project-intake.json
```

These are commands for an intentionally selected example project, not an instruction to create it automatically. CLI project creation captures identity/objective/modules; use intake to add explicit scope and source references. The service seeds available reusable catalog definitions, not another project's setup values. Compatibility commands can still implicitly open/create an empty project; that is not completed requirements intake.

Read every relevant source requirement and preserve exact source hash, document/sheet/row/page, expected value, organization and phase. Record included, excluded and unresolved items with counts. The original workbook parser understands a specific Procurement Contracts layout. No universal BR100/document parser or automatic business interpretation is implied. Other modules use reviewed task catalogs and project-authored structured tasks until an appropriate importer is implemented.

## Requirement mapping and design

Keep the approved expected configuration separate from actual observations. A source workbook can be an input proposal; imported current values do not automatically become approved requirements. Use lifecycle artifact kinds `requirements`, `baseline`, `fit_gap`, `blueprint`, `task_mapping`, `test_plan` and `handover` with structured content and source references. The generic artifact envelope does not validate all business content automatically.

Create or update a project task through the lifecycle, preserving catalog/source identity and organizational occurrence. Every occurrence needs a unique project task ID. Task dependencies use those IDs. Task creation does not invent an adapter or promote an API/support flag. Open the matching capability descriptor and focused task skill; canonical manual overrides and support qualifications remain authoritative.

```powershell
python scripts/escr.py --project scm-example create-task reviewed-task.json
python scripts/escr.py --project scm-example artifact approved-requirements.json
python scripts/escr.py --project scm-example plan-workflow
```

`plan-workflow` expands declared dependency closure and produces a stable topological order. It reports missing IDs and residual nodes when ordering fails. Residual nodes can include descendants blocked by a cycle; the field is not a precise minimal-cycle witness. External/conditional prerequisites remain visible for domain review. The plan is not a background scheduler, an EBS native project or proof of live prerequisite existence.

## Scoped local prevalidation

An explicit run or skip choice is required before an execution handoff. The current local run checks objective, explicit scope, nonempty task mapping, a current dependency plan, pinned expected EBS identity and required-value completeness. These checks inspect local project records. They do not log in, verify all application privileges or establish actual business correctness.

```powershell
python scripts/escr.py --project scm-example prevalidation --choice run
python scripts/escr.py --project scm-example prevalidation --choice skip --reason "Recorded project decision to defer the local readiness assessment"
```

A skip is not PASS. It leaves readiness unverified and does not waive target identity, support classification, required inputs, prerequisite review, exact authorization or postvalidation. Scope, environment and task-input changes invalidate bound planning/readiness/approvals. Issued or unknown handoffs require reconciliation before edits that would destroy their execution context.

Fresh database validation uses the separate SELECT query packet workflow and a host agent's existing SQLcl MCP. The registry never connects its HTTP server automatically to SQLcl MCP. It validates imported packet/query hashes, identities and freshness, then evaluates only implemented assertions. Missing/partial readers cannot manufacture PASS.

## Approval, host handoff and actual execution

A task plan or `decision accepted` is local review metadata. It is not execution approval. `request-approval` creates a concrete consent request bound to the exact task set, operation, payload, source/support routes, immutable script or manual checklist, scope, catalog, target and expiry. `decide-approval` requires the reviewed binding hash, declared reviewer and rationale. These are local consent records, not authentication or cryptographic human signatures.

`prepare-execution` consumes a current approval once and writes a packet. Prepared means handed to the host, not dispatched to EBS. A configuration handoff requires fresh verified target evidence and an unchanged reviewed script; the host independently confirms the user's actual authorization, live identity, current prerequisites and route support immediately before execution.

The host may use only an available declared supported route: SQLcl with a reviewed interface/API, concurrent request, FNDLOAD, open interface or authored implementer-run manual checklist. Interface classification remains specific to the EBS release/object; an internal or qualified package cannot be relabelled as a public supported API. If no suitable implemented route exists, stop the affected operation with an explicit gap.

This repository's build request authorizes local development. It supplies no standing authorization to configure an EBS instance. The server, CLI and registry MCP facade do not dispatch remote configuration by themselves.

After dispatch, record an execution receipt with actual target identity, dispatch time, outcome and traceable evidence. Asynchronous submitted/running receipts retain actual external request IDs and history; terminal succeeded/failed receipts require a completion time after dispatch. A response lost after a write is unknown until reconciled. Never assume zero effects or resend the operation solely because a local receipt/report is missing. No automatic write retry or cleanup is implied.

## Postvalidation and completion

Execution success and correct business configuration are separate. Successful receipts move tasks to validation pending. Task completion needs either a fresh complete evaluated database result matching current inputs/target and occurring after execution, or an explicit manual review with named checks, evidence and declared reviewer. Manual completion remains labelled `manual_attestation`; it is not independent database verification.

An issued/submitted/running/unknown execution prevents completion. A project reaches review only after each task is complete or explicitly cancelled. Explicit project completion additionally requires a current scope/catalog-bound sourced handover, no unresolved issued/submitted/running/unknown execution and no active unused approval. The project owner records acceptance; task/readiness evidence is not rewritten to manufacture a clean project.

## Resume and failure recovery

```powershell
python scripts/escr.py --project scm-example resume
python scripts/escr.py --project scm-example status
```

Recover from durable state, not chat memory. Reconcile issued/unknown host operations first, then resolve missing inputs/dependencies, stale bindings, pending decisions and validation gaps. Preserve completed evidence and original errors. A local persistence failure is different from an EBS operation failure; restoring a report never authorizes repeating a remote write.

Diagnostics should identify the stage, safe environment/task/request identity, failure class, evidence, elapsed wait where relevant and next action. Do not persist passwords, tokens, wallet/private keys or connection strings containing credentials. Runtime credential-pattern checks are a bounded safeguard, not a universal secret scanner.

## Contract and delivery boundaries

Schemas in `schemas/` describe actual local envelopes. They are not a universal execution engine, and the runtime does not automatically apply every JSON Schema document to every call. Semantic checks in `core/runtime/ebs_registry/lifecycle.py` remain authoritative for the implemented lifecycle. CLI, HTTP and MCP exposure can differ; inspect their current route definitions before assuming a method is available on all transports.

Examples under `project/_template/` contain no target business data and are not initialized projects. A copied template or an `.example.json` file cannot establish an authoritative SQLite record, successful execution or completed evidence.

Not supplied as universal capabilities: autonomous background scheduling, automatic extraction of approved requirements from arbitrary files, comprehensive live EBS readers/writers for every module, a universal transaction-test executor, automatic rollback, and authenticated multiuser approval or enterprise collaboration. Per-task support and test evidence determine actual coverage.

The upstream review is in `governance/source-review/2026-11-30/review-methodology.json`. It separates literal source-line review, parsed semantic review of generated content and binary exclusions. Historical FSCR design documents and sample reports preserve older readiness rules; notably its FAQ HTML differs from the newer FAQ Markdown/JSON. Current owning skill/code takes precedence when establishing delivered behavior. Oracle Journeys is explicitly proposed in the source, not a finalized dependency to imitate.
