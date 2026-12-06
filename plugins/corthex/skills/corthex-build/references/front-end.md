# Front-end contract handoff

Read this for new and reworked screens in stage 11. Before coding, resolve the actual product sources via the configured stage settings, part, feature, repository aliases and custom trace ID formats. Read the relevant approved items and refresh human-view exports according to the truth direction. In a feature cycle read shared sources whole. Record the source location, applicable checkpoint and exact revision or dated export. Reconcile with the stage 09 input/coverage evidence, rather than trusting the mockup as the contract.

| Read | Compare and test before accepting implementation |
| --- | --- |
| 01 · CTX, TERM | Domain boundaries, roles, aggregate rules and glossary names; UI copy and code/model names, decisions and prohibited transitions |
| 02 · REQ | Active scope, priority, feature status and dependencies, device/browser/accessibility and other non-functional requirements |
| 03 · FL | Entry, main and failure transitions, roles, back/exit and links; pin E2E assertions for touched transitions including new screens |
| 04 · SPEC | Each touched action and field, preconditions, business rules, exceptions and acceptance criteria; denied actions have the specified result and no prohibited changes to data |
| 05 · TBL / 06 · API | Relevant storage type, length, range, precision, nullability, enum, relation/default versus the client request/response property paths, examples, validation limits, permissions and error codes/messages. No storage-only fields in client data; never use SQL as a client contract |
| 07 · SCR | Match active and alternate addresses, router, role/access and shared shell exceptions; open every active route/alternate address to compare the shell, and check removed routes stay removed |
| 08 · SCR#state | Each applicable state, action, region and its interaction, required widths and presses; preserve kept behaviours on rework |
| 09 · approved design | Open the chosen interactive mockup's exact approved revision/link/export; read frozen tokens, resolver and mode files, shared frame and approved design policy if one exists. Check layout, approved copy and component/spacing/token names and values against the design at supported widths |
| 10 · TASK | Agreed task scope, dependencies and done conditions; relate coverage to the touched task and its SPEC items |

Draw the expected set from the actual sources first. If a source is inapplicable or explicitly skipped, record why; if missing, stale, contradictory or unapproved, ask whether to continue without it and name the affected work. Do not silently resolve a disagreement in code, substitute an unapproved mockup/capture, or treat permission to continue as approval. Follow the owning stage's update and checkpoint procedure. Re-read changed inputs and check their effects; a withdrawn checkpoint stops dependent work.

## Checks

- Build against the mock API, asserting client requests, validation boundaries, each applicable operation response and relevant named example, state and safe user-facing message. Verify real development/staging traffic and effects against the actual contract. Report mock-only and real-server agreement separately, not a backend-only test as client acceptance.
- Run the chosen stage 09 interaction plan on the implementation; adapt selectors and addresses when necessary without changing the agreed expectations. Compare render and responsive widths against the approved mockup, use the project's tokens and mode names, and run the `corthex-uxui` page/interaction checks and token check. Preserve and rerun kept E2E cases when reworking. Stage 12 still performs its own independent QA.
- Compare expected minus observed and unexpected observed fields/actions/transitions/responses/states/routes. An absent required item is a failure even when every supplied scene passes. Unreachable or unmeasured items are not run with a reason, not a pass. Report counts separately for screen types, routes, applicable states and API operations, not a single inflated score. Keep source and commit evidence for each result.
- Run the `corthex-screen` skill's `scripts/coverage-check.py --development` on the source-derived and observed inventories in the form its `references/screen-inputs.md` describes. Reconcile the expected set independently; the script checks declared evidence and revisions, not whether the agent really read the sources or the UI is correct.

## Front-end PR evidence

Add a short source/revision inventory and per-item rows alongside the normal TASK and SPEC links. Illustrative excerpt:

| Source / revision | Expected item | Evidence on PR commit | Outcome |
| --- | --- | --- | --- |
| Approved glossary and flow, commit A | Order label (TERM-001), signed-in entry (FL-002) | Label/navigation E2E | pass |
| Approved API + screen, commit A | API-002#403 leads to SCR-002#permission, no change to order | Mock test and real staging request, state and data assertions | pass |
| Approved 09, export B / token commit A | Detail route (SCR-002) shares shell and matches approved mode, typography and layout | Render comparison, plan and token check | not run: preview unavailable |

Link the actual 09 artifact, resolver and coverage report. Record deviations, their decisions and remaining checks; do not let a passing visual measurement or generic server test cover the missing row. For a backend-only task the extra front-end inputs are inapplicable, not evidence of screen coverage.
