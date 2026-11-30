---
name: escr-onboarding
description: Introduce the EBS registry and establish source, project and host SQLcl MCP prerequisites without claiming live connectivity.
---

# Onboarding

## Procedure contract

These fields describe this agent procedure; the runtime does not parse them as an execution manifest.

```text
skill_id: escr.core.getting-started.onboarding
version: 0.1.0
layer: core
execution_mode: advisory
inputs: [objective, source_workbook, intended_environment]
outputs: [scope_summary, prerequisite_gaps, next_route]
depends_on: []
side_effects: []
required_privileges: []
```


Explain that this is a separate EBS registry inspired by FSCR architecture. Procurement Contracts is the initial module. The 24-task workbook catalog and local state do not by themselves establish EBS configuration or adapter support.

1. Identify the requested project, source workbook/version and target environment. Reuse explicit values; do not assume a tenant, OU, schema or release from a sample.
2. Explain the implemented local interfaces using `python scripts/escr.py --help` and the runtime's operation contract. Use `doctor` and `status` for local readiness; start the console with `python scripts/escr.py --project PROJECT_ID serve --port 4327`. Local HTTP and registry MCP interfaces share SQLite-backed state.
3. For live reads, confirm the host agent has an authorized existing SQLcl MCP connection. Do not request passwords or copy connection secrets into this repository.
4. Use `core/connectivity/sqlcl-mcp/SKILL.md` for packet handoff. The registry service does not automatically connect to SQLcl MCP or authenticate the user.
5. Route planning and module questions through the implementation router. Configuration writes remain blocked.

Report prerequisite status and the next supported action. A configured connection name is not proof of a successful live connection; an offline self-test is not a customer validation run.
