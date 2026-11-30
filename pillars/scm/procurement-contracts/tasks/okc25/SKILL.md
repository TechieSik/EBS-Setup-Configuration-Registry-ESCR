---
name: okc25
description: "Plan and assess Oracle EBS Procurement Contracts task OKC25: run and schedule contracts concurrent programs. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc25
  execution-mode: assisted
---

# OKC25: Run and schedule Contracts concurrent programs

Use task `OKC25` and its imported record identities `OKC25`, `OKC26`, `OKC27`, `OKC28`, `OKC29`, `OKC30`, `OKC31`, `OKC47`, `OKC48`, `OKC49`, `OKC50`. Eleven request record prefixes under one scheduling task; each program has its own parameters, one-time/repeating mode and schedule.

## Inputs

- Program application/short name and validated parameters per record
- Authorized submitter/responsibility/request-group access
- Runtime-evaluated start/end time, timezone and repeat policy

Catalog dependencies: `OKC14`, `OKC46`, `OKC21`. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed schedule/request-status adapter is implemented; current runtime cannot submit or reschedule requests. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_REQUEST.SUBMIT_REQUEST` | Documented submission API. Submission changes application state and can trigger indexing, notifications or imports. | Workbook-declared metadata; see sources below |
| `APPS.FND_REQUEST.SET_REPEAT_OPTIONS` | Documented repeat-options API; verify its success before any later approved submission. | Workbook-declared metadata; see sources below |

## Procedure

1. Separate initial index builds from recurring synchronization/optimization and deliverable notification jobs; validate each record's installed program and parameters.
2. Compare existing pending/running/repeating requests before proposing a new schedule to prevent duplicate jobs.
3. Resolve start times at execution in the approved timezone; never replay a historical workbook timestamp as a new submission schedule.
4. Plan request IDs, expected terminal status, log checks and business postconditions separately. A timeout or unknown submission outcome requires investigation before retry.

## Required completion evidence

- Each selected job has exactly the approved program, parameters, actor context and schedule.
- Request status/log and intended business result reconcile; notification dispatch is not inferred solely from a completed request.

Stop condition: Duplicate schedule, unavailable request access, invalid runtime time or unknown prior submission outcome.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 21.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc25`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [EBS Developer Guide: concurrent processing APIs, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e22961/T302934T458258.htm) — FND_PROGRAM.ADD_TO_GROUP; FND_REQUEST.SUBMIT_REQUEST and SET_REPEAT_OPTIONS.
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- [Oracle Contracts repository setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm) — Repository types, roles and setup reference.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

