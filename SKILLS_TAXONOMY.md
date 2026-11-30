# EBS Registry Skill Taxonomy

Initial version: 0.1.0. These six skills define agent procedures; runtime capability is established separately by code, catalog adapter coverage and verification.

| Skill ID | File | Role | Mode |
| --- | --- | --- | --- |
| `escr.router.implementation-router` | [Implementation Router](router/implementation-router/SKILL.md) | Classify project, module, task and mode | Assisted |
| `escr.core.getting-started.onboarding` | [Onboarding](core/getting-started/onboarding/SKILL.md) | Explain prerequisites and current boundaries | Advisory |
| `escr.core.connectivity.sqlcl-mcp` | [SQLcl MCP Handoff](core/connectivity/sqlcl-mcp/SKILL.md) | Review packets and hand off reads to the host | Assisted |
| `escr.shared.implementation-planning` | [Planning](shared/implementation-planning/SKILL.md) | Resolve task identities and prerequisites | Assisted |
| `escr.shared.validation` | [Validation](shared/validation/SKILL.md) | Interpret scoped expected-versus-observed evidence | Assisted |
| `escr.scm.procurement-contracts` | [Procurement Contracts](pillars/scm/procurement-contracts/SKILL.md) | Own the first module's source and task boundary | Assisted |

## Catalog and capability

The initial catalog contains 24 source-workbook tasks. Six are selected for first read-only adapter coverage: OKC01, OKC05, OKC14, OKC15, OKC16 and OKC17. Others retain planning/setup/API metadata and explicit coverage gaps. Source-workbook completion, runtime workflow state and evidence-backed validation are separate facts.

The SKILL.md YAML header deliberately uses normal `name`/`description` fields. Procedure contracts in their bodies are explanatory; implemented runtime schemas/catalogs own machine validation.

Adding a module requires a source-backed catalog, stable task identifiers, dependency review, scope/natural keys, supported discovery and verification contracts, and offline tests. A new skill document alone does not add a live adapter. Write execution is blocked regardless of planning metadata.
