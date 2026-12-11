# Study: product briefs — connecting product purpose and goals to requirements

[한국어](2026-12-08-product-brief-study.ko.md)

Research date 2026-12-08 (UTC). Repository baseline `11b793fc9c3d224fa49f40960d4dd6c984168a5c`, clean at the start. Read the earlier [policy study](2026-12-08-policy-definition-study.md) and design, distinguishing the proposed changes from the contract at this baseline. No private team documents were used in the research.

## 1. Conclusion

- Although names and depth differ (PRD, product brief, one-pager, PR/FAQ, pitch), public sources agree on explaining **whose problem, why solve it and what outcome is expected**.
- The narrative role is not identical to a requirements list. Broad PRDs combine them, whereas Intercom Intermission and SVPG opportunity assessment separate them from solution or detailed specification.
- The stage 0 CORTHEX summary already guides problem, goal, users and excluded scope but has no required form, approval or independent success-metric field. Stage 01 confirms intent and scope. Stage 02 inputs goals and has per-feature purpose/scope beside EARS requirements, but no formal output contract for a product-level narrative and outcome metrics.
- The policy definition addresses lasting business rules, REQ system behavior/quality, and SPEC execution conditions, concrete behavior, exceptions and acceptance criteria. Product success measurement differs from behavior verification.
- Many sources draft early and revise as work develops. There is no observed common rule for per-release versus product-wide lifetime, separate file, stage or ID.

## 2. Sources and evidence types

Primary means a company's own description, handbook or form, or a practitioner's direct method/experience. A vendor's template is not equally strong evidence of internal practice as a handbook. Secondary means an explanation synthesizing other cases. All entries were read 2026-12-08; undated pages are marked undated rather than using search crawl dates. P numbers are source numbers for this report only.

| ID | Title / publisher and date | Evidence | Finding | Design implication |
| --- | --- | --- | --- | --- |
| P01 | [Product requirements document template](https://www.atlassian.com/software/confluence/templates/product-requirements), Atlassian, undated | Primary, official template | Purpose, goals/success measures, user/technical/business assumptions, requirements/stories and priority/Jira, design links, questions/answer dates, excluded scope, team/target release/status | Distinguish outcomes and feature requirements and link them; not only a feature table |
| P02 | [How to create a product requirements document (PRD)](https://www.atlassian.com/agile/product-management/requirements/), Atlassian Agile Coach, undated | Primary, own practice and method | Background/strategy fit, goals, assumptions, stories, interactions, questions, exclusions; collaborative authoring/revision | Short starting document with detailed links rather than finalizing all details upfront |
| P03 | [1-Pager: Template](https://docs.google.com/document/d/1541V32QgSwyCFWxtiMIThn-6n-2s7fVWztEWVa970uo/edit), author template, undated (document creation 2017-01-22) | Primary, original read via Aside | Eight fill-in questions: description, problem, evidence/value, success, audience, approximate solution, experiment, release date/milestones | Narrative before detailed requirements; experiments and success measures distinct |
| P04 | [A Three-Step Framework For Solving Problems](https://www.lennysnewsletter.com/p/a-three-step-framework-for-solving), Lenny's Newsletter, 2019-06-14 | Primary, author guidance | Before design/build, articulate problem as hypothesis, evidence, success, audience and rough solution; first draft often PM but other roles possible | Separate problem evidence from solution hypothesis; consider problems deliberately excluded |
| P05 | [My favorite product management templates](https://www.lennysnewsletter.com/p/my-favorite-templates-issue-37), 2020-08-04 | Primary, author's own template description and link to another | Author starts projects with own one-pager; links Kevin Yien's original PRD template | Links original forms to direct guidance |
| P06 | [kevinyien: PRD Template](https://docs.google.com/document/d/1mEMDcHmtQ6twzNlpvF-9maNlAcezpWDtCnyIqWkODZs/edit), attribution via P05; undated, created 2020-03-04 and body updated 2020-05-21 | Primary, full original read via Aside | Separate problem and solution alignment reviews; goals, exclusions, features, flows, rules, launch plan, appendix; refine flows to criteria, keep history | One PRD can separate narrative, policy, requirement, spec and launch |
| P07 | [2024 Letter to Shareholders](https://www.aboutamazon.com/news/company-news/amazon-ceo-andy-jassy-2024-letter-to-shareholders), Amazon official CEO letter, 2025-04-10 | Primary, official | Write PR and FAQ before coding; ask customer, value, launch scope, alternatives, reasons for price/architecture | Features alone do not ensure customer value |
| P08 | [An insider look at Amazon's culture and processes](https://www.aboutamazon.com/news/workplace/an-insider-look-at-amazons-culture-and-processes), Amazon republication of practitioners' book excerpt, 2021-02-09 | Primary, direct experience | PR summarizes future customer experience; FAQ covers difficulty/cost/questions; iterations and leadership review before investment, changes after approval | Decision material and evolving work document |
| P09 | [Working Backwards PR/FAQ Instructions & Template](https://workingbackwards.com/resources/working-backwards-pr-faq/), Working Backwards LLC, undated | Primary, free author guidance and examples | Imagined launch PR, external/internal FAQs, competition, market size, resource/technical/legal constraints, viability, risks/assumptions, review and rough schedule; paid course not read | Questions expose uncertainty, possibly multiple customer viewpoints |
| P10 | [Start PR/FAQ with data-driven customer problems today](https://workingbackwards.com/blog/start-pr-faq-with-data-driven-customer-problems-today/), 2026-03-28 | Primary, author coaching | Avoid anecdote-only problem; use data to define a specific problem | Distinguish hypotheses, observations and evidence |
| P11 | [Lessons learned from scaling a product team](https://www.intercom.com/blog/how-we-build-software/), Intercom, 2015-01-28 | Primary, team practice at that time | PM creates project Intermission under team objective, aligns design/build, releases separate from projects | One project brief may link multiple releases |
| P12 | [How we accidentally invented Job Stories](https://www.intercom.com/blog/accidentally-invented-job-stories/), Intercom, 2016-06-28 | Primary, method/experience | Situation, motivation and desired result instead of demographic persona | Persona is not the sole way to characterize users |
| P13 | [Intermission Template](https://marketing.intercomassets.com/assets/IntermissionTemplate.pdf), Intercom PDF, undated (linked from 2016 P12) | Primary, full public form | Problem/reason/research, Job Stories, qualitative/quantitative success, scope and launch; one A4, exclude solution; add release and in/out scope, beta estimate after design outline | Focus first on problem/outcome then refine scope |
| P14 | [Intercom on product](https://www.intercom.com/blog/podcasts/podcast-paul-adams-on-product), Intercom, 2016-01-07 | Primary, interview | Historical recollection of longer Google PRDs as project briefs versus short documents for small teams; explicitly not current Google knowledge | Historical supporting evidence only, not internal template |
| P15 | [Product Manager, Data Management, Google SecOps](https://www.google.com/about/careers/applications/jobs/results/75827911268934342-product-manager/), Google Careers, undated | Primary, official role listing | PM develops PRDs, analyzes feedback/use, collaborates with engineering and UX | PRD existence/role, not internal form, approval or lifespan |
| P16 | [Prompt guide for Gemini Enterprise App](https://cloud.google.com/gemini-enterprise/resources/prompt-guide?hl=zh-CN), Google Cloud, undated | Primary, customer guide | Example problem, solution, user stories, post-release KPIs; PRD and technical design sought separately | Conceptual distinction, not Google internal form |
| P17 | [How To Write a Good PRD](https://www.svpg.com/wp-content/uploads/2024/07/How-To-Write-a-Good-PRD.pdf), SVPG, ©2005 (2024 republication path) | Primary, author method | Release goals/measures, user types/goals, features/use cases/validation, non-functional/release criteria, schedule window/priority; maintained through release | Broad PRD combining brief, requirements and spec |
| P18 | [Revisiting the Product Spec](https://www.svpg.com/revisiting-the-product-spec/), SVPG, 2006-10-12 | Primary, revised method | High-fidelity testable prototype expresses most spec, wiki supplements difficult NFR/exceptions/use cases | Link separate sources rather than duplicate narrative detail |
| P19 | [Assessing Product Opportunities](https://www.svpg.com/assessing-product-opportunities/), SVPG, 2006-12-13 | Primary, author method | Ten questions: problem, market/size, competition, differentiation, timing, go-to-market, success/revenue, constraints and decision | Evaluate which problem merits investment before detailed solution |
| P20 | [Shape Up: Write the Pitch](https://basecamp.com/shapeup/1.5-chapter-06), Basecamp, 2019 book | Primary, own practice and method | Problem, appetite, rough solution, pitfalls/remedies, deliberate exclusion; actual project example | Time/resource constraints link to scope and solution |
| P21 | [Shape Up: Principles of Shaping](https://basecamp.com/shapeup/1.1-chapter-02), Basecamp, 2019 book | Primary, author method | Outline solution and risks before pitch, next-cycle selection, reuse selected pitch at kickoff | More concrete than initial problem document |
| P22 | [Product Development Flow](https://handbook.gitlab.com/handbook/product-development/how-we-work/product-development-flow/), GitLab living handbook | Primary, company work guide | Separate problem/solution validation from implementation; issue/epic maintains problem, users, outcomes/KPI, hypothesis and scope | Real alternative to independent brief file |
| P23 | [Product Processes · Opportunity canvas](https://handbook.gitlab.com/handbook/product/product-processes/), GitLab living handbook | Primary, company guide | Iteratively update hypothesis, evidence/confidence; transfer validated learning to issue/epic; skip canvas for well-understood problems | Document depth proportional to uncertainty |
| P24 | [Product brief template: How to write one + steps](https://asana.com/resources/product-brief-template), Asana, 2026-07-06 | Primary, customer template, not internal policy | Early PM brief: problem, goals, users, rough features, competition, schedule, metrics, budget/resources, questions; share/revise | Explicit product brief distinct from detailed PRD |
| P25 | [Launching a product in one day at Toss](https://toss.tech/article/launching-product-in-one-day), Toss tech blog, 2023-12-11 | Primary, internal design case | User interviews on design-material search, hypothesis, reduced scope, pre-release survey WAU target 20, after-release usage/satisfaction | Small products can set measurable outcomes; no template disclosed |
| P26 | [Toss teams meet users at lunchtime](https://toss.tech/article/user-interview), Toss tech blog, 2024-12-02 | Primary, research practice | Usability testing before/after release, cross-functional participation to understand problems | Qualitative and quantitative investigation; not brief instructions |
| P27 | [The work of a Baemin planner](https://techblog.woowahan.com/13027/), WoowaTech PM interview, 2023-08-29 | Primary, practitioner | Planner's document objectively persuades people and specifies features | Korean 기획서 can combine rationale and features |
| P28 | [How QA turned conjecture into confidence](https://techblog.woowahan.com/28182/), Woowa Brothers tech blog, 2026-11-12 | Primary, QA improvement case | Compare present and desired behavior using planning and API spec; verify stale present behavior with code; separate contradictions/unverified in planning review | Compare assumptions, scope and artifacts; QA process not original brief form |
| P29 | [Development environment and evaluation for AI collaboration](https://tech.kakao.com/posts/753), Kakao tech blog, 2025-09-19, original read via Aside | Primary, development case | Stakeholder minutes led to system planning document v1.0 with goals/features/staged checklist, then screen design; later system evolved, brief revision not stated | Conversation/meeting → organized planning doc |
| P30 | [Different roles solve problems together](https://about.daangn.com/jobs/article/recruit24-interview-damon/), Karrot official recruiting interview, undated | Primary, PM interview | Discover problems, interviews, hypotheses, roadmap, post-release improvements; PM/design/engineering cooperate | Discovery and post-release hypothesis test, not form |
| P31 | [Graph-driven autonomous development](https://d2.naver.com/helloworld/5976687), NAVER D2 public talk introduction, 2026-11-16 | Primary, heading/agenda only | Translate changes in planning document to requirements, then spec freeze and implementation; full video not read | Limited evidence of separate narrative, req and spec |
| P32 | [Turning invisible logic into readable documents](https://techblog.lycorp.co.jp/ko/turn-invisible-logic-into-readable-document), LINE/LY tech blog, 2024-03-19 (HTML metadata) | Primary, internal practice | Long-lived separate policy document consolidates current logic from project docs; other specs link rather than copy, used for cross-project impact and QA | Different lifecycle of per-project brief and maintained rules |
| P33 | [비전공자를 위한 IT 실무 교양서 2부 05장 2-2 기획 산출물](https://wikidocs.net/441980), WikiDocs practice book, undated (last edited 2026-10-02) | Secondary, Korean practice overview | Lists requirements, feature list, IA, flow, screen design and policy definition; does not name separate narrative brief. Discusses project/product work and service/strategy/operations planning | Distinct outputs, not a universal company standard |
| P34 | [Coupang Design CONNECT](https://news.coupang.com/archives/20253/?print=print), Coupang newsroom, 2022-10-21 | Primary, talk summary | Delivery experience investigation via interviews/surveys/usability, prototypes/A-B tests; six-week quick-commerce initiative deliberately excludes work and reuses assets | Problem evidence, experiments, time limit and exclusions; no PRD form |
| P35 | [Software Engineering at Google, chapter 10 Design Docs](https://abseil.io/resources/swe-book/html/ch10.html#design_docs), 2020 book | Primary, engineer practice | Engineers document implementation strategy, alternatives, tradeoffs and specialist review, approval/storage | Technical design differs from product PRD; excluded from PRD comparison |

### 2.1 Access and limits

- Public Google Docs templates P03/P06 required browser reading after ordinary fetch showed a JavaScript shell; read via Aside from P05's public links. Did not read the paywalled [2021-08-31 examples](https://www.lennysnewsletter.com/p/prds-1-pagers-examples); used free P04 and original forms.
- P03 eight headings (Description, Problem, Why, Success, Audience, What, How, When), blank fields; creator/date and content read, no approval/update rules.
- P29 browser reading confirmed meeting-derived goals/features/staged checklist, 14 screen designs and system change in operation; no proof of subsequent brief version.
- P06 whole form read. Sections problem alignment, solution alignment, launch plan, appendix; team/contributors/resources/status/update date, evidence, approach, optional customer narrative, goal/exclusion reasons, current/future features, flow/rules, launch criteria, cross-role checklist, history/questions/optional FAQ/impact. Contributor alignment/signatures before each next section; refine flows to acceptance criteria, record changes and notify contributors. No specified single author/final approver or post-release update deadline.
- Google official pages and public talks did not yield an actual internal PM PRD form. A public [Product School talk introduction](https://www.youtube.com/watch?v=-DTkty5dfFI) (2024-12-07) states personal educational views rather than company facts; only the description was read. P14–16 support use, historical recollection and customer guidance; do not substitute technical design P35.

**Counts:** P01–P35, 35 entries (34 primary, one secondary). P35 is technical design comparison only. Access scope is explicit, not 34 independent companies. Unread paywalled text, removed job listings and reposts by others are excluded. Three public pages were read through Aside without login, edits, copies or downloads; the three reading sessions were removed after recording their findings, and no private material was submitted.

### 2.2 Different document types

| Type | Focus | Boundary observed |
| --- | --- | --- |
| Product brief/one-pager | Intent, core problem/value, success, audience and scope | P03/P04/P13 short; Intermission excludes solution whereas Lenny includes rough approach; P24 includes rough features/schedule, distinguishes detailed PRD |
| Opportunity assessment/canvas | Whether problem deserves investment | P19 market/strategy/outcome before solution; P22/P23 canvas when uncertain, transfer learning to issue |
| Decision pitch / PR/FAQ | Investment, kickoff and scope choice | P07–09 consider future customer experience and viability/cost; P20–21 require rough solution at pitch |
| PRD | Agreement on product purpose, scope and behavior | P01/P02 narrative and story links; P06 problem/solution/launch; P17 broad detail, P18 later prototype approach |
| Requirements specification | List of capabilities/conditions system must meet | P33 ID, content, priority, requester, individually verifiable requirements; resembles CORTHEX EARS plus feature scope |

Names are not one-to-one translations across English/Korean practice. P17 uses PRD and product spec equivalently; P24 distinguishes them. P33 describes planning as broader work. For this study, product brief (서비스 기획서) means the narrative explaining product/feature direction.

## 3. Content comparison

### 3.1 Comparison criteria

● = explicitly part of planning document; △ = similar content implicit or seen in example/process, not a separate required field; — = not observed in the source; ? = source is not a template/content description. Absence in a source is not proof the company omits it. Goals are intended changes, success measures judge them (qualitative or quantitative). Audience is roles/situations, persona only one representation. Scope and exclusion differ; rough solution and system requirement differ; Job Story explains motivation. Schedule refers to target/milestones or appetite, not work decomposition. Risk means assumptions, constraints, dependencies or risks. Stakeholder includes contributor, reviewer, team or accountable role.

### 3.2 Template/method/official document matrix

| Source | Problem | Goal | Metric | Users | Persona | In | Out | Risk | Approach | Req/story | Date | Questions | Roles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P01 Confluence | △ | ● | ● | △ | — | ● | ● | ● | △ | ● | ● | ● | ● |
| P02 Agile Coach | ● | ● | ● | ● | △ | ● | ● | ● | ● | ● | ● | ● | ● |
| P03 original one-pager | ● | ● | ● | ● | — | △ | — | △ | ● | — | ● | — | — |
| P04 usage guide | ● | ● | ● | ● | △ | △ | △ | ● | ● | — | — | △ | ● |
| P05 link list | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? |
| P06 original PRD | ● | ● | ● | △ | — | ● | ● | ● | ● | ● | ● | ● | ● |
| P07 Amazon letter | ● | ● | — | ● | — | ● | △ | △ | ● | △ | — | △ | △ |
| P08 Amazon excerpt | ● | ● | △ | ● | — | △ | △ | ● | ● | △ | — | △ | ● |
| P09 PR/FAQ guide | ● | ● | ● | ● | — | ● | △ | ● | ● | △ | ● | ● | ● |
| P10 problem guidance | ● | △ | — | △ | — | — | — | — | — | — | — | — | — |
| P11 Intercom process | ● | ● | ● | △ | — | ● | △ | — | — | — | △ | — | ● |
| P12 Job Stories | ● | ● | △ | ● | excluded | △ | — | — | — | △ | — | — | ● |
| P13 Intermission | ● | ● | ● | ● | — | ● | ● | — | excluded | △ | ● | — | ● |
| P14 Google recollection | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? |
| P15 Google role | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? |
| P16 customer prompt | ● | △ | ● | ● | ● | △ | — | △ | ● | ● | △ | — | △ |
| P17 SVPG 2005 | ● | ● | ● | ● | ● | ● | △ | △ | ● | ● | ● | △ | ● |
| P18 SVPG 2006 | △ | △ | △ | ● | — | ● | — | △ | ● | ● | — | ● | ● |
| P19 opportunity | ● | ● | ● | ● | — | △ | — | ● | excluded | — | △ | — | △ |
| P20 Shape Up pitch | ● | ● | △ | ● | — | ● | ● | ● | ● | △ | ● | — | △ |
| P21 shaping | ● | ● | △ | ● | — | ● | ● | ● | ● | △ | ● | △ | ● |
| P22 GitLab issue | ● | ● | ● | ● | △ | ● | △ | ● | ● | ● | ● | ● | ● |
| P23 GitLab canvas | ● | ● | △ | ● | — | △ | — | ● | △ | — | — | △ | ● |
| P24 Asana brief | ● | ● | ● | ● | ● | ● | △ | ● | ● | ● | ● | ● | ● |

P09 success includes demand/viability, not universal KPI table; P06 includes qualitative/emotional goals. P03 experiment plan is not a distinct risk field; P13 Job Stories are problem/value, not detailed requirements. P20/P21 appetite is accepted investment time, not a schedule estimate.

### 3.3 Korean public cases

Treat public work descriptions and explicitly seen document fields separately. A missing form is not evidence a company lacks a field; △ refers to activities, ● to explicitly described document content.

| Source | Problem | Goal | Metric | Users | Persona | In | Out | Risk | Approach | Req/features | Date | Questions | Roles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P25 Toss internal product | △ | △ | △ | △ | ? | △ | △ | △ | △ | △ | △ | ? | △ |
| P26 Toss research | △ | △ | △ | △ | ? | ? | ? | ? | △ | ? | ? | ? | △ |
| P27 Woowa PM | △ | △ | ? | ? | ? | ? | ? | ? | ? | ● | ? | ? | △ |
| P28 Woowa QA | ● | △ | ? | ? | ? | ● | △ | ? | ● | ● | ? | △ | △ |
| P29 Kakao system planning | △ | ● | ? | ? | ? | △ | ? | ? | △ | ● | ? | ? | △ |
| P30 Karrot PM | △ | △ | △ | △ | ? | ? | ? | △ | △ | ? | △ | ? | △ |
| P31 Naver talk agenda | △ | ? | ? | ? | ? | ? | ? | ? | ? | △ | ? | ? | △ |
| P32 LINE policy document | △ | △ | ? | △ | ? | △ | ? | ? | ? | △ | ? | ? | △ |
| P33 WikiDocs deliverables | △ | △ | △ | △ | △ | ●(REQ) | △ | △ | △ | ●(REQ) | △ | △ | △ |
| P34 Coupang talk | △ | △ | △ | △ | ? | △ | △ | △ | △ | △ | △ | ? | △ |

P28 is QA experience comparing existing/desired behavior, not the company's full planning form. P29 staged checklist does not establish WBS or release milestones. P33 dots concern requirements spec, not a separate narrative brief.

### 3.4 Similarities and differences

Group comparable **ten document types**: Confluence/Agile Coach, Lenny one-pager, Kevin PRD, Amazon PR/FAQ, Intermission, SVPG 2005 PRD, SVPG opportunity assessment, Shape Up pitch, GitLab validation issue/canvas and Asana brief. Do not treat multiple guidance pieces as independent methods, or counts as industry percentages.

| Item | Commonality | Interpretation |
| --- | --- | --- |
| Problem/background, value/goal | Broadest | All ten; Lenny, SVPG and Basecamp explicitly warn against features without problem |
| Target users | Broad | Role, market, story or situation/motivation/result can replace detailed persona; Kevin uses customer narrative/use cases |
| Success judgment | Broad | Lenny, Atlassian, Intercom, SVPG, GitLab, Asana, Kevin explicit measures/goals; Amazon viability/demand/value, Basecamp problem fit and appetite, not same KPI table |
| In/out scope | Common, distinct levels | Atlassian, Kevin, Intercom, Basecamp explicitly exclude; Lenny form lacks non-goals section but guide discusses not solving some problems; opportunity assessment considers market/constraints, not excluded REQs |
| Solution direction/features | Largest difference | Intermission/opportunity assessment defer solution; Shape Up requires rough solution; Kevin/Atlassian/Asana include stories/features or links; Cagan 2005 detailed features |
| Assumptions/risks/validation | Many | Atlassian assumptions, Lenny hypothesis/experiment, Amazon viability/legal/tech, Shape Up pitfalls, GitLab confidence |
| Timing/milestones | Many, not same kind | Kevin stages/criteria, Intermission beta estimate, Basecamp appetite, opportunity entry timing; not WBS |
| Open questions/stakeholders | Frequent, flexible | Atlassian questions/answer date; Kevin signatures/history; Amazon FAQs; Asana questions; GitLab reviews/issues; Lenny resolves at kickoff without separate question table |

Distinctive techniques: Amazon imagined launch PR/FAQ; Basecamp appetite and concrete constraints avoiding risks; Intercom one A4 and Job Stories; Kevin separate problem/solution alignment with launch criteria, cross-team checklist; SVPG competition/market/opportunity scale and viability. None proves one universal minimum length or mandated stage.

## 4. People, timing and lifecycle

### 4.1 Direct forms and methods

| Approach | Author/review | First use | Unit and continued use |
| --- | --- | --- | --- |
| P01/P02 Atlassian | PO, design, development, customer research and stakeholders | Organize goals/stories/assumptions; rigid up-front sign-off counterexample | Product/feature/release or epic; collaborative refresh |
| P03–05 one-pager | First draft usually PM then team and stakeholders | Before new product/feature design/build depth, kickoff | Project/product/feature; revise from feedback and refer to problem/success |
| P06 PRD | PM, designer, engineers, analysts, launch roles/reviewers | Problem alignment, solution alignment, launch review; signatures before proceeding | Project with components/stages; history/notification and increasingly detailed flows |
| P07–10 PR/FAQ | Usually PM, manager, cross-role/leadership reviews | Before code and investment decision, many ideas not selected | Product/service/feature/initiative, sometimes several viewpoints; revised after approval |
| P11–13 Intermission | PM owns, team input | Project start, add scope/estimate after high-level design | One brief per project, multiple release cards; scope additions and reference explicitly stated, later lifetime unclear |
| P14–16 Google | Official PM/cross-role collaboration | Specific PRD review unknown; role spans idea to launch | Historical project brief; storage/lifetime unknown; technical design procedure not PRD procedure |
| P19 Opportunity | PM presents to senior decision makers | Decide whether problem/market merits resources | Opportunity; no explicit perpetual maintenance |
| P17/P18 SVPG | PM, design, engineering, QA, stakeholders | 2005 sufficiently validated before build, answer later detail; 2006 test prototype with users | Particular release in P17, update through implementation/release; P18 prototype/wikis |
| P20/P21 Shape Up | Shaper with product/tech knowledge, betting table | Rough solution, appetite, risks before cycle investment, reuse at kickoff | Work cycle project (2/6 weeks etc.); selection and kickoff reuse, not perpetual brief |
| P22/P23 GitLab | PM/UX/engineering issue owner, leadership as needed | Validate problem if confidence low; shorten/skip if understood | Issue/epic over milestones; iterative learning copied into issue |
| P24 Asana | PM, team, sponsor/senior stakeholders | Early draft, feedback, kickoff/reference | Product/launch plan; living during planning/development; approver varies; not permanent single file |

### 4.2 Korean cases and lifespan

| Case | Roles/timing/unit | Observed document management |
| --- | --- | --- |
| Toss P25/P26 | Designer interviews/hypotheses/targets pre-release, checks use/satisfaction afterward; developers/analysts join investigation | Repeated validation observed, no independent PRD author/update/approval procedure |
| Woowa P27/P28 | PM and QA/developers use planning review | Compare planning/API/current code; stale descriptions real; template and policy undisclosed |
| Kakao P29 | Stakeholders' discussion → v1.0 system plan, screen/design/build, operational revamp | v1.0 exists; no evidence plan itself revised on revamp |
| Karrot P30 | PM discovery to roadmap and post-release improvement with team | Storage/revision rules unverified |
| Naver P31 | Talk agenda maps plan change to req, spec freeze | Changes anticipated; author, file unit and company-wide workflow unknown |
| LINE P32 | Planners/developers reconstruct logic dispersed in project documents | Project files obscure current rules; QA/cross-role team maintains system-wide policy doc; author's specific case not mandatory template |
| WikiDocs P33 | Service/strategy/operations cooperate; service project/sprint; formal deliverables versus selective product docs | Requirements reflect scope/approval and share current docs; no separate narrative brief form |
| Coupang P34 | Cross-functional problem investigation to release; separate time-limited project | Learn from release/experiments for next feature; file-level governance unknown |

### 4.3 Scope of document versus update method

A release-scoped document can evolve all through planning, implementation and verification (P17). A product/feature idea can be concluded once chosen, with learning transferred to issue (P23). Living is not necessarily one permanent file. Observed lifetimes: opportunity evaluation ending at decision/transfer; per-project brief spanning releases (Intermission/Kevin); per-release PRD updated through release (Cagan/Atlassian); independent system policy kept current across projects (LINE). No common approval or refresh interval.

## 5. Four-document boundary and trace candidates

### 5.1 Roles

Research distinction against baseline CORTHEX, not a requirement for four separate files; P06/P17 combine them. Earlier policy study covers rule fields/ID/lifecycle. Policy can mean high-level principles or derived business rules; a goal/non-goal is not automatically a policy.

| Question | Product brief | Policy definition (earlier proposal) | 02 requirements (baseline) | 04 spec (baseline) |
| --- | --- | --- | --- | --- |
| Primary purpose | Why, for whom, desired change | What allowed/forbidden/required under what conditions | System capability/quality | Concrete behavior by condition |
| Unit | Product/feature/release narrative, evidence, goal/scope | Individual rule, condition/decision/source/status/exception | One EARS REQ/type/priority/context/source/status | One SPEC conditions/main/exception/criteria |
| Audience and scope | User segment/problem, in/out | Role/work/context | External behavior/NFR, feature scope/priority | FL steps, bounds, authority, error/outcome |
| Numbers | User/business outcome measures and method | Quotas, fees, time limits/formula | Measurable quality/function requirement | Observable changes/returns/exception |
| Link rather than copy | REQ/SPEC, detailed authority and UI/DB/API | Unrelated business goals or implementation | Long narrative/architectural mechanism | Vision/KPI or independent policy wording |
| Readers | Direction owners, domain/team | Product/domain/operations/QA/dev | Product/dev/design/QA/approver | Dev/design/QA/contracts |
| Success | Post-release or experiment: actual problem improved | Consistent enforcement/exception | Verifiable and met | Reproduce agreed Given–When–Then |
| Source | User words/research/hypothesis/DEC/features/REQ | User/law/contract/DEC/context/terms, proposed POL | CTX/source/feature, downstream REQ links | REQ/FL/TERM input; downstream trace |

Synthetic example: equipment booking, no project decision implied.

| Document | Synthetic content | Boundary |
| --- | --- | --- |
| Brief | Students repeatedly inquire to find available time. First release supports lookup and booking, excludes automatic payment. Evaluate with 30% lower mean lookup time than pre-study and ten observed users | Problem, users, hypothesis, scope/outcome; system tests alone cannot prove reduction |
| Policy | A student may borrow only one item at a time (POL-001); operator exception considered separately | Business decision, no display location |
| 02 REQ | When requesting available times, system shall provide them (REQ-001); when requesting valid reservation, system shall report result (REQ-002, related POL-001) | Separate cancel/conflict requirements and assign features as needed |
| 04 SPEC | Authenticated student and chosen slot; valid returns booking. Already borrowing: refuse, keep existing loan; accept criteria no second booking and explanation (SPEC-001 ← REQ-002, FL-001, rule) | Preconditions, behavior, exception/data effect; follow-up screen and API |

Passing SPEC tests does not establish target user-time improvement. Meeting time target does not excuse violation of borrowing rule. NFRs may contribute to experience but measure different obligations.

### 5.2 Candidate trace links

| Link | What it traces | Baseline or candidate |
| --- | --- | --- |
| Problem/goal/users ↔ stage 0 turns/evidence | Who decided intent, data supporting problem | Summary turn links exist; separate brief candidate |
| Purpose/audience ↔ 01 overview/CTX | Domain duties/actors fit product | 01 purpose check exists; authoritative brief candidate |
| Scope ↔ feature/REQ | Goal supported, excluded feature not included | Existing feature keys/REQ Feature; goal link new |
| Constraints/decisions ↔ policies | Scope vs business rule, rule evidence/applicability | Earlier POL/DEC proposal; not every goal POL |
| Open question ↔ hotspot/questions/DEC/SPEC | Who decides when, where applied | Existing hotspot/questions/DEC; linking candidate |
| Outcomes ↔ NFR/04/12/after-release evidence | Measurement features, system behavior and observed outcomes | 12 checks REQ/SPEC, separate outcome record candidate; not all KPIs gate |
| Brief change ↔ DEC/feature-change/REQ/SPEC | Earlier approval and implementation impact | Existing approved-change/DEC, narrative extension candidate |

Possible local numbers, section anchors or existing feature/DEC/REQ references; no source prescribes a prefix. Direct traces cost sync; feature→REQ→FL/SPEC→later artifacts can reduce duplication, but cross-feature goals may need separate relation. Design decides.

## 6. Existing CORTHEX field-by-field check

The findings are from baseline documents, not actual private project contents. "Absent" means no required output/structured field, not inability to add Markdown. Sources: [starting conversation](../../plugins/corthex/skills/corthex/references/starting-conversation.md), [feature cycle](../../plugins/corthex/skills/corthex/references/feature-cycle.md), [stage contract](../../plugins/corthex/skills/corthex/references/stage-contract.md), [01 discovery](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-discover/references/01-domain.md), [event storming board](../../plugins/corthex/skills/corthex-discover/references/event-storming-board.md), [interviews](../../plugins/corthex/skills/corthex-discover/references/interviews.md), [02 PRD](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-define/references/02-prd.md), [04 spec](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-define/references/04-functional-spec.md), [12 QA](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-build/references/12-qa.md), [changes](../../plugins/corthex/skills/corthex/references/changes.md).

### 6.1 Five core fields

| Field | Stage 0 | 01 | 02 | Gap |
| --- | --- | --- | --- | --- |
| Problem | User's own difficulty/cost | Step 0 establishes purpose and scope, goals/actors, not backward inference | Goals/constraints as inputs; requirement rows, feature For | Product-level problem/evidence output |
| Target users | Product and users by role | Actors and service overview | CTX/requirements, per-feature purpose | Shared audience narrative linked to domains |
| Goal | Goals and non-goals | Desired outcome in user's words, purpose check | Product goals input, feature For | Product-wide goal list approved and linked to req |
| Success metric | Desired results not dedicated metric | Purpose/outcome, not product KPI | NFR measurable tests, QA coverage | Formal product outcome, method/time/target |
| Exclusions | Deliberately out of first release | In/out scope agreement | Feature Out of scope plus scope freeze; project-cycle REQ no non-goal field | Distinguish product non-goal and per-feature exclusion |

### 6.2 Other information

| Field | Stage 0 | 01 | 02 | Gap or existing link |
| --- | --- | --- | --- | --- |
| Research/evidence | Sources separate observation/guess; turn reference | Confidence, interviews, hotspots | Source who/where/when, CTX, independent missing-scope checklist | Problem validity, validation/rebuttal and versions not structured |
| Assumptions/constraints/risks | Time/platform/money/tech/privacy | Hotspots, dependencies/external systems | Constraints/contradiction/questions, Feature Depends on | Risk/validation/deadline not required in brief; avoid duplication |
| Feature/priorities | First features/order | Candidate domain behavior, refine in 02 | Feature key/name/For/in/out/deps/order/status, REQ priority | Already explicit, avoid rival source |
| Schedule | Time constraint | Preparation/scope | Scope/version freeze, feature order | Target date/milestone not field; detailed WBS is 10 |
| Open questions | Refer to 01 | Hotspots, answers/next stage, inference/guess | Conflict/duplicate/question list and scope missing check | Can link instead of duplicate; never settle guessed intent |
| Decision/owner | Exact words and location | Checkpoint evidence | Source, scope/version freeze, profile delegates, changes | Existing DEC/roles even without separate author/form field |

### 6.3 Six slots and cycles

- Stage 0 before 01 once in feature cycle, optional in project. Transcript and faithful summary are truth at records location, default summary copy docs/00-conversation/summary.md; no mandated form, checkpoint, stage key or trace ID. 01/02 read original words, ask unclear; after 01 goals/features/constraints changes are feature changes.
- Stage 01 outputs domain document, CTX/TERM. Obtain user's purpose, audience and desired result, not code-derived intent; agree in/out scope, prepare without 0 if needed. Domain rules/events/roles/hotspots, transfer detailed screen/field requirements to 02.
- Stage 02 baseline outputs requirements.md, REQ rows; feature cycle adds feature list and Feature; default NEXUS items or Notion db with human truth in teams, scope/version freeze. No narrative fields to approve.
- Stage 04 writes SPEC from REQ/FL/TERM, exceptions and criteria, spec freeze and separate approval for change; surface missing requirement or scope creep.
- Stage 12 tests NFR/SPEC/FL/API/SCR, read-only after-release walk and device rollout success signals. These check behavior/safe release, not general user/business KPI analysis.
- Feature cycle 0/01/02 once then 03–13 per feature; already listed unaffected feature starts at 03, new/changed approved scope returns to 01. Project cycle 01–13 once, 0 optional. Product-wide description and current-release scope may be distinct.
- Baseline trace kinds lack policy and brief goal IDs. Existing record links, feature keys/status, DEC provide some trace without new kind; earlier POL design not yet implemented at research baseline.

Thus not all narrative information is absent; gap is an output/check contract organizing existing intentions/evidence into readable product/release narrative tied to REQ, and explicit outcome measures.

## 7. Evidence strength and limitations

| Judgment | Support and limits |
| --- | --- |
| Product direction and individual requirements conceptually distinct | **Strong:** P03/06/13/19/24 forms and P22 handbook, compatible with same PRD file |
| Problem/users/goals/success as planning starting point | Multiple methods and cases, not controlled efficacy studies; P25/P34 measure/experiment not template comparison |
| Product outcomes versus requirement measurement | **Strong:** P01/04/13/19/22/25 vs baseline NFR tests; qualitative possible, safe-release criteria may take priority |
| Collaboration before release and later changes | Multiple cases; Amazon/Kevin review/sign, Atlassian warns rigid upfront pass, GitLab skips already validated work; no universal process |
| Independent brief mandatory in every Korean company | **Insufficient:** seven Korean groups' public cases but no complete internal standard/form/approval/lifetime guidance; P33 doesn't name separate narrative output |
| Google PM PRD form | Unknown; historical P14, role P15, customer guide P16; talk not internal form; technical P35 not generalized |
| Rulebook and lifecycle | Earlier policy study supports rule separation; P06 combines rule section, P32 cross-project current policies; separate file varies |
| Optimal separate stage/kind/file/format for CORTHEX | Insufficient evidence; gaps observed not empirical optimization, no controlled small/student-team comparison |

### 7.1 Not verified

Paywalled Lenny 2021 article unread; free 2019 guide, 2020 collection and original forms read. Kevin template not verified as company standard or actual frequency. No full Amazon internal investment doc; official letter, practitioner excerpt, free instructions read; paid course not read. Actual Google PM PRD not found; some roles removed, used live P15; no substitution of engineering design. Intercom one-page PDF read, not proof practices unchanged since 2015/16. Seven Korean groups' public evidence; Naver agenda, Coupang summary rather than full videos/internal forms; WikiDocs last-edited date only. Three public browser reads with no private material/login/edits/downloads; session cleanup confirmed.

## 8. Design materials

Candidate required fields derive from common functions, optional from project context. Not a determination of placement, file count, names, IDs or hub.

### 8.1 Candidate required fields

| Field | Content | Evidence and overlap |
| --- | --- | --- |
| Title/summary/unit | Product/feature/release in one sentence, cycle | P01/03/06/13/24, overlaps Feature Name/For |
| Problem/evidence | Difficulty, symptom/cost, alternative, research/observation/turn; separate hypothesis | P02/03/04/09/13/19/22/25, 0 Problem/Evidence and 01 purpose |
| Users/situation | Core/support roles, needs/timing | P03/04/09/12/17/19/24, 01 actors/terms |
| Goals/value | User/business change, priority/value | P01/06/13/17/19/24, stage 0 and Feature For |
| Success/measurement | Criteria, when/how measured, quantitative or qualitative, unknown/reason | P01/03/06/13/17/19/22/24/25, distinguish NFR and SPEC |
| Scope/non-goals | In/out, reason/decision, deferred vs permanent | P02/06/13/20/34, overlap stage 0, 01 scope, Feature in/out |
| Assumptions/open questions | Distinguish hypothesis, needed verification, decision, N/A | P01/04/06/09/22/24, 0/01/02 questions; can link |
| Owner/approval | Decision roles, record/time, version and current vs accepted | P01/06/08/13/24, DEC/checkpoints/truth |

### 8.2 Candidate optional fields

| Item | When | Evidence |
| --- | --- | --- |
| Market, alternatives, differentiation, why now, viability/revenue | Market/investment | P09/19/24 |
| Constraint/risk/dependency/remedy | High investment, tech/legal/time or outside dependency | P01/06/09/20/22 |
| Rough solution/experience sketch/weighed alternatives | Need solution direction; omit for opportunity-only | P03/06/20/24 vs P13/19 |
| Job Story/research links | Clarify experience/value | P02/12/13/24 |
| Feature list/REQ links | Trace scope without copying existing sources | P01/06/17/22 |
| Metric detail | Definition, baseline/target, denominator/population/window/data source/owner | P01/04/13/22/25, candidate synthesis not universal |
| Experiment/usability/hypothesis rejection | Pre-validate or post-release learning | P03/04/23/25/34 |
| Date/appetite/milestone/phase criteria | Portfolio/team timing constraints, distinct WBS | P01/03/06/20/24 |
| Cross-role review/readiness | Sales/ops/legal/support impact | P06/09/24 |
| FAQ/imagined launch | Stakeholder narrative | P07–09/P06 |
| Revision/version/approval | Change approved goals/scope or multiple releases | P06/08/17/22/24, DEC/changes |

### 8.3 Candidate checks

| Check | What to detect | Evidence |
| --- | --- | --- |
| Context completeness | Problem/users/goals/scope/exclusions or unknown/N/A with reason | P03/13/19, unlike optional stage 0 guide |
| User intent | User actually said it, no AI-settled guess; separate evidence/decision/hypothesis | P04/09/22 and 0/01 |
| Problem-goal alignment | Feature name not problem; goal solves problem | P04/19/20 |
| Goal-metric alignment | Population/method/time, unknown/alternative, release pass not proof of user value | P01/13/17/22/25 |
| Scope cross-check | Excluded item in active feature/REQ, included item unrelated | P02/06/20 and 02 scope |
| Evidence/currentness | Link, decision, date, revision vs earlier | P06/28, DEC/changes |
| Open/dependency | Missing necessary input, later-stage dependencies stated | P01/06/22 and 0/01/02 |
| Trace/duplication | Goal/feature/REQ gaps, competing originals, bad links, approved changes | P01/06/22/32 and contract/changes |
| Readability/depth | Brief explains problem/users/outcome; implementation linked | P02/03/13/24; one page not universal |

Presence, required fields, link/ID formats and scope mismatch can be checked structurally. Truth/value of problem, who decides goals, adequacy of research, validity of metric need people; automation never approves.

### 8.4 Formats and lifetime

| Format | Evidence | Consider against CORTHEX |
| --- | --- | --- |
| Separate 1–3-page narrative | P03/13/24 | Faithful stage 0 source vs agreed brief overlap |
| Upper PRD narrative plus REQ table/links | P01/06/17 | Read alongside requirements; account for policy output and reader ranges |
| Lightweight per-feature brief and implementation issue | P11/22/23 | Feature cycle and whether product-wide goal source needed |
| Product narrative plus scoped release/feature differences | P13/17/24 | Preserve approval evidence, sync/change cost |
| Fill only narrative gaps using stage 0/01 | Existing 0/01, P23 optional canvas | Transcript faithful/no checkpoint; determine when agreed brief formed |

Trace candidates are in §5.2. Design should consider six slots, optional stage 0, cycle differences, consumers reading English REQ/feature headers and earlier proposed POL definition; research does not choose any placement, prefix, file, fields or tests.

Korean terminology, table widths and local links were checked on the research record; the study did not implement or commit changes.
