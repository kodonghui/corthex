# WBS (`wbs`)

| Slot | This stage |
| --- | --- |
| Inputs | The approved final functional spec case tables, integration CRUD matrix, write ownership, contract pack, functional spec (SPEC), API and screen specification. For screen tasks also wireframe, flows, requirements, baseline tokens and mockup dependencies |
| Outputs | `wbs.md`, by default `docs/wbs/wbs.md`, or issues in the tracker: one TASK per small, testable slice of a SPEC row, such as one behaviour with its operation and tests, with the tables and files it owns, its dependencies, wave, owner and estimate |
| Human view | On a project on NEXUS, by default NEXUS's list of the tasks; otherwise by default a GitHub Projects board, or a Notion database, as set in `human`. See [task-board.md](task-board.md) |
| Sync | When the tracker is the truth, the file is a refreshed list. Every task links back to its SPEC IDs. In Notion, create the inline database first with one row per TASK and keep only the review outline below it. See the [task board procedure](task-board.md). |
| Human checkpoints | The plan for the next iteration is agreed |
| Trace IDs | TASK-001… |

## Steps

1. Slice each SPEC row into tasks that one person can finish and test on their own. Slice by behaviour, through every layer one owner can take; the CRUD letters in the row's `Data` say what the slice covers, not one task per letter.
2. Add the API operations and screens each task touches.
   For screen tasks name their REQ/FL/SPEC, SCR routes and states, API responses, the dependency on that screen's mockup approval and token revision (or the integration-approved baseline and screen specification for an explicit skip), shared-source dependencies and testable behaviour/visual acceptance conditions. Mock-server work can start without a built backend, not without its agreed contract or the task-plan checkpoint.
3. Reference the integration-frozen contract pack as wave 0; do not rebuild contracts in WBS. Later tasks depend on the pack's closing task, not on another task's unfinished code. After WBS approval, backend work may start alongside mockup; common shell work follows the approved baseline. Screen tasks wait for the corresponding mockup checkpoint, recorded in their dependencies; an explicit mockup skip uses the approved integration screens and baseline.
4. Give each task an `Owns` list: the tables whose row-writing operations it provides and the files it changes (`none` when it owns neither); the contract pack owns the migration files, not the row-writing operations. Allocate tasks using the integration-frozen CRUD matrix and write ownership; send changes back through integration. When several tasks need writes to a table, give its writing operation, such as a create-version service, to one owning task; its callers list the table in `Touches` only and depend on the owning task. If they cannot share a writing operation, each direct writer lists the table in `Owns` and runs in a different wave.
5. Mark the dependencies, then the owner and the estimate on the project's scale.
6. Group the tasks into waves: tasks that run in parallel in a wave have no dependency between them and no owned table or file in common. Close each wave with an integration task in that wave that depends on its work, merges it and runs checks (schema rebuild and contract examples against the mock server in wave 0; contract tests on the built implementation in later waves). Tasks in the next wave depend on this closing task; exclude it from the parallel width. The longest chain of estimates bounds the finish; the widest parallel group bounds how many people or agents can work at once. Add a worker only while the plan gets shorter by more than the merge and review work it adds.

## Checks

- Every Must SPEC row has tasks.
- Every task has one owner and a done condition someone else can check.
- A task that touches an API operation is done only when every response the operation lists has a passing test, not only its success.
- The dependencies have no cycles.
- No two parallel tasks in a wave depend on each other or own the same table or file; the contract pack may follow dependency order. Every wave ends with an integration task in the same wave, depending on its work and required by the next wave, not counted in the parallel width.
- Each screen task names its screen's mockup approval dependency and touched coverage, and its done condition checks actual behaviour and design.

## Output template

```markdown
| ID | Task | From | Touches | Owns | Depends on | Wave | Owner | Estimate | Done when |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TASK-001 | Prepare contract pack | SPEC-001 | API-001, TBL-001 | `migrations/001_orders.sql`, `openapi.yaml`, `mock/orders.json`, `fixtures/orders.json` | none | 0 | backend | 1 day | Contract pack files are ready for integration |
| TASK-002 | Integrate contract pack | SPEC-001 | API-001, TBL-001 | none | TASK-001 | 0 | backend | 1 hour | Schema rebuilds and the contract examples and fixtures pass against the mock server |
| TASK-003 | Create order endpoint | SPEC-001 | API-001, TBL-001 | TBL-001, `src/orders/create.ts` | TASK-001, TASK-002 | 1 | backend | 1 day | Contract tests pass and every response API-001 lists has a passing test |
| TASK-004 | Integrate wave 1 | SPEC-001 | API-001, TBL-001 | none | TASK-003 | 1 | backend | 1 hour | Merged wave passes the contract tests |
```
