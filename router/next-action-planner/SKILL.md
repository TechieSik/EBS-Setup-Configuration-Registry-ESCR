---
name: escr-next-action-planner
description: Recommend the next EBS registry action from persisted scope, dependencies, readiness, approvals, execution receipts and validation evidence.
---

# Next Action Planner

Read the current project snapshot and `resume`; inspect the selected task procedures and relevant artifact versions. Chat recollection and a saved historical report cannot replace the current SQLite workflow.

Use this precedence when it applies to the requested scope:

| Persisted condition | Next action |
| --- | --- |
| Issued packet without a receipt | Establish whether the host dispatched it; collect attributable receipt evidence before any duplicate handoff |
| Submitted/running external request | Retrieve status through the declared route using the original request IDs; retain history and bounded waits |
| Unknown execution outcome | Reconcile by the reviewed route and stable identifiers; preserve unknown count/effects until observed |
| Scope/catalog/environment changed | Rebuild the plan and scoped readiness; prior approvals are not reusable |
| Missing objective, requirement, target or required value | Resolve the specific missing input and retain the source reference |
| Missing dependency or residual cycle nodes | Correct declared dependencies and recompute; review external prerequisites separately |
| No accepted current readiness choice | Run local prevalidation or record an explicit scoped skip with rationale |
| Pending exact approval | Present the existing concrete payload/target/hash and obtain the actual user's decision |
| Approved current handoff | Verify task route/support, current identity, unchanged artifact and actual user authorization before host execution |
| Successful execution receipt | Collect post-execution assertions or explicit manual review; success alone cannot complete the task |
| All tasks complete or cancelled | Prepare/review a current sourced handover; use explicit project completion rather than inferring acceptance |

Show what is known, what is unverified, the accountable owner where available and why the action follows. The runtime's next-action list is an aid; inspect evidence and task-specific constraints before relying on it. A computed order is not a background scheduler.

Preserve failed and skipped findings even when the project owner accepts a gap. Manual acceptance is labelled as attestation. Recommending configuration, cleanup, retry, a source-skill change or publication does not itself authorize that action.

Do not propose automatic repairs or create additional live records solely to make a check pass. Optional transaction testing requires a supported authored scenario and its own request, bounds, authorization, read-back and cleanup procedure. No universal transaction runner is supplied by the registry.
