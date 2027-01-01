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

1. Read repository rules first, such as `AGENTS.md`, `CLAUDE.md` and `CONTRIBUTING.md`. Verify the route. Consult [branch rules](branch-rules.md) for PR operations.
2. Check the real repository root, branch, existing changes, concurrent work and each path's target.
3. Implement against the frozen contracts and task plan. Backend and independent shell work can overlap mockup; screen implementation waits for that screen's mockup approval, or uses the integration-approved screens and baseline for a documented skip. Mark unapproved inputs and reconcile a difference table at the checkpoint, updating the owning sources and tests before accepting dependent work. If the code needs a contract change, change the contract first (stage `erd` or `api`) and say so. Work that adds, removes, defers or changes an approved requirement, flow or spec row is a feature change: follow the `corthex` skill's change procedure, from stage `brief`.
4. Implement OpenAPI responses, schemas, error shape and codes in the back end. Log each error's `traceId`. Check the real `ErrorCode` export against OpenAPI in contract CI with `api-pages.py --error-enum` (stage `api`). Test on a development or staging server with a test account, never production. For Schemathesis, run `schemathesis run api/openapi.yaml --url <server> -H "Authorization: Bearer <test token>"`. For a back end that calls a service it does not control, read [outside-calls.md](outside-calls.md).
5. When the product calls an AI model's API itself, such as OpenAI's or Anthropic's, follow [ai-calls.md](ai-calls.md): where the key lives, how the client is built and tested, how a response is read, and what a change to a live AI service needs.
6. Before front-end coding, reconcile approved source revisions from brief through integration and mockup via [front-end.md](front-end.md). Never infer the contract from the mockup. Build each screen against the mock server first (stage `api`), show responses as the screen definition specifies, then switch to the real server. Before reworking a screen, list all its behaviours and pin the ones that stay with end-to-end tests using [interaction-walk.md](interaction-walk.md).
7. Write tests for each acceptance criterion the change touches. For a bug fix, write its regression test first and see it fail, as [bug-fix.md](bug-fix.md) says.
   When the change touches a pure calculation or a state-transition rule, also write at least one test that sweeps many input combinations from a fixed rule, such as every rounding remainder with every rate, every boundary value with every option, or every reachable state with every event. Compare each result with an expectation worked out separately from the implementation, or check rules that every result must satisfy. If inputs are random, fix the seed.
   For risky concurrency, delivery, idempotency, state-machine or permission rules, consider [formal verification](formal-verification.md) alongside tests. Record the property, model scope and evidence in the PR.
8. Apply [branch checks](branch-rules.md#before-opening-and-merging) before each push. Open against the approved base with TASK/SPEC IDs, tests and untested areas. Update affected usage, build and test documentation. Write new guides on request.
   For every pull request that changes a screen, have someone other than its maker try the changed screens before it is ready to merge. Give the tester their addresses and only the other inputs in [interaction-walk.md](interaction-walk.md); record on the pull request what they tried, expected, observed and did not try. A missing result leaves the pull request not ready to merge.
9. When a review finding or a bug is of a kind seen before, stop it at the strongest layer that can hold it and record that layer, as [bug-fix.md](bug-fix.md#a-mistake-seen-twice) says, instead of adding text.

## Checks

- The tests for the touched acceptance criteria pass.
- The touched operations' contract tests pass, as does the ErrorCode drift check. Record the tool, server and commit.
- Every response a touched operation lists has a passing test.
- Each touched operation is reported in two steps that do not imply each other: provided, when the back end passes its contract tests and a test for each response, and accepted, when the front end works against the real server and its screens pass.
- The diff and its commits contain only intended paths and no secrets. Record [branch evidence](branch-rules.md#before-opening-and-merging) and verify the user's release authorization when applicable.
- When the product calls an AI model's API, Git ignores `.env` (`git check-ignore -q .env`), neither `.env` nor `.env.example` sets a key and no front-end variable holds one (look at the names only and never print the values), and the tests pass with no key in the environment.
- Screen changes match their screen definitions, including the state each response leads to and what each region does when used. A reworked screen still does everything its list of behaviours marks as kept.
- For front-end work, the PR records the actual source revisions, approved mockup artifact and tokens used (or the documented skip, approved design policy baseline and its token files), and coverage evidence against the expected field/action/flow/response/state/route set; apply the checks in [front-end.md](front-end.md). Missing or stale evidence is not a pass.
- A screen-changing pull request has an independent try result recorded before it is ready to merge.
- A change to a live AI service checked the live version first, and has its regression run and its record.
- A bug fix has a regression test that failed before the fix and passes after it, each with its commit.

## Output template

```markdown
TASK-001 Create order endpoint (SPEC-001)

- Branches: example/app:feature/orders → example/app:main (CONTRIBUTING.md), `api/openapi.yaml`, base/head <full SHAs at opening>
- Implements API-001 as in api/openapi.yaml
- Contract tests: Schemathesis against staging, all checks passed for API-001 (commit <full SHA>)
- Tests: payment failure path (REQ-002)
- API-001: provided; not yet accepted, the checkout screen still uses the mock server
- Not tested: load
```

Add the [branch evidence](branch-rules.md#before-opening-and-merging) to the PR. For screen-changing work add the source/coverage and design comparison record in [front-end.md](front-end.md), with the actual PR commit. A task without screens records that the extra front-end inputs and checks do not apply.
