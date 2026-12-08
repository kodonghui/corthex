# Stage 02 · Policy definition

The policy definition is a stage 02 output, written after the brief, feature list (where applicable) and requirements, not another stage. Keep one living file for the whole project, even across releases and feature cycles. A policy says what the business allows, requires or determines; a requirement says what the system shall do.

| Slot | Policy definition |
| --- | --- |
| Inputs | Stage 01 contexts, terms, aggregate rules and hotspots; stage 0's conversation and summary; decisions (DEC); applicable laws and contracts |
| Outputs | `policies.md`, by default `docs/02-prd/policies.md`, with one POL per rule; optional roles and permissions or state-transition tables, open questions and change history |
| Human view | On a project on NEXUS, by default the stage's policy items where supported; otherwise by default a Notion database with one row per policy or a single policy page |
| Sync | Follow stage 02's `truth`: a refreshed read-only copy when the human view is the truth; otherwise edit the file first and update the view. Keep the policy view link and refresh time in its copy |
| Human checkpoints | At scope freeze approve the active policies and each open policy's owner and decide-by date alongside the requirements; a later change to the meaning of an active policy is a feature change |
| Trace IDs | POL-001… (kind `policy`); the project's `ids.policy` may set area prefixes such as POL-ROLE and POL-FORM and a digit count |

## Steps

1. Collect candidate rules from stage 01 and the stage 0 conversation, the decisions and the applicable external sources. Read the existing policy definition before adding rules.
2. Write a row per rule using the forms below. Record its scope, evidence and status. If no source answers a question, mark it open, name the owner and decide-by date and ask; never invent a rule.
3. Check shared rules across requirements and features. Link REQ rows to the POLs they follow; later the flow's decision points, SPEC's From and TC's From name those same IDs. Usually ERD, API and screen states link through SPEC; they may name POL directly when a constraint, response or screen state expresses the rule itself.
4. Review the checks with the domain experts and sync the file and the human view in the direction of truth. At scope freeze, promote approved proposals to active, and record the active list and the owner and decide-by date of every open policy. Do not approve an unanswered question as a rule.
5. Keep the file current in later stages. Record a source or change as a DEC. A gap discovered later is an open POL. An approved active policy changed in meaning, removed or deferred goes through the feature-change procedure from 01, with each affected approved item answered separately. Answering an open policy for the first time is not a feature change unless it changes an approved REQ, FL or SPEC. Record the decision and set the approved rule active. Keep IDs, replacements and history.

## Writing a policy

- One decision per row. Split two independent decisions joined by "and". Use the glossary's business terms, not screen names, buttons, API or table names, or implementation details.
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

Approval and effective date are different facts. An approved rule without downstream references is a trace gap, not another status.

## Checks

1. Every row has ID, Policy, Context, Source, Status and Used by. No duplicate or reused IDs. The hub detects duplicate IDs, missing fields in policy rows and broken references; people check reuse against history.
2. Each row has one decision, uses glossary terms and neither duplicates nor contradicts another rule. Exceptions name the policy they override.
3. Numerical rules and periods have units, boundaries, reference events and time zones where applicable; state whether existing data is affected where it matters.
4. Policy statements have no screen or implementation details. Screen-wide display rules such as error-message wording and date formats belong in stage 08 screen states; stage 09 may keep shared design conventions. Only rules carrying a business decision become POL rows.
5. An active rule is named by at least one REQ or SPEC, or its Used by cell gives a reason why not. The hub warns if no REQ or SPEC names it and no reason is recorded, and if a REQ, SPEC or TC names an open or removed rule.
6. Legal sources give the provision and check date.
7. A roles-and-permissions table, if included, has every cell filled and agrees with its policy rows; check any state-transition table against the same rules.
8. Every open policy has an owner and decide-by date.
9. At stage 12, every checkable active policy has a TC; numeric boundaries have just-before, exactly-at and just-after cases.

The hub can check structure and trace gaps; the other checks need the agent and people. Neither a clean scan nor a completed checklist is approval.

## Output template

Keep the six required columns (ID, Policy, Context, Source, Status, Used by) and their English headers so the hub can read them. Check is recommended; Area, Feature, Effective, Owner, Replaces and Recheck are optional. Used by lists the links (maintain them as the later stages are written), or an explicit reason, such as `none: a manual operating rule` rather than a bare `none`. Optional tables for roles and permissions, state transitions, open questions and change history can sit beside the main table.

```markdown
# Policy definition

As of 2026-01-05. Use the stage 01 glossary. Change a rule here first, record its decision and update its affected REQ, SPEC and TC.

## Roles and permissions (optional)

| Action | Invitee | Operator | Policy |
| --- | --- | --- | --- |
| Accept invitation | Only an unexpired invitation addressed to them | Not allowed | POL-002 |

## Policies

| ID | Policy | Context | Source | Status | Used by | Check |
| --- | --- | --- | --- | --- | --- | --- |
| POL-001 | An invitation may be accepted only before seven days have elapsed since issue (UTC; exactly seven days is expired). | CTX-001 | DEC-004 | active | REQ-003, SPEC-007 | Just before, at and after seven days |
| POL-002 | Only the addressed invitee may accept an invitation. | CTX-001 | DEC-004 | active | REQ-003, SPEC-007 | Reject another invitee |
| POL-003 | Expired invitations are retained for N days. | CTX-001 | Scope freeze question 1, 2026-01-05 | open | none: open question 1 | — |

## Open questions

| No. | Question | Why | Policy | Owner | Decide by |
| --- | --- | --- | --- | --- | --- |
| 1 | How long should expired invitations be retained? | Agree on the retention period | POL-003 | Product owner | 2026-01-12 |

## Change history

| Date | Policies | Change | Decision |
| --- | --- | --- | --- |
| 2026-01-05 | POL-001, POL-002, POL-003 | First draft | DEC-004 |
```
