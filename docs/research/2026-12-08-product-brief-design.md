# Design: add a product brief to CORTHEX alongside the policy definition

[한국어](2026-12-08-product-brief-design.ko.md)

Written 2026-12-08 by the CORTHEX bot (Claude Opus design). Basis: [research report](2026-12-08-product-brief-study.md) (35 public source entries, 34 primary and one secondary, read 2026-12-08; repository baseline `11b793f`) and a private team's planning document (format only). The [policy definition design](2026-12-08-policy-definition-design.md) was considered first; this design places both together.

## Conclusion

The product brief is also an **output of stage 02 PRD (alternative A)**. Write in order: product brief, feature list where applicable, requirements, policy definition. In the scope freeze ask first about the brief's problem, users, goals, metrics and non-goals, then the remaining outputs. No new trace ID kind. Use document-local goal and metric numbers, referenced by feature-list rows and requirements.

## 1. Facts and judgment

| Distinction | Finding | Basis |
| --- | --- | --- |
| Fact (broad agreement) | Names and depth vary (PRD, one-pager, product brief, PR/FAQ, pitch), but the document explains whose problem, why solve it and what outcome is expected. All ten comparable methods include problem and goals; users and success appear in most | Study §3.4 (Atlassian, Lenny, Kevin Yien, Amazon, Intercom, SVPG, Basecamp, GitLab, Asana) |
| Fact | A brief is not the requirements list. Some PRDs contain both (Atlassian, Cagan 2005, Kevin Yien); others separate them (Intermission, SVPG opportunity assessment) | Study §§1, 3 |
| Fact | Often drafted early and updated as work develops. A project/release document (Intermission, Kevin, Cagan) differs from a policy document maintained across projects (LINE) | Study §4.3 |
| Observation (existing CORTHEX) | Stage 0's summary guides problem, users, goals, non-goals and constraints but faithfully records the conversation without required fields, checkpoint or ID. Stage 01 confirms purpose; 02's feature list has per-feature purpose and scope. Missing is the output contract of a readable planning document for agreement and product outcome metrics | Study §6 |
| Observation (format) | Narrative planning can be separate from requirements and lasting rules | A private team's planning document (format only) |
| Judgment | Organize and agree on what 02 already reads from 0 and 01; 02 is the natural stage. With the policy definition, stage 02 confirms problem, scope, rules and requirements together | Inference |

## 2. Placement alternatives

| Alternative | Change | Benefit | Cost |
| --- | --- | --- | --- |
| **A. First output of stage 02 PRD (recommended)** | Write brief.md first; ask about it first in scope freeze | Existing stage keys, hub and NEXUS remain. 02 now reflects PRD's narrative and requirements. Same checkpoint as policy definition | Heavier stage 02 (three documents); problem/goals formally agreed after domain discovery |
| B. Expand stage 0 summary | Add required sections and a checkpoint | Agree on problem early | Changes the principle that the summary is faithful and has no checkpoint; project cycle may omit 0; CTX and journeys not yet known |
| C. New stage between 0/01 or 01/02 | Add stage key | Brief visible separately | Same costs as a new policy stage: hub, NEXUS, settings, "13 stages"; overlaps 0/01 step 0 |

**Recommendation:** A is least costly and fills the gap between evidence gathered in 0/01 and a document for agreement.

**Counterargument:** Problem alignment should precede solution alignment (Kevin Yien obtains separate signatures); 01 modeling would precede formal brief approval. In response, 01 already confirms purpose, users and desired outcome from the user's words, and 0 gathers problems, goals and non-goals. At 02 scope freeze ask its "why" before requirements. Reconsider a draft brief at the end of 0 only if late problem agreement proves problematic.

## 3. Six-slot addition to stage 02

| Slot | Product brief |
| --- | --- |
| Inputs | Stage 0 transcript and summary, 01 service overview, contexts (CTX), roles, decision records (DEC), user goals and constraints |
| Outputs | brief.md, default docs/02-prd/brief.md; one-line summary, problem/evidence, target users, goals, success metrics, non-goals, open questions; optional journeys, scope, service makeup, assumptions and risks, target dates, change history |
| Human view | NEXUS stage 02 document view for projects on it; otherwise one Notion page |
| Sync | If Notion is truth in a team (truth: human), repository copy refreshed read-only; otherwise file is truth |
| Checkpoint | At scope freeze, first problem, target users, goals, metrics and non-goals, then feature list, requirements, policies. Changing approved goal/non-goal is feature change |
| Trace IDs | No new kind; local goal and metric numbers; feature list For and requirements may name goal numbers |

Lifecycle: one brief per project/release in project cycle; one product-wide brief in feature cycle because 02 runs once, with each feature's purpose/scope in its list. The policy definition is maintained beyond a project/release.

## 4. Template

Required: one-line summary, problem and evidence, target users, goals, success metrics (or reason not yet known and open question), non-goals, open questions. Optional: key journeys (link 03), scope (link feature list), service makeup, assumptions/risks, target schedule, competition/alternatives, change history.

```markdown
# Product brief

Status: draft | approved (scope freeze, DEC-…). Basis: stage 0 summary
and the approved stage 01 commit. Rules: policies.md.
System requirements: requirements.md. Detailed behavior: stage 04.

## One-line summary
An equipment booking service lets students find and book an available time.

## Problem and evidence
1. Students must ask several times to learn availability. Evidence:
   synthetic stage 0 turns 12–14, synthetic interviews with five students
   (2026-01-04).
2. … (mark unverified evidence and raise an open question)

## Target users
| User | Task | Value |
| --- | --- | --- |
| Student | Find and book a time | Book without an inquiry |

## Goals
1. Find an available time without inquiries.

## Success metrics
| No. | Metric | Calculation | Target | Measure when | Goal |
| --- | --- | --- | --- | --- | --- |
| Metric 1 | Search time | Median time from entering reservation screen to choosing a time | 30% lower than pre-study | Two weeks after release | Goal 1 |

## Non-goals
| Non-goal | Reason | Decision |
| --- | --- | --- |
| Automatic payments | Out of first release | DEC-003, 2026-01-05 |

## Open questions
| No. | Question | Why decide | Owner | Decide by |
| --- | --- | --- | --- | --- |
```

The example is synthetic and does not establish an actual product goal.

## 5. Checks

| No. | Check | Who |
| --- | --- | --- |
| 1 | Required sections exist; undecided ones name the open question | AI and people |
| 2 | Problem, users and goals come from user's words (source transcript/DEC); conjectures labelled; no backwards inference of intention from code/old docs | AI and people |
| 3 | Problem is not a feature name or lack of a feature | AI and people |
| 4 | Each goal has a metric or a reason not yet; each metric has calculation, target or open question and measurement time | AI and people |
| 5 | System quality objectives (e.g. response time) go into non-functional REQ and the brief references it; brief metrics are outcomes after release, not release gate | AI and people |
| 6 | Non-goals not in feature list or active requirements; each feature supports at least one goal | AI and people (possible future hub warning) |
| 7 | Link feature list, requirements and policies, do not copy them | AI and people |

## 6. Boundaries and links across four documents

| Document | Question | Unit | Lifecycle |
| --- | --- | --- | --- |
| Product brief | Why, for whom, what success, what will not be done | One document, sections/numbers | Project/release, update during work |
| Policy definition | Under what conditions is what permitted, forbidden or required | Rule row (POL) | Living across releases/projects |
| 02 requirements | What must system do (one EARS statement) | REQ row | Scope and version freeze |
| 04 spec | How does each behavior respond to conditions | SPEC row | Spec freeze |

- Brief sources: stage 0 transcript turn, stage 01 overview/CTX/roles and DEC.
- Feature list For → local goal number. Requirements can name a goal number. Non-goals ↔ feature Out of scope and excluded/deferred requirements.
- Metrics: system quality targets link non-functional REQ; business/user outcome measured after release compared to target in progress record or retrospective.
- Target user table summarizes roles; the policy definition's roles/permissions table governs authority.
- Changing approved goals/non-goals is feature change. First answer to an open question is not unless it changes approved work, as with policies.

## 7. Name

Sources use PRD, one-pager, product brief and other names for documents that explain direction. Since stage 02 is already PRD, keep product brief in English; the user decided on 2026-12-08 that the Korean name is 서비스 기획서. Other names are research terminology.

## 8. Implementation scope (same PR as policy definition)

1. Define stage 02: contract, writing order brief → feature list → requirements → policy definition, checks/template, brief first at scope freeze, goal number in feature-list For.
2. Entry skill: stage contract output, optional brief path in project settings, stage 0 summary feeds brief, changes to approved goals/non-goals.
3. Record skill: compare post-release metrics in progress record or retrospective.
4. Hub: no new ID kind; accept optional brief path without new scan behavior. NEXUS document display follows separately with policy list.
5. Bilingual research and design records.

## 9. Not verified

- Actual internal Google PRD, paywalled Lenny article and private common corporate templates (study §7.1).
- How much heavier the three-document scope freeze is in practice; measure with a synthetic project in the implementation PR.
