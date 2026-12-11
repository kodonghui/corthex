# Front-end contract handoff

Before coding screens, resolve sources through stage settings, part, feature, aliases and custom IDs. Read approved items, refresh exports by truth direction, and read shared feature-cycle sources whole. Record location, checkpoint and revision or dated export. Reconcile 09 coverage; mockups are not contracts.

| Read | Compare and test before accepting implementation |
| --- | --- |
| 01 · CTX, TERM | Domain boundaries, roles, aggregate rules and glossary names; UI copy and code/model names, decisions and prohibited transitions |
| 02 · brief, REQ, POL | Goals, users, active scope, business rules, priority, feature status/dependencies, device/browser/accessibility and other non-functional requirements |
| 03 · FL | Entry, main and failure transitions, roles, back/exit and links; pin E2E assertions for touched transitions including new screens |
| 04 · SPEC | Each touched action and field, preconditions, business rules, exceptions and acceptance criteria; denied actions have the specified result and no prohibited changes to data |
| 05 · TBL / 06 · API | Relevant storage type, length, range, precision, nullability, enum, relation/default versus the client request/response property paths, examples, validation limits, permissions and error codes/messages. No storage-only fields in client data; never use SQL as a client contract |
| 07 · SCR | Match active and alternate addresses, router, role/access and shared shell exceptions; open every active route/alternate address to compare the shell, and check removed routes stay removed |
| 08 · SCR#state | Each applicable state, action, region with its interaction and component, copy table, required widths and presses; preserve kept behaviours on rework |
| 09 · approved design | Open the chosen interactive mockup's exact approved revision/link/export; read frozen tokens, resolver and mode files, shared frame and design policy, its approved rules and component list. Check layout, approved copy and component/spacing/token names and values against the design at supported widths. When the project skips 09, use the tokens and component list of the design policy's baseline, written and approved before the first screen is built. Use `tokens.py init` only when the approved baseline names the CORTHEX default and the base has not yet been initialized; never replace approved tokens |
| 10 · TASK | Agreed task scope, dependencies and done conditions; relate coverage to the touched task and its SPEC items |

Derive expectations from sources first. Explain skips/inapplicability. Name affected work for missing, stale, conflicting or unapproved inputs; ask before proceeding without them. Never resolve disagreements silently in code, substitute unapproved mockups/captures or mistake permission for approval. Follow owning-stage updates/checkpoints. Re-read changes; withdrawn checkpoints stop dependent work.

## Checks

- Against the mock API, assert client requests, validation boundaries, each applicable response/relevant named example, state and safe user-facing message. Verify real development/staging traffic and effects against the contract. Report mock-only and real-server agreement separately; backend-only tests do not establish client acceptance.
- Run stage 09's chosen interaction plan on implementation, adapting selectors/addresses without changing expectations. Compare renders at supported widths with the approved mockup. If 09 was skipped, derive the interaction plan from stage 08's definitions and compare with the approved screen specification and design policy baseline instead. Use project tokens/mode names; run `corthex-uxui` page/interaction and token checks. Preserve and rerun kept E2E cases on rework; stage 12 performs independent QA.
- Compare missing and unexpected fields/actions/transitions/responses/states/routes. Missing required items fail despite passing scenes; unreachable/unmeasured items are not run with a reason. Count screen types, routes, applicable states and API operations separately. Keep source and commit evidence per result.
- Run `corthex-screen`'s `scripts/coverage-check.py --development` on source-derived and observed inventories per its `references/screen-inputs.md`. Reconcile expectations independently; the script checks declared evidence and revisions, not actual reading or semantic correctness.

## Front-end PR evidence

Add a short source/revision inventory and per-item rows alongside the normal TASK and SPEC links. Illustrative excerpt:

| Source / revision | Expected item | Evidence on PR commit | Outcome |
| --- | --- | --- | --- |
| Approved glossary and flow, commit A | Order label (TERM-001), signed-in entry (FL-002) | Label/navigation E2E | pass |
| Approved API + screen, commit A | API-002#403 leads to SCR-002#permission, no change to order | Mock test and real staging request, state and data assertions | pass |
| Approved 09, export B / token commit A | Detail route (SCR-002) shares shell and matches approved mode, typography and layout | Render comparison, plan and token check | not run: preview unavailable |

Link the actual 09 artifact (or the documented skip and approved baseline), resolver, coverage report, deviation decisions and remaining checks. Visual measurements or generic server tests cannot cover missing rows. Backend-only tasks mark extra front-end inputs inapplicable, not screen coverage.
