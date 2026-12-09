# Stage 02 · Product brief

The product brief (Korean: 서비스 기획서) explains why the product is needed, who it serves, what success means and what it leaves out. Write it first in 02, then the feature list (in a feature cycle), the requirements and the policy definition. The brief is not the requirements list, the policy definition or the functional spec.

| Slot | Product brief |
| --- | --- |
| Inputs | Stage 0's transcript and summary where present; stage 01's service overview, contexts (CTX) and roles; decisions (DEC); the user's goals and constraints |
| Outputs | `brief.md`, by default `docs/02-prd/brief.md`: one-line summary, problem and evidence, target users, goals, success metrics or why not yet, non-goals and open questions; optional sections below |
| Human view | On a project on NEXUS, by default the stage 02 document view where supported; otherwise one Notion page |
| Sync | Follow 02's `truth`: with `human` the page is the truth and the repository holds a refreshed read-only copy with its source and refresh time; with `source`, edit the file first, then update the view |
| Human checkpoints | At scope freeze, first ask about the brief's problem, users, goals, metrics and non-goals, then the feature list, requirements and policies. Changing an approved goal or non-goal is a feature change |
| Trace IDs | No new kind. Number goals and metrics within the document (Goal 1, Metric 1). Feature list `For` and requirements may refer to goal numbers |

In a project cycle keep one brief for the project or release, updated as it develops. In a feature cycle 02 runs once, so keep one product-wide brief; the feature list holds each feature's purpose and scope. The policy definition, in contrast, is one living file across releases.

## Steps

1. Read the user's words, the stage 0 summary and 01 results, and the relevant decisions. State the intended problem and users in their own terms with evidence. Label hypotheses and unknowns; do not infer intent backwards from existing product code or other documents.
2. Describe the intended outcomes as numbered goals and the non-goals with reasons. Use the user's words and decisions as their source. If an input is undecided, explicitly mark it open and name its question; do not invent it.
3. For each goal, identify a qualitative or quantitative outcome metric, its calculation or assessment method, target and measurement time, or explain why a metric is not yet known and record an open question. Product metrics measure outcomes after release, not whether the software passes its release gate. If the system must meet a quality target, write a measurable non-functional REQ and point to it from the brief instead.
4. Where useful, summarize key user journeys and link to 03 when available, scope and service makeup via the feature list, constraints, assumptions and risks, target dates, alternative directions and change history. Link the detailed requirements and policy definition; do not copy their rows. Role and authority rules belong to the policy definition.
5. Check the brief with the team and sync in the direction of truth. In the stage 02 scope freeze put the questions about its problem, users, goals, success metrics and non-goals first; then the feature list, requirements and policies. Record decisions and the approved revision. This is the same stage checkpoint, not an additional stage or checkpoint.
6. Keep the brief current. A change to an approved goal or non-goal follows the feature-change procedure; name the brief's section and local number/title and its approval evidence. The first answer to an open question is not a feature change unless it changes an approved item. Record the answer as a DEC. After release, compare observed metric results to targets in the progress record or retrospective.

## Checks

1. All seven required sections are present. An undecided section says undecided and names the open question.
2. Problem, target users and goals come from the user's words (transcript turns or DEC), and conjecture is labelled; do not infer intention backwards from code or old documents.
3. A problem describes a user difficulty or cost, not the absence of a named feature.
4. Each goal has at least one success metric or a reason why not. Each metric gives its calculation, target (or undecided with an open question) and measurement time.
5. System quality targets belong in non-functional REQ, linked from the brief. Product outcome metrics measure success after release; they are not release-gate tests.
6. No non-goal appears in the feature list's included scope or in an active requirement. Each listed feature serves at least one goal.
7. Link the feature list, requirements and policy definition instead of duplicating their contents.

The agent and people review these checks. The brief introduces no trace kind and the hub does not compute its meaning or metric coverage.

## Output template

Required: One-line summary, Problem and evidence, Target users, Goals, Success metrics (or reason not yet known and open question), Non-goals, Open questions. Optional: Key journeys (link stage 03), Scope (link feature list), Service makeup, Assumptions and risks, Target dates, Alternatives, Change history. The numbers below are local to the document, not trace IDs. This is a synthetic invitation service, not an approval or research result.

```markdown
# Product brief

Status: draft. Basis: synthetic starting conversation, turns 4–8; stage 01 review.
Rules: policies.md. System requirements and feature list: requirements.md.
Specific behavior: stage 04 functional spec.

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

1. Let eligible invitees join without contacting an organizer (synthetic decision DEC-001).

## Success metrics

| No. | Metric | Calculation | Target | Measure when | Goal |
| --- | --- | --- | --- | --- | --- |
| Metric 1 | Self-service completion | Completed joins without organizer contact / all completed joins | At least 80% | Two weeks after release | Goal 1 |

## Non-goals

| Non-goal | Reason | Decision |
| --- | --- | --- |
| Transfer an invitation to another person | Out of the first release scope | Synthetic DEC-002, 2026-01-05 |

## Open questions

| No. | Question | Why decide | Owner | Decide by |
| --- | --- | --- | --- | --- |
| 1 | Which retention period applies after expiry? | Needed to settle the open policy | Product owner | 2026-01-12 |
```
