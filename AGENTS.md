# EBS Registry Agent Instructions

These directives apply only inside this new repository. Follow system, developer and current user instructions first, including the owner's control over protected files. This file does not authenticate an owner or grant standing permission for external actions.

## Route and establish scope

1. Start implementation requests at `router/implementation-router/SKILL.md`; use onboarding for an introduction or connection question.
2. Resolve the project, module, exact task IDs, requested mode, source version and target environment. Reuse known explicit inputs; ask only for material ambiguity.
3. Use catalog identities and supplied source references. Do not turn a workbook row number, local completion flag or approximate title into proof of EBS configuration.
4. Keep unsupported tasks visible with the exact gap and next action. Do not substitute an unrelated SQL query or API to make a task appear supported.

## Evidence and execution

- The initial module is Procurement Contracts with 24 workbook-derived tasks. The first read-only adapter scope is OKC01, OKC05, OKC14, OKC15, OKC16 and OKC17.
- Generate reviewed read-only query packets through the implemented registry operation. The host agent executes them using an existing authorized SQLcl MCP connection and imports the matching results.
- Prove the target and required metadata before accepting module observations. Keep scope, timestamps, source/query versions and packet identity attached to evidence.
- Treat an imported result as a supplied observation. A successful import, SQL request, report or completed task is not by itself a passing business assertion.
- Preserve errors, insufficient scope, ambiguous matches and incomplete evidence as unresolved. Do not convert absence of evidence into missing setup or PASS.
- The HTTP console, CLI and registry MCP facade share `project/{project_id}/state/registry.sqlite3`; JSON state/index files are generated portable projections, not an alternative write route. None independently supplies SQLcl MCP access or an authenticated EBS session.
- All live configuration mutation paths remain blocked in this release. Plans and documented API metadata are reference material, not executable permission. A future write route requires an implemented reviewed adapter and exact authorization for target, operation and payload.

## Storage and change discipline

Keep customer workbooks, local environment evidence and credentials out of distributable source. Do not store passwords, tokens, cookies, wallet material or private keys in project files, packets or diagnostics. Refer to authorized host connection names without exporting secrets.

Use the runtime service for state changes so CLI, console and MCP views remain consistent. A local `accepted`, `deferred` or `needs_review` decision records review only; it never triggers a configuration write. Preserve run/artifact provenance and distinguish imported workbook status from evidence-backed validation. Do not edit the SQLite file directly as a shortcut.

Keep library changes separate from project data. Never overwrite source workbooks or installed skills. Existing instructions, skill files and Markdown remain protected under the user's current typed-approval rule. Explicit authorization for this new build covers its requested files; source FSCR and installed EBS skills are outside that scope.

## Verification and reporting

Run the offline checks relevant to a code change. Verify actual runtime help and schemas before documenting method names. Report what was implemented, tested offline, imported, attempted live and verified live separately. Never claim complete EBS coverage, Oracle certification, live validation or execution approval from this scaffold.
