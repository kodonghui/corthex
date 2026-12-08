# Design: add a policy definition to CORTHEX

[한국어](2026-12-08-policy-definition-design.ko.md)

Written 2026-12-08 by the CORTHEX bot (Claude Opus design). Basis: the [Codex research report](2026-12-08-policy-definition-study.md) (36 primary sources and three practice-book pages read on 2026-12-08), the stage contract of main at `11b793f`, and a private team's policy document (format only).

**Combined design update:** the [product brief design](2026-12-08-product-brief-design.md) adds a first output to stage 02, so the policy definition is written after the brief and requirements. The policy contract, checks and lifecycle below are unchanged.

## Conclusion

**Naming decision (2026-12-08):** The owner chose the Korean name 정책 정의서, as relayed by the owner's agent. The English name is policy definition. Other names encountered in the research are discussed only as terminology evidence, not as names of the CORTHEX output. Some sources use a separate operations-planning document; that distinction is not a renaming of this output.


Make the policy definition **the second output of stage 02 PRD (alternative A)**. Keep all 13 stage numbers and keys. Stage 02 creates and approves policies (POL) alongside requirements (REQ). Keep one file for the whole project regardless of release, and continue to update it. Later stages such as 04 functional spec and 12 QA reference POL IDs. The hub reads the `policy` trace kind (default prefix `POL`).

## 1. Facts and judgment

| Distinction | Finding | Basis |
| --- | --- | --- |
| Fact (strong evidence) | Write business rules separately from procedure and implementation, in business terms, one decision per rule, tracing the evidence and where each is applied | BRG manifesto, SBVR, IIBA glossary (report S02–S10) |
| Fact (several cases) | Policies are discovered and changed from planning through operation; multiple roles (PO, legal, operations, QA) participate | Public posts by Toss, Woowa Brothers, Kakao, Karrot, LINE and Uber (S17–S31) |
| Fact (insufficient evidence) | No evidence that a separate policy definition at a fixed time before or after PRD is an industry-wide requirement | Report section 10 |
| Observation (existing CORTHEX) | Rules are scattered across 01 aggregate rules, 02 REQ and 04 SPEC exceptions and acceptance criteria, without their own ID, status, approval or evidence field | Report section 8, stage contract |
| Observation (format) | A rule list with lifecycle statuses is also a workable document format | A private team's policy document (format only) |
| Fact (Korean practice book) | Calls the document 정책 정의서, meaning rules applied to features (password, coupon stacking and retention after account closure); places it alongside requirements definition, feature list, information architecture, user flow and storyboard in service planning. A separate 운영 정책서 is an operations-planning deliverable | [비전공자를 위한 IT 실무 교양서, 05. IT 비개발 영역: 기획, 디자인, 총괄 / 2-2. 기획 산출물](https://wikidocs.net/441980), read 2026-12-08 |
| Fact (appendix) | Storyboard begins with common screen rules, e.g. error messages and date formats; also includes screen-specific policy. Does not specify boundary between policy definition and storyboard | [부록 06. IT 프로젝트 기획 용어 / 5. SB(스토리보드, 화면설계서)](https://wikidocs.net/442062), read 2026-12-08 |
| Fact (same book, chapter 03) | Requirements definition is planning output; storyboard is design output; does not mention policy documents | [03. IT 개발 업무 전체](https://wikidocs.net/441978), read 2026-12-08 |
| Not read | The youngju.dev IT deliverables guide could not be opened: DNS failure on this machine and no web archive copy found | 2026-12-08 |
| Judgment | First approval at the stage 02 scope freeze is the most natural; evidence for a separate stage remains weak. The practice book also places the policy definition with requirements in planning. Use policy definition (정책 정의서) as the name | Inference from the above |

## 2. Placement alternatives

| Alternative | Change | Benefit | Cost |
| --- | --- | --- | --- |
| **A. Second output of 02 PRD (recommended)** | 02 writes requirements.md and policies.md and approves both at scope freeze | 13 stage keys, hub, NEXUS and project settings stay; REQ can refer to POL from the start | Heavier scope freeze; might look release-scoped |
| B. New stage between 02 and 03 | Add or renumber stage keys, new checkpoint | Visible and separate approval | Changes hub table, NEXUS, memory plugin, tests, every project's stages settings and the phrase "13 stages"; no evidence a separate stage is required (report section 10); extra checkpoint for small teams |
| C. Section in 04 functional spec | Add policy section to spec.md | Rule next to behaviour | 02 REQ and 03 flow need rules before they exist; conflicts with BRG's separation of rule and behaviour; harder to reuse across features |

**Recommendation:** A has the lowest cost, and moving to B later would retain the file and ID.

**Main counterargument:** Rules continue to emerge after 02 (boundary conditions in 04, changes in operation); stage 02 ownership may suggest policies end when 02 ends, or a rule change could trigger a heavy feature-change procedure each time.

**Response:** State explicitly that the file is project-wide and living. Record later gaps as open; first answers to open questions are not a feature change unless they change approved items. If scope freeze becomes burdensome in practice, ask whether to move to B.

## 3. The six-slot addition to stage 02

| Slot | Policy definition |
| --- | --- |
| Inputs | 01 contexts and terms (CTX, TERM), aggregate rules and unresolved hotspots; stage 0 conversation and summary; decision records (DEC); applicable laws and contracts |
| Outputs | policies.md, default docs/02-prd/policies.md: one POL per rule with statement, context, source, status and uses; optional role/permission or state-transition tables, open questions and change history |
| Human view | NEXUS policy list for projects on NEXUS; otherwise Notion database, one row per policy (or one Notion page) |
| Sync | In a team with Notion as truth, truth: human, repository file a refreshed read-only copy; otherwise file is truth |
| Checkpoint | At stage 02 scope freeze with REQ, approve the active list and each open item's owner and decide-by date. An approved active rule's meaning change is a feature change |
| Trace IDs | POL-001… (kind policy). ids.policy in .corthex/project.json can set area prefixes such as POL-ROLE and digit counts such as 2 |

## 4. Template

Required: ID, Policy, Context, Source, Status, Used by. Recommended: Check. Optional: Area, Feature (feature cycle), Effective, Owner, Replaces, Recheck.

```markdown
# Policy definition

As of 2026-01-05. Use the stage 01 glossary (`docs/01-domain/glossary.md`).
Change this document first, record the decision and change history,
then update the related REQ, SPEC and TC.

## Roles and permissions (optional)

| Action | Customer | Seller | Operator | Policy |
| --- | --- | --- | --- | --- |
| Cancel order | Own order only, within one hour of payment | Not allowed | Allowed | POL-002 |

## Policies

### Orders (area)

| ID | Policy | Context | Source | Status | Used by | Check |
| --- | --- | --- | --- | --- | --- | --- |
| POL-001 | Invitations may be accepted only before seven days have elapsed since issue (server time; exactly seven days is expired). | CTX-001 | DEC-004 | active | REQ-003, SPEC-007 | Just before, at, after seven days |
| POL-002 | Customers may cancel only their own orders within one hour of payment. Exception: operators may cancel at any time. | CTX-002 | Scope freeze question 5, 2026-01-05 | active | REQ-008, SPEC-012 | Just before, at, after one hour; other customer |
| POL-003 | Payment records of cancelled orders are kept N years. | CTX-002 | E-commerce enforcement decree article 6, checked 2026-01-05 | open | none: open question 1 | — |

## Open questions

| No. | Question | Why decide | Policy | Owner | Decide by |
| --- | --- | --- | --- | --- | --- |
| 1 | How long should payment records be retained? | Depends on applicable law and business status | POL-003 | Product owner | 2026-01-12 |

## Change history

| Date | Policies | Change | Decision |
| --- | --- | --- | --- |
| 2026-01-05 | POL-001–003 | First draft | DEC-004 |
```

### Writing the statement

- One decision per row. Split independent decisions joined by "and".
- Forms: "<subject> may <action> only if <condition>", "if <condition>, <result> must hold", "<value> is determined by <method>", "exception to <policy ID>: <condition>".
- Leave out screen appearance, button, table and API names and implementation; those belong in 04, 05, 06 and 08.
- State unit, inclusive/exclusive boundary, reference event and time zone for numbers. Leave an undecided number explicitly unknown ("N days") and raise an open question; do not guess.
- For statutory sources give the provision and date checked; state that it is not legal advice.

### Statuses

| Status | Meaning |
| --- | --- |
| open | Undecided; list by number in open questions |
| proposed | Written but not yet through checkpoint |
| active | Approved and in force |
| deferred | Put off; record decision, recheck date and owner |
| removed | No longer used; keep ID, date and decision |
| replaced by POL-… | Superseded by the named policy |

A decided rule not yet reflected in REQ or SPEC is a trace gap, not a separate status. Check 5 detects it.

## 5. Checks

| No. | Check | Who |
| --- | --- | --- |
| 1 | Every policy has ID, statement, context, source, status and uses. No duplicate or reused IDs | Hub (automated) |
| 2 | One decision per row, glossary words, no conflicting or duplicate rules; exceptions name the overridden policy ID | AI and people |
| 3 | Quantities and dates have units, boundary inclusion, reference event and time zone; retroactive applicability stated when needed | AI and people |
| 4 | No screen or implementation detail in the policy statement. Screen-wide display rules (error-message wording, date formats) stay in 08 screen states or 09 design; only business decisions become POL | AI and people |
| 5 | At least one REQ or SPEC names each active policy, or there is a reason why not. Warn on a REQ, SPEC or TC referencing removed or open | Hub (warning) |
| 6 | Legal evidence has provision and date checked | AI and people |
| 7 | When a role/permission table exists, every cell is filled and agrees with its policy rows | AI and people |
| 8 | Every open policy has an owner and decide-by date | AI and people |
| 9 | (12 QA) Every checkable active policy has a TC; numerical policies have just-before, at, and just-after boundary tests | Stage 12 |

## 6. Trace links across stages

| Stage | Link |
| --- | --- |
| 01 Domain | Aggregate rules and hotspots are candidates. The event storming policy (event triggers command) is not a POL in itself; transfer only business rules requiring approval |
| 02 PRD | Optional Policies column names the POLs each REQ follows |
| 03 Flow | Decision points name POL |
| 04 Spec | From names POL (e.g. SPEC-014 ← REQ-003, FL-002, POL-005); acceptance criteria are the checkable rule result. A gap discovered in 04 becomes an open POL |
| 05 ERD, 06 API, 08 states | Usually indirect through SPEC; constraints, error responses or screen states expressing a policy result can link directly |
| 12 QA | TC names the POL tested; BUG names the POL violated |
| Records | Record a policy's source/change as DEC and link from the policy Source |

## 7. Change rules

- Changing the meaning of, removing or deferring an approved active policy is a feature change. Go through 01 again and ask separately about the affected REQ, SPEC and TC.
- Answering an open policy for the first time is not a feature change unless the answer changes approved REQ, FL or SPEC. Record the decision-maker's words as DEC and set the approved rule to active.

## 8. Implementation PR scope

1. Entry skill: stage-contract.md stage table and policy kind POL; project.md ids and the 02 stage's policies path.
2. Define skill: 02 policy contract, steps, checks, template (either inside 02-prd.md or new 02-policies.md); POL links in 04 From and checks.
3. Discover 01, build 12 and record decisions: trace guidance.
4. Hub: policy kind, default POL prefix, read the stage 02 file, check 5 warning, hyphenated prefixes such as POL-ROLE. Existing projects and NEXUS servers must keep working.
5. Save the research report and design in docs/research/ using the existing bilingual format.

## 9. Not verified at design time

- How much heavier the scope freeze becomes in actual use; measure with a sample project in the implementation PR retrospective.
- Whether NEXUS lists POL items; read its server code and identify any follow-up.
- The shared harness sync config (`~/.corthex/sync/config.json`) does not exist on this machine. The canonical source is the kodonghui/corthex repository.

## 10. Second look at the example's format (2026-12-08)

After the initial implementation, a private team's policy document, version 1.3 (format only), was reviewed again. No rule contents were copied. The coordinator approved these five format decisions for the same implementation PR:

1. **Status and trace gap.** Map confirmed to active, decided but not yet reflected to active with a trace gap, open question to open, and discarded to removed. Use `pending: change` in Used by until downstream links are reflected; it is a warning, not a reason to suppress one.
2. **Source labels.** Explain each shorthand source label once above the table rather than making readers infer the meeting, question or note behind it.
3. **Policy statement.** Present what, when and the exception in one or two sentences. Keep a short narrowing exception with its rule; separate an override or an exception requiring its own test and name the overridden POL.
4. **Open questions.** Separate blockers (Decide first with Blocks), others, and decided questions, retaining decision, place, date, POL and DEC. Do not reuse question numbers; unanswered questions retain owner and decide-by date.
5. **Optional policy flow at a glance.** A life-cycle, business state or time line can clarify three or more chained rules; independent rules need no figure. The counterargument is that figures overlap 03 user flows and can go stale. Limit them to business-level order, label each step or transition with POL IDs, omit screens/buttons/API calls, retain rows as truth, update the figure in the same change and apply checks 7 and the new check 10: every named POL exists and is not removed, and no depicted rule lacks a row. A state diagram may replace or accompany the state-transition table. Use the diagram skill's grammar and legend; the hub checks unknown/removed IDs in fenced Mermaid, but semantic agreement is reviewed by people.
