# EBS loads, files and asynchronous requests

This is the logical service contract for applicable EBS adapters. Each task's
catalog and capability metadata must separately identify whether its actual
reader, writer, loader or manual procedure is implemented and target-verified.
These instructions do not create a universal EBS loader.

## Choose the correct task route

| FSCR service responsibility | EBS logical adaptation | Boundary |
|---|---|---|
| ESS submission and monitoring | Declared concurrent request, SRS argument discovery, audit context and request/log/output evidence | ESS REST paths and status codes are not EBS request contracts. |
| FSM setup export/import | Exact supported FNDLOAD control/entity, supported API extraction/load or verified manual route | There is no blanket FNDLOAD entity for every setup. |
| HDL/FBDI or Data Loader source validation | Module-specific interface/API format, metadata, source-to-target mapping and row validation | Do not relabel Fusion DAT, ZIP or REST business-object metadata as EBS formats. |
| UCM upload/download | Approved application-tier transfer, EBS-supported attachment/download route or local artifact handoff | UCM accounts and dDocName values are not EBS attachment identifiers. |
| Data-set/error hierarchy | Concurrent request hierarchy, actual interface errors, accepted/rejected counts and target postchecks | Request submission and Completed/Normal are not sufficient business verification. |
| Run Book update | Local durable project/task journal linked to actual request and evidence references | Do not call Fusion Journeys APIs or invent an EBS Run Book service. |

## Source and mapping stages

Read only the selected sources. Validate filenames, encoding, delimiters,
headers, parent/child relationships and required values against the selected
EBS interface and release. Resolve mappings by exact technical name or a
reviewed unique match. Preserve explicit NULL, absent input, empty text, generated
ID and unresolved input states separately.

Source, mapping, script or target changes require a fresh preflight and binding.
The bytes sent to a loader must match the reviewed digest. Hash ordered file
names and lengths as well as contents when order or member boundaries matter.
Retain the source provenance and exact prepared artifact; never substitute a
current-data export for a template without an explicit reviewed purpose.

## Concurrent request service

Resolve the program application/short name and inspect SRS parameter definitions
and value-set sources. Resolve an active EBS user/responsibility with access.
For a recurring request, compare existing Pending/Running schedules, arguments,
cadence and start basis before proposing another submission. Do not cancel or
replace a conflicting recurrence without exact authority.

The host uses the installed supported submission route, ordinarily the proven
`FND_REQUEST` interface where applicable. Treat a nonzero request ID as submission
evidence, not successful completion. Record the commit boundary. Poll actual
request status, preserve child-request evidence and inspect business errors and
target counts. Verify downloaded bytes rather than treating a server path or an
HTML error page as the requested log/output file.

## FNDLOAD service

Verify the actual application-tier environment, control file, entity and logical
keys before generating the handoff. Separate responsibility definitions from
user assignment; do not invent a loader entity from a table name. Preserve
source/target manifests, generated-ID remapping and loader logs. Static approval
groups and other instance-dependent references need their specialized supported
API/UI route where direct loader promotion would carry incorrect source IDs.

## Open interface or supported API service

Choose one supported, documented task interface and verify its current signature
or interface contract. Declare batch identifiers, duplicate/retry behavior,
business validation, audit context, commit model and supported error recovery.
Never introduce generic base-table DML as an open-interface adapter.

After loading, reconcile accepted, rejected, pending and target-created records
using the exact batch/request scope. An interface insert or API success message
is not final functional closure. Unknown or partial results need evidence-led
recovery rather than a blanket resubmission.

## Application-common features

Profile levels, lookups, value sets, DFFs, KFFs, categories/hierarchies and
attachments retain shared planning and validation needs. Reuse their EBS
public/supported task interfaces only after target/source validation. Fusion
reference-data sets, EFF deployment, tree-version APIs and SCIM role provisioning
have no universal EBS equivalent. Keep a missing module-specific route explicit.

## Implementation status

The platform can prepare plans, approval-bound handoffs and evidence journals.
The initial Procurement Contracts validation adapters are implemented separately.
Additional module sources establish guidance coverage; they do not implement all
of the adapters above. A task requiring an absent adapter must show that gap or
use its explicitly reviewed manual workflow. No silent mock execution is allowed.
