# Task board

How stage `wbs` keeps the tasks on a board and the WBS file in line. With `truth: human`, the board leads and `wbs.md` is a refreshed list.

## GitHub Projects

- Each TASK is an issue in the product repository, titled with its ID first, such as "TASK-003 Create order endpoint". Its body names the SPEC, API, table and screen IDs it comes from or touches and its done condition, so the links survive outside the board.
- The project's fields hold the rest: Status (Todo, In progress, Done), the assignee as the owner, Estimate as a number and Depends on as a list of TASK IDs. Keep `Owns` as a text field listing the tables whose row-writing operations the task provides and the files it changes (for example `TBL-001, src/orders/create.ts`), or `none` for a task that owns no table or file. Keep `Wave` as a number field, a whole number starting at 0 for the contract pack. Find or agree the mapping of existing fields, or obtain approval to create the two fields, before relying on the board for the parallel task plan.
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

- Follow the `corthex` skill's `references/notion-database.md`. Create the inline task database first and keep only the review outline below it. Use one row per TASK, with the template's columns as properties (Owns as text and Wave as a number) and Status as a select. Use the shared default table columns. A separate board view can group tasks by Status.
- Never renumber or delete a row; mark a removed task as removed in its Status, with the date.
- If the task database has a last changed date property, follow the datetime rule in `corthex-record` (Records in Notion) on every row write.
- Run the Notion check before reporting the board as updated.

## Board and file

- With `truth: human`, refresh `wbs.md` from the board at each checkpoint: one row per task in the template's format, sorted by ID, starting with the board's link and the refresh time. In either board tool, read `Owns` and `Wave` from their actual board fields into the corresponding WBS columns; do not infer them from the dependencies, owner or issue title. Report missing fields or values as gaps, not as an empty ownership list or an approved plan: a missing wave is not wave 0. Resolve the gaps before approving the ownership and wave checks for parallel work.
- A task is done only when its done condition is met; for a task that touches an API operation, when every response the operation lists has a passing test. A card moved to Done by hand is a claim to check, not a result.
- With `truth: source`, change `wbs.md` first, then the board: write both fields for each changed task and compare both with the file when reading the board back. Report the board as updated only after you have read it back and verified the ownership and wave values.
