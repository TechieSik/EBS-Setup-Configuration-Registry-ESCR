---
name: escr-procurement-contracts
description: Own source-backed Oracle EBS Procurement Contracts task planning and initial read-only validation boundaries for the EBS registry.
---

# Procurement Contracts

## Procedure contract

These fields describe this agent procedure; the runtime does not parse them as an execution manifest.

```text
skill_id: escr.scm.procurement-contracts
version: 0.1.0
layer: pillar
execution_mode: assisted
inputs: [project, source_workbook, task_ids, approved_expected_values, target_scope]
outputs: [module_task_plan, setup_guidance, read_validation_handoff, coverage_gaps]
depends_on: [escr.shared.implementation-planning, escr.shared.validation]
side_effects: [local_module_artifacts_when_requested]
required_privileges: []
```


Oracle EBS Procurement Contracts is the initial module. Use the imported 24-task source workbook as the task/source baseline. Source addresses, decisions, setup steps and documented API metadata must remain traceable. Keep the customer workbook and values in its private project; reusable source must not contain copied customer setup values.

## Open the matching task procedure

Resolve module `pc` in [the module registry](../../../knowledge/modules.json). For every requested task ID, look up exactly one entry in [the capability descriptor](../../../knowledge/capabilities/pc-capabilities.json), then open the entry's `skill_path` under `tasks/`. These 24 procedures provide task-specific inputs, record grouping, qualified interfaces, steps, postconditions, stop conditions and optional host routes.

Use canonical `effective_route` and `manual_route_override` for routing. Preserve raw workbook `execution_route` and API declarations for traceability, but do not let them override the canonical manual selection. In particular, `OKC23` stays `MANUAL_UI` although its workbook declares an API; an installed migration skill is supporting guidance and does not activate that API. `OKC02` and `OKC41` remain planning-only with their internal/support qualifications and absent read/write adapters explicit.

The runtime task/plan includes `capability.skill_path`, `capability.effective_route`, `capability.manual_route_override`, declared interfaces, procedure and postconditions. Read those fields and the actual task skill rather than treating a capability label as execution permission. If an entry is missing or inconsistent, report the specific gap. Do not invent task guidance or silently fall back to an installed executor.

When planning for another environment, use its separately selected project/context and approved desired values. Resolve application, organization, group and resource identities by target logical keys; POC observations and generated IDs are not transferable target proof. Source record grouping matters: several workbook field rows can describe one definition, and CRM member record `OKC42` belongs to task `OKC41` rather than becoming an inferred extra task.


Implemented read-only task paths are OKC01, OKC05, OKC14, OKC15, OKC16 and OKC17. Consult catalog adapter definitions for their actual task names, supported fields, query metadata, scope and current implementation state. Do not assign names or API routes to IDs from memory. Adapter availability is not evidence that a target passed.

Route source/scope/dependency questions to shared planning. Route packet generation and authorized live reads through the host-mediated SQLcl MCP handoff; route result interpretation to shared validation. Prove release and required metadata before using target-specific table or column assumptions.

Coverage is deliberately bounded: OKC05 checks nine selected raw SITE profile assignments rather than effective profile inheritance. OKC14 remains partial because manual OU fields are blank. OKC16 and OKC17 retain explicit clause/template field-coverage gaps. See the repository-root `README.md` for the exact coverage table. No unresolved coverage gap becomes task PASS.

For the remaining tasks, show the source setup/API plan and exact validation/execution gap. Do not hide tasks to improve a completion percentage. Do not infer installed setup from workbook status or infer supported mutation from a documented package name.

All configuration writers remain blocked. Clause/template publication, workflow approvals, concurrent imports, profile changes, account administration and direct base-table data fixes require separate reviewed adapters and exact live-action authorization; this build enables none by implication.

Additional modules should reuse the common runtime while adding their own source-backed task catalogs, dependencies, scope, query/result contracts and tests. Do not import Fusion task codes, profiles, roles or loader routes into EBS.
