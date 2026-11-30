---
name: escr-implementation-router
description: Route EBS SCM registry requests through project intake, task planning, readiness, exact host handoffs, evidence review and recovery.
---

# Implementation Router

Resolve the requested outcome, project, module, environment and mode from the current request and persisted project. Use `knowledge/modules.json`; do not infer that registering a module provides complete configuration automation. All nine registered SCM modules are in scope, with Procurement Contracts the deepest initial module.

## Select the procedure

| User intent | Procedure |
| --- | --- |
| Learn prerequisites or understand connectivity | `core/getting-started/onboarding/SKILL.md` |
| Create a project, interpret requirements or resolve module scope | `router/project-objective-classifier/SKILL.md`, then explicit project/intake operations |
| Identify setup tasks, dependencies, assumptions or design alternatives | `shared/implementation-planning/SKILL.md`, module entry and selected task procedures |
| Resume or decide the next step | `router/next-action-planner/SKILL.md` |
| Check environment/workflow readiness | Local `prevalidation`; explain its coverage before interpreting the result |
| Collect database evidence | `core/connectivity/sqlcl-mcp/SKILL.md`, then `shared/validation/SKILL.md` |
| Configure or guide manual setup | Selected task procedure plus exact approval and host handoff below |
| Review actual setup or project completeness | `shared/validation/SKILL.md`; separate task status, observed checks and manual acceptance |
| Finish the implementation | Reviewed current handover artifact and explicit `complete_project` operation |

Detailed lifecycle, CLI examples and implementation limits are in `governance/lifecycle-methodology.md`. Check the actual CLI/MCP/HTTP definitions before calling an interface; a lifecycle operation existing in the Python service does not mean every transport exposes it.

## Resolve module, task and source evidence

1. Select the exact module registration and open its `entry_skill`, catalog and capability descriptor. Preserve every matching source row and its source hash/sheet/row or document location. Report total included, excluded and unresolved source items; never shorten a plan by silently omitting tasks.
2. For each named task, look up exactly one capability entry by `task_id` and open its `skill_path`. Open the focused task procedure, including support qualifications, inputs, dependencies, interfaces, evidence and postconditions. A raw workbook API flag is source evidence, not a route selection.
3. The descriptor's canonical `effective_route` and `manual_route_override` take precedence over workbook API availability or free-text route labels. A manual task cannot become an API task because its worksheet says Yes. Preserve internal/qualified/public support distinctions. No missing interface can be invented.
4. Distinguish catalog identity from project task occurrence. Use unique project task IDs for repeated organizational or environmental contexts and preserve the original catalog/task/source reference. Ambiguous mapping stays unresolved.
5. Importing a workbook, creating a task or saving a plan is local work. The original Procurement Contracts workbook parser is a specific adapter; other module sources use reviewed catalog/task definitions or structured intake, not a fictional universal BR100 parser.

## Project and execution lifecycle

Use explicit `create-project` with objective, name and selected module IDs for new work. Record approved scope and requirements before interpreting actual state as correct. Existing implicit project creation is compatibility behavior, not evidence that intake is complete.

Generate `plan-workflow` from declared dependencies. Inspect missing dependencies, residual cycle nodes and external/conditional prerequisites. Stable topological order is a plan, not a background scheduler or proof that prerequisites exist in EBS.

Record an explicit run or skip choice for scoped local prevalidation. Run checks local objective, scope, mapping, dependency plan, pinned target and required input completeness. It does not log in, inspect all privileges or certify live readiness. A skip leaves readiness unverified and waives none of the task-specific prerequisites, identity, support, payload, authorization or postvalidation controls.

Before a configuration/manual handoff, resolve all required values and target identities, show the exact reviewed operation, payload/checklist, routes, support qualifications, dependencies, effects and evidence plan. The local approval is bound to scope, catalog, environment and payload, expires, and is one-use. Recording a declared actor is consent bookkeeping, not speaker/account authentication. The host agent must independently verify the actual user's exact authorization.

`prepare-execution` issues a packet only. The host agent uses the declared available EBS skill and supported SQLcl/API, concurrent, FNDLOAD, interface or implementer-run manual route. The service does not connect to EBS or dispatch remote writes. Build authorization does not authorize any live configuration. If no implemented and supported host route exists, leave the operation blocked.

Record a host-supplied execution receipt with target identity, dispatch time and evidence. Submitted/running receipts preserve external request IDs and leave execution in progress; a terminal successful receipt moves the task to validation pending. Complete it only through current passing evaluated database assertions or explicitly labelled manual review; preserve manual attestation as manual acceptance. Complete the project only after the current handover and lifecycle completion gates pass.

## Recovery and response

An issued, submitted, running or unknown operation blocks duplicate handoffs and scope edits until reconciled. Preserve original evidence, request identifiers and known effects; never repeat a mutation to recover a local publication problem. Read `resume` and inspect outstanding approvals, stale bindings, failed/unknown executions and missing evidence.

Return resolved project/module/task scope, selected route and rationale, actual operation outcome, evidence basis/limitations, blockers and one concrete next action. Never report a prepared packet as executed, an approved plan as configured, a historical report as fresh, or a local manual review as independently observed database verification.
