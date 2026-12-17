# Integration (`integration`)

| Slot | This stage |
| --- | --- |
| Inputs | Reviewed functional spec (SPEC), ERD (TBL), API and response examples, wireframe and screen specification drafts (SCR), approved design policy baseline, applicable REQ, POL and FL |
| Outputs | `docs/integration/integration.md`: link to the final functional spec, CRUD matrix, write ownership, fork checklist and revisioned contract pack; final per-behaviour case tables in the functional spec source; completed screen specification in the wireframe's `screens` source; test-case drafts in the QA source |
| Human view | On a project on NEXUS, by default its integration document; otherwise by default the repository document and the linked screen specification |
| Sync | Resolve the owning source's truth first. Integration links to the original functional spec for the final cases. For a Notion integration page, create the inline CRUD database first with one row per SPEC and TBL pair, and keep only the review outline below it. Update spec, screen and QA rows in their owning databases. See [notion-database.md](notion-database.md) |
| Human checkpoints | Freeze the integration and contract pack before WBS and the fork into mockups and development. The design baseline has its own approval under the mockup checkpoint owner before this freeze |
| Trace IDs | No new kind; link SPEC, TBL, API#response, SCR#state and the TC drafts (TC IDs are defined in the QA source) |

## Steps

1. Read the approved source revisions and the screen specification draft. After the wireframe checkpoint the API contract and the design policy baseline may have been prepared in parallel. Check that the baseline (base system, resolver, accessibility, component list, states and copy rules) has its recorded approval from the mockup checkpoint owner. This also applies when mockup is skipped.
2. Complete the final cases in the functional spec source (functional-spec reference): each applicable SPEC behaviour, shared case name, API, status, error code/response, tables with CRUD, screen state/copy and TC reference. List backend-only or client-only behaviours with reasons for the inapplicable cells. Reconcile gaps in the owning source; completing the table needs the integration pass, but changes to approved behaviour or acceptance criteria need separate decisions. Review the kinds of cases from functional spec and API: access, input, target, state changes, repeats, concurrency, limits, outside services, data exposure, empty and streamed answers, screen states and AI answers.
3. Complete the screen specification using the screen skill's screen-spec reference: exact schema property paths and derived fields, action results/failures, every response-to-state link, components from the approved baseline and the final error copy. Update the frames and wireflows if needed; mark and compare any difference from the approved structure. A new component or copy rule is added to the baseline with its own decision, not invented by an implementer.
4. Freeze the CRUD matrix from the SPEC Data column, ERD entity-to-table mapping and API: rows are behaviours and operations, columns are tables, cells are C/R/U/D or inapplicable with a reason. For each table identify the creating and reading behaviours or recorded row source and reader/use, carrying forward reasons for inapplicable updates or deletions. When several behaviours write a table, assign a single write owner/service for the others to call, or serialize the writers in different waves. Record this choice; WBS allocates tasks using it, rather than defining another matrix. Compare each SPEC and entity with its owning operations by effect. Match C/R/U/D to create/read/update/delete. A transition covers U for the state it changes, including a POST. For a difference, record the entity, CRUD letter, operation, kind and reason on one line in the original spec and link it from the matrix. Check side effects against the actual writer and a test. A later edit with no operation remains a gap.
5. Draft QA cases in the QA source for every applicable response, state and failure transition, including data effects and entity life cycles across behaviours. Preserve the test IDs; QA completes and runs them later. Link the cases in the final functional spec tables without redefining them here.
6. Assemble a contract pack that records the revisions of the spec, schema and migrations, OpenAPI with named examples, its generated operation pages and error-code list, mock server and shared fixtures, completed screen specification and wireframes, design policy, resolver, base tokens and QA drafts. Link the generated views and keep OpenAPI authoritative. Check the API examples against schemas and run the mock server from its contract. For asynchronous requests, connect the 202 response, status lookup, completion callback and retries to their cases and tests. Check each JOB outcome separately. Where a person starts work, test readiness, early rejection and the explicit action. Freeze the internal contract and job revisions too. Link each handoff to the caller, provider, trigger, success, timeout, retry, duplicate and terminal failure cases. Use the JOB ID and a reason for inapplicable HTTP or screen cells. Report which checks ran and what is still unverified.
7. Review the diagrams and tables, trace links, check results and unresolved inputs with the checkpoint owner. Freeze the pack and final functional spec only after the baseline and required inputs are approved. WBS references this pack as wave 0. After the WBS pass, backend work and mockups may proceed together. Shared-shell work follows the baseline, and each front-end screen task depends on that screen's mockup approval (or the approved integration screens and baseline for a documented skip).

## Kinds of cases

| Case kind | Link and check at integration |
| --- | --- |
| Access | Role and allowed/refused operations, response and screen state; TC verifies no forbidden data change |
| Input | Required fields, bounds and rejected values, schema paths and field error copy |
| Target | Missing, removed or inaccessible object, API response and navigation or empty state |
| State changes | SPEC precondition and resulting state, responsible writer and data-effect TC |
| Repeats | Duplicate requests, idempotency rule and retry/duplicate result |
| Concurrency | Conflicting writes, ownership or serialization, response and concurrent TC |
| Limits | Quota, loading and timeout responses, visible limits and recovery |
| Outside services | Unavailable dependency, mock failure response and recovery TC |
| Data exposure | Exact permitted returned fields, hidden fields and access assertions |
| Empty and streamed answers | Empty, partial and complete responses, screen states and completion TC |
| Screen states | Every action result, response mapping, frame and transition TC |
| AI answers | Pending, valid, refused and failed answer paths, verification and fallback |

Mark any inapplicable link with its reason. Draft the TC in the QA source, not a second definition in this document.

## Checks

- Every Must SPEC has a final case table, every OpenAPI response has a linked case, and no case names a status code absent from OpenAPI; inapplicable or missing cells are distinct and explained. No unapproved input is treated as approved.
- The CRUD matrix accounts for every table and applicable read/write; multi-writer tables have a single write owner or a serialized schedule.
- Recheck both directions of every SPEC link and every CRUD explanation against the approved revisions. Keep ownership of an operation distinct from ownership of a table write.
- Account for internal writers and job side effects in the same CRUD matrix and QA drafts.
- Each displayed field has a valid API schema property path; each applicable response and example has a described state and error message where applicable. Every component is in the approved list. The contract, screen specification and test drafts agree.
- The final functional spec tables, pack revisions and checkpoint refer to the same approved sources. The pack opens from those sources, and the mock server returns its examples. This is not a real-server or release-gate pass.
- Check the revised screen definition against its draft and the design policy; compare changes with the prior approved items. Report any unresolved differences before the fork.

## After the freeze

Mark work using unapproved inputs. At each affected approval make a difference table against the exact revision the work used, account for all differences and update the owning sources and tests before accepting the work. For a change after the fork, update the owning SPEC, API or screen specification first, then reconcile the final functional spec tables and mock responses; then the design policy/tokens if affected, QA drafts, both tracks and decision log. Renew approval of affected items with their respective owners using the change procedure.

## Output template

The entries below link existing IDs; no new trace items are defined by these tables. Replace the example link with the configured spec source and its exact revision.

```markdown
# Integration

## Final functional spec

[Final cases in the functional spec](https://example.invalid/library-loans/docs/spec/spec.md#final-cases)

## CRUD matrix

| SPEC / API | TBL-001 Loan |
| --- | --- |
| SPEC-001 / API-001 | C |
| SPEC-002 / API-002 | R |
| SPEC-003 / API-003 | U (returned) |

Deletion not applicable: retain completed loans under the approved policy.
The return transition updates the loan state (SPEC-003, API-003). See the functional spec for exceptions by entity.

## Write ownership

| Table | Write owner | Other writers |
| --- | --- | --- |
| TBL-001 | Loan service | Return calls the same service; no independent writes |

## Contract pack (wave 0)

| Source | Revision | Check / approval |
| --- | --- | --- |
| Spec, DDL and migration | commit A | Link to reviewed specification |
| OpenAPI, generated API pages and error codes, mock and fixtures | commit A | Link to contract review and generated views |
| Screen specification and wireframes | commit B | Link to completed response mapping |
| Design policy and resolver | commit B | Link to baseline approval |
| QA drafts | commit B | Link to response/state coverage |

## Fork checklist

- [ ] Baseline approved; pack and final case table checks reviewed.
- [ ] Integration checkpoint passed on the recorded pack.
- [ ] WBS plan approved before backend or shared-shell work.
- [ ] Each screen task depends on its own mockup pass.
```
