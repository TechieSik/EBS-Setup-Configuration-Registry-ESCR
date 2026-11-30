# Procurement Contracts V4 review

The Configuration Workbook POC V4 is the operational baseline for this module. BR100 supplies functional design and traceability. Oracle EBS articles supply product and interface guidance. Changes to the reviewed workbook require reconciliation before rebuilding the catalog or planning a target change.

| Decision | Authoritative source |
| --- | --- |
| Task ID, name, applicability and detail tab | V4 Setup Tracker, rows 6–29 |
| Task order | V4 Setup Tracker column F and task details. Explicit task dependencies take precedence. Tracker order resolves ties. Target-specific and conditional prerequisites remain part of the review. |
| Desired inputs | Column D of each corresponding V4 detail tab. Preserve field IDs, blanks and applicability. The local review project holds these values. |
| How to perform the setup | V4 Setup Tracker columns L–N record the API flag, routine and execution route. The task procedure carries the reviewed route and any manual override. |
| Design traceability | BR100 Contract Setups rows 3–19 and the referenced step tabs. The catalog records split, supplementary, adapted and V4-only tasks. |
| Reusable script patterns | The installed Migration Assistance and EBS Utilities skills. See [script routing](script-routing.md) for the task handoffs and checks. |
| Oracle product guidance | [Article links](product-guidance.md) and the [structured article index](article-index.json). |

## Review the workflow

Open Workflows in project `pc-v4-review` and select a task to see its V4 source row, dependencies, BR100 reference, inputs, and API or manual route. Record decisions in the local task review. All 24 V4 tasks entered the project with workbook status Open.

- The request group and program membership (`OKC46`) precede responsibility configuration (`OKC32`) and the user grant (`OKC01`). BR100 records the group under PC-17.
- Document sequence and category (`OKC02`, `OKC03`) precede their assignment (`OKC04`). CRM resources (`OKC40`) precede their group membership (`OKC41`).
- AME conditions and rules (`OKC23`, `OKC24`) use the manual route recorded in V4 despite the API flags. Verify the scope of profile assignments (`OKC05`), AME policies (`OKC43`) and concurrent schedules (`OKC25`) before accepting the applicable design decisions.

The [module registry](../../../../knowledge/modules.json) points to the [task catalog](../../../../knowledge/setup-task-catalog/pc-tasks.json), [hierarchy](../../../../knowledge/setup-task-catalog/effective/pc-hierarchy.json), [task sequence](../../../../knowledge/setup-task-catalog/effective/pc-task-sequence.json), and [BR100 crosswalk](../../../../knowledge/setup-task-catalog/pc-source-mapping.json). This project is scoped to workbook review. Any EBS execution needs a designated target, verified route, reviewed payload and separate approval.

## Recreate the local review

From the EBS registry directory, use Python 3.11 or later.

```powershell
python .\scripts\escr.py build-pc-review --configuration '<path-to-configuration-v4.xlsx>' --br100 '<path-to-br100.xlsx>'
python .\scripts\check_registry.py
.\Start-Console.ps1 -Project pc-v4-review
```

Open [PC V4 Workflows](http://127.0.0.1:4327/?project_id=pc-v4-review#workflows). The builder verifies the reviewed workbook hashes and preserves a project that has diverged from the source import.
