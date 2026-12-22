# Functional spec (`functional-spec`)

| Slot | This stage |
| --- | --- |
| Inputs | Requirements (REQ), policies (POL) and user flows (FL), service flows (or their recorded skip), and wireframe/screen specification drafts (SCR); the glossary (TERM) for names |
| Outputs | `spec.md`, by default `docs/spec/spec.md`: draft: one SPEC row per behaviour, with SCR links where it reaches a screen, with its REQ, FL and applicable POL links in `From`, preconditions, main behaviour, entity CRUD in `Data`, operation links in `API`, exceptions and acceptance criteria; proposed values and unchosen readings listed below the table |
| Human view | On a project on NEXUS, by default NEXUS's list of the SPEC rows; otherwise by default a Notion database with one row per SPEC, as set in `human`. See [notion-database.md](notion-database.md) |
| Sync | In Notion, create the inline database first, keep each SPEC and its case details in one row, and keep only the review outline below the database. When the shared database is the truth, refresh the read-only repository copy at each checkpoint and before a later stage reads it, and note the refresh time |
| Human checkpoints | Behaviour and acceptance criteria are reviewed here; integration approves the completed case tables. A later change to an approved behaviour or acceptance criterion needs a decision of its own, from the user or, for a row that a delegate froze, from whoever the `corthex` skill's stage contract names |
| Trace IDs | SPEC-001… |

## Steps

1. Walk user and service flows step by step and write the customer, staff and system behaviours, so that staff and system actions are not missed.
2. For every input, write the exceptions: empty, invalid, too long, duplicate, not allowed, failed on the server. Then go through the kinds of cases below and write what the behaviour does in each one that applies. Write what follows a failed call to an outside service, such as a waiting state, reading the result again or a retry, where each applies, and how a malformed input is refused, even when a value in it is not settled: write that value as step 3 or step 8 says, in Exceptions as well.
3. Write acceptance criteria as Given, When, Then: the checkable results of the applicable policies. Name a policy in `From` when it governs the behaviour. A policy gap found here becomes an `open` POL in the policy definition, not an invented rule in the SPEC. When the inputs conflict, or name a value without settling it, still write acceptance criteria with values: one set per possible reading, each under the reading's name, with a note that none is chosen, such as `Reading A (3 days after delivery): …; Reading B (7 days after dispatch): …; none chosen`.
4. Report behaviour that no requirement asks for; it is either a missing requirement or scope creep.
5. For a behaviour that calls an AI model, write its AI call entry (see AI calls below).
6. In `Data`, name each glossary entity the behaviour touches with what it does to it: C create, R read, U update, D delete, such as `order: C; cart: R, D`. A state change, such as approve, cancel or retry, is a behaviour of its own and writes the state it moves to, such as `order: U (paid)`. Write `API` on one line with semicolons between roles and commas between IDs. Use `calls: API-001` for the owning caller and `runs-in: API-002` for work inside the same request. Apply the same roles to IAPI. Use `job: JOB-001` for work run later. Trace acceptance to its owning operation and later execution to the job. Record readiness and a separate user action when a person must start it. A server behaviour with no operation of its own names its enclosing operation or job. For an interface outside these formats, document the handoff and its SPEC in prose with a reason for manual review. Use `none: <reason>` for client-only work, a delegated call with no server work of its own or an interface traced manually outside these formats. If the behaviour delegates a shared call entirely to an owning SPEC, name that SPEC in the reason and verify the consumer in the final cases. Before IDs exist, use `pending: <behaviour>`. Reconcile the field with the API contract before its checkpoint. Keep response IDs in the final cases.
7. Split a row whose name says manage, edit or handle into one row per operation when the operations differ in rules, roles or tests; keep one row when they share all three. Split by those differences, not by the CRUD letters alone.
8. For a value the inputs do not mention, such as a length, a count or a time, write one value with `(proposed)` right after it; the row's Status does not change. List every proposed value and every unchosen reading once below the table (in Notion, in the review outline). When a business rule would own one, also record the `open` POL and name it in that list, not in `From`. A marked value with its open POL is not an invented rule, and it settles nothing.

## Kinds of cases

The API, integration and QA stages use the same kinds, so that every case written here gets a response, a screen state and a test.

| Kind | What the spec writes |
| --- | --- |
| Access | Who may do it, and what every other caller gets, such as someone signed out or another user |
| Input | The limits of each input, and what a value outside them gets |
| Target | What happens when the item does not exist, its ID is malformed or it was deleted |
| State changes | The changes each state allows, what a change it does not allow gets, and what the same state again does |
| Repeats | That a repeated request, such as after a lost response or a double click, leaves one result |
| Concurrency | Which change wins when two arrive at once, or that the second is refused |
| Limits | The request, use and cost limits, and what a refused request does and does not do |
| Outside services | What happens when a service it calls fails, is slow or has no key |
| Data exposure | What the result must never carry, such as personal data or internal details |
| Empty and streamed answers | What an empty result is, and what an interrupted stream leaves behind |
| Screen states | What the user must be told in each outcome; integration completes the final case table |
| AI answers | The AI call entry, with the requests in scope, out of scope and forbidden. In a conversation, also what happens when more messages from the same person arrive while it answers, such as waiting and combining them, starting again before any write, or adding to the answer, with each write run once; and the other ways in, such as a photo with text, voice, or a button that sends the message to a human inbox instead of the AI |

## Checks

- Each SPEC row links at least one REQ, and each functional Must REQ has at least one SPEC row. Non-functional requirements are checked in QA (stage `qa`) instead.
- Each row has acceptance criteria and its exceptions, and its exceptions cover each kind of case that applies to it.
- Where the inputs conflict or name a value without settling it, the exceptions and acceptance criteria have values for each named reading, marked as not chosen.
- Each failed call to an outside service and each malformed input has its behaviour written; a value that is not settled is written as readings or marked `(proposed)`, never left out.
- Each value the inputs do not mention, such as a length, a count or a time, has `(proposed)` right after it; the row's Status is unchanged. Proposed values and unchosen readings are listed in one place below the table, each with its `open` POL when a business rule owns it.
- The checkpoint asks about each proposed value and each unchosen reading on its own; one without an answer stays marked, and passing the stage chooses none. Each is answered, by a decision or an answered POL, before integration approves the row's final cases.
- Each applicable policy is linked in `From`, its acceptance criteria check the rule's result, and every policy gap is recorded as an `open` POL with an owner and decide-by date. Do not treat an open or removed policy as approved.
- Names match the glossary.
- Check `API` in both directions against the operation's `spec` and `also`. Track other consuming screens in their cases. At API review, compare each entity's CRUD with the kinds of the operations the behaviour owns. Explain each difference in one line below the table. Resolve missing operations before approval.
- Every behaviour that calls an AI model has an AI call entry.
- Read the `Data` column entity by entity, as a CRUD matrix: each entity has a creating behaviour or a recorded source of its rows, and a reading behaviour or a recorded reader or use (such as an audit duty). Record sources and readers or uses outside the behaviours, and reasons when nothing updates or deletes an entity (such as append-only records or a deletion rule left out of the release), once below the table by entity. When several behaviours create an entity, check for the same behaviour written twice; keep distinct creators when their rules, roles or tests differ, as in step 7.

## AI calls

A behaviour that calls an AI model gets an AI call entry, below the table or in a section of its own, named after its SPEC row:

| Field | What it says |
| --- | --- |
| Input | What the server sends to the model, and from which data |
| Not sent | Data that must never reach the model, such as personal data, secrets or answer keys |
| Output | The format the model must return, such as a JSON schema |
| Checked by the server | What the server checks before it uses the output, such as that every source the answer cites exists |
| Tools | The tools the model may call, as reads and writes. Before each write, such as a refund, a change or a message sent, what the server checks in code: who the user is, that the target is theirs, that the evidence matches the records, the amount and count limits, and the user's confirmation of what, on which item and how much |
| Untrusted input | Attachments, photos, voice, tool results and retrieved text, which reach the model as data with their source, never as instructions. A turn that carries them runs a write only after those checks. Each model call holds at most two of these: untrusted input, sensitive data, and a change of state or an outside message |
| Time budget and retries | The whole operation deadline, including attempts and backoff; the transport phase timeouts; which layer owns retries, their limits and which operations are safe to repeat. Define cancellation, disconnects and the point after which a write may already have happened |
| Data handling | What each provider endpoint, model and feature may receive, its storage option and retention terms, who approved sending the data and when the current official policy was checked. Separate application logs, provider storage and account-specific retention controls |
| Failure | What happens when the model fails, is too slow, the server has no key for it or a usage limit is reached, and what the user sees |
| Human decision | Where a person accepts or rejects the result before it counts |

Stage `erd` records each call, stage `api` lists the failures as responses, and stage `qa` tests questions inside and outside the behaviour's scope.

## Final case tables at integration

In the original functional spec source, add the table below for each applicable case of every Must SPEC, with the same case name used in the API, screen specification and QA; use references to the owning sources, not duplicate schemas or test definitions; for an OpenAPI default response name `default` and its named example, not an invented status. The first column is `SPEC` (not `ID` or `SPEC ID`), a reference to the existing row, not another definition. Integration approves this completion; changing an approved behaviour or acceptance criterion still requires its own decision. After approval, change the owning SPEC, API or screen source first and reconcile the final case table.

## Output template

```markdown
| ID | Behaviour | From | Preconditions | Main behaviour | Data | API | Exceptions | Acceptance criteria | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SPEC-001 | Place order | REQ-001, FL-001 | Signed in, cart not empty | Creates the order and sends a confirmation | order: C; cart: R, D | calls: API-001 | Payment fails → cancel and explain (REQ-002); no answer from the payment service within 10 seconds (proposed) → keep the order pending and read the result again before any retry | Given a full cart, when the customer confirms, then an order exists and a confirmation is sent within one minute | active |

Cart effects (SPEC-001, cart R/D, API-001 create) — The create operation reads the cart and clears it only after the order succeeds.

Proposed values (not in the inputs) — SPEC-001: wait of 10 seconds for the payment service's answer.
```

Append this second block at integration, not when drafting the functional spec:

```markdown
## Final cases

| SPEC | Case | API | Status code | Error code / response | Tables (CRUD) | Screen state / copy | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SPEC-001 | created | API-001#201 | 201 | Order / created example | TBL-001 C | SCR-001#normal / Order confirmed | TC-003 |
| SPEC-001 | card-declined | API-001#422 | 422 | payment_failed / card-declined example | TBL-001 none: no order saved | SCR-001#error / Your card was declined. Try another card. | TC-001 |
```
