# Stage 10 · WBS

| Slot | This stage |
| --- | --- |
| Inputs | The functional spec (SPEC), the API contract (API) and the screen definitions (SCR); for screen tasks, user flows (FL), requirements (REQ), sitemap (SCR) and the approved stage 09 mockups, resolver and coverage evidence |
| Outputs | `wbs.md`, by default `docs/10-wbs/wbs.md`, or issues in the tracker: one TASK per small, testable slice, such as one create, read, update or delete operation of one SPEC row, with its dependencies, owner and estimate |
| Human view | On a project on NEXUS, by default NEXUS's list of the tasks; otherwise by default a GitHub Projects board, or a Notion database, as set in `human`. See [task-board.md](task-board.md) |
| Sync | When the tracker is the truth, the file is a refreshed list. Every task links back to its SPEC IDs |
| Human checkpoints | The plan for the next iteration is agreed |
| Trace IDs | TASK-001… |

## Steps

1. Slice each SPEC row into tasks that one person can finish and test on their own.
2. Add the API operations and screens each task touches.
   For screen tasks name their REQ/FL/SPEC, SCR routes and states, API responses, approved 09 link and token revision, shared-source dependencies and testable behaviour/visual acceptance conditions. Mock-server work can start without a built backend, not without its agreed contract or the task-plan checkpoint.
3. Mark the dependencies, then the owner and the estimate on the project's scale.

## Checks

- Every Must SPEC row has tasks.
- Every task has one owner and a done condition someone else can check.
- A task that touches an API operation is done only when every response the operation lists has a passing test, not only its success.
- The dependencies have no cycles.
- Each screen task names the approved design and touched coverage, and its done condition checks actual behaviour and design.

## Output template

```markdown
| ID | Task | From | Touches | Depends on | Owner | Estimate | Done when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TASK-001 | Create order endpoint | SPEC-001 | API-001, TBL-001 | none | backend | 1 day | Contract tests pass and every response API-001 lists has a passing test |
```
