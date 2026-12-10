# Stage 10 · WBS

| Slot | This stage |
| --- | --- |
| Inputs | The functional spec (SPEC), the API contract (API) and the screen definitions (SCR); for screen tasks, user flows (FL), requirements (REQ), sitemap (SCR) and the approved stage 09 mockups, resolver and coverage evidence |
| Outputs | `wbs.md`, by default `docs/10-wbs/wbs.md`, or issues in the tracker: one TASK per small, testable slice of a SPEC row, such as one behaviour with its operation and tests, with the tables and files it owns, its dependencies, wave, owner and estimate |
| Human view | On a project on NEXUS, by default NEXUS's list of the tasks; otherwise by default a GitHub Projects board, or a Notion database, as set in `human`. See [task-board.md](task-board.md) |
| Sync | When the tracker is the truth, the file is a refreshed list. Every task links back to its SPEC IDs |
| Human checkpoints | The plan for the next iteration is agreed |
| Trace IDs | TASK-001… |

## Steps

1. Slice each SPEC row into tasks that one person can finish and test on their own. Slice by behaviour, through every layer one owner can take; the CRUD letters in the row's `Data` say what the slice covers, not one task per letter.
2. Add the API operations and screens each task touches.
   For screen tasks name their REQ/FL/SPEC, SCR routes and states, API responses, approved 09 link and token revision, shared-source dependencies and testable behaviour/visual acceptance conditions. Mock-server work can start without a built backend, not without its agreed contract or the task-plan checkpoint.
3. Before work runs in parallel, plan wave 0, the contract pack: the agreed schema and its migration, the API contract with its named examples, the mock server and shared fixtures. Later tasks build on the pack, not on another task's unfinished code.
4. Give each task an `Owns` list: the tables it writes and the files it changes. Build the CRUD matrix of tables and API operations from the spec's `Data` and the contract. A table that several tasks write gets one owner, who provides the writing operation, such as a create-version service, for the others to call; otherwise put its writers in different waves.
5. Mark the dependencies, then the owner and the estimate on the project's scale.
6. Group the tasks into waves: a wave holds tasks with no dependency between them and no owned table or file in common, and ends at a meeting point, an integration task that merges the wave and runs the contract tests. The longest chain of estimates bounds the finish; the widest wave bounds how many people or agents can work at once. Add a worker only while the plan gets shorter by more than the merge and review work it adds.

## Checks

- Every Must SPEC row has tasks.
- Every task has one owner and a done condition someone else can check.
- A task that touches an API operation is done only when every response the operation lists has a passing test, not only its success.
- The dependencies have no cycles.
- No two tasks in one wave own the same table or file, and every wave ends with an integration task.
- Each screen task names the approved design and touched coverage, and its done condition checks actual behaviour and design.

## Output template

```markdown
| ID | Task | From | Touches | Owns | Depends on | Wave | Owner | Estimate | Done when |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TASK-001 | Create order endpoint | SPEC-001 | API-001, TBL-001 | TBL-001, `src/orders/create.ts` | none | 1 | backend | 1 day | Contract tests pass and every response API-001 lists has a passing test |
```
