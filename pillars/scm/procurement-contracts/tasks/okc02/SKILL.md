---
name: okc02
description: "Plan and assess Oracle EBS Procurement Contracts task OKC02: define automatic document sequences. Use for this setup record and its evidence; this registry enables no configuration writer."
metadata:
  skill-id: escr.scm.procurement-contracts.okc02
  execution-mode: assisted
---

# OKC02: Define automatic document sequences

Use task `OKC02` and its imported record identities `OKC02`. One document sequence per application/name/effective interval; six field rows form one definition.

## Inputs

- Sequence name and owning application
- Automatic/manual type, start/end dates and initial value
- Approved numbering policy and target release

Catalog dependencies: no explicit parent-task IDs in the imported tracker. Resolve external and conditional prerequisites from the private project before treating the task as ready.

## Current capability

No reviewed sequence-definition query adapter is implemented. All live configuration changes remain blocked in this registry; an interface name and an installed skill do not authorize execution. A future change needs the reviewed target-specific adapter/host procedure and exact authorization for the target, operation and payload.

| Declared interface | Qualification | Source |
| --- | --- | --- |
| `APPS.FND_SEQNUM.DEFINE_DOC_SEQ` | Internally annotated Product Team utility in the reviewed installed procedure; not a generally certified public customer API. A successful rehearsal does not remove the target-specific route approval requirement. | Workbook-declared metadata; see sources below |

## Procedure

1. Resolve the owning application by target logical key and inspect same-name sequence definitions before planning CREATE or REUSE.
2. Compare type, initial value and effective dates as a single definition; sequence existence alone does not prove numbering policy compliance.
3. For a future approved route, inspect the installed package specification and release-specific support position. Account for underlying sequence DDL: a rollback rehearsal requires an explicit residue/DDL cleanup check.
4. Produce a definition diff and recovery plan; do not invoke DEFINE_DOC_SEQ from this registry.

## Required completion evidence

- Exactly one intended definition has the approved application, type, dates and initial value.
- Any generated database sequence and metadata agree; duplicate or DDL residue is reconciled.

Stop condition: Conflicting definition, unsupported routine annotation, or incomplete DDL recovery plan.

Record expected/observed values, unresolved checks and source/query provenance through the shared runtime. A local review decision or historical workbook note cannot replace task-specific evidence.

## Sources and host routes

- [Catalog task and field crosswalk](../../../../../knowledge/setup-task-catalog/pc-tasks.json), `Setup Tracker` row 6.
- [Capability descriptor](../../../../../knowledge/capabilities/pc-capabilities.json), `escr.scm.procurement-contracts.okc02`.
- [Implemented read coverage](../../../../../core/runtime/ebs_registry/adapters.py) and [execution boundaries](../../../../../governance/execution-boundaries.md).
- [Oracle Procurement Contracts setup, Release 12.2](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm) — Functional setup reference; does not certify workbook package calls or an unspecified target.
- Host route `$CODEX_HOME/skills/oracle-ebs-migration-assistance/SKILL.md` — Optional host skill; verify installation and exact selected procedure before use.
- Host route `$CODEX_HOME/skills/ebs-expert/SKILL.md` — Optional host skill for target-specific Oracle source and manual setup guidance.

Oracle links are Release 12.2 references, not a verified target release. Resolve optional host skills in the current installation; if unavailable or outside their reviewed scope, report the gap rather than inventing a route.

