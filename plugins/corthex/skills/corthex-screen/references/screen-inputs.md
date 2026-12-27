# Screen inputs and coverage

Read before `mockup`. Carry coverage evidence into `development` and use the product contract.

## Read before building

Find feature sources, part, repository aliases and ID prefixes in `.corthex/project.json`. Follow truth and checkpoint rules. Read approved items, schemas and examples directly. Read whole shared feature-cycle sources. Skip unrelated features.

| Source | Reconcile in the screen |
| --- | --- |
| `brief` | Problem, users, goals, non-goals and metric targets |
| `domain` · CTX, TERM | Domain boundaries, roles, aggregate rules, glossary definitions, permitted names and names to avoid; UI labels and code names |
| `requirements` · REQ, POL | Active scope, business rules, priorities, feature dependencies/status, devices, accessibility and other non-functional requirements |
| `user-flow` · FL | Entry, main/failure transitions, roles, back/exit; reachability |
| `service-flow` | Staff/operator screens and handoffs, or recorded skip |
| `wireframe` · SCR, SCR#state | Active/alternate paths, roles and shell exceptions, frames, actions, regions/components, draft copy and press counts; removed paths stay removed |
| `functional-spec` · SPEC | Actions, preconditions, inputs, rules, criteria, exceptions and final case tables |
| `erd` · TBL | Relevant type, nullability, length, precision, ranges, enums, relations and defaults. Distinguish stored data from API-exposed data |
| `api` · API | Exact request/response schema paths, examples, constraints, permissions and error codes |
| `integration` | Completed screen specification, approved baseline and frozen contract pack |

Record location, IDs, commit or dated export, and passed checkpoint per source. Explain skips and inapplicability. For missing or inaccessible sources, follow the stage's Inputs step. Ask before using stale or conflicting sources. Outside marked stage overlaps, ask before using unapproved sources. Permission to continue grants no approval. Correct discrepancies in the owning source via the change procedure before approval.

## Establish the expected set first

Before seeing a candidate, derive one row from sources per applicable field, action, transition, operation response/example, screen state or route. Include the source item's ID and exact property path or condition. Write expected results in words. Generate ordinary, longest, boundary, null/empty and representative row-count fixtures from API schemas and approved examples. Preserve data relationships. Only expose approved client fields; do not copy live records, secrets or personal data. Reuse identical fixtures and expectations across candidates. Input/coverage records mention IDs, not define them.

Example coverage rows

| Source and revision | Item and expected result | Candidate scene / evidence | Result |
| --- | --- | --- | --- |
| Domain glossary, commit A | Order (TERM-001): approved name, not an avoided synonym | Label at 390 px / capture | pass |
| Contract, commit A | API-002#200, `total`: currency and allowed precision | Order detail (SCR-002#normal) / assertion | pass |
| Contract and screen definition, commit A | API-002#403, SCR-002#permission: reason and way back | No permission scene | fail |
| Sitemap and flow, commit A | SCR-002 (FL-002): detail and alternate address, correct role and shell | Route plan and walk | not run: preview unavailable |

Check every candidate and the chosen final revision for missing and unexpected items. Count unique active screen types, routes, applicable states and API operations separately, with separate response/example row totals. Fail rows with missing fields, states, routes, transitions or responses. Mark unreachable or unmeasured assertions not run. Cite the source and reason for genuinely inapplicable rows. Even clean renders fail with missing rows. Review UI semantics and copy against actual sources. Scripts measure only what they reach.

## Repeatable completeness check

Keep two inventory JSON files beside the report (report-local keys, not new trace IDs). Expected `sources` maps each current key from `brief` through `integration` to a `status: "read"` record with `where`, `revision`, `checkpoint` (strings), or a `status: "skipped"`/`"inapplicable"` record with `reason`. Record only present, approved sources as read. For development also list `mockup` and `wbs`. Keep all eight old input rows for old-key inventories (plus two old development rows). Preserve receipts and record only actual brief/integration approvals. Reconcile mixed old/new stage inventories before coverage passes. The expected `rows` list contains e.g. `{"key":"SCR-002:total","kind":"field","source":"API-002#200 total, commit A","expected":"Currency amount with contract precision"}`. Kinds are term, field, action, transition, response, state and route. Mark explicit inapplicability with `"applicable": false` and give its reason in the expectation. Observed `sources` record actual checks and exactly match expected receipts. Keep notes elsewhere. Observed `rows` carry matching keys, `result` (pass, fail, not run, not applicable) and `evidence` (test/scene and revision or reason). Use render/test evidence. Never copy projected passing rows from the expected file.

Run `python3 '<absolute corthex-screen skill directory>/scripts/coverage-check.py' -- '<expected.json>' '<observed.json>'` (on Windows `py -3`). For front-end `development`, add `--development` before `--`. It checks source revisions, missing/extra rows and results, reading supplied files only. Exit 0 signals complete declared coverage, 1 incomplete coverage and 2 invalid/unreadable inventories. It prints **rows per kind**. Count distinct screen types and API operations separately using the source inventory. It cannot read original sources, infer missing expectations, inspect renders or judge semantic correctness. Independently review the expected set against actual sources. Keep the review with the script result. Exit 0 grants no stage approval.

Hand off the reviewed expected set, each candidate's evidence and final interaction plan, chosen pressable link/export and revision, and frozen resolver, mode files and shared frame. Reconcile again if a source or candidate changes. Make the plan exercise all active sitemap routes including alternate addresses, applicable states and region behaviours, not just normal screenshots.
