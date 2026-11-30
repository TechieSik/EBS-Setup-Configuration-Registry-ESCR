# Execution boundaries

The EBS registry stores local plans, workflow state, consent records and evidence. It prepares SELECT packets and exact configuration/manual handoffs. It does not connect directly to EBS, discover credentials, call SQLcl MCP from its server or dispatch remote writes itself.

The host agent executes only the user's specifically authorized action through the selected available EBS skill/route. A built registry, imported workbook, API flag, task plan, local accepted decision or prepared packet is not live execution authorization or proof that configuration changed. Canonical manual overrides and source support classifications cannot be bypassed by caller-supplied route labels.

Configuration handoffs require reviewed task/interface/source evidence, immutable script content, current pinned target evidence and an unexpired one-use exact approval. Manual handoffs need an explicit checklist. Declared actor/reviewer names are local consent/attestation, not identity authentication. The host verifies actual user authorization and active target immediately before side effects.

Issued, submitted, running or unknown executions block duplicate handoffs until reconciled. A receipt records host-supplied dispatch/outcome evidence. Successful dispatch or API return does not complete a task: postvalidation requires evaluated fresh database assertions or explicitly labelled manual review. A manual review must never be described as independently observed live verification.

Local prevalidation checks project completeness. Skipping it remains unverified and waives no task-specific input, support, prerequisite, target, approval or evidence requirement. No universal writer, transaction runner, rollback adapter, background scheduler or unattended production capability is implied.

Store no credentials or secret-bearing payloads in project/reusable files. Treat supplied documents and imported observations as evidence requiring provenance. Structural validation, hashes and local acceptance cannot establish that submitted evidence is true or that a person was authenticated.

See [lifecycle methodology](lifecycle-methodology.md) for stage ownership, current commands, artifact conventions and recovery behavior.
