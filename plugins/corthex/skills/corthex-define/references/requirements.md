# Requirements and policies (`requirements`)

| Slot | This stage |
| --- | --- |
| Inputs | The approved product brief, its draft features and rule candidates; stage `domain` contexts and glossary (CTX, TERM), the transcript of stage 0 with its summary's first features and constraints where there is one (read as the `corthex` skill's starting conversation reference says), and the product goals and constraints from the user; aggregate rules, hotspots, decisions (DEC) and applicable laws or contracts for policies |
| Outputs | `requirements.md`, by default `docs/requirements/requirements.md`: one REQ ID per requirement in EARS wording, with its type (functional or non-functional), priority, source and context, and in a feature cycle its feature, after the feature list; the project-wide policy definition with POL IDs, by default `docs/requirements/policies.md` ([policy contract](policies.md)) |
| Human view | On a project on NEXUS, by default NEXUS's list of requirements and policies (where supported); otherwise by default a Notion database with one row per requirement and a separate policy database, as set in `human`. Each database comes first on its page with only the review outline below it. See [notion-database.md](notion-database.md) |
| Sync | In a team project the shared pages and databases are often the truth (`truth: human`), and the text is a refreshed copy. Otherwise edit the text and update the view |
| Human checkpoints | Scope freeze: agree the feature list (where applicable), requirements and the active policies and each open policy's owner and decide-by date, then version freeze. In a feature cycle the scope freeze also fixes the feature list and its order |
| Trace IDs | REQ-001…, POL-001… |

## EARS wording

EARS (Easy Approach to Requirements Syntax) keeps each requirement to one of five shapes:

| Shape | Pattern |
| --- | --- |
| Ubiquitous | The <system> shall <response>. |
| Event-driven | When <trigger>, the <system> shall <response>. |
| State-driven | While <state>, the <system> shall <response>. |
| Unwanted behaviour | If <condition>, then the <system> shall <response>. |
| Optional feature | Where <feature is included>, the <system> shall <response>. |

Write requirements in the project's language; keep the shape.

## Steps

1. Read stage 0's transcript and summary where present, the stage `domain` service overview, roles, contexts and glossary, and decisions. Use the glossary's words. Read the approved product brief; raise a change to any approved goal/non-goal separately, rather than rewriting the brief here.
2. In a feature cycle, reconcile the draft feature list from the brief, above the requirements in their document, starting from the first features in stage 0's summary, checked against its transcript: one row per feature with its key, name, what it is for (may name a brief goal ID), what is in and out of its scope, the features it depends on, its order and its status. A feature, an order or a scope that the user did not decide in their own words in the transcript is asked of the user, whoever answers this stage's checkpoint. Cut each feature as a slice from its screen to its data, as the `corthex` skill's feature cycle says.
3. Write one requirement per row in one EARS shape. Split a row that needs "and" to describe two behaviours.
4. Name the relevant brief goal ID when it helps trace the requirement. Give each row its type (functional or non-functional), its context (CTX), in a feature cycle its feature, its source (who asked, where and when) and a priority on the project's scale, such as Must, Should, Could.
5. Write each non-functional requirement so that a test can measure it. Give a performance target as a percentile with its load and the place it is measured, such as "within one second at the 95th percentile (P95) with 20 users at once, on the staging server".
6. List conflicts, duplicates and open questions separately for the user.
7. Write and review the living policy definition using [policies.md](policies.md). Link each requirement to the policies it follows in an optional `Policies` column.

## Checks

- Each requirement uses one EARS shape and one "shall".
- Each requirement names its type, priority, context and source. List the ones without a priority: later checks on Must requirements cannot cover them.
- No two requirements say the same thing or contradict each other.
- Terms match the glossary.
- Each non-functional requirement says how it is measured, and each performance target names its percentile, its load and where it is measured.
- In a feature cycle, each requirement names a feature on the list, or `all` for one that holds for every feature, and each feature has at least one requirement. A feature depends only on features before it in the order.

- Run the [brief checks](brief.md#checks) and the [policy checks](policies.md#checks) before scope freeze.

## Scope freeze

Ask about the feature list (where applicable), requirements and policies, against the approved brief and domain. Keep separately required item answers separate. With question-led planning on, first run its perspective check on the scope and the policies this freeze makes active (the `corthex` skill's starting conversation reference); a point the user keeps becomes an open question or an open policy with its owner and decide-by date.

Ask once what might be missing: compare the requirements with an independent list, such as similar services, regulations or stakeholders, and say which list you used. In a small project one short list is enough.

The scope freeze also approves the list of `active` policies (promote approved proposals) and the owner and decide-by date for every `open` policy. Record this decision alongside the requirements. This does not settle the open policies themselves.

## Output template

```markdown
| ID | Requirement | Type | Priority | Context | Source | Status |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-001 | When a customer places an order, the system shall send an order confirmation within one minute. | functional | Must | CTX-001 | Kickoff meeting, 2026-01-05 | active |
| REQ-002 | If a payment fails, then the system shall cancel the order and tell the customer why. | functional | Must | CTX-001 | Kickoff meeting, 2026-01-05 | active |
| REQ-003 | The system shall work in the latest two versions of the major desktop and mobile browsers. | non-functional | Must | none | Kickoff meeting, 2026-01-05 | active |
```

A requirement may name a goal ID from the brief, or a legacy goal label for an existing brief. Add a `Policies` column when a requirement follows a POL rule; list the IDs, rather than redefining the rules.

In a feature cycle, the feature list comes before the requirements (using the approved brief), and the requirements table gains a `Feature` column after `Context`. The hub and the session-start context read these two tables by their English headers: in any language, keep `Feature`, `Name` and `Status`, the feature keys and the status values as they are written here.

```markdown
## Features

| Feature | Name | For | In scope | Out of scope | Depends on | Order | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ordering` | Ordering | A customer orders what is in the cart and hears that the order arrived | Order, confirmation, failed payment | Refunds | none | 1 | in_progress |
| `refunds` | Refunds | A customer gets money back for a cancelled order | Full refunds | Partial refunds | `ordering` | 2 | planned |

## Requirements

| ID | Requirement | Type | Priority | Context | Feature | Source | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REQ-001 | When a customer places an order, the system shall send an order confirmation within one minute. | functional | Must | CTX-001 | `ordering` | Starting conversation, 2026-01-05, turn 12 | active |
| REQ-002 | If a payment fails, then the system shall cancel the order and tell the customer why. | functional | Must | CTX-001 | `ordering` | Starting conversation, 2026-01-05, turns 14 to 15 | active |
| REQ-003 | The system shall work in the latest two versions of the major desktop and mobile browsers. | non-functional | Must | none | `all` | Starting conversation, 2026-01-05, turn 21 | active |
| REQ-004 | When a customer cancels a paid order, the system shall refund the full amount to the original payment method. | functional | Should | CTX-002 | `refunds` | Starting conversation, 2026-01-05, turn 30 | active |
```
