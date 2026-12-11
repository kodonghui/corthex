# Front-end contract handoff

Before coding screens, resolve sources through stage settings, part, feature, aliases and custom IDs. Read approved items, refresh exports by truth direction, and read shared feature-cycle sources whole. Record location, checkpoint and revision or dated export. Reconcile mockup coverage; mockups are not contracts.

| Read | Compare and test before accepting implementation |
| --- | --- |
| `brief` | Approved goals, users and scope |
| `domain` · CTX, TERM | Domain boundaries, roles, aggregate rules and glossary names; UI copy and code/model names |
| `requirements` · REQ, POL | Business rules, priority, feature status/dependencies, non-functional requirements |
| `user-flow` · FL | Entry, main and failure transitions, roles, back/exit; pin E2E assertions for touched transitions |
| `wireframe` · SCR, SCR#state | Active and alternate addresses, router/access, shell exceptions; open every route and check removed routes stay removed; preserve structure and kept behaviours |
| `functional-spec` · SPEC | Each touched action and field, preconditions, rules, exceptions and criteria; denied actions have specified results and no prohibited data effects |
| `erd` · TBL / `api` · API | Storage type, length, range, precision, nullability, enum, relation/default versus client property paths, examples, validation, permissions and errors. No storage-only data in client |
| `integration` | Frozen pack, completed screen specification including response states, interaction/component and copy tables, widths/presses, and linked test drafts |
| `wbs` · TASK | Approved scope, dependencies, ownership/waves and done conditions; each screen task depends on its own approved mockup |
| `mockup` · approved design | Exact pressable revision, frozen tokens/modes, shared frame and design policy. If skipped, the integration-approved baseline and completed screens govern |

Derive expectations from sources first. Explain skips/inapplicability. Name affected work for missing, stale, conflicting or unapproved inputs; ask before proceeding without them. Never resolve disagreements silently in code, substitute unapproved mockups/captures or mistake permission for approval. Follow owning-stage updates/checkpoints. Re-read changes; withdrawn checkpoints stop dependent work.

## Checks

- Against the mock API, assert client requests, validation boundaries, each applicable response/relevant named example, state and safe user-facing message. Verify real development/staging traffic and effects against the contract. Report mock-only and real-server agreement separately; backend-only tests do not establish client acceptance.
- Run the mockup's chosen interaction plan on implementation, adapting selectors/addresses without changing expectations. Compare renders at supported widths with the approved mockup. If mockup was skipped, derive the interaction plan from the completed screen specification and compare with the approved screen specification and design policy baseline instead. Use project tokens/mode names; run `corthex-uxui` page/interaction and token checks. Preserve and rerun kept E2E cases on rework; stage `qa` performs independent QA.
- Compare missing and unexpected fields/actions/transitions/responses/states/routes. Missing required items fail despite passing scenes; unreachable/unmeasured items are not run with a reason. Count screen types, routes, applicable states and API operations separately. Keep source and commit evidence per result.
- Run `corthex-screen`'s `scripts/coverage-check.py --development` on source-derived and observed inventories per its `references/screen-inputs.md`. Reconcile expectations independently; the script checks declared evidence and revisions, not actual reading or semantic correctness.

## Front-end PR evidence

Add a short source/revision inventory and per-item rows alongside the normal TASK and SPEC links. Illustrative excerpt:

| Source / revision | Expected item | Evidence on PR commit | Outcome |
| --- | --- | --- | --- |
| Approved glossary and flow, commit A | Order label (TERM-001), signed-in entry (FL-002) | Label/navigation E2E | pass |
| Approved API + screen, commit A | API-002#403 leads to SCR-002#permission, no change to order | Mock test and real staging request, state and data assertions | pass |
| Approved mockup, export B / token commit A | Detail route (SCR-002) shares shell and matches approved mode, typography and layout | Render comparison, plan and token check | not run: preview unavailable |

Link the actual mockup artifact (or the documented skip and approved baseline), resolver, coverage report, deviation decisions and remaining checks. Visual measurements or generic server tests cannot cover missing rows. Backend-only tasks mark extra front-end inputs inapplicable, not screen coverage.
