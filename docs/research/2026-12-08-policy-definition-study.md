# Study: policy definitions — service policies and business rule management in practice

[한국어](2026-12-08-policy-definition-study.ko.md)

## Conclusion

**Naming decision (2026-12-08):** The owner chose the Korean name 정책 정의서, as relayed by the owner's agent. The English name is policy definition. Other names encountered in the research are discussed only as terminology evidence, not as names of the CORTHEX output. Some sources use a separate operations-planning document; that distinction is not a renaming of this output.


- BABOK, BRG and SBVR distinguish business policies at the level of principle from business rules that can be evaluated and verified. Rules do not depend on processes or implementation.
- Cases from Woowa Brothers, Toss, Kakao, Karrot and Uber show that policies are discovered, reviewed and changed from early planning through operation. Product, operations, engineering, QA and legal have distinct roles.
- Across sources, what matters more than the document's name is making each rule's scope, conditions, results, exceptions, evidence, responsibility and change history clear, and referring to it from specifications and tests.
- Existing CORTHEX stages 01, 02 and 04 already hold some policy content; stages 05–12 implement and test it. There is no separate policy list, rule ID or lifecycle contract at the research baseline.
- There is no evidence that every company uses a separate policy definition or approves it collectively at a fixed point before or after PRD. Use the sources to inform the design, not to settle a new stage, number or template.

Research reference date and date all sources were read: **2026-12-08**. Numbers starting with S are source identifiers for this study, not project trace IDs. Internal company documents are distinguished from published policies and engineering cases; limits of access are noted. No external search used private project material.

## 1. Source summaries

### 1.1 Business analysis, standards and verification methods

| ID | Source (publisher, date/edition) and access | Class | Main point | Design implication |
| --- | --- | --- | --- | --- |
| S01 | [BABOK Guide §10.9 Business Rules Analysis](https://www.iiba.org/knowledgehub/business-analysis-body-of-knowledge-babok-guide/10-techniques/10-9-business-rules-analysis/), IIBA, v3 2015; public heading and contents | Primary, official guide | Business rules analysis is a recognized technique; the detailed section was not public | Supports analysis as a discipline, not a particular document or prescribed timing |
| S02 | [BABOK Guide Appendix A: Glossary](https://www.iiba.org/career-resources/a-business-analysis-professionals-foundation-for-success/babok/glossary/), IIBA, v3 2015; page date not shown | Primary, official terminology | Policy is guidance at a higher level; rules are specific and can be enacted and verified. Behavioral rules express obligations and prohibitions; definitional rules establish concepts | Separate broad intent from a testable rule |
| S03 | [Global Business Analysis Core Standard](https://www.iiba.org/globalassets/standards-and-resources/core-standard/iiba-core-standard.pdf), IIBA, 2017, BABOK v3 companion, §2.3, CS 5.1–5.5 | Primary, official publisher summary | Requirements traceability can include rules, designs and components. Maintenance, change impact, priority and approval are lifecycle activities | Trace rules to requirements, decisions and affected artifacts |
| S04 | [Business Rules Manifesto](https://www.businessrulesgroup.org/brmanifesto.htm), Business Rules Group, v2.0 2003-11-01, articles 1–5 | Primary, method | Rules are central to requirements; express them declaratively, apart from process and enforcement; manage exceptions as rules and check consistency | Avoid independent redefinition of the same condition in each screen or process |
| S05 | [Defining Business Rules — What Are They Really?](https://www.businessrulesgroup.org/first_paper/BRG-whatisBR_3ed.pdf#page=15), BRG, [3rd edition](https://www.businessrulesgroup.org/first_paper.php), 2000, mainly chapter 3 | Primary, method | Refine ambiguous statements discovered in business into individual rules that cannot be decomposed without loss; ground them in terms and facts | One decision per rule and glossary linkage |
| S06 | [Semantics of Business Vocabulary and Business Rules (SBVR) v1.5](https://www.omg.org/spec/SBVR/1.5/PDF), OMG, 2019-10, §§16–18 | Primary, standard text | Distinguishes policies, rules and advice in defined business vocabulary; supports definitional and behavioral rules, exceptional permissions and enforcement levels | Separate meaning, obligation and exceptions from implementation |
| S07 | [Decision Model and Notation overview](https://www.omg.org/dmn/), [v1.6 adoption](https://www.omg.org/spec/DMN/1.6/), OMG, adopted 2026-09; [v1.5 decision table excerpt](https://www.omg.org/spec/DMN/1.5/PDF#page=71), adopted 2024-08; v1.7 beta 2026-09 | Primary, official overview and prior edition excerpt | Describes decision logic independently of process models, with input combinations, results and hit policy | Decision tables for complicated conditions; not every rule needs one |
| S08 | [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html), [public terminology preview](https://www.iso.org/obp/ui?_escaped_fragment_=iso%3Astd%3Aiso-iec-ieee%3A29148%3Aed-2%3Av1%3Aen), 2018-11 (2nd edition), reconfirmed 2024; DIS revision under development | Primary, standard overview/preview | Requirements express needs and related conditions and constraints; trace matrices connect higher and lower items | Rules can be sources of requirements; full standard not examined |
| S09 | [Business Policies, Business Rules, and Rulebook Management: Let Us Be Well-Governed](https://www.brcommunity.com/articles.php?id=b648), Business Rules Journal, 2012-04 (excerpt of 2011 book) | Primary, method author | A rulebook keeps vocabulary and rules, original evidence, interpretation, change history and current enforcement; governance includes deployment and retirement | Keep an authoritative rule, provenance and lifecycle |
| S10 | [RuleSpeak Sentence Forms](https://www.rulespeak.com/en/RuleSpeak%20Sentence%20Forms%20v2-2-3.pdf), Business Rule Solutions, copyright 2001–2009, pp. 2–4 and examples | Primary, method | Consistent natural-language forms distinguish obligations and prohibitions from permissions and advice | Small teams can write rule-level records without an engine |
| S11 | [ISTQB CTFL Syllabus v4.0.1](https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf), ISTQB, 2024-09-15, §§2.2.3–2.3, 4.2.2–4.2.4, 4.5.2 | Primary, testing syllabus | Test feasible decision-table combinations, boundaries and state transitions; plan regression by impact | Connect tests to each verifiable rule and its changes |

### 1.2 Law and public authorities

| ID | Source (publisher, effective/publication date) | Class | Main point | Design implication |
| --- | --- | --- | --- | --- |
| S12 | [Personal Information Protection Act art. 21](https://www.law.go.kr/lsLawLinkInfo.do?chrClsCd=010202&lsJoLnkSeq=1020398651), Republic of Korea, Act 21445, effective 2026-09-11 | Primary, law | Prompt destruction of unnecessary personal information, non-recoverable measures, statutory retention exception, separate storage and management | Record destruction triggers and lawful exceptions by data category |
| S13 | [Personal Information Protection Act art. 30](https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1006185717), effective 2026-09-11 | Primary, law | Establish and disclose a privacy notice including purposes, periods, disposal methods and statutory retention | Distinguish internal rules from public notices but keep them consistent |
| S14 | [Enforcement decree art. 16](https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1032356231), Presidential Decree 36804, effective 2026-11-10 | Primary, law | Destruction methods by electronic or other medium, including technical exceptions where permanent deletion is very difficult | A delete button or disabled account does not prove destruction |
| S15 | [E-commerce consumer protection enforcement decree art. 6](https://www.law.go.kr/LSW/lsLinkCommonInfo.do?lsJoLnkSeq=1018638379), Presidential Decree 36900, effective 2026-12-01 | Primary, law | Statutory retention periods by transaction record type for covered businesses | Check source and applicability of retention exceptions |
| S16 | [Privacy notice drafting guidance (April 2026 revision)](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030040&nttId=12018), Personal Information Protection Commission, 2026-04-23; notice and attachment listing only, not PDF text | Primary, official guide announcement | Guidance and examples support appropriate transparent public notices | Follow the applicable guidance; no claim about details of unread PDF |

### 1.3 Korean IT companies — internal work and public documents

| ID | Source (publisher, date) | Class | Main point | Design implication |
| --- | --- | --- | --- | --- |
| S17 | [Interview on planners and developer collaboration](https://techblog.woowahan.com/4122/), Woowa Brothers, 2021-06-07 | Primary, practitioner interview | Planners review policies and specifications with peers after project selection; delivery fee planning coordinates merchant settings, app, ordering and customer notices | Policy can span several interfaces and teams |
| S18 | [Four A/B experiments on the minimum order amount bar](https://techblog.woowahan.com/26379/), Woowa Brothers PM, 2026-06-26 | Primary, practitioner tech blog | Gathered existing benefit policies and decided display priority by basket conditions; UI, promotions and business strategy interact | Consider overlapping price and coupon conditions and priority |
| S19 | [Migrating a page with ten million monthly visitors using AI](https://techblog.woowahan.com/28589/), Woowa Brothers, 2026-11-27 | Primary, practitioner interview | A first-come coupon rule concerns use order, not receipt order; exhausted coupons show as closed even if obtained. Humans decided it and pinned regression tests | Do not let a migration or AI invent a rule |
| S20 | [Strategy and implementation for valuable tests](https://toss.tech/article/test-strategy-server), Toss, 2024-10-24 | Primary, practitioner tech blog | Separates domain policy unit tests, user journey acceptance tests and serialization tests; checks promotion age boundaries | Testing a rule differs from testing integrated behavior |
| S21 | [Toss Income tax refund E2E automation journey](https://toss.tech/article/income-qa-e2e-automation), Toss Income QA, 2025-12-02 | Primary, practitioner tech blog | For many exceptions and tax rules, QA participates from planning/design, tests user journeys and checks after deployment | QA can surface ambiguity before implementation |
| S22 | [Recommendation team's DDD adoption](https://tech.kakao.com/posts/555), Kakao, 2022-12-12; indexed body read, direct page returned JavaScript shell | Primary, practitioner tech blog | Project participants discovered events, commands and business rules via event storming and centralized domain knowledge | Discovery of rules can precede implementation specs |
| S23 | [Kakao privacy management framework](https://privacy.kakao.com/protect?lang=ko), Kakao, page date not shown | Primary, official operations description | Review collection, transfer and storage at introduction; revisit authority, use and disclosure when operation changes; check destruction on closure | Data lifecycle calls for review before, during changes and at termination |
| S24 | [2024 ESG report, privacy and information security](https://www.kakaocorp.com/media/esg-resource/pdf/Kakao_ESGReport2024_KR.pdf#page=32), Kakao, released 2025 (exact date unverified) | Primary, official company report | Board and ESG committee oversee key security matters; ERM committee participates in policy establishment | Corporate governance and feature-level approval are distinct |
| S25 | [Common operating policy for a healthy local community](https://about.daangn.com/company/pr/archive/당근-건강한-지역-커뮤니티-연결-위한-공통-운영-정책-발표/), Karrot, 2024-11-13 | Primary, press release | Published common principles spanning service-specific guides, situational prohibitions and restrictions; revised earlier guides | Consolidate shared rules and keep revision history |
| S26 | [Privacy policy and user protection committee launch](https://about.daangn.com/company/pr/archive/당근마켓-프라이버시-정책-및-이용자보호-위원회-출범/), Karrot, 2022-04-04 | Primary, press release | Outside legal/academic experts participate in policy monitoring, dispute mediation and complaint review | Distinguish consultation from final internal approval |
| S27 | [OpenChain certification and stronger OSS management](https://engineering.linecorp.com/ko/blog/line-achieves-openchain-isoiec-5230-certification), LINE Open Source Program Office TF, 2023-08-25 | Primary, practitioner tech blog | Compared existing rules with external standards, revised and documented legal, patent, security and CTO responsibilities; added education and development checks | Specific example of policy ownership, review, evidence and rollout, not a service-feature rule |
| S28 | [Naver post operating policy](https://policy.naver.com/policy/service_group.html), NAVER, announced 2026-07-06, effective 2026-07-07 | Primary, public policy | Sets report review, posting restriction/deletion, sanctions, appeal targets and periods, applicable laws and specific policy links | Public policy example with scope, effective date, exceptions, reconsideration and notices |
| S29 | [Privacy notice amendment, 2026-05-22](https://privacy.coupang.com/ko/notice/?mod=document&uid=141), Coupang, announced/effective 2026-05-22 | Primary, public change notice | Publishes targeted services, changed retention rules and removed data in before/after table, effective date and inquiries | Change history can record subject, former/new value, effective date and retirement |
| S30 | [Privacy notice v11.0](https://privacy.coupang.com/ko/center/coupang/coupang-v11-0/), Coupang, effective 2022-11-25, historical edition | Primary, public policy | Maps information, retention periods and laws in tables, states edition and effective date; older editions separately readable | Evidence of edition preservation and legal retention rules; not the current notice |

### 1.4 Overseas companies — management, expression and development

| ID | Source (publisher, date) | Class | Main point | Design implication |
| --- | --- | --- | --- | --- |
| S31 | [Customer Support Automation Platform at Uber](https://www.uber.com/us/en/blog/customer-automation-platform/), Uber Engineering, 2021-07-14 | Primary, internal-system tech blog | Policy Engine lets operations author customer support SOPs, supplies simulations, version statuses and deployment/change audit logs | Concrete ownership, testing, versioning, immutable approved versions and effective versions; SOP not identical to declarative rule |
| S32 | [Refund and cancel payments](https://docs.stripe.com/refunds), Stripe, continuously updated docs, publication date not shown | Primary, official product docs | Explains refund/cancel feasibility by payment outcome and method, cumulative ceiling, insufficient balance exceptions, fees, deadlines, email conditions and interface | Policy, state, operations and API relate within one topic |
| S33 | [Product Development Flow](https://handbook.gitlab.com/handbook/product-development/how-we-work/product-development-flow/), GitLab, living handbook | Primary, public internal handbook | Issue description is the reference, separates problem/solution validation from implementation, considers limits, storage and legal risk in design and again at planning | Rules can also be managed in an issue-centered workflow |
| S34 | [REST API endpoints for rules](https://docs.github.com/en/enterprise-server@3.22/rest/repos/rules), GitHub Enterprise Server 3.22 docs, history and version fields | Primary, official product docs | Separates ruleset and version identifiers, exposes when/by whom changed and historical states | Distinguish rule identity, version and audit; product repository-control feature, not planning template |
| S35 | [What is a Product Requirements Document?](https://wac-cdn.atlassian.com/agile/product-management/requirements), Atlassian, living article | Primary, company's practice/product guide | Confluence PRD template shares objectives, assumptions, requirements, designs and excluded scope | Comparison evidence for short linked documents and PRD focus |
| S36 | [Merge request approval policies](https://docs.gitlab.com/user/application_security/policies/merge_request_approval_policies/), GitLab, living product docs | Primary, official product docs | Describes policy file schema, authority, MR-based changes, effective time and deletion | Configuration with history, limited to development approval policy |

**Count:** 36 source entries, 36 primary, 0 secondary, all read 2026-12-08. Multiple links from the official publisher count together. Primary means a standard or guide from the institution, method from its author, or company's own policy, practice or technical explanation, not independent audited empirical research. S01: heading and contents only; S07: official overview, editions and prior 1.5 excerpt; S08: paid standard's public preview; S16: announcement only; S22: indexed body. The study does not claim more than those portions.

### 1.5 Supplementary naming and deliverables study

In addition to the 36 primary source entries, three pages of the WikiDocs Korean practice book 《비전공자를 위한 IT 실무 교양서》 were read via Aside on 2026-12-08. A practice-book explanation is not an industry-wide standard.

| ID | Source and original section titles | Read | Finding and limit |
| --- | --- | --- | --- |
| S37 | [02. 제2부. IT 업무 전체 구조 / 03. IT 개발 업무 전체](https://wikidocs.net/441978), 2-1. 기획 단계 / 3. 단계별 산출물과 참여자 | 2026-12-08 | Describes requirements definition as a planning output and storyboard as a design output; does not name a policy document or its stage |
| S38 | [02. 제2부. IT 업무 전체 구조 / 05. IT 비개발 영역: 기획, 디자인, 총괄](https://wikidocs.net/441980), 2-2. 기획 산출물 | 2026-12-08 | Names 정책 정의서 (policy definition), a record of rules applied to features, e.g. password, coupon stacking and retention after account closure; lists it alongside requirements definition, feature list, information architecture, user flow and storyboard as a service planning output; distinguishes operations planning's 운영 정책서 |
| S39 | [07. 부록. IT 용어 / 부록 06. IT 프로젝트 기획 용어](https://wikidocs.net/442062), 1. 요구사항 정의서(명세서) / 5. SB(스토리보드, 화면설계서) | 2026-12-08 | Storyboard starts with common policies (error messages, date formats) and also states per-screen policies; no precise boundary with independent policy definition given |

S38 supports the Korean name and placement alongside requirements in planning. S39 shows that both shared display rules and business rules may be called policies. How CORTHEX distinguishes them is a design judgment. The youngju.dev IT project deliverables guide was not read because the domain did not resolve and no web archive copy was found; it is not used as a source.

## 2. Meaning and timing of documentation

### 2.1 Policy, rule, constraint and procedure

| Term | Meaning | Synthetic example | Evidence |
| --- | --- | --- | --- |
| Business policy | Organizational direction or principle that may need interpretation | Keep data only as long as needed for the customer | S02, S06, S09 |
| Definitional/structural rule | Classification, derivation or criteria establishing concepts | Remaining refundable amount is paid amount minus prior refunds | S02, S05, S06 |
| Behavioral/operative rule | Obligation or restriction on who must/must not do what; violation is possible | Cumulative refund must not exceed original payment | S02, S04, S06 |
| Solution requirement | System ability or condition meeting needs and constraints | When a refund is requested, check remaining refundable amount and refuse excess | S03, S08 |
| Functional specification | Concrete outcome, error behavior and acceptance criteria for action, input and condition | If balance is 2,000 won and request 2,001 won, refuse and leave refund records and balance unchanged | S08, CORTHEX 04 |
| Standard operating procedure | Sequence of actions by persons or systems | Agent receives request, checks transaction, processes and informs | S04, S31 |
| Public terms, operating policy, privacy notice | Rights, duties, standards and processing disclosed to users; purpose differs from internal policy | Public sanction criteria and appeal channel | S13, S25, S28–30 |

One document may hold principles and rules. Principles alone cannot verify particular outcomes; describing screens alone loses the reason for the rule. BABOK definitional rules include classification and calculation as well as word definitions, so a price calculation and a payment limit are different types.

BRG (2003) calls for explicit natural-language rules apart from processes, exceptions as rules and review by domain experts. SBVR addresses business semantics, obligations, prohibitions, enforcement strength and exceptional permission. A role's authority (only an operator may approve) differs from enforcement responsibility (server checks). DMN separates decision logic from process models. These support **logical separation**, not a standard number of files or stages. ISO 29148 treats conditions and constraints as part of requirements, supporting policies as sources of requirements; the paywalled body was not checked, so no claim that it mandates a policy definition or particular timing.

### 2.2 Who writes, reviews and confirms in practice

| Case | Discovery and author | Observed review/approval | Afterward |
| --- | --- | --- | --- |
| Woowa Brothers S17–19 | PM/planner gathers logic, policies and specs and coordinates interfaces; existing rules reinterpreted for changes | Peer and cross-team review; engineers decide coupon rule AI misread. No company-wide approval forms or authority disclosed | Experiment, monitor, improve; pin intended behavior with regression tests |
| Toss/Toss Income S20–21 | Developers write rule-level tests; QA learns requirements/history from early planning/design | QA participates in risk and priority; exact final policy approver not disclosed | Journey integration tests and live monitoring |
| Kakao S22–24 | Workshop participants discover domain rules; privacy reviews begin at planning | Dedicated privacy/security organizations, leaders and committees described; company governance differs from feature approval | Recheck changes and disposal at shutdown |
| Karrot S25–26 | Service-specific guides consolidated into common standards and revised | External advice, complaint and dispute committee disclosed; final internal approval not the same | Revise as users and operational needs change |
| LINE S27 | Dedicated team compares existing rules with certification criteria and revises across teams | Documents legal, patent, security, CTO and committee responsibilities; ultimate approval chain not disclosed | Education, communication and development checks, not just release |
| Uber S31 | Local operations author policy flows reflecting exceptions and differences from wiki SOP | Author tests, pre-evaluation, validity checks of readiness transitions; approver titles not disclosed | Select applied version; audit changes and deployments |
| GitLab S33 | PM, designer and engineer design solution after issue validation, refining requirements and limits | Stage owner maintains source; team, leadership and legal review where relevant | Recheck legal risk in implementation plan, verify and learn after release |

Observed points include problem/domain discovery that may precede PRD (S22), concretizing rules during scope/spec discussion after goals (S17–18, S33), checking testability before/during implementation (S20–21, S31), and revision in operation (S23, S25, S29, S31). Do not combine different companies into one supposed fixed PRD process.

Policy meaning and business intent may be reviewed by PM/PO and domain experts; exceptions/customer service by operations; legal needs/retention by legal or privacy roles; implementation, data and API constraints by engineers; testable conditions and regression risk by QA. This is a synthesis, not a universal RACI. Small teams may combine roles, but authorship, interpretation, approval and verification remain different activities.

## 3. Contents of a policy definition

| Topic | What to record or ask | Evidence | Scope of evidence |
| --- | --- | --- | --- |
| Purpose, source, scope | Reason, higher policy/law/decision, service/domain/customer scope | S05 S09 S12 S25 S31 | Common |
| Terms, definition, classification | Meaning of same subject, validity, expiry, eligibility, formula | S02 S05 S06 S32 | Common |
| Roles and permissions | Actor, ownership/organization, action permission/denial, exception authority | S06 S23 S27 S31 | Common |
| Business state and transitions | Which action and next state; invalid transition and repetition | S06 S11 S18 S32 | Common; not screen loading states |
| Counts, time, limits | Amount, frequency, duration, unit, inclusion, reference time, excess outcome | S10 S20 S28 S32 | Common |
| Account and data lifecycle | Signup/closure/suspension, purpose, data, disposal trigger, period, legal exceptions and method | S12–16 S23 S28–30 | Common; verify legal applicability |
| Exceptions, violations, priority | Default, exact exception, approver, conflicting rule order and consequences | S04 S06 S07 S18 S28 S32 | Common |
| Notification/disclosure | Event, recipient, content and timing, required vs optional, business outcome on failure | S13 S28 S29 S32 | Common; retry implementation belongs in spec |
| Operation, reports, sanctions, support | Prohibited actions, review, sanction, appeal/dispute/support criteria | S25 S26 S28 S31 | Common |
| Money, fees, benefits | Fee bearer, payment/refund limit, coupon eligibility and priority, calculation, rounding, unit | S17 S18 S19 S32 | Money rules common; rounding is an additional question, not shown by all |
| AI/third-party data handling | Disclosure, outsourcing, uses, risk and responsibility | S23 S24 S27, CORTHEX 04 | Field-specific; actual model/prompt/cost rules vary |
| Enforcement strength | Strict, exception approval, later justification | S06 §18.1.3 | Concrete classification in SBVR, not a universal mandatory field |
| Version test status and cohorts | Pre-application simulation, immutable final version, experiments | S31 | Uber platform case, not mandatory small-team procedure |
| Statutory public notice process | Change notice, effective date, contact and privacy notice | S13 S28 S29 S30 | Common; deadlines vary by terms, law and change |

Recurring structures: (1) clarify principles and scope (S02, S09, S25); (2) discover ambiguity and write individual rules with permission, conditions, values and outcomes (S05, S06, S10); (3) express complex conditions in decision tables and sequences/transitions as flows/state tables (S07, S11); (4) review with product/domain roles and link implementation, acceptance criteria and verification (S04, S09, S17, S20, S31); (5) keep history and applied version (S09, S29–31). These are synthesized from evidence, not a common company template.

## 4. Document boundaries and traceability

### 4.1 What goes where

Synthetic invitation issuance/acceptance for a small online service; compare BRG rule independence (S04), ISO/IIBA traceability (S03, S08), DMN (S07) and CORTHEX. Not a reconstruction of any company's documents.

| Document | Main question | Example | Link |
| --- | --- | --- | --- |
| Policy definition/rulebook | What is permitted, forbidden or required? Subject, condition, result, exception and source | Accept only before seven days since issue; no route/button | Individual rule, terms, domain, source |
| PRD | User need, goal, feature, scope, priority | Appropriate person may join in the specified period | REQ refers to rule, sets scope |
| User flow | Normal/failure branches of user goal | Open invite, check conditions, accept or show expiry | FL decision refers to rule |
| Functional spec | What system does and does not do at each input/outcome | Check validity, join if valid, refuse unchanged if expired; reissue conditions | SPEC references REQ/FL/rule; acceptance criteria verify result |
| Screen definition | Information, interaction, state, wording | Disable acceptance on expired invite, explain/reinvite | SCR links SPEC/API response and rule if needed |
| ERD/schema | Data, relations, integrity, retention | Issue/expiry timestamps, status, ownership, unique constraint, disposal data | TBL/constraint links SPEC/domain rules; time-dependent refusals may need more than DB constraint |
| API contract | Input/output, shape, errors, HTTP statuses, authority | Success and expiry error, authorization check | API ID/operationId links SPEC; error expresses policy result |
| Tests | Does actual behavior meet rule? | Before/at/after expiry, unchanged membership on refusal, roles | TC names rule/criteria/API#response/SCR#state; expected and evidence in test source |

Some overlap between policy and requirement is normal. Deduplication does not mean removing numeric limits from OpenAPI or exact expected values from tests. The distinction is between authoritative values and their derived expressions. When a policy changes, compare derived interfaces, behavior and tests with it instead of deciding the value independently.

### 4.2 Example trace and change impact

Extend S03/S08 trace relationships to rules. IDs are synthetic, not evidence that CORTHEX already has policy IDs.

| Item | Source or derived statement | Upstream | Downstream |
| --- | --- | --- | --- |
| Synthetic BR-001 | Accept before seven days elapsed (server time) | DEC-001, TERM-001, CTX-001 | REQ-001, SPEC-001 |
| REQ-001 | Join via valid invitation | BR-001, CTX-001 | FL-001, SPEC-001 |
| FL-001 | Valid/expired branch | REQ-001 | SPEC-001, SCR-001 |
| SPEC-001 | Period and authority check, acceptance/refusal, unchanged data | BR-001, REQ-001, FL-001 | API-001, TBL-001, SCR-001, TASK-001, TC-001–003 |
| TBL-001 | Issue/expiry/status storage and expiry calculation | CTX-001, TERM-001, SPEC-001 | Persistence and migration |
| API-001 and SCR-001#expired | Accept/expiry error and expiry notice | SPEC-001, API-001#409 | TASK-001, TC-002 |
| TASK-001 | Validation service, API and screen | SPEC-001, API-001, SCR-001 | PR, commit, test code |
| TC-001–003 | Before, exactly at, after expiry | BR-001, SPEC-001, API-001#409, SCR-001#expired | Run evidence, BUG/fix PR if failure |

- **Source:** store the declaration once; link its ID/source elsewhere. Compare derived values in schemas/fixtures to it (S04, S09).
- **Forward trace:** find justification, affected features and implementation.
- **Reverse trace:** start from failed tests or changed screens to see SPEC and violated rules. Include all users of a shared rule.
- **Relationship types:** source, implementation, verification are different many-to-many relationships. Distinguishing their meaning helps impact assessment; word similarity alone does not determine inconsistency.

Changing expiry from seven to three days raises retroactivity, stored/calculated expiry, error notice, API response and test boundaries; if shared between app and operator screen, consider both. Mark unaffected artifacts (e.g. unrelated RGB or API response shape) with reason. Finding derived links and determining the effective version are distinct tasks.

## 5. Policy IDs, versions, approval and history

| Approach | Identifying unit | Change, version, application | Retirement/caution | Evidence |
| --- | --- | --- | --- | --- |
| Business rulebook | Each rule's source and enforcement | Who interpreted, when/why, history, current enforcement | Governance manages deployment and retirement; no required ID string format | S09 |
| Public operating policy | Document name, topic, service | Naver separates notice/effective dates; Coupang before/after, effective date and retired items | Past editions and retired items public, internal row IDs/retention unknown | S28–30 |
| Uber support engine | Policy and version | Draft, Shadow, Final, Live; testing/evaluation before final immutable version; select applied version and audit actor/time/change | Experiment may use another version, not simply latest | S31 |
| GitHub rulesets | Ruleset ID and version ID | Query changes, actor and version state | Product history feature, not planning format | S34 |
| GitLab configuration | Policy name/config/MR | MR changes, merge and effect can differ in time | Deletable; no evidence of internal planning retirement criteria | S36 |
| CORTHEX trace IDs | Stable REQ, SPEC etc. plus DEC | No reuse/renumber; record removals/deferrals, human checkpoint, trace documents/code | Rule kind, effective dates and rule versions undefined | Baseline contract |

Distinguish four kinds of metadata: **item ID** (identity across changes; replacement/splitting may need a new ID and link); **version** (changed wording of one ID or entire document; document-only version may obscure changed rows); **effective period** (approval, notice, start and end may differ; retroactivity separate); **lifecycle** (draft, undecided, approved, in force, deferred, retired; approval before enforcement possible).

No observed standard prescribes the prefix POL-001, version scheme or fixed retirement procedure. Document-level versions (Coupang), item-level versions (Uber/GitHub), and commit history (CORTHEX/GitLab) are distinct. There is support for separating change history and effective date, but the extent of small-team management is a design decision.

## 6. Examples of rules based on law

Applicability and interpretation depend on the operator/controller, information and contract. These are exercises in separating published provisions into rules as read on the study date, not legal advice for a project.

### Example 1. Personal data purpose and statutory retention

Basis: [Act art. 21](https://www.law.go.kr/lsLawLinkInfo.do?chrClsCd=010202&lsJoLnkSeq=1020398651) (S12), [art. 30](https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1006185717) (S13), [decree art. 16](https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1032356231) (S14), with PIPC notice guidance announcement S16.

| Distinction | Candidate rule |
| --- | --- |
| General | Destroy unnecessary personal data promptly when purpose or retention period ends |
| Retention exception | Keep only information another law requires, separately managed; not all data indefinitely |
| Method | Permanently delete electronic files so not recoverable as a rule, check technical exceptions and other media under decree |
| Disclosure | Privacy notice reflects purposes, periods, procedure/method, retained categories and legal basis |
| Derived test | How is end of need determined? Does deleted data reappear? Are only legally retained records separate and not exposed as normal records? |

The provisions do not grant identical 30/90-day grace periods to every service. Account departure, inaccessible data, legal retention and actual destruction are distinct. Examine caches, backups and outsourced storage during design, but do not invent backup durations from the law.

### Example 2. Transaction record retention

[E-commerce enforcement decree art. 6](https://www.law.go.kr/LSW/lsLinkCommonInfo.do?lsJoLnkSeq=1018638379) (S15) specifies periods for covered business records: advertising six months, contracts/withdrawal five years, payment/supply five years, consumer complaints/disputes three years; intermediary scope is limited. Coupang's historical notice S30 mapped legal basis to item and period, and the amendment announced 2026-05-22 (S29) changed refund/compensation data retention. This supports linking specific items to reason, period and change history, not copying periods to unrelated non-transaction services. Check applicable provisions, record event, scope and disposal after expiry.

## 7. From policy to tests in practice

S20 separates fast domain-policy unit tests from journey integration acceptance tests. S21 describes early QA involvement. S19 pins a human interpretation of coupons in regression tests. S31 lets policy authors check scenarios before a version goes live. ISTQB decision table, boundary, state-transition and impact analysis (S11) connect these to test design.

### 7.1 Simplified decision table and cases

Synthetic example, not a particular company or existing CORTHEX feature. Three conditions (addressed person, unused, unexpired). Rows represent decisions for explanation, not a full DMN model. Intended unique hit; dash means irrelevant. Missing invite and invalid input are outside this table and need separate specs.

| Rule | Addressed | Unused | Before expiry | Decision | Expected effect | Related rules |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | No | – | – | Prohibited | No change | BR-002 |
| D2 | Yes | No | – | Already used | No change | BR-003 |
| D3 | Yes | Yes | No | Expired | No change | BR-001 |
| D4 | Yes | Yes | Yes | Allowed | Membership and use recorded | BR-001–003 |

Three binary conditions yield eight combinations; D1 covers four, D2 two, D3/D4 one each. If all feasible, one test per row yields 4/4 reduced decision-table coverage, not all eight experiments, all boundaries, transitions or integration tests.

| Synthetic TC | Given and When | Then | Relationship |
| --- | --- | --- | --- |
| TC-001 | Addressed invitee, unused, just before seven days | Success; membership/use once | BR-001, D4, SPEC-001 |
| TC-002 | Same invitee/unused at exactly seven days | Expired refusal; membership/use unchanged | BR-001, D3, SPEC-001 |
| TC-003 | Same just after seven days | Same as TC-002 | BR-001, D3, SPEC-001 |
| TC-004 | Not addressed, still valid | Prohibited; other person's data/authority unchanged | BR-002, D1 |
| TC-005 | Addressed, already used, still valid | Repeat refused; no extra membership | BR-003, D2 |
| TC-006 | Accepted before expiry, retry after expiry | D2 priority; no second use | BR-001/003, D2, transition |

Inclusion at exactly seven days is decided here. Time zone, server clock, precision and concurrent acceptance are further questions for spec, implementation and verification; tests must not decide them arbitrarily. A disabled UI button alone does not establish server enforcement or unchanged data.

### 7.2 Regression scope after change

Example seven-to-three-day revision.

| Impact | Evidence and verification |
| --- | --- |
| Direct | New boundary before/at/after, prior items under old rule, effective time |
| Decision table | D3/D4 expiration and preservation of D1/D2 priority; justify checking unchanged rows |
| Implementation | Inspect actual server judgment, issue/expiry data, scheduled work, dependents and cache; pre/post migration if needed |
| Interface | Response contract, error code, screen notice and required text |
| Operation | Existing invitation explanation, support guidance, notice |
| Evidence | Rule unit tests, affected API/screen integration, side effects when rule should not apply, version/commit/result |

Regression is more than rerunning tests of the changed row. S11 sets maintenance scope by risk, size of change/system and impact analysis; S03 traces related artifacts. This is an example applying both, not proof an automated trace tool completed verification.

## 8. Existing CORTHEX overlap and gaps

Baseline: repository HEAD `11b793f`, clean tree at start of the study; no implementation changes made by the study. Links point to the repository's corresponding reference files, which later work may change.

| Stage/source | Present contract and traces at baseline | Missing from a standalone-rulebook perspective |
| --- | --- | --- |
| [01 Domain](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-discover/references/01-domain.md) | Aggregate rules, evidence/confidence, hotspots, event/time-triggered DDD policies, dependencies, CTX/TERM; Given–When–Then command examples passed to 04/12 | Rule IDs, versions/effective dates, cross-domain rulebook; DDD event policy not all service policies |
| [02 PRD](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-define/references/02-prd.md) | Stage 0 goals/constraints and CTX/TERM to EARS REQ; type, priority, source, status and scope; payment, refund and notification examples | Independent policy IDs and reference column |
| [03 Flows](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-define/references/03-user-flow.md) | REQ/CTX/TERM, normal/failure branches, REQ and SCR links | Independent decision rule source |
| [04 Spec](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-define/references/04-functional-spec.md) | SPEC From REQ/FL, conditions, behavior, exceptions, acceptance criteria; access, state, repeats, concurrency, limits, data exposure; AI provider handling/retention date/approval | Reusable rule IDs, per-rule approval and changes |
| [05 ERD](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-contract/references/05-erd.md) | Data requirements/aggregate rules to TBL and constraints, FKs, deletes, uniqueness, comments, migration, AI records | Policy IDs for integrity and retention |
| [06 API](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-contract/references/06-api.md) | API/SPEC per operation, permissions, values/formats, responses and codes; DEC error meaning; breaking-change checks | Source rule IDs or applied versions |
| [07 Sitemap](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-screen/references/07-sitemap.md) | SCR/routes/access, context/terms, removed screens | Source rule by policy ID |
| [08 Screen states](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-screen/references/08-screen-states.md), [09 Mockup](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-screen/references/09-mockup.md) | Normal/loading/empty/error/permission/stale, screen behavior for responses, limits/reset notices; mockup behavior/tokens | Authority/limit linked to central rule |
| [10 WBS](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-build/references/10-wbs.md), [11 Development](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-build/references/11-development.md) | TASK to SPEC/API/SCR; approved bounds, PR, affected acceptance tests, contract-first | Policy ID not required in PR/task/commit |
| [12 QA](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-build/references/12-qa.md) | TC to FL, SPEC criteria, API#response, SCR#state and nonfunctional REQ; access, state, limits, deletion; BUG | Separate rule coverage or direct policy reference |
| [Stage contract](../../plugins/corthex/skills/corthex/references/stage-contract.md) | 13 stages and records, six slots, ID retention, approved changes, delegation, source of truth | No policy stage or kind, effective dates or approval timing |

Stage 01's event storming "policy" is specifically an event-to-command relationship, not equivalent to the broader service policy including timing, constraint or obligation (e.g. destroy particular data after expiry). If the aggregate rule or REQ/SPEC already captures an approved intent or legal basis, the baseline contract does not imply re-approval or reinterpretation. Nor does research alone prove the need for an independent stage. The existing change procedure revisits from 01 for changes to approved work; bugs are reproduced and their causal documents corrected first. Impact on stage, ID, output and checks is a separate design decision.

## 9. Design materials for small teams

Candidate elements only, not mandatory standard fields or a final stage/prefix. Compare lean templates.

### 9.1 Format alternatives

| Type | Composition | Evidence and limits |
| --- | --- | --- |
| Rule list (table/Markdown/spreadsheet) | One rule per row, terms, scope, decision, source, status, related items | S05 S09 S10; no exact CORTHEX row template or verified student team outcomes |
| Topic policy principles/rules | Purpose, scope, principles, domain rules, exceptions, related policies | S25 S28; public policies, internal rulebook may be more detailed |
| Decision/role/state table | Conditions, result/permission, conflict resolution; state/event/condition/next state | S06 S07 S11; useful for complex combinations, not every rule |
| Rules section in issue or spec | Condition, decision, review, links in source issue/document | S33 S35; shared source instead of separate file, need consider cross-feature trace |
| Executable policy/rule config | Per-version authoring, test, active status, history | S31 S34 S36; automation examples, no engine requirement for small teams |

### 9.2 Candidate required fields

| Field | Meaning | Evidence |
| --- | --- | --- |
| Rule ID and short title | Stable identifier; prefix undecided | S03 S08 S09 S34, existing ID principles |
| Scope/domain | Role, subject, work, service/context | S06 S25 S31, CTX/TERM |
| Statement (condition and decision/obligation) | One judgment; optionally distinguish definitional and behavioral | S02 S04–06 S10 |
| Evidence | Decision maker, meeting decision, law/edition, external contract | S05 S09 S12–15 |
| Exceptions/conflicts | No exception confirmed, exception ID and precedence, unresolved | S04 S06 S07 S18 |
| Owner/status | Deciding role, draft/open/approved/retired; not same as effect | S09 S27 S31, checkpoints |
| Related REQ/SPEC or no-use reason | Use trace; unfinished links indicated by status | S03 S08 S09 |
| Verification criterion/example | Testable expected result and later TC link | S02 S11 S19–21 |
| Revision evidence/effective date | Approval and application, when/whom; unknown explicit | S09 S28–31 |

### 9.3 Candidate optional fields by domain/risk/size

| Field | When useful | Evidence |
| --- | --- | --- |
| Rule type/topic, glossary ID | Classify derivations/obligations, many shared rules | S02 S06 |
| Independent version, end date, replacement IDs | Concurrent versions or rules retained for old items | S09 S30–31 S34 |
| Numeric parameter, unit, time zone/reference event | Quota, money, expiry | S10 S11 S18 S32 |
| Decision table ID, inputs/outputs, hit policy | Combined conditions or priority | S07 S11 |
| Enforcement strength, exception authority/duration | Human override or later procedure | S06 |
| Statutory applicability, checked/recheck dates | Laws/external contracts may change | S12–16 S23 |
| Notice audience/public document | Terms/privacy/notice | S13 S28 S29 |
| Implementation/test/evidence links | Impact and audit | S09 S11 S19 S31 |
| Data type, storage, retention, disposal, exception | Lifecycle/processor | S12–16 S23 S29–30 |
| Open question, deadline/status, relationship to confirm | Undecided policy | S03 S05, CORTHEX 01 hotspot |

Common metadata may live in a header or referenced decision instead of duplicating it in each row. If all rules share approval/effective date, document version may suffice; differing effective periods may call for row-level values. Decide based on real work.

### 9.4 Synthetic lean template for a small team

Simplification of RuleSpeak and rulebook concepts, not a real company's internal template or approved decisions.

| ID (arbitrary) | Topic/scope | Rule and exception | Source/owner | Effect/status | Specs/tests |
| --- | --- | --- | --- | --- | --- |
| BR-001 | Invitation/member management | Accept only before seven days from issue; addressed/duplicate conditions BR-002/003 | Synthetic DEC-001, product role | Draft/effect undecided | REQ-001, SPEC-001 planned; before/at/after |
| BR-002 | Invitation/member management | Only addressed person may accept | Synthetic DEC-001, product role | Draft/effect undecided | SPEC-001 planned; other person refused |
| BR-003 | Invitation/member management | Do not accept used invitation again | Synthetic DEC-001, product role | Draft/effect undecided | SPEC-001 planned; no extra membership |

Forms: subject may act only if condition, if condition result must hold, X is calculated by Y, exception to A is B condition. Do not mix controller/table/screen mechanics into the statement; derived spec states observable result (S04, S10). Blank and not applicable differ; example explicitly states unknown status and planned references.

### 9.5 Candidate checks

| Check | What can be checked | Evidence |
| --- | --- | --- |
| Structure | Duplicate ID, broken links, missing required statement/source/status, active references to retired items | S03 S08 S09, existing traces |
| Semantics | Terms, ambiguous condition/obligation/permission, multiple decisions per row, contradictory rules/exceptions | S02 S04–06 S10 |
| Numeric/time | Unit, inclusive boundary, zone/reference event, pre/post effectiveness, retroactivity, not applicable reason | S11 S20 S28–32 |
| Decision table | Missing feasible combinations, overlapping disallowed hits, contradictory results, priority/default | S07 S11 |
| Roles/state | Permission/denial preconditions, valid/invalid transition, retries, operator exception | S06 S11 S23 S28 |
| Legal | Provision/edition/check date, uncertain applicability, destruction/retention exception, public notice consistency | S12–16 S23 S29–30 |
| Trace/test | Missing REQ/spec/data/API/screen/test links, untested impact, missing evidence | S03 S08 S11 S19–21 S31 |
| Approval/version | Draft vs decided, decision/owner, active vs retired, division/replacement | S09 S28–31, checkpoints |

Structural checks can be automated. Fit to business purpose, legal interpretation and exceptional permissions require domain review. Automated checks cannot imply approval.

### 9.6 Candidate trace relationships

| Relationship | Meaning | Existing or new |
| --- | --- | --- |
| Rule ↔ CTX/TERM | Scope, terms/domain | Existing 01 information; no rule ID |
| Rule ↔ DEC/source | Reason, interpretation, approval, change | DEC exists; rule links undecided |
| Rule ↔ REQ | Derive/share constraint or decision | S03 support; REQ has source/CTX |
| Rule ↔ FL/SPEC | Branches, behavior, criteria | FL→REQ and SPEC→FL/REQ exist |
| Rule ↔ TBL/API/SCR | Enforcement/implementation/display | Direct vs indirect through SPEC to decide |
| Rule ↔ TASK/PR/code | Implement change/decision | Existing TASK/SPEC trace downstream |
| Rule ↔ TC/BUG | Test result and violation | Direct rule tests vs derived feature tests |
| Rule ↔ former/replacement version | Effect, retirement, replacement, split | Item removal exists; separate effective version undefined |

No evidence requires all as direct links. Avoid duplicating indirect paths when they suffice; distinguish a TC directly verifying a rule from a derived feature test.

## 10. Evidence strength and limits

| Judgment | Evidence and limits |
| --- | --- |
| Represent rules separately from procedure in business terms; trace original source and enforcement | **Strong** from BRG, SBVR, IIBA glossary/companion, rulebook author; standards do not dictate every practical document arrangement |
| Multiple roles participate | **Multiple primary cases** from Woowa Brothers, Toss, Kakao, Karrot, LINE, Uber; authority varies; posts/interviews are the company's own accounts at a particular time |
| Before/after changes, effective date and version | **Cases and methods** from Naver, Coupang, Uber, rulebook and GitHub; distinguish document and rule versions; no observed Korean corporate internal row ID format |
| Statutory personal data retention/destruction | **Official provisions** as read 2026-12-08; separately verify actual service applicability and later changes |
| Rule→decision table→test and impact analysis | **Standardized testing methods and cases** ISTQB, DMN, Toss, Woowa Brothers, Uber; traces alone do not ensure exhaustive verification |
| Independent policy definition at fixed PRD timing in Korean IT | **Insufficient evidence**; public policy/spec reviews, discovery and operations seen; no company-wide internal templates or approval chains; public notices not internal planning |
| Best field count and stage configuration for student teams | **Insufficient evidence**; RuleSpeak and lean PRD/issues offer materials; no controlled comparison or validated student-team template found |

### Not verified

- Paid BABOK v3 §10.9 body and ISO 29148:2018 body, including any exact standard policy-field provisions. Classification and trace evidence from official glossary, companion and preview.
- DMN 1.6 adopted status confirmed, direct PDF inaccessible; decision tables based on official introduction and v1.5 excerpt. 1.7 beta not treated as replacement of adopted 1.6.
- PIPC April 2026 announcement and attachment existence confirmed, not PDF text.
- Cases or official policies from all seven Korean company groups (Toss, Woowa Brothers, Kakao, Karrot, LINE, Naver, Coupang); private common templates, per-policy ID systems, exact internal approval chain and fixed PRD timing not verified. Naver evidence mostly public policy, LINE an open-source governance example.
- Uber and GitHub/GitLab are particular platforms; not representative of every service policy document, nor evidence small teams need a large rule engine.

This study provides concepts, cases, overlap with the existing CORTHEX contract and materials for designing a template, checks and traces. It does not decide placement, approval scope, mandatory fields or format.

Korean terminology check: the two occurrences of edition terminology (S05 and S08) accurately describe publication/standard editions and are retained.
