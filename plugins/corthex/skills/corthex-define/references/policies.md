# Policy definition (`policies`)

The policy definition is a stage `requirements` output, written after domain discovery, the feature list (where applicable) and requirements, not another stage. Keep one living file for the whole project, even across releases and feature cycles. A policy says what the business allows, requires or determines; a requirement says what the system shall do.

| Slot | Policy definition |
| --- | --- |
| Inputs | Stage `domain` contexts, terms, aggregate rules and hotspots; stage 0's conversation and summary; decisions (DEC); applicable laws and contracts |
| Outputs | `policies.md`, by default `docs/requirements/policies.md`, with one POL per rule; optional roles and permissions, business-level policy flow figures or state-transition tables, open questions and change history |
| Human view | On a project on NEXUS, by default the stage's policy items where supported; otherwise by default an inline Notion database first on its page, one row per policy and only the review outline below it. See [notion-database.md](notion-database.md) |
| Sync | Follow stage `requirements`'s `truth`: a refreshed read-only copy when the human view is the truth; otherwise edit the file first and update the view. Keep the policy view link and refresh time in its copy |
| Human checkpoints | At scope freeze approve the active policies and each open policy's owner and decide-by date alongside the requirements; a later change to the meaning of an active policy is a feature change |
| Trace IDs | POL-001… (kind `policy`); the project's `ids.policy` may set area prefixes such as POL-ROLE and POL-FORM and a digit count |

## Steps

1. Collect candidate rules from stage `domain` and the stage 0 conversation, the decisions and the applicable external sources. Read the existing policy definition before adding rules.
2. Write a row per rule using the forms below. Record its scope, evidence and status. If no source answers a question, mark it open, name the owner and decide-by date and ask; never invent a rule.
3. Check shared rules across requirements and features. Link REQ rows to the POLs they follow; later the flow's decision points, SPEC's From and TC's From name those same IDs. Usually ERD, API and screen states link through SPEC; they may name POL directly when a constraint, response or screen state expresses the rule itself.
4. Review the checks with the domain experts and sync the file and the human view in the direction of truth. At scope freeze, promote approved proposals to active, and record the active list and the owner and decide-by date of every open policy. Do not approve an unanswered question as a rule.
5. Keep the file current in later stages. Record a source or change as a DEC. A gap discovered later is an open POL. An approved active policy changed in meaning, removed or deferred goes through the feature-change procedure from the brief, with each affected approved item answered separately. Answering an open policy for the first time is not a feature change unless it changes an approved REQ, FL or SPEC. Record the decision and set the approved rule active. Keep IDs, replacements and history.

## Writing a policy

- One decision per row. Split two independent decisions joined by "and". Use the glossary's business terms, not screen names, buttons, API or table names, or implementation details.
- State what is allowed, required or determined, then when it applies, then its exception, in one or two sentences. A short exception that only narrows the same rule stays in that row; an exception overriding another rule or needing its own test gets its own row with its POL reference.
- Use forms such as "<subject> may <action> only if <condition>", "if <condition>, <result> must hold", "<value> is determined by <method>", or "exception to <POL ID>: <condition>". Give an exception's precedence over the default rule.
- For quantities and periods, specify the unit, inclusive or exclusive boundary, reference event and time zone when applicable. Say whether existing data is affected when the rule changes. Use an explicit unknown, such as "N days", only in an open policy.
- For a law or contract, cite its provision and the date checked; distinguish the project's decision from the external source. A citation is not legal advice.

## Status

| Status | Meaning |
| --- | --- |
| `open` | A question awaiting a decision; name it in Open questions |
| `proposed` | A rule written but not yet approved |
| `active` | Approved and in force |
| `deferred` | Put off; keep the decision, recheck date and owner |
| `removed` | No longer used; keep ID, date and decision |
| `replaced by POL-…` | Superseded by the named policy; keep both IDs and the decision |

Approval and effective date are different facts. For teams using four statuses, map confirmed to `active`, decided but not yet reflected in REQ/SPEC to `active` with a trace gap, open question to `open`, and discarded to `removed`. For the trace gap, write `pending: <the change that will add the links>` in Used by. This remains a warning until resolved, not a reason to silence one; replace it with actual links when reflected.

## Optional policy flow at a glance

When three or more policies chain across a life cycle, state change or time period, generate a few business-level figures with `corthex-diagram`. Choose a life-cycle flow, a state diagram or a timeline according to what the policies govern. Skip the figures for a handful of independent rules. Name the governing POL IDs on each step or transition. No screens, buttons or API calls; those belong to user flows and functional specs.

Generate the document image from JSON and check its legend and SVG. Keep a fenced Mermaid figure where the hub reads POL IDs from its source. The rows are the source of truth; the figures show only order. Update the figures in the same change as their rows. A state diagram may replace or accompany a state-transition table; check 7 applies to it. A figure cannot define a rule or establish Used by coverage.

## Open questions (optional)

Group questions into **Decide first** (blocks the data model, first build step or scope freeze; name what in Blocks), **Others**, and **Decided** (keep the question, decision, where and when decided, resulting POL and DEC). Never reuse question numbers. Every unanswered question keeps its Owner and Decide by.

## Checks

1. Every row has ID, Policy, Context, Source, Status and Used by. No duplicate or reused IDs. The hub detects duplicate IDs, missing fields in policy rows and broken references; people check reuse against history.
2. Each row has one decision, uses glossary terms and neither duplicates nor contradicts another rule. Exceptions name the policy they override.
3. Numerical rules and periods have units, boundaries, reference events and time zones where applicable; state whether existing data is affected where it matters.
4. Policy statements have no screen or implementation details. Each screen's own copy and display details belong in the screen specification; shared display rules such as the form of error messages and date formats belong in the stage `mockup` design policy, even when mockup is skipped. Only rules carrying a business decision become POL rows.
5. An active rule is named by at least one REQ or SPEC, or its Used by cell gives a reason why not. The hub warns if no REQ or SPEC names it and no reason is recorded, when Used by is still `pending:`, and if a REQ, SPEC or TC names an open or removed rule.
6. Legal sources give the provision and check date.
7. A roles-and-permissions table, if included, has every cell filled and agrees with its policy rows; check any state-transition table or state diagram against the same rules.
8. Every open policy has an owner and decide-by date.
9. At stage `qa`, every checkable active policy has a TC; numeric boundaries have just-before, exactly-at and just-after cases.
10. Every POL a figure names exists and is not removed; a figure shows no rule that is not a row. The hub warns about unknown or removed POL IDs in fenced Mermaid figures; review the rule meanings manually.

The hub can check structure and trace gaps; the other checks need the agent and people. Neither a clean scan nor a completed checklist is approval.

## Output template

Keep the six required columns (ID, Policy, Context, Source, Status, Used by) and their English headers so the hub can read them. Check is recommended; Area, Feature, Effective, Owner, Replaces and Recheck are optional. Used by lists the links (maintain them as the later stages are written), or an explicit reason, such as `none: a manual operating rule` rather than a bare `none`. Optional roles-and-permissions and state-transition tables, policy flow figures, open questions and change history can sit beside the main table. Explain each short Source label (scope-freeze question number, meeting name or note number) once above the table.

````markdown
# Policy definition

As of 2026-01-05. Use the stage `domain` glossary. Change a rule here first, record its decision and update its affected REQ, SPEC and TC.

Source label: Scope freeze question 2 = the unresolved retention question raised at the 2026-01-05 scope freeze.

## Roles and permissions (optional)

| Action | Invitee | Operator | Policy |
| --- | --- | --- | --- |
| Accept invitation | Only an unexpired invitation addressed to them | Not allowed | POL-001, POL-002 |

## Policy flow at a glance (optional)

The shortened figure below illustrates the notation: an issued invitation can be accepted by the addressed invitee before expiry, or expires at seven days. In a full document draw figures when three or more policies chain.

```mermaid
stateDiagram-v2
    Issued --> Accepted: POL-001, POL-002 — addressed invitee, before expiry
    Issued --> Expired: POL-001 — seven days elapsed (UTC)
```

Legend: boxes = business states; arrows = transitions labelled by their governing policy IDs. The policy rows below control the rule meanings.

## Policies

| ID | Policy | Context | Source | Status | Used by | Check |
| --- | --- | --- | --- | --- | --- | --- |
| POL-001 | An invitation may be accepted only before seven days have elapsed since issue (UTC; exactly seven days is expired). | CTX-001 | DEC-004 | active | REQ-003, SPEC-007 | Just before, at and after seven days |
| POL-002 | Only the addressed invitee may accept an invitation. | CTX-001 | DEC-004 | active | pending: reflect the invitee rule in REQ-003 and SPEC-007 | Reject another invitee |
| POL-003 | Expired invitations are retained for N days. | CTX-001 | Scope freeze question 2 | open | none: open question 2 | — |

## Open questions

### Decide first

| No. | Question | Blocks | Policy | Owner | Decide by |
| --- | --- | --- | --- | --- | --- |
| 2 | How long should expired invitations be retained? | Data model's retention schedule | POL-003 | Product owner | 2026-01-12 |

### Others

| No. | Question | Why | Policy | Owner | Decide by |
| --- | --- | --- | --- | --- | --- |

### Decided

| No. | Question | Decision | Where and when | Policy | Decision ID |
| --- | --- | --- | --- | --- | --- |
| 1 | How long can invitations be accepted? | Before seven days have elapsed (UTC) | Scope freeze, 2026-01-05 | POL-001 | DEC-004 |

## Change history

| Date | Policies | Change | Decision |
| --- | --- | --- | --- |
| 2026-01-05 | POL-001, POL-002, POL-003 | First draft | DEC-004 |
````
