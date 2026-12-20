# Domain discovery (`domain`)

| Slot | This stage |
| --- | --- |
| Inputs | The approved brief, its term and rule candidates; the transcript of stage 0 with its summary, read as the `corthex` skill's starting conversation reference says, or else the product idea; interview and meeting notes, and existing documents. A board from an earlier workshop, or its export or photos, is an input too |
| Outputs | One domain design document per product or part, `<name>.md` in the stage's `source` folder, by default `docs/domain/domain.md`: bounded contexts with CTX IDs, the dependencies between them, the hotspots and the glossary with TERM IDs, and a reconciliation of the brief's draft terms (kept terms, renamed terms and reasons) |
| Human view | An event storming board with one frame per step through 7-b, then the same context cards through 9, by default a Miro board, as set in `human` and `link`, on which the steps run. On a project on NEXUS, NEXUS also draws the DDD board from the domain source once the contexts have IDs, with a Context view (default) and a Flow board, and from checkpoint 3 on the user reviews it there. Layout, legend and tools: [event-storming-board.md](event-storming-board.md) |
| Sync | While the workshop runs, the board leads: at each checkpoint, read the board and write the document, with the board's link and the time you read it. The default `truth` is `source`: once the last checkpoint is passed, change the document first, then the board. In a Notion view, create the inline database first. Write each context and glossary term as its own row. Keep only the review outline below the database. |
| Human checkpoints | The event timeline after step 1-b, the context boundaries on the context cards after step 7-b, and the context tables and the context map after step 9. In a feature cycle the stage runs once for the project; with the one-pass draft it asks once, after step 9 (`corthex` feature cycle) |
| Trace IDs | CTX-001…, TERM-001… |

## Ways of working

Event storming is a conversation held on a board. At the start, agree on who puts the stickies on the board first, and record the choice in the stage's `note`. A standing, recorded user preference can select another way. Otherwise, use draft and correct.

| Way | Who goes first | When the AI stops for the user |
| --- | --- | --- |
| Draft and correct (default) | The AI drafts each step on the board, using the frame rules below; people move, rewrite, add and comment there. In step 1-a, people may write their own events first | After steps 1-b, 7-b and 9 |
| Workshop | People place the stickies in every step, with a time box, such as an hour for steps 1 to 4 and forty minutes for steps 5 to 9. The AI checks the rules, asks questions and writes the document | After every step, with its checks |
| One-pass draft | The AI drafts steps 1 to 9 at once | Once, after step 9 |
| Step-by-step draft | The AI drafts each step and people correct the current frame | After every step from 1-a to 9; full checkpoints stay at 1-b, 7-b and 9, with short step notes at the other stops |

Mistakes in early steps carry into later ones and are harder to see at the end, so suggest the one-pass draft only when the user wants speed more than review.

When the knowledge comes from interviews or chats with people, plan and run them as [interviews.md](interviews.md) says.

## Steps

Each step adds a layer or reorganizes the same items on the board. Through step 7-b, start each new step in a copy of the previous step's frame, placed below it by default, or to its right if the board uses that direction. Keep previous frames unchanged after copying. Title each frame `Step <number> <name>`; directly below the title, give one line saying what was copied, what this step adds and which previous answers it incorporates (their times and decision IDs). Follow the copying and placement rules in [event-storming-board.md](event-storming-board.md). Steps 8 and 9 fill the same context cards from step 7-b without copying them again; preserve a dated capture or export of the shared frame at each step, before changing it for the next.

End each sticky the AI makes with a confidence label: `[sure]` when the user's words or a document support it, `[inferred]` for an inference, or `[guess]` for an unsupported guess. Use the board's language: on a Korean board, `[확실]`, `[추론]` and `[추측]`. A `[guess]` is also a hotspot. Remove the label when a person corrects or confirms the item; keep any answered hotspot and its source.

- **Step 0 · Prepare.** Start from the approved brief and the user's purpose, not from what is already built. Ask what the product is for, who it is for and what they want from it, and put the answer on the board in their own words, with your restatement beside it. With a stage 0 transcript, take those words from it with their turns, and ask only what it leaves open. Even without a stage 0 transcript, use the "How to ask" section of the `corthex` skill's starting conversation reference. Establish the user's purpose from their words first; do not use the existing code or documents to answer that question. If the purpose is still open, wait for the user's words before reading existing material or drafting dependent work. Only then read the existing code and documents, as material for the later steps. Find other facts yourself and cite their sources on the board. Set the way of working before the board work, defaulting to draft and correct unless the user chooses another, including a standing preference. Agree on the scope (what is in and what is out), the inputs and the parts of the product if there are several; ask during preparation about what is needed to run the steps. These are Step 0 preparation questions, not stops of steps 1 to 9 in the Ways of working table or checkpoint questions; the checkpoint question limits do not postpone a missing input needed now. Do not rely on an unanswered input: if the user permits work without it, continue only with work that does not need it. Keep that input open with its dependency noted, and ask again before beginning the work that needs it. Check that this session has Miro's tools, as [event-storming-board.md](event-storming-board.md) says, then open the board in `link`, or ask before creating one. Put the legend and a scope note on the board, and give Step 0 its Prepare frame, with the remaining open questions numbered and a recommended answer for each. Record one direction for that board's step frames: below (default) or to the right. At the first stop for the user in the Ways of working table, ask only questions whose dependencies are settled, keeping that stop's checks and any checkpoint question limits below. Keep every non-blocking unasked or unanswered question, including those over a question limit, as an open hotspot for a later scheduled stop or the stage that can settle it; keep the chosen way of working's stops (including the user's recorded fast-forward to the next checkpoint, described below), and do not add, move or bypass a checkpoint.
- **Step 1-a · Events.** Collect domain events: things that happened and that the business cares about, in the past tense, such as "Order placed". Each one changes data; leave out reads, searches and signing in. When people write events too, the AI puts the events it finds in the inputs in a separate strip of AI proposals, and people move the ones they accept out of it.
- **Step 1-b · Timeline.** Order the events from left to right in time, one lane per flow. Merge events that mean the same thing under one name, and keep the other names for the glossary's Avoid column. The name kept is the field's standard term, as people in the field write it in the document's language (in Korean often a loanword); a coined word goes to Avoid, never the standard term. Stack outcomes that depend on a condition, such as "Payment taken" and "Payment failed", one above the other. **Checkpoint 1: the timeline.**
- **Step 2 · External systems.** Add each system outside the product that sends or receives an event, next to that event.
- **Step 3 · Commands.** Add the command that causes each event, to its left, in the imperative, such as "Place order". When one command causes several events, mark them as one transaction candidate.
- **Step 4 · Hotspots.** Add hotspots at any step, next to the sticky concerned, for open questions, risks, disagreements and every guess the AI made. In this step, collect them and fill gaps. Use the "How to ask" section of the `corthex` skill's starting conversation reference to arrange them by dependency, with one question per hotspot and the stage that can settle it where it needs later work. Mark them; do not solve them now. Use that method when asking about hotspots, keeping the question limits, owners and timing of this stage's checkpoints and its rule for answers on the board; do not add or bypass a checkpoint.
- **Step 5 · Actors.** Add who gives each command, below it. People who sign in differently or have different permissions are different actors.
- **Step 6 · Aggregates.** Add, above each group of events, the thing that receives the commands and keeps the rules, such as "Order". Write one or two lines of rules on each aggregate's sticky. Where nothing fits, or its rules are not yet known, add a hotspot.
- **Step 7 · Bounded contexts.** Group the aggregates, with their commands and events, into contexts by responsibility and by language: where one word means two things, there are two contexts. Draw each boundary and name it. Each context is a candidate package or service; say whether it is core, supporting or generic. Keep these boundaries on the flow frame.
- **Step 7-b · Context view.** Copy step 7 into a new frame and arrange one card per context, core, supporting, then generic, keeping document order within each type. Put name, purpose, type, external systems and glossary distinctions at the top; below them arrange six columns: Aggregate, Read model, Actor or policy, Command, Events, Next (policy). Group all rows for each aggregate once, in first-appearance order, with its known rules and their confidence/source. Show unanswered items as open; do not invent read models, rules or links. Put the context's hotspots under the table, including shared questions on every affected card. See [event-storming-board.md](event-storming-board.md) for placement. For checkpoint 2, check each card: (1) the purpose and commands have one responsibility; (2) every aggregate has a rule or a rules-unknown hotspot; (3) words with different meanings have separate glossary entries; (4) policy candidates concentrated between two contexts raise a boundary question; (5) all its hotspots are visible. **Checkpoint 2: the contexts, on these cards.** If a boundary is wrong, return to step 7 and redraw the cards. Give each agreed context a CTX ID only after this checkpoint; any earlier draft IDs are provisional and the document status must say so.
- **Step 8 · Policies, read models and the context map.** Fill the same cards with policies, written as `When <event>, <command>`, between an event and the command it triggers, and read models, the information an actor looks at before a command. A policy that crosses a boundary is a dependency between two contexts. Fill incoming and outgoing links on the cards from the context map. Draw the context map: a solid arrow for a synchronous call, a dashed arrow for an asynchronous event, and on each arrow the data it carries.
- **Step 9 · Context tables.** Fill the same cards at the depth set by the type assigned in step 7. For a core context, fill the whole table with a row per command, each an API candidate: who or what gives it (an actor, a policy or another context), the read model it needs, the aggregate that takes it and the events it causes. For a supporting context, keep the table's format and fill the Command and Events columns; other columns are optional. For a generic context or an external system, one line of purpose and its relationship pattern is enough. Directly below each table, start with `- Aggregate rules:` and indent one bullet per aggregate; for each core rule, give its source in parentheses: user's words, document or inferred. Keep confidence labels until people confirm the rule. In a core context, add one Given–When–Then example per key command, one line each, to carry into stage `functional-spec`'s acceptance criteria and stage `qa`'s tests. Then list the external systems, links and hotspots. The rows keep in text the links that the board shows by position. When a table makes the board too large, the board may show command names only, with the full table in the document. On a project on NEXUS, first write the domain document with its timeline, merge it and push it, so that NEXUS draws the board, and ask for checkpoint 3 with the board's NEXUS address, using the same context cards. **Checkpoint 3: the tables and the context map.**
- **Document.** Write or update the domain design document from the board, with the template below, and link the frames and dated captures of steps 7 to 9. Keep each open hotspot as an open question, including items marked for review in stage `requirements`, and name those that need an answer before the requirements are written.

## Starting from an existing document

When the stage already has a domain document, written without a board, still begin Step 0 with the user's words, and compare the document with them before you use it. Where the document serves that purpose, use it as the AI's draft: in each step, draw what the document says in that step's frame, and stop where the chosen way of working says. Where it describes what is already built rather than what the user wants, mark the difference as a hotspot. In a workshop, people still go first, and the AI uses the document for its checks and questions. Put each context's CTX ID in its name on the board, such as "CTX-001 Ordering", so the board and the document keep the same IDs. What changes on the board updates the document under its existing IDs; an item that goes away is marked as removed, never renumbered. At each checkpoint, list what the board leaves out of the document and why, such as reads and sign-ins that are not events. Keep omissions of approved items in the earlier-approval list at the start of the note. Keep other omissions on the board and in the document and link the relevant frames in the note.

## Adding to an existing product

When a product already has a domain document or code and the work adds a feature, still begin step 0 with the user's purpose. Draw the current context map from the document or code, then run steps 1 to 9 in new frames for only the contexts that change. Refer to unchanged contexts by their existing CTX IDs instead of drawing them again. Keep the same checkpoints for the changed part.

## When the board drifts from the purpose

If the user asks whether you and they mean the same thing, or the board no longer matches their words, stop before the next step and withdraw any checkpoint question still open. Put the user's words beside the board and say plainly where the two differ and why, such as a Step 0 that started from what is built. If the purpose was wrong, ask the user to say it again in their own words, and start over from Step 0 in a new lane clear of the old frames, keeping the board's chosen direction. Keep the old frames as material, and never delete them. Instead of updating the document at each checkpoint, leave it as it is until the new column passes its last checkpoint, then rewrite it once: the IDs that carry over keep their numbers, and the rest are marked as removed.

## Checkpoints

At each checkpoint, stop and start the note with the earlier-approval list: approved items the work removes, defers, changes in meaning or leaves out. Say when there are none. For each item give its exact ID, approved text and the reason for the change. Ask about each unanswered item as a question of its own, numbered A1, A2 and so on. Keep those numbers separate from the questions in bundle 2. A pass or permission to continue answers none of these questions. Each item stays as approved until its owner explicitly answers for it. On NEXUS, show the note and ask the item questions before sending the checkpoint request on its own, in the required short form.

After the list, use these three bundles and link the frames concerned. Keep the rest on the board and in the document:

1. Items the AI marked as guesses.
2. Two or three questions about what the AI is least sure of, each with two choices, a number and a recommended answer. The user can answer by number, such as "1 to 3 as recommended" or "1 and 3 as recommended, 2: B"; a question that the answer does not name stays open. These answers settle board items under this checkpoint procedure; if a question would establish or redefine the product's intended purpose, users or goals, apply the starting conversation reference's Facts and decisions rule before counting an intent decision.
3. At checkpoints 2 and 3, the aggregate rules of the core contexts.

At checkpoints 1 and 2, use one of the questions in bundle 2 to ask once what might be missing: compare the actors, external systems and contexts with an independent list, such as similar services, regulations or stakeholders, and say which list you used. In a small project one short list is enough. With question-led planning on, run its perspective check on the timeline or the boundaries before checkpoints 1 and 2 (the `corthex` skill's starting conversation reference) as one such list; what the user keeps becomes that question or a hotspot, within bundle 2's limit. At checkpoints 2 and 3, if policy candidates or policies crossing a boundary cluster around one pair of contexts, or synchronous calls form a circle, include a question in bundle 2 about revisiting the boundaries in step 7.

The user answers on the board or in the conversation. Read the board again before you go on: a change on the board is an answer, but silence is not approval.

- An answer that lets you go on without approving the content, such as "I don't follow it, but go ahead", lets you continue with your recommendations. Record it as permission to continue, not as approval, keep your guesses marked as guesses, and bring them back at the next checkpoint.
- When the user says they do not follow the board, explain with examples from their own product before you go on, and add what you explained to the frame's term memo ([event-storming-board.md](event-storming-board.md)).
- Record each answer with `corthex-record`: the user's words, the time and what it settles. On the board, turn each hotspot the answer settles into an answered hotspot, with the answer and where it came from. Mark a checkpoint passed, with its date, only on explicit approval. An answered hotspot stays on the board, so the board shows what was decided.
- In the checkpoint's `corthex-record` record, also give the number of items people edited on the board, the number of comments people left and whether the answer came only in the conversation. When a checkpoint is approved with no human board edits or comments, write "approved as drawn" in section 2 of the document and offer once an optional ten-minute read-through: tell each flow as a one-line story and ask only what is wrong. Put the aggregate rules and command rows approved as drawn in section 6's hotspot table with state "review in stage `requirements`", so they remain among the open questions stage `requirements` reads.

### Step notes between checkpoints

In the step-by-step draft, at a non-checkpoint stop send only a short step note, with the current frame's link: what this step added, new guesses, and at most two numbered questions whose answers the next step depends on. Give two choices and a recommended answer for each. Keep other questions as hotspots for the later step or checkpoint that can settle them; the missing-items question remains at checkpoints 1 and 2. Step 0 preparation questions still follow their own rule above.

- Stop until the user answers or explicitly gives permission to continue; re-read the board before the next step. A step-note answer gives permission for the next step, not a checkpoint pass or permission to rely on an unresolved input. Silence is not approval. Record answers with the user's words, place and time; a decided hotspot becomes an answered hotspot, and unresolved guesses stay open.
- At any stop the user may say "continue to the next checkpoint". Record that instruction, skip only the interim step-note stops up to that checkpoint and resume step-by-step stops after it. Never fast-forward past a checkpoint or a missing input the work depends on.

## Board and document

- Read the board before every step and before every checkpoint. People may have changed it since your last read. Carry a person's corrections into the latest frame and the next copy; do not rewrite older frames. Keep the saved captures of the shared context-card frame when steps 8 and 9 fill it.
- At each checkpoint, bring the document up to date with the board and set `synced_at` to the time you read the board. Give IDs only to what people agreed on at a checkpoint.
- Keep a step log in the domain document, for each way of working: step number, frame link or dated capture, start, stop and answer times (with time zone), counts of stickies added, human edits and questions, and any decisions or fast-forward instruction. Leave a time that did not occur blank rather than inventing it. When a board link, capture or count cannot be checked, name that gap and the export or conversation copy you used. Use the recorded pauses and answers to measure the added review time across runs.
- IDs are unique in the whole project, across all parts of the product. Before numbering, search the project's documents for the IDs already used, such as with `grep -rhoE "(CTX|TERM)-[0-9]+" docs/`, and continue after the highest.
- With `truth: source`, the document holds once the last checkpoint is passed. Make a later change in the document first, then on the board, and say what changed in a comment on the board.
- A project that keeps working on the board sets `truth: human`. Then refresh the document from the board, and do not edit the document directly.
- In domain, follow the documented board sync direction and preserve human edits in the project records before refreshing. If both sides changed since the last sync or the direction is unset, list the differences and ask before changing either side. Before refreshing, tell the user which human edits you found on the side being refreshed. Keep dated copies in the project records and link them in the step log. Keep human-authored board content in its original frame and draw the refreshed view in a new frame if needed. Use the checkpoint procedure for edits that change an approval.

Reconcile the brief's term candidates against the final glossary; list any differences and their reasons for requirements. Aggregate rules and unresolved hotspots are candidates for stage `requirements`'s policy definition (POL). An event storming policy that triggers a command after an event is not itself a POL row; carry it into the definition only when it expresses a business rule that needs approval.

## Checks

- The board holds the user's purpose in their own words, and the document's service overview agrees with it.
- Every event is in the past tense, changes data and has its place on the timeline.
- Every command is in the imperative and causes at least one event; commands in core and supporting contexts have a row in their context's table.
- Every aggregate belongs to exactly one context, and every event to the context of its aggregate.
- Every aggregate has at least one rule or a hotspot saying its rules are not yet known.
- Every timeline event has the same name in a command row; the row order is not time order.
- Read model names, explicit `not needed` and empty (open) cells are distinct.
- Each command row distinguishes alternative events from events produced together; never mix the two in one cell.
- Every event-triggered policy names its trigger exactly as in the timeline and command tables, and the command it gives. A time-triggered policy states its time instead. A policy that crosses a boundary appears in the context map with its direction, its kind (call or event) and its data.
- Every link to or from an external system names its relationship pattern.
- A circle of synchronous calls between contexts is a hotspot.
- A word that means different things in two contexts has a glossary row for each, with the difference stated.
- Every glossary term is the field's standard term, as people in the field write it in the document's language, and no Avoid cell holds the standard term of its row. A coined word or a metaphor is not a term.
- Every hotspot is answered, with where the answer came from, or kept open with what would answer it.
- Step titles, frame direction, previous-frame copies and the step log agree with the board; step notes are not marked as checkpoint passes. The saved context-card captures show steps 7-b, 8 and 9 without duplicating the cards.
- Screens, fields and other requirement-level details are not fixed here. Note them for stage `requirements`.

## Preserve an explicit timeline

When the board has an event timeline, keep it in the domain source as a Markdown table with `Lane` and `Events` columns, in the board's lane order. Separate successive places with ` → ` and alternatives in one place with ` or `, for example `Order placed → Payment taken or Payment failed`. Read it back against the board at the checkpoint. Keep the user's sequence and simultaneous alternatives; a context's command table alone does not define a timeline. Leave it absent when no timeline was given. On a project on NEXUS, NEXUS draws this table as the board's timeline, and the NEXUS workflow in [nexus-work.md](nexus-work.md) also explains recording and reflecting approved stage work.

## Context card source forms

The cards are a view of the same source, not new domain items. Keep the document's status line (`Status:` or `상태:`), and never add facts to fill empty cells. Older documents are readable; when refreshing them from the board, use these forms without changing decisions. Respect `truth: human`: update the board first.

- Read model: a name, `not needed` (`필요 없음`) if explicitly agreed, or an empty cell for open. Do not use an unnamed read model as a placeholder.
- Given by: name the actor(s), or write `Policy: when <Event> (CTX-###), if <condition>, one transaction` (`정책: <이벤트>이면 (CTX-###), 조건: <조건>, 한 트랜잭션`). The parenthesized CTX identifies the trigger's context, only for a cross-context trigger; the receiving context and command are the row's heading and Command cell. Condition and transaction note are optional; record them only when known. For a time trigger use `Policy: at <time>` (`정책: 시간: <언제>`). Keep earlier prose as text until its event name is confirmed.
- Events: `A, B` means together (one transaction candidate); `A, or B` or `A, 또는 B` means one of the events. For more than two alternatives repeat `or` or `또는` before each later event. If both relations are needed, split rows or leave a hotspot.
- Aggregate rules: under `- Aggregate rules:`, indent `- <Aggregate>: <rule> (<source>). <rule> (<source>).` Use the aggregate name as in the table; keep the actual rule, confidence and source, not a newly inferred label. The older single-line form with named aggregates remains readable. If no rule is known, record an explicit rules-unknown hotspot naming that aggregate.
- Glossary: keep one row per context for terms with the same name and different meanings, distinguishing the term with a parenthetical qualifier if needed.
- Dependencies: use From, To, Kind, Pattern, Why and Data. Kind is `call (sync)` or `event (async)` (`호출(동기)` or `이벤트(비동기)`); external links require Pattern. Record a row for each agreed cross-boundary policy, including its data. A policy referencing another context without a dependency row is only a candidate; do not decide its kind or data from the policy alone.

## Output template

`domain.md`, or one file per part of the product, named after the part:

````markdown
---
board: https://miro.com/app/board/<board-id>/
synced_at: 2026-01-12T10:00+09:00
---

# Acme shop: domain design

Status: steps 1 to 9 done, checkpoints 1 to 3 passed on 2026-01-12.

## 1. Service overview

Acme shop sells goods online and delivers them.

- Customer: places and cancels orders, and pays
- Store staff: prepare and ship orders, and refund payments
- Payment provider (external system): takes payments

## 2. Event storming

- Board: [Acme shop domain](https://miro.com/app/board/<board-id>/)
- Frames: [Step 7 Contexts](https://miro.com/app/board/<board-id>/?moveToWidget=<frame-id>), [Step 7-b Context view](https://miro.com/app/board/<board-id>/?moveToWidget=<frame-id>); dated captures of that context view after steps 7-b, 8 and 9
- Way of working: draft and correct; step frames continue down
- Checkpoint records: <answers, counts of items people edited and comments they left, and whether the answer was only in conversation>
- Approval with no human board edits or comments: <approved as drawn, when applicable>

### Step log

| Step | Frame / capture | Started | Stopped | Answered | Stickies added | Human edits | Questions | Decisions / resume |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1-b | <frame link> | <time> | <time> | <time> | <count> | <count> | <count> | <checkpoint record> |

### Timeline

| Lane | Events |
| --- | --- |
| Ordering | Order placed → Payment taken or Payment failed → Order cancelled |
| Refunds | Payment refunded |

## 3. Bounded contexts and packages

| Context | Type | Aggregates | Package |
| --- | --- | --- | --- |
| CTX-001 Ordering | core | Order | `ordering` |
| CTX-002 Payment | supporting | Payment | `payment` |

## 4. Context tables

### CTX-001 Ordering

Purpose: customers place and cancel orders.

| Given by | Read model | Command | Aggregate | Events |
| --- | --- | --- | --- | --- |
| Customer | Cart summary | Place order | Order | Order placed |
| Customer, Store staff | not needed | Cancel order | Order | Order cancelled |
| Policy: when Payment failed (CTX-002), if the order is unpaid | not needed | Cancel order | Order | Order cancelled |

- Aggregate rules:
  - Order: an order has at least one item, and its total is the sum of its items (inferred).
- Given–When–Then: Given a cart with one item, When the customer gives Place order, Then an order for that item is placed with its total.
- Given–When–Then: Given an unpaid order, When the customer gives Cancel order, Then Order cancelled.
- External systems: none
- Links: calls Payment to take a payment; follows Payment failed
- Hotspots: Can staff cancel a paid order?

### CTX-002 Payment

Purpose: take and refund payments through the payment provider.

| Given by | Read model | Command | Aggregate | Events |
| --- | --- | --- | --- | --- |
| | | Take payment | Payment | Payment taken, or Payment failed |
| | | Refund payment | Payment | Payment refunded |

- Aggregate rules:
  - Payment: an order has at most one taken payment, and a refund never exceeds the amount taken.
- External systems: Payment provider
- Links: called by Ordering; tells Ordering when a payment fails
- Hotspots: none

## 5. Dependencies between contexts

| From | To | Kind | Pattern | Why | Data |
| --- | --- | --- | --- | --- | --- |
| CTX-001 | CTX-002 | call (sync) | | Placing an order takes a payment | order number, amount |
| CTX-002 | CTX-001 | event (async) | published language | When a payment fails, cancel the order | Payment failed |
| CTX-002 | Payment provider | call (sync) | anticorruption layer | Take or refund a payment | order number, amount |

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
  %% grammar: structure
  ordering["CTX-001 Ordering"]
  payment["CTX-002 Payment"]
  provider["Payment provider (external)<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;'>System</span>"]
  ordering -->|"order number, amount"| payment
  payment -.->|"Payment failed"| ordering
  payment -->|"order number, amount (anticorruption layer)"| provider
```


## 6. Hotspots

| Hotspot | Context | State | Answer or next step |
| --- | --- | --- | --- |
| Can staff cancel a paid order? | CTX-001 | open | Ask the store owner before stage `requirements` |
| Order has at least one item and its total is the sum of its items | CTX-001 | review in stage `requirements` | Approved as drawn; revisit the rule when writing requirements |
| Place order command row | CTX-001 | review in stage `requirements` | Approved as drawn; revisit the command when writing requirements |

## 7. Glossary

| ID | Term | Definition | Context | Code name | Avoid |
| --- | --- | --- | --- | --- | --- |
| TERM-001 | Order | A customer's request to buy items, from placement to delivery | CTX-001 | `Order` | purchase, booking |
| TERM-002 | Payment | Money taken from a customer for one order | CTX-002 | `Payment` | charge, transaction |
````
