# Screen inputs and coverage

Read before drawing stage `mockup`. Carry evidence to stage `development`; a mockup cannot replace the product contract.

## Read before building

Resolve configured sources, part, repository aliases and custom trace prefixes from `.corthex/project.json` for the current feature. Follow truth and checkpoint rules. Read actual approved items, schemas and examples, not titles, IDs, prior UI or summaries. Read shared feature-cycle sources whole; skip unrelated features.

| Source | Reconcile in the screen |
| --- | --- |
| `brief` | Problem, users, goals, non-goals and metric targets |
| `domain` · CTX, TERM | Domain boundaries, roles, aggregate rules, glossary definitions, permitted names and names to avoid; UI labels and code names |
| `requirements` · REQ, POL | Active scope, business rules, priorities, feature dependencies/status, devices, accessibility and other non-functional requirements |
| `user-flow` · FL | Entry, main and failure transitions, roles, back/exit; every applicable step is reachable |
| `wireframe` · SCR, SCR#state | Active/alternate paths, roles and shell exceptions, frames, actions, regions/components, draft copy and press counts; removed paths stay removed |
| `functional-spec` · SPEC | Actions, preconditions, required inputs, business rules, criteria, exceptions and refused actions |
| `erd` · TBL | Relevant type, nullability, length, precision, ranges, enums, relations and defaults; distinguish stored data from data exposed by the API |
| `api` · API | Exact request/response schema paths, examples, constraints, permissions and error codes |
| `integration` | Completed screen specification (including final copy/regions/states), response-to-state and QA links, approved baseline and frozen contract pack |

Record location, IDs, commit or dated export, and passed checkpoint per source. Explain skips and inapplicability. Name inaccessible, stale, contradictory or unapproved inputs as gaps; ask before proceeding without them, without treating permission as approval. Correct discrepancies in the owning source through the change procedure before approving them.

## Establish the expected set first

Use one row per applicable field, action, transition, operation response/example, screen state or route, deriving it from the sources before looking at a candidate. Include the source item's exact property path or condition, not just its ID. Put the expected result in words. Generate fixtures from the API schemas and approved examples: ordinary, longest, boundary, null/empty and representative row counts, with the data relationships intact. Only expose approved client fields; do not copy live records, secrets or personal data. Reuse identical fixtures and expectations across candidates. Input/coverage records mention IDs, not define them.

Example record (shortened, not a complete expected set):

| Source and revision | Item and expected result | Candidate scene / evidence | Result |
| --- | --- | --- | --- |
| Domain glossary, commit A | Order (TERM-001): approved name, not an avoided synonym | Label at 390 px / capture | pass |
| Contract, commit A | API-002#200, `total`: currency and allowed precision | Order detail (SCR-002#normal) / assertion | pass |
| Contract and screen definition, commit A | API-002#403, SCR-002#permission: reason and way back | No permission scene | fail |
| Sitemap and flow, commit A | SCR-002 (FL-002): detail and alternate address, correct role and shell | Route plan and walk | not run: preview unavailable |

Compare expected minus observed and unexpected observed items on every candidate and the final chosen revision. Count unique active screen types, routes, applicable states and API operations separately (and response/example rows separately from operation counts). A missing field, state, route, transition or response fails its row; an unreachable or unmeasured assertion is not run; a genuinely inapplicable row cites its source and reason. A clean render with a missing row cannot pass. Check UI semantics and copy against actual sources by review; scripts measure only what they reach.

## Repeatable completeness check

Keep two inventory JSON files beside the report (report-local keys, not new trace IDs). In the expected file, `sources` maps every current key from `brief` through `integration` to a record with `status: "read"`, `where`, `revision`, `checkpoint` (strings), or `status: "skipped"`/`"inapplicable"` with a `reason`. A missing or unapproved source is not a read. For development also list `mockup` and `wbs`. Old-key inventories keep all eight old input rows (plus the two old development rows); do not rewrite a receipt or invent a brief/integration approval. Mixed old/new stage inventories must be reconciled before a coverage pass. The expected file's `rows` list contains e.g. `{"key":"SCR-002:total","kind":"field","source":"API-002#200 total, commit A","expected":"Currency amount with contract precision"}`; kinds are term, field, action, transition, response, state and route. Use `"applicable": false` for an explicitly inapplicable item, with its reason in the expectation. Observed `sources` record actual checks and match expected receipts exactly; add notes outside them. Observed `rows` have the same keys, `result` (pass, fail, not run, not applicable) and `evidence` (test/scene and revision or reason). Fill evidence from the render/tests, never copy projected passing rows from the expected file.

Run `python3 '<absolute corthex-screen skill directory>/scripts/coverage-check.py' -- '<expected.json>' '<observed.json>'` (on Windows `py -3`). Add `--development` before `--` for front-end stage `development`. It reads only the supplied files and checks source revisions, missing/extra rows and results, with exit 0 for covered declared items, 1 for incomplete and 2 for invalid/unreadable inventories. Its printed totals are **rows per kind**, not distinct screen types or API operations; count unique types and operations separately from the source inventory. It does not read the original sources, infer missing expectations, inspect a render or decide semantic correctness: review the expected set against the actual sources independently. Keep that review and script result together; never equate exit 0 with stage approval.

Keep the reviewed expected set, each candidate's evidence and final interaction plan, the chosen pressable link/export and revision, and the frozen resolver, mode files and shared frame with the handoff. Reconcile again if a source or candidate changes. Make the plan exercise all active sitemap routes including alternate addresses, applicable states and region behaviours, not just normal screenshots.
