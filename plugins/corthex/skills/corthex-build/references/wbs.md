# WBS (`wbs`)

| Slot | This stage |
| --- | --- |
| Inputs | The approved final functional spec case tables, integration CRUD matrix, write ownership, contract pack, functional spec (SPEC), API and IAPI operations, JOB definitions and screen specification. For screen tasks also wireframe, flows, requirements, baseline tokens and mockup dependencies |
| Outputs | `wbs.md`, by default `docs/wbs/wbs.md`, or issues in the tracker: one TASK per testable slice, with its SPEC links, touched operations, owned tables and files, dependencies, wave, owner, estimate, done condition and status. Record the slice unit and progress source above the table. |
| Human view | On a project on NEXUS, by default NEXUS's list of the tasks; otherwise by default a GitHub Projects board, or a Notion database, as set in `human`. See [task-board.md](task-board.md) |
| Sync | Follow `truth` for the only editable task list. Refresh its other views by TASK ID. Every task links back to its SPEC IDs. In Notion, create the inline database first with one row per TASK and keep only the review outline below it. For a new or adopted API view, use one WBS timeline over the shared API, IAPI and JOB database. Nest each directly delegated JOB under its 202 client API and each successor under its immediate predecessor. Keep the remaining jobs at the top level, including those started by synchronous APIs or IAPIs. Link each item to its implementation TASKs. See the [task board procedure](task-board.md). |
| Human checkpoints | Agree on the slice unit, progress source, owners and next iteration plan before work starts |
| Trace IDs | TASK-001… |

## Steps

1. Propose slices by behaviour across the layers one owner can finish and test. Use `Data` for coverage. At the WBS checkpoint record `behaviour` (default) or `operation` and the progress source in the plan and decision log. Put the decision ID and date in `stages.wbs.note`. Keep the existing plan and source for an ongoing project until it agrees to change.

   By operation, assign one backend implementation TASK per API or IAPI to the owning behaviour's agreed assignee. Give each calling screen its own front-end TASK per operation. Record a non-screen consumer in its calling task. With no screen, omit the front-end task and say why. Where the plan lacks an assignee, settle it before approval. For a solo operation without a declared owner, assign its backend TASK directly.

   In either plan give each JOB a separate implementation TASK, including each successor even when it has the same owner. Assign separate testable tasks for in-request audit work, notification delivery and client-only behaviour where they have no operation of their own. Link shared implementation tasks from every caller. Keep contract preparation, integration and implementation tasks distinct.
2. List the API, IAPI, JOB and screen IDs each task touches. Put its SPEC IDs in `From`. Keep runtime triggers separate from implementation dependencies.
   For screen tasks name their REQ/FL/SPEC, SCR routes and states, API responses, the dependency on that screen's mockup approval and token revision (or the integration-approved baseline and screen specification for an explicit skip), shared-source dependencies and testable behaviour/visual acceptance conditions. Mock-server work can start without a built backend, not without its agreed contract or the task-plan checkpoint.
3. Reference the integration-frozen contract pack as wave 0; do not rebuild contracts in WBS. Later tasks depend on the pack's closing task, not on another task's unfinished code. After WBS approval, backend work may start alongside mockup; common shell work follows the approved baseline. Screen tasks wait for the corresponding mockup checkpoint, recorded in their dependencies; an explicit mockup skip uses the approved integration screens and baseline.
4. Give each task an `Owns` list: the tables whose row-writing operations it provides and the files it changes (`none` when it owns neither); the contract pack owns the migration files, not the row-writing operations. Allocate tasks using the integration-frozen CRUD matrix and write ownership; send changes back through integration. When several tasks need writes to a table, give its writing operation, such as a create-version service, to one owning task; its callers list the table in `Touches` only and depend on the owning task. If they cannot share a writing operation, each direct writer lists the table in `Owns` and runs in a different wave.
5. Mark the dependencies, then the owner and the estimate on the project's scale. Resolve the owning SPEC to one actual assignee in the agreed plan. A trace ID is never an assignee.
6. Group the tasks into waves: tasks that run in parallel in a wave have no dependency between them and no owned table or file in common. Close each wave with an integration task in that wave that depends on its work, merges it and runs checks (schema rebuild and contract examples against the mock server in wave 0; contract tests on the built implementation in later waves). Tasks in the next wave depend on this closing task; exclude it from the parallel width. The longest chain of estimates bounds the finish; the widest parallel group bounds how many people or agents can work at once. Add a worker only while the plan gets shorter by more than the merge and review work it adds.
   Before adding a worker, look at the last ten or more merged pull requests or closed tasks. With fewer, use what there is and mark the wait as a guess. Separate time spent working from time spent waiting for a review, an answer or a merge. If most of the time goes to waiting for one person or check, adding workers can lengthen that queue. Plan for the wait first and start fewer tasks at once. If two owners must settle an interface together, give it a task with an end date and a test, such as the receiving owner running the agreed example without help.

## Checks

- In a new or adopted plan, every active SPEC and every API, IAPI and JOB in scope has an implementation TASK. Verify each calling screen, internal behaviour and job separately. List deferred or excluded work with its decision. Check that the recorded unit and progress source agree with the board. For an existing plan, use its agreed coverage until the team adopts the new workflow.
- Every task has one owner and a done condition someone else can check. Verify the owner and planned dates on every scheduled item, including JOB sub-items. Check each job's success, retries, duplicate handling and terminal failure. Verify HTTP responses only for operations.
- A task that touches an API operation is done only when every response the operation lists has a passing test, not only its success.
- The dependencies have no cycles.
- No two parallel tasks in a wave depend on each other or own the same table or file; the contract pack may follow dependency order. Every wave ends with an integration task in the same wave, depending on its work and required by the next wave, not counted in the parallel width.
- Each screen task names its screen's mockup approval dependency and touched coverage, and its done condition checks actual behaviour and design.

## Output template

Use the agreed unit above the table. Name the board as the source for `truth: human` and `Progress source: wbs.md (truth: source)` for a file-owned plan. For a file-owned plan using a timeline, append `Plan` after `Status`. Write each scheduled TASK's inclusive range as `YYYY-MM-DD..YYYY-MM-DD`. Keep this column optional for plans without a timeline.

```markdown
Slice unit: behaviour
Progress source: task board (truth: human)

| ID | Task | From | Touches | Owns | Depends on | Wave | Owner | Estimate | Done when | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TASK-001 | Prepare contract pack | SPEC-001 | API-001, TBL-001 | `migrations/001_orders.sql`, `openapi.yaml`, `mock/orders.json`, `fixtures/orders.json` | none | 0 | backend | 1 day | Contract pack files are ready for integration | Not started |
| TASK-002 | Integrate contract pack | SPEC-001 | API-001, TBL-001 | none | TASK-001 | 0 | backend | 1 hour | Schema rebuilds and the contract examples and fixtures pass against the mock server | Not started |
| TASK-003 | Create order endpoint | SPEC-001 | API-001, TBL-001 | TBL-001, `src/orders/create.ts` | TASK-001, TASK-002 | 1 | backend | 1 day | Contract tests pass and every response API-001 lists has a passing test | Not started |
| TASK-004 | Integrate wave 1 | SPEC-001 | API-001, TBL-001 | none | TASK-003 | 1 | backend | 1 hour | Merged wave passes the contract tests | Not started |
```
