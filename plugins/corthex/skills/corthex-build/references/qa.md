# QA (`qa`)

| Slot | This stage |
| --- | --- |
| Inputs | Integration QA case drafts, completed screen specification and frozen tokens; flows (FL), spec acceptance criteria (SPEC), API/IAPI responses, errors and JOB outcomes, screen states (SCR), non-functional requirements (REQ), active policies (POL) |
| Outputs | By default `docs/qa/` holds `test-plan.md`, with TC IDs mapped to FL, SPEC, API responses, SCR, non-functional REQ and applicable POL; `bugs/`, with one Markdown file per BUG; `runs/`, with walk reports, release gate reports and after-release records; and `verify/`, with the verification runbook. Keep contract tests, API tests that fire every listed response (by default in `tests/api/`) and pinned end-to-end tests in the repository |
| Human view | On a project on NEXUS, by default NEXUS's list of the cases and bugs; otherwise the test plan, test and run reports and bug files in the repository, as set in `human` |
| Sync | Test runs update the plan. Bugs link the TC, SCR, SPEC, API response and applicable POL. Read the plan and bugs for the release gate. In Notion, create the database first, a row per case or bug with evidence and only the review outline below. |
| Human checkpoints | The go/no-go release decision after the release gate, with its known risks and recorded waivers. The user answers it, whatever `checkpoints` says |
| Trace IDs | TC-001…, BUG-001…; a case names the responses and states it checks, such as `API-001#401` and `SCR-002#permission` |

## Steps

1. Derive cases from flows and acceptance criteria; reuse the named cases in the integration-approved final functional spec and test interrupted service-flow handoffs (failure, timeout or missing response). Name each stage `user-flow` flow arrow (transition) by its flow and connected steps. Cover every transition in the run list and add failure transitions for risky states. Use a pairwise table for role, device, permission, network and sign-in states rather than a path for each combination. Use three-way combinations only in gate areas.
2. Add a case for each response in the API contract, such as `API-001#401`, and for each screen state, such as `SCR-002#permission`. One case can cover several of them, and the contract tests (stage `development`) cover many responses at once. Use controlled fault injection on disposable development/staging targets to trigger framework and internal errors, including 500s. If a response cannot safely be triggered, mark the server path untested with its reason; a mock-server screen check (stage `api`) covers only the client.
3. Name the checked POL in each TC's `From`. For each behaviour, add applicable [case kinds](#kinds-of-cases); explain each inapplicable kind. For each entity with multiple writers in SPEC `Data`, add a life-cycle case using only its specified behaviours: create or prepare rows from their recorded source, read, each specified update with a read after it, and delete and read when deletion is specified. Check that an update or delete ruled out by the spec is not offered or is refused; verify cross-behaviour reads.
4. Write each expected result as the response and its effects: the status, the error code from the contract's list, and what changed in the data or that nothing did, such as no order saved, counts unchanged or no AI call made. Contract tests check only the response, so check the data separately.
5. For a behaviour that calls an AI model, add the cases that [ai-cases.md](ai-cases.md) asks for.
6. Say how each case runs in `Runs as`: `contract` for contract tests, `api` for an API test that sends the request itself, `e2e` for an end-to-end test that drives the screens, `agent` for an agent walk, `manual` for human execution, or `device` for a real-device check. In the `Gate` column, mark a case `gate` if it covers a release path or an S1-class risk. Include install and update, sign-in and access, payment and money, data migration, deletion and backup, and any case whose failure would be S1 ([bug-fix.md](bug-fix.md)). Automate the cases that run often or guard money, data or access.
7. Run the plan on a development or staging server, never on production. Start, check and clean up the product by its verification runbook; without one, write one first by [verify-runbook.md](verify-runbook.md). A runbook's commands are code that a change can edit: read a changed one before running it, and use test credentials only. Create the test accounts with a seed script and keep their passwords in the secret store; cases and reports name only their roles, such as anonymous, signed-in user, another user and administrator.
8. Fire every response. For each operation, send the request that should get each response it lists, the way Try it out sends it in Swagger UI, and check the status, the error code, the error shape and the effect on the data. Count responses checked only against the mock server separately; they do not prove the back end returns them (step 2). Keep these requests as API tests in the repository, by default in `tests/api/`, so they run again after every change; the contract tests add generated requests on top of them.
9. Walk every kind of screen people use on every QA run, without waiting for the user to ask. This comes on top of the project's own tests. Walk the flows the changes touch, and every flow before a release, after a large change and when the user asks. Walk as each role that uses the flows, and report the tool, verdicts, evidence and impressions. A tester who did not build a screen uses it by hand; a script's screenshot is no walk ([interaction-walk.md](interaction-walk.md)). Tools, in order: [browser-agents.md](browser-agents.md); mobile: [on-demand device pool](device-agents.md). Walk even a single screen. A product with no screens records why the walk was skipped.
10. Pin what works. Turn successful coverage rows into end-to-end tests and run them on every pull request. Treat an agent's verdict as a claim. A row passes on screenshots and the data check, or on a pinned test's assertions. A test agent such as Playwright's healer may fix locators and waits in a pinned test. Keep the assertions and expected results as written. A skip it adds counts as not passed.
11. Before a bulk or performance run, verify the actual target, environment, deployed revision and effective AI mode without a paid model probe. Ordinary runs require fake mode; stop on real, disabled, unknown or stale state. A real-model run needs its own approved target, data, spending limit and run scope. Then measure each performance requirement as it is written, with its percentile, load and environment. Report measurements on a developer's machine apart from the deployed environment, and back a claim that a change made something faster with runs before and after it under the same conditions.
12. Record each result as described in [Results](#results). A mock-server pass covers the screen's response handling. File bugs with the failing response's trace ID and fix each one by [bug-fix.md](bug-fix.md). List impressions apart from bugs. The user decides which become bugs, tasks or changes to the requirements. Where [formal verification](formal-verification.md) applies, link model evidence and counterexample regressions to cases; apply the existing risk-based gate.
13. Report passing cases out of the total for flows, acceptance criteria, API responses and screen states. Count mock-only responses separately and name what was not run. Report the walk as “N of M transitions on commit X with tool Y”, counting distinct transitions with recorded evidence.
14. Before go/no-go, name any device rollout's first group, success signal and deadline in the plan and apply the release gate. After authorized release, complete the after-release check.

## Results

Put one of these results in the plan's `Status` column:

| Status | Meaning |
| --- | --- |
| `pass` | The evidence meets the expected result |
| `fail` | The evidence shows the expected result was missed |
| `blocked` | The case could not run or finish. Give the reason |
| `not run` | The case was not run under the required conditions |
| `waived` | The user waived the named case. Cite the recorded decision (DEC) |

Treat any other wording, including “pending”, “partial” or “not met”, as not passed. In `Run evidence` keep the environment, commit and supporting evidence. For an unrun or waived case, name the intended environment and commit and say that no qualifying run took place.

### Migrating a legacy plan

Replace `Last result` with `Status` and `Run evidence`. Keep the original text and its environment, commit and evidence in `Run evidence`. Use the leading verdict when it clearly gives one of the five values. For example, `pass on staging (commit abc1234)` becomes `pass` with its evidence in the separate column. Use `blocked` only with a reason and `waived` only with the user's decision. Map ambiguous or unsupported verdicts to `not run`. Keep any forced evidence marked `forced` and apply the rule below before recording a pass.

Until these rows are migrated, count them separately in the gate report as “needs format migration”. Resolve their results before using them in the gate or asking for go/no-go.

### Forced runs

A case about platform behaviour can pass only under unforced conditions. This applies to background work, scheduled jobs, install and update, notifications, power saving and permissions the system grants. Mark evidence as `forced` if the tester ran a job by hand (such as `adb shell cmd jobscheduler run`), shifted the clock, used a test broadcast in place of the system or otherwise forced the behaviour. Such runs check the logic and count as `not run` for the gate. For each platform case, name the unforced check it needs and mark the real-device check `device`. Keep forced and unforced evidence identifiable when both exist.

## Exploratory testing (optional)

After TC runs, consider [exploratory testing](exploratory-testing.md), including [simulated user walks](exploratory-testing.md#simulated-user-walk) for changed user-facing flows.

## Release gate

For a release PR, apply the [branch rules](branch-rules.md). Before the go/no-go checkpoint, read the plan, bug records and pinned test results for the release commit. Each of these blocks release:

- Any `fail`.
- Any `gate` case without a `pass`, except a `waived` case with the user's DEC for that named item.
- Any open S1 or S2 bug. A `fixed` S1 or S2 production-incident bug with steps still owed also blocks, except for further fixes for that incident ([bug-fix.md](bug-fix.md#production-incidents)).
- Any pinned end-to-end test of a `gate` case that is skipped or marked `fixme`.

A skipped optional exploratory run is not a blocking item.

When a gate case cannot pass before release because it needs real users' devices or days of time, ask for a go for the first group only. Other blockers still apply to that group. The wider release waits for the case to pass. If it fails or the signal times out, keep the wider release on hold and open a bug.

For any other exception, the user must answer for the named blocking item and the answer goes in a DEC, as in step 4 of the `corthex` skill's change procedure. An agent never waives a case. A bulk go does not clear a blocking item.

List the other cases without a `pass` as known risks in the release report, with each result, reason and follow-up. Show the list at the checkpoint. The user's go accepts that list as a whole. Report counts for blocking items, known risks and waivers, with the decisions for the waivers.

## After release

- **Web.** After each production release, browser agents walk the flows that change nothing on production, on the released commit. Record the verdicts and evidence.
- **Releases to users' devices.** Release to a first group (canary), such as one device. Use the store's staged rollout for a store app. Check for the signal and deadline named in the plan, such as the app reporting the installed version to the server by a stated time. Widen only after the signal arrives and the gate permits widening. If it does not arrive in time, open a bug and record the rollout as held.
- Record the released commit and the outcome for each production release. For a canary, include the first group, the signal, the time it took (or the elapsed time at timeout) and when the release widened or why it is held.

## Kinds of cases

The `functional-spec`, `api` and `integration` stages use the same kinds, so that every case the spec names has a response, a screen state and a test.

| Kind | Cases | Expected, for example | Runs as |
| --- | --- | --- | --- |
| Access | Signed out; an expired sign-in; another user's item; a user calling an administrator's operation; an administrator | 401; 401 and sign in again; 403, or 404 where the contract hides the item; 403; success. A refused request changes nothing | `contract`, `api`, `agent` |
| Input | An empty required value; a value too long; the wrong format; a number out of range; a dangerous value, such as a URL with a script scheme or a negative position; each sent straight to the API as well as through the screen | 400 or 422 with its error code, and nothing saved. The server's limits equal the columns' (stage `erd`) | `contract`, `api` |
| Target | An ID that does not exist; an ID in the wrong format; an item already deleted | 404; 400; 404 or the code the contract decides. Never 500, and nothing changes | `contract`, `api` |
| State changes | A change the state does not allow; going back a step; reopening a closed item; changing to the state it already has | 409 with its error code. The same state again does what stage `functional-spec` decides, such as success with nothing changed | `api` |
| Repeats | Sending again after a lost response; a double click; the same update twice | One result, and the second request gets the same answer | `api`, `agent` |
| Concurrency | Two users changing one item at once; two users claiming one resource at once | 409, or one change applied. Nothing is broken or duplicated | `api` |
| Limits | Too many requests; the free uses of an AI feature used up; a cost limit reached | 429 or the code the contract decides. A refused request makes no AI call and uses no tokens, and the screen says why | `api`, `agent` |
| Outside services | A service with controlled delay, phase timeout, exhausted total deadline including SDK retry/backoff, provider failure or no key; cancellation and disconnects | The fallback the spec decides, or 502, 503 or 504. The rest keeps working | `api`, `agent` |
| Data exposure | Personal data, internal error details, and fields the screen hides but the response carries | None of them in the response body | `api`, `manual` |
| Empty and streamed answers | 204 with no body; an empty list; a stream cut off midway; a closed connection | The screen shows its empty state or a retry, and does not hang | `api`, `e2e` |
| Screen states | Loading, empty, error, permission and stale; back to sign-in after a 401; a narrow screen and long text | What the screen definition (stage `wireframe`) says, and every action still usable | `agent`, `e2e` |
| AI answers | A question in scope; a question out of scope; a forbidden request, such as one asking for a guarantee; messages sent at their real intervals while it answers; a photo with text; voice; a way in that skips the AI | The format of the AI call entry (stage `functional-spec`). A forbidden request gets its fixed answer without a model call. Messages that arrive while it answers get what stage `functional-spec` decides, and each write runs once | `api`, `manual` |

## Checks

- Every transition has a test case in the run list, including failure transitions for risky states and interrupted service-flow handoffs. The pairwise table covers environment factors, with three-way combinations only in gate areas.
- Every acceptance criterion has a test case.
- Every entity that several behaviours write has the life-cycle case in step 3, including reads after applicable writes and the absence or refusal of updates and deletes ruled out by the spec.
- Every checkable active POL has a TC; numeric boundaries have just-before, exactly-at and just-after cases.
- Every response in the API contract and every applicable screen state has a test case.
- Every kind of case has cases for each behaviour it applies to, or is marked not applicable with the reason.
- Every expected result names the status, the error code where there is one, and the effect on the data.
- Every response the contract lists is fired by an API test in the repository, against a development or staging server, or the report names the untested server path and why. A response which is checked against the mock server is counted apart and never qualifies that server path.
- Every QA run, on top of the project's own tests, walks the changed flows on every kind of screen the product has, including a product with one screen, each used by hand by a tester who did not build it. The report names the browser, desktop or device tool, and gives the reason if the product has no screens.
- Before a release, agents walk every flow on the release commit for each role that uses it. Record any coverage that could not run and why.
- Every coverage verdict cites screenshots and the data check or a pinned test's assertions, and impressions are reported apart from bugs.
- Every non-functional Must requirement (REQ) has a test case or a stated way to check it.
- A behaviour that calls an AI model passes the checks of [ai-cases.md](ai-cases.md).
- Every performance result names its percentile, its load and where it ran. See [screen checks](exploratory-testing.md#targeted-screen-checks).
- Every case uses one of the five `Status` values and records its environment and commit. Every platform-behaviour case names its unforced or real-device check and labels forced evidence.
- The release gate report counts blocking items, known risks and waivers with their decisions. Every release has an after-release record.
- Every bug has a status, severity, priority, where it was found, defect type, cause stage, steps, expected and actual results, environment, trace ID and evidence. Every bug found after release has an escape analysis. A repeated bug has its `Stopped by:` line.
- Every fixed bug names the stage of its cause and a regression test case that failed before the fix and passes after it, or the corrected case or gate and its evidence for a Test or gate defect, as [bug-fix.md](bug-fix.md) says.
- The report gives the counts and names what was not run.

## Output template

Write the plan as `docs/qa/test-plan.md` by default. The hub reads the `Status` column. `Gate`, `Runs as` and `Run evidence` stay in the plan for the agent to read.

```markdown
| ID | Case | From | Runs as | Gate | Steps | Expected | Status | Run evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-001 | Order with a failing payment | FL-001, SPEC-001, API-001#422 | api, agent | gate | card-declined: As a signed-in user, pay with a declined card | 422 `payment_failed` and its message by the card; the order is cancelled and nothing is charged | pass | Staging, commit abc1234. See run R01 for the screenshot and data check |
| TC-002 | Open another account's order | FL-002, API-002#403, SCR-002#permission | contract, agent, e2e | gate | As another user, open the order | 403 `forbidden`; "This order belongs to another account" and a link home; the order is unchanged | not run | Planned for staging on commit abc1234. No qualifying run |

Coverage at commit abc1234: passing cases cover 1 of 2 flows, 1 of 1 acceptance criteria, 1 of 9 API responses and 0 of 3 screen states. The walk covered 1 of 2 transitions on commit abc1234 with Aside. Not run: TC-002.

Release gate: 1 blocking item (TC-002), 0 known risks, 0 waivers.
```

Write each bug in its own file, such as `docs/qa/bugs/BUG-001.md`. The hub reads the ID, title, status and priority from the front matter and the trace IDs from the body. Keep `severity`, `found_in`, `defect_type` and `cause_stage` in the file for QA. Without a stage override, the hub reads `test-plan.md` and the Markdown bug files in `docs/qa/bugs/`. Existing projects can keep an explicit `source` of `docs/qa/test-plan.md` and their in-plan BUG entries. Explicit sources continue to follow the project's settings.

```markdown
---
id: BUG-001
title: Cancel button stays enabled after payment
status: fixed
severity: S2
priority: P1
found_in: production
defect_type: Spec
cause_stage: wireframe
---

From: TC-004 · SCR-002 · SPEC-005
Cause: The screen definition has no state for a paid order. The fix adds it.
Steps: Pay for an order and reopen its details.
Expected: A paid order has no cancel action.
Actual: The cancel button stays enabled.
Environment: Production web on commit abc1234.
Found on: 2026-10-24.
Trace ID: API-001#200
Evidence: Redacted screenshot of the paid order and its available actions.
Escape: TC-004 checked the payment response alone. The gate accepted a pass without checking the paid screen state. Add the paid-state check to TC-004.
Regression test: TC-004 failed on commit abc1234 and passes on commit def5678.
```

Keep run reports under `docs/qa/runs/`. Name reports after the run. The default hub scan leaves out run reports and their evidence. When writing a report, mention trace IDs in sentences or use a run row ID as the first column of a table, with trace IDs inside descriptive text. Reserve headings led by a trace ID, columns of bare trace IDs and item front matter for source definitions and trace tables. See the [run report template](browser-agents.md#the-report).
