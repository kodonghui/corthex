# Task board

How stage `wbs` keeps the tasks on a board and the WBS file in line. With `truth: human`, the board leads and `wbs.md` is a refreshed list.

## Implementation progress

Keep exactly one editable owner and implementation status per TASK. Follow the WBS `truth`. A board can be the task database shown from an API page. Show the same tasks on specification pages, operation and job rows and the PM board by relation, rollup, linked view or link. Do not copy editable status fields. Keep contract status, SPEC lifecycle, PR state, QA results and stage checkpoints separate.

For new or adopted plans, use Not started, In progress, In review and Done. Start work to enter In progress. Submit it for review to enter In review. Send requested changes back to In progress. Before Done, verify that the acceptance evidence meets the done condition and that review, applicable checks and merge passed. For work without a pull request, use the agreed acceptance evidence. Preserve removal and deferral records outside the active workflow.

For an existing board, keep its current fields and source until the team agrees to adopt this workflow. At adoption, agree on the mapping before changing its schema. Map Todo to Not started. Keep existing In progress and Done claims for verification. With no In review option, report the missing state and link the review evidence. Never infer approval or change historical statuses in bulk.

## GitHub Projects

- Each TASK is an issue in the product repository, titled with its ID first, such as "TASK-003 Create order endpoint". Its body names the SPEC, API, table and screen IDs it comes from or touches and its done condition, so the links survive outside the board.
- The project's fields hold Status, the assignee as the owner, Estimate as a number and Depends on as a list of TASK IDs. For a new or adopted board use Not started, In progress, In review and Done. Keep `Owns` as a text field listing the tables whose row-writing operations the task provides and the files it changes (for example `TBL-001, src/orders/create.ts`), or `none` for a task that owns no table or file. Keep `Wave` as a number field, a whole number starting at 0 for the contract pack. Find or agree the mapping of existing fields, or obtain approval to create the two fields, before relying on the board for the parallel task plan.
- The AI uses `gh`, whose token needs the `project` scope: `gh auth refresh -s project`. The GitHub MCP server can do the same where its `projects` toolset is turned on; it is not on by default.
- List the issues you are about to create, and ask before you create many at once or assign people, since assignees and watchers are notified.

| To | Command |
| --- | --- |
| Find the field and option IDs | `gh project field-list <number> --owner <owner> --format json` |
| Find the project's ID | `gh project view <number> --owner <owner> --format json` |
| Add an issue to the project | `gh project item-add <number> --owner <owner> --url <issue URL> --format json`, which returns the item's ID |
| Set one field of an item | `gh project item-edit --id <item> --project-id <project> --field-id <field>` with `--single-select-option-id`, `--number`, `--text` or `--date` |
| Read the board | `gh project item-list <number> --owner <owner> --format json --limit 1000` |

`item-edit` sets one field per call; use `--text` for Owns and `--number` for Wave.

## Notion database

- Follow the `corthex` skill's `references/notion-database.md`. Create the inline task database first and keep only the review outline below it. Use one row per TASK, with Owns as text and Wave as a number. On a new or adopted board use the template's columns as properties and Status as a select with the four implementation values. Use the shared default table columns for a new view. A separate board view can group tasks by Status.

For a new or adopted view, use the API stage's data source for one WBS timeline covering API, IAPI and JOB rows. Show nested sub-items and include parents and sub-items. Link the timeline from the WBS plan. Keep the PM board on the original TASKs.

Use `Plan` (`계획 기간`) for each TASK's agreed implementation dates. Follow the WBS source of truth. For `truth: source` update the task table in the WBS file first. For `truth: human` edit the task board first. Refresh the other view by TASK ID. Use the existing date property by ID when adopting the timeline. Verify both dates and their order.

Link each item to its own implementation TASKs. Show TASK ID, owner and status together for each task, in a linked view or using a formula that returns all three values per task. Set the item's `Plan` date range from the earliest start to the latest finish among its own active implementation tasks. Set the range once their dates are complete. Never infer dates from an estimate, a wave or a job schedule. Keep task dates and owners empty during contract preparation until the tasks exist.

In the WBS timeline use the item's `Plan` date, Nested in toggle, and Parents and sub-items. Check the unfiltered rows and the expanded timeline against the approved scope. Verify date ranges, owners and TASK links after sync. Report missing data or an inaccessible view before claiming timeline coverage.

- Never renumber or delete a task. For new boards and boards adopting this workflow, use a separate `Lifecycle` select (active, removed, deferred). Read it before Status and show only active tasks in progress views. Start new tasks as active. Report missing or conflicting markers in those boards as unchecked and exclude those tasks from the active counts until resolved. Keep each inactive task's ID, decision and date. For other boards, continue to use their current removal and deferral markers. Export inactive rows with `removed` or `deferred` in the WBS Status column and keep their decision and date in the history.
- If the task database has a last changed date property, follow the datetime rule in `corthex-record` (Records in Notion) on every row write.
- Run the Notion check before reporting the board as updated.

## Board and file

- With `truth: human`, refresh `wbs.md` from the board at each checkpoint: one row per task in the agreed format, sorted by ID, starting with the board's link and the refresh time. Include its latest edit time. For a new or adopted plan, export English `Status` values using the template. In a Korean view use 시작 전, 진행 중, 검토 중 and 완료 in the same order. In either board tool, read `Owns` and `Wave` from their actual board fields into the corresponding WBS columns; do not infer them from the dependencies, owner or issue title. Report missing fields or values as gaps, not as an empty ownership list or an approved plan: a missing wave is not wave 0. Resolve the gaps before approving the ownership and wave checks for parallel work.
- A task is done only when its done condition is met; for a task that touches an API operation, when every response the operation lists has a passing test. A card moved to Done by hand is a claim to check, not a result. Read Owner and Status by TASK ID in the same direction as Owns and Wave. Compare the saved values and links after each sync. Report conflicts before overwriting either side.
- With `truth: source`, change `wbs.md` first, then the board: write both fields for each changed task and compare both with the file when reading the board back. Report the board as updated only after you have read it back and verified the ownership and wave values.

## Operation view example

Use a TASK relation for backend work and a separate relation for screen tasks. Show each task with its owner and status. Keep the contract status generated from OpenAPI.

| Item | Contract status | Backend task / owner / status | Screen tasks / owner / status |
| --- | --- | --- | --- |
| API-101 | Reviewed | TASK-401 / BE-A / In review | SCR-401 · TASK-402 / FE-A / In progress, SCR-402 · TASK-403 / FE-B / Not started |
| IAPI-201 | Reviewed | TASK-404 / BE-B / Done | No screen. The order service calls this operation. |
| JOB-301 | | TASK-406 / BE-D / In progress | No screen. |

The PM board groups the same tasks by implementation status. Include the audit task (TASK-405) and the receipt job (TASK-406) even though neither owns a screen operation. A date filter for upcoming work is optional. Read the unfiltered task list for coverage. Keep each screen linked to its TASK with that task's owner and status together.

## WBS timeline example

This view uses the audio export example from the API stage's output template.

| ID | Name | Tags | Method | Path | Parent | Implementation TASK / owner / status | Plan |
| --- | --- | --- | --- | --- | --- | --- | --- |
| API-510 | Approve recording | Synchronous API | POST | /recordings/{id}/approve | | TASK-810 / BE-A / Done | 2027-01-04..2027-01-05 |
| API-511 | Request export | Asynchronous request | POST | /recordings/{id}/exports | | TASK-811 / BE-B / In review | 2027-01-05..2027-01-06 |
| JOB-611 | Render audio | Background job (JOB) | | | API-511 | TASK-821 / BE-C / In progress | 2027-01-06..2027-01-07 |
| JOB-612 | Verify audio | Background job (JOB) | | | JOB-611 | TASK-822 / BE-D / Not started | 2027-01-07..2027-01-08 |
| JOB-613 | Index export | Background job (JOB) | | | JOB-612 | TASK-823 / BE-E / Not started | 2027-01-08..2027-01-09 |
| API-512 | Retry export | Asynchronous request | POST | /exports/{id}/retry | | TASK-812 / BE-B / In progress | 2027-01-06..2027-01-07 |
| API-513 | Read status | Synchronous API | GET | /exports/{id} | | TASK-813 / BE-A / Done | 2027-01-05..2027-01-06 |
| IAPI-710 | Check rights | Server-to-server API, Synchronous API | GET | /rights/{id} | | TASK-830 / BE-F / Done | 2027-01-04..2027-01-05 |
| JOB-610 | Check readiness | Background job (JOB) | | | | TASK-820 / BE-A / Done | 2027-01-04..2027-01-05 |

The export request lists IAPI-710 in Called APIs and external services. The render job lists both API-512 and API-511 in Callers and triggers. Only API-511 is its parent. Each job has its own implementation task. The table shows backend assignments. Linked screen tasks keep their own owners and statuses.
