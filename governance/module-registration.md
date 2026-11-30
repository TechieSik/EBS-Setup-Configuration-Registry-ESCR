# Module Registration

This guide describes extension work. It does not claim that another module or a configuration writer is already implemented.

Register the module in `knowledge/modules.json` with its stable `module_id`, name/pillar, lifecycle, `entry_skill`, task catalog, capability descriptor, adapter reference, implemented read-task list, write-enabled flag and extension-guide path. Keep `configuration_writes_enabled` false unless an independently reviewed release actually implements and authorizes that capability. Registration alone does not implement runtime dispatch, a workbook importer or an adapter for a new module.

Use `knowledge/capabilities/{module_id}-capabilities.json` for exact task-to-skill mapping. Every entry must identify a unique `task_id`, existing `skill_path`, canonical `effective_route`, `manual_route_override`, actual runtime coverage and qualified interface declarations. Keep required inputs, record grouping, procedure, postconditions and stop conditions aligned with the task skill. A manual override is authoritative over an API-availability flag or mixed legacy route text. The host opens this task skill after module/task selection; the runtime enriches task/plan output from this descriptor.


1. Establish the EBS module, release applicability and source rights. Keep real customer workbooks and environment values in private project data.
2. Add stable task IDs and source references using the runtime's actual catalog/schema contract. Keep source ordering, prerequisite edges, setup/API guidance, adapter coverage and explicit gaps distinguishable. Do not change existing Procurement Contracts IDs.
3. Review dependencies for unresolved IDs and cycles. A guide's suggested order is not automatically a proven business prerequisite.
4. For each read adapter, define expected inputs, target scope, natural keys, required metadata, bounded SQL, identity columns, returned uppercase columns and explicit assertion semantics. Use the existing packet generation/ingestion services instead of an independent database connection.
5. Add synthetic offline cases for valid, absent, different, ambiguous, wrong-scope, error, expired packet, wrong identity, changed hash, missing query and duplicate evidence conditions. Prove all UI/CLI/MCP entry points use the common service.
6. Add a module SKILL.md that explains task meaning and links to shared planning/connectivity/validation procedures. Keep normal `name`/`description` front matter; machine contracts belong in validated runtime catalog/schema files.
7. Verify new capabilities in a separately authorized non-production read session. Offline tests alone do not establish actual target metadata or business correctness.
8. Publish only demonstrated coverage. Unimplemented task checks remain visible with reasons and next actions; do not populate synthetic completion figures.

A write extension is a separate release/design decision. It requires an implemented, reviewed object-specific adapter, exact live-action authorization and the checks in [execution boundaries](execution-boundaries.md). Adding an API name, new module row or console action must not weaken the current write block.
