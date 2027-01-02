# Development (`development`)

| Slot | This stage |
| --- | --- |
| Inputs | Tasks (TASK), the frozen integration contract pack, functional spec (SPEC), API contract (API), schema (TBL); for front end, also domain/glossary (CTX, TERM), brief, requirements (REQ), policies (POL), flows (FL), sitemap (SCR), screen definitions (SCR states), approved stage `mockup` interactive mockups, frozen tokens/resolver, design policy and coverage evidence, or the approved baseline and documented skip when mockup is skipped |
| Outputs | Code and tests on a branch, in a pull request whose title or description names the TASK and SPEC IDs |
| Human view | Pull request review on the code host, by default GitHub; on a project on NEXUS, with the stage's record, talk and checkpoint in NEXUS |
| Sync | Update the sole task status from PR evidence. Done requires review, checks, merge and acceptance evidence. In Notion, create the database first, one row per pull request with only the review outline below. |
| Human checkpoints | Review approval and the merge, under the repository's own rules. A delegate can answer the review approval; the merge stays the user's unless their own words gave it to the delegate, and so does an approval that merges by itself, as with auto-merge |
| Trace IDs | No new IDs; pull requests and commits name TASK and SPEC IDs |

## Steps

1. Read `AGENTS.md`, `CLAUDE.md`, and `CONTRIBUTING.md` first. Consult [branch rules](branch-rules.md) for PR operations and verify routing. For gaps, see [conventions](conventions.md).
2. Check the real repository root, branch, changes, concurrent work and each path's target.
3. Build from frozen contracts and tasks. Backend and independent shell work can overlap mockup. Screens wait for mockup approval or use integration-approved screens and baseline on a documented skip. Mark unapproved inputs. At the checkpoint tabulate differences and update owning documents and tests before accepting dependent work. Report and make contract changes first in `erd` or `api`. Adding, removing, deferring or changing an approved requirement, flow or spec row is a feature change: follow the `corthex` skill's change procedure from `brief`.
4. Implement OpenAPI responses, schemas and error shapes/codes. Log each error's `traceId`. In contract CI, check the `ErrorCode` export against OpenAPI with `api-pages.py --error-enum` (stage `api`). Use a development or staging server and a test account, never production. Run `schemathesis run api/openapi.yaml --url <server> -H "Authorization: Bearer <test token>"`. For a back end that calls a service it does not control, read [outside-calls.md](outside-calls.md).
5. Model API calls follow [ai-calls.md](ai-calls.md) for keys, clients, responses, tests and live changes.
6. Apply [front-end.md](front-end.md) before coding. Reconcile approved revisions from brief through mockup and read contract sources. Show defined responses against the mock server (stage `api`), then switch to the real server. Before rework, list behaviours and pin kept ones with end-to-end tests ([interaction-walk.md](interaction-walk.md)).
7. Test each touched acceptance criterion. For a bug fix, see its regression test fail first ([bug-fix.md](bug-fix.md)).
   When the change touches a pure calculation or a state-transition rule, also write at least one test that sweeps many input combinations from a fixed rule, such as every rounding remainder with every rate, every boundary value with every option, or every reachable state with every event. Compare each result with an expectation worked out separately from the implementation, or check rules that every result must satisfy. If inputs are random, fix the seed.
   For risky concurrency, delivery, idempotency, state-machine or permission rules, consider [formal verification](formal-verification.md) alongside tests. Record the property, model scope and evidence in the PR.
8. Apply [branch checks](branch-rules.md#before-opening-and-merging) before each push. Open against the approved base with TASK/SPEC IDs, tests and untested areas. Update affected usage, build and test documentation. Write new guides on request.
   For every pull request that changes a screen, have someone other than its maker try the changed screens before it is ready to merge. Give the tester their addresses and only the other inputs in [interaction-walk.md](interaction-walk.md); record on the pull request what they tried, expected, observed and did not try. A missing result leaves the pull request not ready to merge.
9. Stop repeat findings and bugs at the strongest layer and record it, as [bug-fix.md](bug-fix.md#a-mistake-seen-twice) says, instead of adding text.
10. For work outside PR review, follow [Review before handover](#review-before-handover).

## Review before handover

- After tests pass, have an agent who did not build it review work outside PR review once before handover, including folder builds and feature additions. Skip [short-path bug fixes](bug-fix.md) and single copy or setting value edits.
- The session reporting to the user arranges review. Workers report independent review as pending.
- Begin with `Read '<absolute corthex skill directory>/references/worker.md' before anything else.` Give the original request, acceptance criteria, files to read, launch steps and ports. Omit the maker's conclusions and suspicions. Request up to ten findings, most severe first, with file, line, failure and whether and how reproduced. The reviewer reports without edits and stops only processes it starts.
- The maker verifies findings, fixes confirmed issues, reruns relevant tests and explains what remains. The same reviewer checks only confirmed [S1/S2](bug-fix.md#status-severity-and-priority) fixes once. Report anything left.
- Report agent review, human review still due, counts found and fixed, and reasons for anything left. If another agent is unavailable, report a maker-only check. The [hands-on screen walk](interaction-walk.md) needs its own tester.

## Checks

- Touched acceptance, response and contract tests pass, including the ErrorCode drift check. Record tool, server and commit.
- Report each operation as provided, when the back end passes its contract tests and tests for every listed response, and accepted, when the front end works against the real server and its screen checks pass.
- The diff and its commits contain only intended paths and no secrets. Record [branch evidence](branch-rules.md#before-opening-and-merging) and verify the user's release authorization when applicable.
- For model API calls, Git ignores `.env` (`git check-ignore -q .env`), no key is set in `.env`, `.env.example` or front-end variables, and tests pass without keys. Inspect names only.
- Screens match defined response states and region behaviours. Rework preserves kept behaviours.
- The PR records [actual front-end revisions, design and coverage](front-end.md), with approved mockup and tokens or the documented skip and approved design policy baseline. Missing or stale evidence fails.
- A screen-changing pull request has an independent try result recorded before it is ready to merge.
- A live AI service change checks the live version first and records its regression run.
- A bug fix records the failing and passing regression test with their commits.
- The handover records the [independent review](#review-before-handover) or why it was skipped or unavailable.

## Output template

```markdown
TASK-001 Create order endpoint (SPEC-001)

- Branches: example/app:feature/orders → example/app:main (CONTRIBUTING.md), `api/openapi.yaml`, base/head <full SHAs at opening>
- Implements API-001 as in api/openapi.yaml
- Contract tests: Schemathesis against staging, all checks passed for API-001 (commit <full SHA>)
- Tests: payment failure path (REQ-002)
- Handover review (when applicable): agent reviewed, human review due, two found, one fixed, one left (reason)
- API-001: provided; not yet accepted, the checkout screen still uses the mock server
- Not tested: load
```

Add [branch evidence](branch-rules.md#before-opening-and-merging) and, for screen changes, [source/coverage and design comparison](front-end.md) at the PR commit. Otherwise mark front-end inputs and checks inapplicable.
