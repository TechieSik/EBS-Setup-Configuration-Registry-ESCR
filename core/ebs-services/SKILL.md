---
skill_id: core.ebs-services
name: EBS Shared Implementation Services
description: Route EBS implementation work through project scope, capability checks, dependency planning, exact approvals, host-mediated execution, evidence and postvalidation.
layer: core
type: orchestration
execution_mode: host-mediated
module_ids: [pc, po, icx, slm, isp, pon, inv, om, svcproc]
---

# EBS Shared Implementation Services

Use this service contract across the SCM modules in the local source catalog.
Procurement Contracts is the primary worked implementation. A module's source
coverage, its declared task route and its tested executable adapters are three
separate facts. Never turn the presence of a manual or skill into an implemented
API writer.

## Shared routes

Read [transport and identity](references/transport-and-identity.md) for SQLcl,
application-tier access and audit-context checks. Read
[execution and recovery](references/execution-and-recovery.md) for approvals,
handoffs, receipts, postvalidation and resumption. Read
[loads and concurrent services](references/load-and-concurrent-services.md)
before choosing an asynchronous request, FNDLOAD or open-interface route.

The runtime and console manage local implementation state. The authorized host
uses the available SQLcl MCP, application-tier connector or supported UI to
perform a declared live action. These are separate connections and capabilities.
The registry does not acquire permission to perform an EBS write merely because
it can prepare or display the operation.

## Implementation workflow

1. Create or select the exact project and environment. Capture objective,
   module scope, requirements, assumptions and source references.
2. Add or revise task inputs, applicability, ownership and dependencies. Preserve
   workbook status separately from workflow status and live observations.
3. Run local prevalidation or record an explicit scoped skip with its reason.
   A skip does not waive target, supported-interface or authorization gates.
4. Build the dependency plan. Resolve missing dependencies, cycles, unsupported
   routes and required unresolved inputs. Preserve the plan's project revision.
5. Discover the installed target contract through bounded, authorized checks.
   A known package name or historical incident is not current support evidence.
6. Prepare the exact execution proposal: target, tasks, route, immutable input
   and script digests, task-specific interface evidence and transaction policy.
7. Request and record approval of that exact binding. A declared actor in a local
   approval record is reviewer metadata, not authenticated owner identity.
8. Consume one approved request to prepare a host handoff. Handoff creation does
   not execute SQL, submit a concurrent request or change EBS configuration.
9. The authorized host verifies the target and follows only the approved route.
   Record actual dispatch/outcome evidence. Reconcile an unknown outcome before
   considering any retry; preserve partial successes and returned identifiers.
10. Complete current postvalidation through a validation run or evidence-backed
    manual review. Manual review does not become a database assertion PASS.
    Resume from durable state and actual next actions.

## Capability honesty

- The six initial Procurement Contracts readers are bounded read adapters;
  their existence does not implement the corresponding mutation routes.
- The lifecycle supports controlled host-mediated execution preparation and
  evidence recording. Each live EBS operation still needs a supported,
  target-verified task adapter or an explicitly reviewed manual procedure.
- Fusion OAuth, SCIM, BOSS, FSM CSV, HDL/FBDI Data Loader, ESS and UCM clients
  are not EBS transport implementations. Their useful planning, integrity and
  recovery patterns are adapted without carrying over Fusion endpoints.
- EBS extensions such as DFFs, KFFs, module-specific UDAs, profile levels,
  hierarchies and attachments need their own release-specific contracts.
  There is no generic one-to-one mapping from Fusion EFFs or reference sets.
- An unimplemented interface must remain a declared capability gap. Do not
  insert a dummy writer, broad direct DML or a fabricated success receipt.

## Evidence and output

Return project/task identifiers, recorded source references, current workflow
state, exact capability boundaries, approval/handoff references and verified
outcomes. Separate local operations, dispatched EBS actions, API/database
verification and end-user functional validation. Never store credentials or
complete secret-bearing connection strings in project artifacts.

The source-review ledger under `governance/source-review/2026-11-30/` records
per-file FSCR dispositions and review coverage. A disposition is an adaptation
decision, not a claim that every source line or EBS task writer has been ported.
