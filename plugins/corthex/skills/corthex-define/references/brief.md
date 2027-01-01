# Product brief (`brief`)

The product brief (Korean: 서비스 기획서) explains why the product is needed, who it serves, what success means and what it leaves out. Write it before domain discovery; its draft feature list, core terms and rule candidates feed the domain and requirements stages. The brief is not the requirements list, the policy definition or the functional spec.

| Slot | Product brief |
| --- | --- |
| Inputs | Stage 0's transcript and summary where present, with any reference mockups as reference material only; existing documents; decisions (DEC); the user's goals and constraints |
| Outputs | `brief.md`, by default `docs/brief/brief.md`: one-line summary, problem and evidence, target users, goals, success metrics or why not yet, non-goals, open questions, draft features, core terms and rule candidates; the riskiest assumption's check or the reason for none when drafting or revisiting assumptions; optional sections below |
| Human view | On a project on NEXUS, by default its brief view where supported. In Notion, use separate inline databases for the brief, goals and success metrics. Each is its page's first block, with only the review outline below it. See [notion-database.md](notion-database.md) |
| Sync | Follow the brief's `truth`: with `human` the page is the truth and the repository holds a refreshed read-only copy with its source and refresh time; with `source`, edit the file first, then update the view |
| Human checkpoints | Agree the problem, users, goals, metrics and non-goals before domain discovery. Changing an approved goal or non-goal is a feature change |
| Trace IDs | Goals use GOAL-001… and success metrics use METRIC-001…; each metric links its goal IDs. Feature list `For` and requirements can name goal IDs |

In a project cycle keep one brief for the project or release, updated as it develops. In a feature cycle the brief runs once, so keep one product-wide brief; the feature list holds each feature's purpose and scope. The policy definition, in contrast, is one living file across releases.

## Steps

1. Read the user's words, the stage 0 transcript and summary where present (by the `corthex` skill's starting conversation reference), and the relevant decisions. State the intended problem and users in their own terms with evidence. Label hypotheses and unknowns. Establish intent from the user's words. Say what the intended users do today, including doing nothing, and what it costs them. Rank demand evidence by what it cost the person who gave it, in order of money paid, then time spent or a workaround in use, then words. Praise and "I would use it" do not establish demand.
2. Describe the intended outcomes as goals with stable GOAL IDs and the non-goals with reasons. Use the user's words and decisions as their source. If an input is undecided, explicitly mark it open and name its question.
3. For each goal, identify a qualitative or quantitative success metric with a stable METRIC ID, its goal IDs, calculation or assessment method, target and measurement time. If today's value is unknown, say who measures it and by when, over the same period and in the same way as the target. Explain why a metric is not yet known and record an open question where needed. In Notion, write goals and metrics as separate collections, link each metric's `Goal` relation to its goal rows, and sort both new views by their ID with no number column. Product metrics measure outcomes after release. If the system must meet a quality target, record a candidate for a measurable non-functional REQ and link it once requirements define it.
4. For a new brief or when revisiting its assumptions, name the riskiest assumption. Pick the one with the least evidence whose failure would change the plan most. Propose the cheapest check that lets you observe what people do, such as running the service by hand for a few of them. For a paid product, test whether people actually pay. Record who decides to buy, the price and terms they see and the act that counts as paying. Accept payment during the test only if you can deliver by the end date or have told buyers they are placing a refundable pre-order. Before starting, write down the measure, the date, the minimum sample size and pass, unclear and fail ranges that cover every result without overlap. A sample below the minimum on that date is unclear. For each range, recommend a next action to the brief's checkpoint owner for a decision. Record that the result alone starts no development and changes no approved item. Mark each contact, booking or payment as waiting for approval until approved. A product for its own maker, for study or built to a fixed order may record "no demand check" with the reason. Write the check, or the reason for none, under Assumptions and risks.

   If people pay for the product, read [People pay for it](brief-options.md#people-pay-for-it) to work out the sales it needs.
   If the first user needs other users before they get any value, read [The first user needs other users](brief-options.md#the-first-user-needs-other-users).
   If the first release cannot solve every problem, read [The first release cannot solve every problem](brief-options.md#the-first-release-cannot-solve-every-problem).
   Open only the section for the question at hand.

5. Where useful, summarize key user journeys and link to user flows when available, scope and service makeup via the feature list, constraints, assumptions and risks, target dates, alternative directions and change history. Link the detailed requirements and policy definition; do not copy their rows. Role and authority rules belong to the policy definition.
6. Draft the feature list, key terms and rule candidates from the agreed problem and journeys. Do not fix REQ, POL or TERM IDs here. Sync the brief and ask its checkpoint owner about the problem, users, goals, metrics and non-goals before domain discovery; record the decision and exact revision. What the owner settled in conversation before seeing this revision is a decision, not its pass. Domain discovery reconciles the terms and candidates, then requirements freezes scope and policies.
7. Keep the brief current. A change to an approved goal or non-goal follows the feature-change procedure. Name its ID or existing label and its approval evidence. Keep earlier numbered goal and metric citations resolvable. If assigning IDs to an existing brief, record the old label to ID mapping and keep the original approval evidence. Record answers as DECs. A first answer to an open question starts a feature change only when it changes an approved item. After release, compare measured results with their targets by metric ID.

## Checks

1. All seven required sections are present. An undecided section says undecided and names the open question. While the problem, target users or goals are undecided, ask those questions and do not ask for the pass yet.
2. Problem, target users and goals come from the user's words (transcript turns or DEC) and are never inferred from existing code or old documents. Label conjecture. Treat anything shown only in a reference mockup as an open question unless the user has already said no to it. Keep it out of the draft features.
3. A problem describes a user difficulty or cost, not the absence of a named feature.
4. Each goal has at least one success metric or a reason why not. Check unique IDs in both collections and verify each metric's relation to its intended goal rows. Each metric gives its calculation, target (or undecided with an open question) and measurement time.
5. System quality targets belong in non-functional REQ, linked from the brief. Product outcome metrics measure success after release; they are not release-gate tests.
6. No non-goal appears in the feature list's included scope or in an active requirement. Each listed feature serves at least one goal.
7. Link the feature list, requirements and policy definition instead of duplicating their contents.
8. For a new brief or when revisiting its assumptions, the riskiest assumption has a check with its measure, date, minimum sample, ranges for pass, unclear and fail, and a recommended next action for each, or a reason to omit the check.

Review the content and evidence with the checkpoint owner. The hub checks brief IDs and trace links. For Notion, run the shared check on each saved database and verify the metric relations against the source.

## Output template

Required: One-line summary, Problem and evidence, Target users, Goals, Success metrics (or reason not yet known and open question), Non-goals, Open questions. Optional: Key journeys (link stage `user-flow`), Scope (link feature list), Service makeup, Assumptions and risks (needed for a new brief or when revisiting assumptions; holds the riskiest assumption's check or the reason for none), Target dates, Alternatives, Change history.

```markdown
# Product brief

Status: draft. Basis: example starting conversation, turns 4–8.
Draft feature: accept an invitation. Core terms: invitee, invitation, organizer. Rule candidates: an invitation must address its recipient. Detailed rules and requirements are linked when available.
Specific behavior: stage `functional-spec` functional spec.

## One-line summary

Invitees can join an event through a valid invitation without asking an organizer to complete membership.

## Problem and evidence

1. Invitees cannot tell whether they may still join without contacting an organizer.
   Evidence: synthetic starting conversation, turns 4–5.

## Target users

| User | What they do | Value |
| --- | --- | --- |
| Invitee | Accept an invitation | Join without waiting for a reply |

## Goals

| ID | Goal | Source | Status |
| --- | --- | --- | --- |
| GOAL-001 | Let eligible invitees join without contacting an organizer | Decision DEC-001 | Draft |

## Success metrics

| ID | Metric | Calculation | Target | Measure when | Goal |
| --- | --- | --- | --- | --- | --- |
| METRIC-001 | Self-service completion | Completed joins without organizer contact / all completed joins | At least 80% | Two weeks after release | GOAL-001 |

## Non-goals

| Non-goal | Reason | Decision |
| --- | --- | --- |
| Transfer an invitation to another person | Out of the first release scope | Synthetic DEC-002, 2026-01-05 |

## Open questions

| No. | Question | Why decide | Recommendation | Owner | Decide by |
| --- | --- | --- | --- | --- | --- |
| 1 | Which retention period applies after expiry? | Needed to settle the open policy | 30 days, so that a late invitee can still be told why | Product owner | 2026-01-12 |

## Assumptions and risks

Invented example. Assume invitees with a valid link can join without the organizer's help. Give invitees a link to a clickable prototype of the invitation flow and measure the share who reach the join confirmation without help. Count each invitee once and observe at least 10 invitees by 2026-01-12.

| Outcome | Recommended next action for the checkpoint owner |
| --- | --- |
| Pass, at least 10 invitees and 80% or more reach the join confirmation without help | Keep the proposed self-service target |
| Unclear, fewer than 10 invitees or 50% to under 80% reach the join confirmation without help | Review where invitees got stuck and propose another check |
| Fail, at least 10 invitees and under 50% reach the join confirmation without help | Revise the invitation flow and propose a new check |
```
