# Project contract examples

This folder contains sanitized shapes for a new EBS SCM workspace. The runtime's explicit project-creation operation creates SQLite state and seeds available module task definitions. It does not initialize a project by treating these examples as approved customer data.

Use `intake.template.json` as the input shape for structured intake, `task.template.json` for a project-authored task, and `artifacts/lifecycle-artifact-input.template.json` for a requirements artifact. Replace every example identity/value with the selected project's reviewed scope and real source references before use. A null expected value is unresolved and cannot pass business validation.

`state/project-state.template.json` illustrates a generated projection, not authoritative mutable state. SQLite is authoritative; edit the project through runtime operations. No example approval, receipt, target identity or PASS is seeded. Environment configuration remains separate and credential-free.

Keep raw sources, authorized exports and evidence private to the selected workspace. Use immutable artifact/run IDs, preserve original failures and historical scope, and never infer configuration success from copied templates or local plans.
