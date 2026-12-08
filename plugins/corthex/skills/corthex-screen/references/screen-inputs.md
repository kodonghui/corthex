# Screen inputs and coverage

Read this before drawing stage 09. Carry its evidence to stage 11 so that a mockup cannot replace the product contract.

## Read before building

Use `.corthex/project.json`'s configured sources, part, repository aliases and custom trace prefixes, with the current feature where applicable. Follow the source-of-truth and checkpoint rules in the entry skill. Read the actual approved items, schemas and examples, not their titles, IDs, a previous UI or a summary. In a feature cycle read shared sources whole. Do not load unrelated feature details merely to tick a box.

| Source | Reconcile in the screen |
| --- | --- |
| 01 · CTX, TERM | Domain boundaries, roles, aggregate rules, glossary definitions, permitted names and names to avoid; UI labels and code names |
| 02 · REQ | Active scope, priorities, feature dependencies and status, supported devices, accessibility and other non-functional requirements |
| 03 · FL | Entry, main and failure transitions, roles, back/exit; every applicable step is reachable |
| 04 · SPEC | Actions, preconditions, required inputs, business rules, acceptance criteria, exceptions and refused actions |
| 05 · TBL | Relevant type, nullability, length, precision, ranges, enums, relations and defaults; distinguish stored data from data exposed by the API |
| 06 · API | Operation and exact request/response schema paths, examples, constraints, permissions and error codes/messages; map every applicable response/example to a state and action |
| 07 · SCR | Active paths, other addresses, access, common shell and its documented exceptions; removed paths stay removed |
| 08 · SCR#state | Data, actions, normal/loading/empty/error/permission/stale and other applicable states, regions, widths, transitions and press counts |

Record the location, trace IDs, commit or dated export, and applicable passed checkpoint for each kind. Mark skipped or inapplicable with its reason. An inaccessible, stale, contradictory or unapproved input is a named gap, not an empty contract: ask before proceeding without it; do not turn permission to proceed into approval. Correct a discrepancy in the source that owns it under the existing change procedure before treating it as approved.

## Establish the expected set first

Use one row per applicable field, action, transition, operation response/example, screen state or route, deriving it from the sources before looking at a candidate. Include the source item's exact property path or condition, not just its ID. Put the expected result in words. Generate fixtures from the API schemas and approved examples: ordinary, longest, boundary, null/empty and representative row counts, with the data relationships intact. Only expose approved client fields; do not copy live records, secrets or personal data. Keep the same fixture and expected set for every candidate. Input and coverage records keep IDs as mentions, not definitions.

Example record (shortened, not a complete expected set):

| Source and revision | Item and expected result | Candidate scene / evidence | Result |
| --- | --- | --- | --- |
| Domain glossary, commit A | Order (TERM-001): approved name, not an avoided synonym | Label at 390 px / capture | pass |
| Contract, commit A | API-002#200, `total`: currency and allowed precision | Order detail (SCR-002#normal) / assertion | pass |
| Contract and screen definition, commit A | API-002#403, SCR-002#permission: reason and way back | No permission scene | fail |
| Sitemap and flow, commit A | SCR-002 (FL-002): detail and alternate address, correct role and shell | Route plan and walk | not run: preview unavailable |

Compare expected minus observed and unexpected observed items on every candidate and the final chosen revision. Count unique active screen types, routes, applicable states and API operations separately (and response/example rows separately from operation counts). A missing field, state, route, transition or response fails its row; an unreachable or unmeasured assertion is not run; a genuinely inapplicable row cites its source and reason. A clean render with a missing row cannot pass. Check UI semantics and copy against actual sources by review; scripts measure only what they reach.

## Repeatable completeness check

Keep two inventory JSON files beside the report (report-local keys, not new trace IDs). In the expected file, `sources` maps every stage key in 01–08 to a record with `status: "read"`, `where`, `revision`, `checkpoint` (strings), or `status: "skipped"`/`"inapplicable"` with a `reason`. A missing or unapproved source is not a read. Stage 11 also lists 09 and 10. The expected file's `rows` list contains e.g. `{"key":"SCR-002:total","kind":"field","source":"API-002#200 total, commit A","expected":"Currency amount with contract precision"}`; kinds are term, field, action, transition, response, state and route. Use `"applicable": false` for an explicitly inapplicable item, with its reason in the expectation. Observed `sources` record actual checks and match expected receipts exactly; add notes outside them. Observed `rows` have the same keys, `result` (pass, fail, not run, not applicable) and `evidence` (test/scene and revision or reason). Fill evidence from the render/tests, never copy projected passing rows from the expected file.

Run `python3 '<absolute corthex-screen skill directory>/scripts/coverage-check.py' -- '<expected.json>' '<observed.json>'` (on Windows `py -3`). Add `--development` before `--` for front-end stage 11. It reads only the supplied files and checks source revisions, missing/extra rows and results, with exit 0 for covered declared items, 1 for incomplete and 2 for invalid/unreadable inventories. Its printed totals are **rows per kind**, not distinct screen types or API operations; count unique types and operations separately from the source inventory. It does not read the original sources, infer missing expectations, inspect a render or decide semantic correctness: review the expected set against the actual sources independently. Keep that review and script result together; never equate exit 0 with stage approval.

Keep the reviewed expected set, each candidate's evidence and final interaction plan, the chosen pressable link/export and revision, and the frozen resolver, mode files and shared frame with the handoff. Reconcile again if a source or candidate changes. Make the plan exercise all active sitemap routes including alternate addresses, applicable states and region behaviours, not just normal screenshots.
