# Approval-bound execution and recovery

## Durable implementation state

Keep project intent, task workflow and observed EBS state separate. A task may
be administratively in progress while its last database observation is UNKNOWN;
a passing subset of assertions can coexist with PARTIAL task coverage. Neither
workbook completion nor a manual status change supplies missing observations.

Plans, baselines and approval requests belong to explicit project revisions.
Task input, dependency, environment or source changes can invalidate the prior
binding. Rebuild and review affected artifacts instead of silently updating
approved data.

## Execution proposal

A proposal identifies exact task IDs, target, operation, source references and
route. Allowed route categories are `manual`, `sqlcl_supported_api`,
`concurrent_request`, `fndload` and `open_interface`. These names do not implement
or certify an interface.

For configure operations, provide one `task_routes` entry per task containing
`task_id`, `interface_name`, `support_classification` and `source_ref`. Script
handoffs identify a private-project relative `script_ref` and immutable
`script_sha256`. Retain transaction policy, expected result, postchecks and
restoration/recovery evidence. Manual work has a reviewed checklist and evidence
references rather than a fabricated executable API.

## Consent and binding

Present the exact target, task scope, payload and binding SHA-256 before the
reviewer decides. Retain decision, declared actor, reasoning, reviewed hash and
time. A local actor label is consent metadata and does not authenticate an
account holder or a speaker. Protection against hostile replacement by the same
unlocked account requires controls outside this local application.

Do not reuse broad project acceptance, a local review decision or a prior
environment's approval as exact execution authority. Do not manufacture an
approval record simply because the helper accepts an `approved` boolean.

## One-use host handoff

Consuming an approved request creates one execution packet. Its state initially
means prepared, not dispatched or successful. The local console/API does not
send SQL itself. The host reviews the immutable packet, proves current target
identity and follows only the authorized supported route.

Record returned request IDs and per-step outcomes. A batch can have per-recipient
or per-notification commits, one all-or-none transaction, or a nontransactional
loader/job boundary. A later rollback cannot undo earlier committed work or
external notifications. Preserve the approved transaction model explicitly.

## Actual receipt and unknown outcomes

A receipt records succeeded, failed or unknown, actual observed target identity,
dispatch/completion times, request IDs, evidence references and reasoning.
Report source/API messages without credentials. A host success receipt advances
the task toward validation; it does not by itself prove the requested business
configuration or end-user scenario.

Unknown dispatch/outcome blocks replay. Reconcile current target state and
request history first. Preserve partial successes. If the runtime does not yet
provide an applicable reconciliation action, report that gap and use the reviewed
host procedure; never invent a reset/retry endpoint or clear history to proceed.

## Postvalidation and resumption

Use current validation-run evidence or a documented manual review with named
checks, pass/fail/unknown status and actual evidence references. A manual review
can support workflow completion only through its own gate; it does not set a
database check to PASS. Failed or unknown checks and required uncovered scope
remain visible.

Transaction tests additionally need stable record/request identity, known or
unknown created counts, side effects and cleanup or approved retention evidence.
Local evidence-contract validation checks consistency; it cannot establish that
the supplied evidence is true or that an API is supported in the live target.

Resume using durable next actions and current bindings. Do not replay an entire
task merely because a report publication or local UI refresh failed.

## FSCR patterns retained and corrected

Retain source task-context pinning, deterministic dependency plans, immutable
artifact digests, one-use authorization, partial/unknown outcomes and conservative
evidence reporting. The source CX import approval helper has stronger manifest,
expiry and consumption controls than its older task-preview boolean helpers.
The EBS lifecycle must use its own revision/target binding rather than duplicate
the weaker helper or copy Fusion OAuth/Run Book identifiers.
