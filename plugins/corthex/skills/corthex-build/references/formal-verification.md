# Formal verification when tests leave a material risk

Use this reference on demand in `development` and `qa`. The default is still the ordinary test plan. Formal verification is a way to specify and assess a property of a model or implementation, not another name for a QA walk or a verification runbook.

## Choose by risk, not by tool

Look at the accepted requirements (REQ), flows (FL), functional specification (SPEC), API (API), data (TBL) and screen states (SCR). In development, find a small, consequential promise for which the possible orderings or combinations make example tests inadequate:

- Concurrency, retries, duplicate or out-of-order messages, idempotency, lost acknowledgements, restart and partial failure: can a charge, write or answer happen twice, or never?
- State machines, lifecycle rules, simultaneous events and recovery: can an invalid state become reachable?
- Authorization policy as an abstract relation: can a forbidden state ever be permitted? Model intended rules with synthetic actors and resources; do not test real access by attempting to bypass it.

Choose a property with a measurable cost of failure and a tractable scope; do not impose a tool on the whole repository. Usually skip formal models for ordinary CRUD, static screens, straightforward deterministic transformations with useful unit/property-based tests, subjective usability, and performance measurements. A model cannot measure latency or prove the displayed UI meets its screen definition. If the actual code must satisfy a property for all inputs, consider a verifier that checks that code rather than treating a separate hand-written model as proof. For unbounded claims, a finite search alone is not a proof.

Recommend a technique and explain the alternative, expected engineering time, installation/CI cost, state-space limits, maintenance and what the check would buy. The chief argument against adoption is model drift and duplicated maintenance: a fast passing but inaccurate model can create more confidence than evidence. Start with a single property and a local, repeatable check. Expand or require it for subsequent changes only after it demonstrates value; record why it was chosen or omitted when the risk warrants that decision. No new default dependency, hook, project slot or mandatory release step is introduced by this reference.

## Pick a tool

The following is a snapshot of upstream sources checked on 2026-12-06 UTC, not a claim that these versions are always the latest. Select and pin a version appropriate to the repository. Only TLC was run for the pilot below.

| Tool | Good fit and limits | Upstream evidence |
| --- | --- | --- |
| TLA+ and TLC | First choice for exploring interleavings of state transitions, safety and temporal progress with explicit finite parameters and fairness. TLA+ is the specification language; TLC explores its model. PlusCal can express an algorithm and translate it to TLA+. Explicit exploration grows with states. | [TLA+ tools repository and v1.7.4 release](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4), TLC 2.19 in that distribution, 2024-08-05 |
| Apalache | Symbolic TLA+ model checking via SMT, useful for bounded executions and checking inductive invariants, including complex data where explicit enumeration is costly. Check the supported language fragment, bounds and property support rather than assuming TLC configurations transfer unchanged. | [Apalache repository](https://github.com/apalache-mc/apalache), [v0.63.0](https://github.com/apalache-mc/apalache/releases/tag/v0.63.0), 2026-11-10 |
| Quint | Typed, executable specification language in the TLA tradition. Simulation and verification tooling may be more approachable for teams used to modern programming languages. Check which backend and property semantics are supported; simulation is not exhaustive verification. | [Quint repository](https://github.com/quint-co/quint), [v0.35.0](https://github.com/quint-co/quint/releases/tag/v0.35.0), 2026-11-27 |
| Alloy | Relational structure, associations and structural/policy constraints over a finite scope; Alloy 6 also has temporal modeling. A finding is relative to the scope and selected analysis. | [Alloy repository](https://github.com/AlloyTools/org.alloytools.alloy), [v6.2.0](https://github.com/AlloyTools/org.alloytools.alloy/releases/tag/v6.2.0), 2025-01-09 |
| P | Distributed protocols represented by communicating state machines and monitors, with automated reasoning backends. Choose when modeling events, actors and their coordination is the natural representation. | [P source and documentation at the inspected commit](https://github.com/p-org/P/tree/05038c898acb9a0e25e6c6d878df3111e883991e), [P 3.1.0 package](https://www.nuget.org/packages/P/3.1.0) |

## Stage `development`: from specification to reproducible check

1. **State the contract.** Use the approved requirement or spec, not a guarantee invented from the current code. Identify what counts as an effect, when the obligation begins and when it ends. Split safety (a bad state must never be reached) from liveness (a promised event must eventually occur). For example, at-most-once delivery does not imply delivery eventually occurs. State assumptions about availability, fairness, concurrency, durability and external systems separately. Unsettled policy goes through the normal checkpoint/change process, not a silent change to the property.
2. **Build a small model.** Read real files and functions. Map variables, transitions and atomic boundaries to code and screen/API states. Preserve the asynchronous gaps and failure branches; don't combine a durable reservation, a remote commit and its acknowledgement into one action. Choose finite domains, queue sizes, numbers of actors, fault assumptions, and explicit exclusions. Avoid production accounts and live side effects. Where no implementation exists, say this verifies the proposed design only.
3. **Run the checker.** Keep the specification, configuration and a local invocation in the product repository, for example under `verification/<area>/`. Select actual tool versions and use the installed executable; do not auto-install or send repository data to a service. Check whether the installed tool sends telemetry, and turn that off for local verification. Save the run evidence, commands, version, commit, scope, assumptions, verdict, durations and checker-reported state counts. Separate invariant and temporal runs, including a fault-free baseline where useful. Show the check detects a deliberate model violation in an isolated scratch copy or a known failing property; restore the original and report its actual result. A skipped, truncated, timed-out, or never-executed check is not a pass.
4. **Review correspondence and findings.** Have a reviewer compare actions and properties against the code, including every place a change can cross a modeled boundary. A counterexample proves a behavior is allowed in the model; it may identify a design/code defect, a false assumption or a modeling mistake. Explain the path and impact in ordinary language, distinguish verified facts from hypotheses, and check against code and safe fixtures. Do not weaken a property to get a pass. In a verification-only task, report the defect without changing product code. In development or an authorized fix, follow the [bug procedure](bug-fix.md), including a regression test that fails before the fix and passes after it.
5. **Keep the result useful.** In the PR, cite the existing TASK and SPEC IDs, the affected REQ/FL/API/SCR/TBL as appropriate, the model file and exact code commit it represents. Record which files/functions and contracts require rechecking. When those change, first reconcile the model against the new code/contract; only then advance the evidence's commit and rerun the checks. An older successful run is stale for the affected property.

## Stage `qa`: test and gate

Keep all ordinary API, UI, regression, contract, device and walk coverage. Turn counterexample actions into a deterministic test schedule using test doubles, seeded data, controlled interruption and a local/staging target. Assert the required observable result and data effects independently of the model, not the model's incorrect output. Never reproduce a finding against production. Link the TC to the affected requirement, transition, API response and screen state; if a defect is confirmed, link the BUG and its model trace and stage of cause. If a model was wrong, fix the model and rerun, not the approved product expectation.

Use the existing test plan, with the implemented test's `Runs as` value (for example `api` or `e2e`), and keep the model report as additional evidence in `Run evidence`. If a selected check is explicitly about the model itself, use a `manual` TC whose human step runs the pinned checker command or reviews its CI artifact against the approved property. Record the command, result and human review in `Run evidence`, not just the automated verdict. Keep other product tests separate; a model pass never marks an unexecuted product test as passed. Put the run report in the project's stage `qa` `runs/` with model path, linked existing TC/BUG and TASK/SPEC, tool/configuration, code revision, bounds and fairness, generated and distinct state counts as printed, elapsed time and counterexample (or no counterexample in scope). Follow [stage `qa`'s run-report format](browser-agents.md#the-report): trace IDs in sentences or descriptive cells, never ID-led headings or bare-ID definition columns. No new trace ID family is needed.

Select a required model check or regression as a release gate on the existing risk criteria (release paths and S1-class consequences) where its evidence addresses the requirement; record the selection before release. Mark a required run that cannot finish `blocked` or `not run` with its reason. A counterexample confirmed against an approved expectation is a failed case or an open bug, not a passing exploratory check. Read and apply every item of [stage `qa`'s release gate](qa.md#release-gate) unchanged; only the user can waive the named blocking item with a DEC. A skipped optional model exploration is not itself a blocking item; a discovered confirmed defect still goes through the gate. Neither TLC's exit code nor an AI summary decides go/no-go.

## Connect to stage `wireframe` and XState

Use the stage `wireframe` screen definitions and stage `user-flow` flow transitions as sources, including loading, empty, error, permission and stale states. An XState machine is a useful implementation/design artifact, but model checking and UI statechart path generation are different activities.

- Inventory state nodes (including nested/parallel regions), initial and final states, context fields, input events/payloads, guards, actions, invoked actors, timeouts, retries and error results. Align each with the screen-state ID (for example `SCR-002#error`), flow transition and relevant SPEC/API. Map context values to finite abstract domains with a reason for each grouping. In the model, state values and context become variables; guards become enabling conditions; effects become next-state assignments. Preserve the ordering of internal/external events and separate asynchronous service request, response and failure. Handle hierarchy with the relevant active leaf states/region product, not a guessed flattening. Write the mapping table and document events/state absent from either source; do not assume a UI state covers the server's state.
- Generate candidate paths from the actual committed machine or a documented finite abstraction using XState graph functions. On 2026-12-06, [XState's official graph documentation](https://stately.ai/docs/graph) directs users to `xstate/graph` in the main package instead of the deprecated standalone `@xstate/graph`. The installed version matters: [XState 5.33.5 package exports](https://github.com/statelyai/xstate/blob/xstate%405.33.5/packages/core/package.json) and [graph exports](https://github.com/statelyai/xstate/blob/xstate%405.33.5/packages/core/src/graph/index.ts) include `getShortestPaths(logic, options?)`, `getSimplePaths(logic, options?)`, and `getPathsFromEvents(logic, events, options?)`. The [types](https://github.com/statelyai/xstate/blob/xstate%405.33.5/packages/core/src/graph/types.ts) describe path `steps` as state/event pairs, and options including `events`, `limit` and `serializeState`.
- For example, use `getShortestPaths(machine, { events: testEvents, limit: traversalLimit })` with fixture event payloads and a project-chosen traversal limit. Use shortest paths for state reachability; use simple paths and inspect transitions to fill gaps. Neither guarantees all transitions, repeated loops, races, actor interleavings or real service behavior. Do not merge context states with different guards/effects in serialization. Execute the resulting event sequences against an actor or real UI with mocked services, asserting actual state, visible behavior and side effects at each step. Add uncovered transitions and loop/fault cases by hand. Assign TC IDs and record coverage through the existing QA transition rules.
- To carry a TLC counterexample to XState, match each modeled action to the mapped event, guard, external response or fault. Reconstruct event payloads and timing with a controlled fixture (including ordering of async actor responses). For a finite bad trace, replay the prefix and assert the invariant at the first bad state; for a liveness cycle, implement a bounded, deterministic retry/recovery scenario and assert the intended completion signal, naming the time/retry bound. A finite regression is evidence about that schedule, not a proof of eventual progress. If a server step is not visible in the chart, write the corresponding API/integration test too, and assert the persisted effect. `getPathsFromEvents` can help derive candidate paths for an event list; it does not inject server faults or execute production services on its own.

Example mapping for a hypothetical reply UI (adapt to the real screen machine, not a new product contract):

| Screen / event | Model action | TC assertion |
| --- | --- | --- |
| Waiting for reply / submit | Reserve answer | Request ID and pending indicator remain tied to this question |
| Sending / disconnect before delivery | Lose connection | No success indicator without delivery evidence |
| Unconfirmed / reconnect + retry | Look up prior request | When the approved recovery policy permits, the same answer reaches the recipient once; otherwise the UI truthfully reports uncertainty |

Here is a small path-generation example checked with Node 24.22.3 and XState 5.33.5 in a disposable project:

```js
import { createMachine } from "xstate";
import { getShortestPaths, getSimplePaths, getPathsFromEvents } from "xstate/graph";

const machine = createMachine({
  initial: "waiting",
  states: {
    waiting: { on: { SUBMIT: "sending" } },
    sending: { on: { LOST: "unknown", ACK: "done" } },
    unknown: { on: { RETRY: "sending" } },
    done: { type: "final" }
  }
});
const events = ["SUBMIT", "LOST", "ACK", "RETRY"].map(type => ({ type }));
const options = { events, limit: 100 };
const shortest = getShortestPaths(machine, options);
const simple = getSimplePaths(machine, options);
const retry = getPathsFromEvents(machine,
  ["SUBMIT", "LOST", "RETRY", "ACK"].map(type => ({ type })));
```

Both generated path sets reached the four states, but neither included RETRY. The explicit retry path reached done through SUBMIT, LOST, RETRY, ACK. It is a TC candidate, not evidence that the server acknowledges a retry. Path steps include the initial `xstate.init` event: start the actor for that step instead of sending it as a user event. Run the sequence against the real mapped machine with a controlled service double, assert the intermediate unknown state and the approved final data effect, and add the corresponding server regression.

## Pilot evidence

The [reply-delivery pilot evidence](formal-verification-pilot.md) records an actual TLC run with one question, two answer values, a bounded FIFO, retries, concurrency and bounded combinations of transient failures. It found a progress failure even after a single IPC fault or HTTP-server restart with fair retries, although the safety model passed under its runtime assumptions. The original product repository is access-controlled; the linked result is an anonymized summary of that run, not a public runnable model. It illustrates why a safety pass is not a liveness pass and why the defect and regression need their own decision.

## Source and license

The on-demand workflow was informed by Cursor's pstack [create-formal-verification-skill](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/skills/create-formal-verification-skill/SKILL.md) (repository snapshot commit ab87fbc2134ca71833bfb23e44ac4cb398960053, 2026-12-05 22:25:54 UTC; checked 2026-12-06 UTC). Its latest file-specific commit at inspection was 34b1b7c96f09f81a21a6c78f65b7833f7dcb5b24, 2026-10-27 04:08:29 UTC. The [Claude Code adapter copy](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/harness/pstack/claude-code/skills/create-formal-verification-skill/SKILL.md) is also present. Both copies have the MIT license in their respective plugin directories; see the [retained license](formal-verification-source-LICENSE.txt) and the [original pstack license](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/LICENSE). This reference adapts the approach of choosing a high-value property, mapping it to code, testing the check itself and tracking model/code correspondence. It is written for CORTHEX's existing stages and does not import the Cursor-specific skill, host commands or code.
