# Front-end contract handoff

Before coding new or reworked screens, resolve actual sources through stage settings, part, feature, repository aliases and custom trace ID formats. Read relevant approved items, refresh human-view exports by truth direction, and read shared feature-cycle sources whole. Record location, applicable checkpoint and exact revision or dated export. Reconcile with stage 09 coverage; the mockup is not the contract.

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

Derive expectations from actual sources first. Explain skipped/inapplicable sources. For missing, stale, contradictory or unapproved inputs, ask before continuing without them and name affected work. Never silently resolve disagreements in code, substitute unapproved mockups/captures or mistake permission for approval. Follow the owning stage's update and checkpoint procedure. Re-read changed inputs and assess effects; withdrawn checkpoints stop dependent work.

## Checks

- Against the mock API, assert client requests, validation boundaries, each applicable response/relevant named example, state and safe user-facing message. Verify real development/staging traffic and effects against the contract. Report mock-only and real-server agreement separately; backend-only tests do not establish client acceptance.
- Run stage 09's chosen interaction plan on implementation, adapting selectors/addresses without changing expectations. Compare renders at supported widths with the approved mockup. Use project tokens/mode names; run `corthex-uxui` page/interaction and token checks. Preserve and rerun kept E2E cases on rework; stage 12 performs independent QA.
- Compare missing and unexpected fields/actions/transitions/responses/states/routes. Missing required items fail despite passing scenes; unreachable/unmeasured items are not run with a reason. Count screen types, routes, applicable states and API operations separately. Keep source and commit evidence per result.
- Run `corthex-screen`'s `scripts/coverage-check.py --development` on source-derived and observed inventories per its `references/screen-inputs.md`. Reconcile expectations independently; the script checks declared evidence and revisions, not actual reading or semantic correctness.

## Front-end PR evidence

Add a short source/revision inventory and per-item rows alongside the normal TASK and SPEC links. Illustrative excerpt:

| Source / revision | Expected item | Evidence on PR commit | Outcome |
| --- | --- | --- | --- |
| Approved glossary and flow, commit A | Order label (TERM-001), signed-in entry (FL-002) | Label/navigation E2E | pass |
| Approved API + screen, commit A | API-002#403 leads to SCR-002#permission, no change to order | Mock test and real staging request, state and data assertions | pass |
| Approved 09, export B / token commit A | Detail route (SCR-002) shares shell and matches approved mode, typography and layout | Render comparison, plan and token check | not run: preview unavailable |

Link the actual 09 artifact, resolver, coverage report, deviation decisions and remaining checks. Visual measurements or generic server tests cannot cover missing rows. Backend-only tasks mark extra front-end inputs inapplicable, not screen coverage.
