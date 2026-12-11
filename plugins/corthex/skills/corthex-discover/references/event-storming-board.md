# Event storming board

How the board of stage 01 is laid out, and how the AI reads and writes it. The steps are in [01-domain.md](01-domain.md).

## Legend

| Element | On the board | Miro colour | Where |
| --- | --- | --- | --- |
| Domain event | sticky, past tense | `orange` | on the timeline, left to right in time |
| External system | sticky | `pink` | next to the event it sends or receives |
| Command | sticky, imperative | `blue` | left of the event it causes |
| Hotspot | sticky | `red` | next to the sticky it concerns |
| Answered hotspot | sticky starting with a check mark (✓), with the answer and where it came from | `green` | where the hotspot was |
| Actor | small sticky | `light_yellow` | below the command it gives |
| Aggregate | large sticky | `yellow` | above the events it owns |
| Policy | sticky, `When <event>, <command>` | `violet` | between the event and the command it triggers |
| Read model | sticky | `light_green` | next to the command whose actor reads it |

The element names in this legend, such as Domain event and Command, are the reference; map each tool's colours to those names.

A bounded context is a boundary drawn around its aggregates, commands and events, with the context's name on it. A team that already uses another legend keeps it; put it in the legend frame, which is what the AI follows.

## Layout

- One board per project. Give each project part its own lane of frames, with room for the selected direction (side-by-side columns when the steps run down, separate rows when they run right).
- At the start of each lane, a legend frame and a scope note: the user's purpose in their own words, what is in, what is out, the inputs, the way of working and the board's single frame direction: down (default) or right.
- One new frame per step through 7-b, titled `Step <number> <name>`, such as "Step 1-b Timeline". Start each step in a copy of the previous frame, in the recorded direction. Directly below the title give one line: copied from the previous step, what this step adds, and previous answers incorporated, with their times and decision IDs. For step 0 say what was prepared instead.
- In draft and correct or step-by-step draft, the AI makes the copy, so it may tidy and merge its own items there. Carry people's corrections into the latest frame and the next copy; the earlier frames stay unchanged as the record of how the model grew.
- In steps 1-b through 7, time runs from left to right, with one lane per flow. Each lane starts with a one-line story, in plain words, of what happens in it.
- Each frame has a short term memo that explains, in plain words, the terms it uses for the first time, such as "aggregate" or a name from the product. People who are new to event storming or to the product read the board through these.
- A checkpoint is a box at the bottom of its frame, with the numbered questions and the recommended answers. When the user answers, write the answer and the date in it; mark it passed only on approval. A step note between checkpoints is not a checkpoint box.
- When the work starts over from Step 0, the new lane stays clear of the old frames, which remain as material for the new run. Keep the same frame direction.
- Step 7-b Context view reorganizes the copied step 7 stickies into context cards; steps 8 and 9 fill the same context cards without copying them again. Step 8 adds the context map: one box per context, with arrows between them. Step 9 fills the card tables at the depth set by the context's type. Save a dated capture or export of this shared frame and its step's one-line additions before advancing, and link it in the domain document's step log.

## Context view

- Place the Step 7-b Context view frame after Step 7 in the board's recorded direction. Arrange bordered cards vertically, core, supporting, generic, in document order within each group. Leave at least one sticky height between cards.
- Card header: name (with the CTX ID only after checkpoint 2), type, one-line purpose and the glossary distinctions. Put pink external-system stickies to its right. From step 8, show incoming and outgoing links as text, distinguishing confirmed context-map links from policy candidates whose kind is unknown.
- Align the six column headings across cards: Aggregate, Read model, Actor or policy, Command, Events, Next (policy). Group an aggregate's commands even when separated in the source table; preserve their order. Put one yellow aggregate sticky at the group's first row with its rules, sources and confidence. A pale yellow background rectangle spans the group; do not assume the tool can stretch a sticky to that height.
- Put actors in light yellow and triggering policies in violet before the blue command. Put the orange events to its right. Stack alternatives with the word "or" between them; stack events produced together with a brace and "together". Match event names to policy triggers exactly (ignoring case and spacing), and put the matched violet policy and target command to the right of the event. If it targets another context, name that context on a second line; draw connectors only within the card.
- In step 7-b show "open (step 8)" in the read model column; from step 8 use light green for named models, text for explicitly not needed or still open. Never fill an unanswered cell with a guess.
- Below each table put red open hotspots and then green answered hotspots (check mark, answer and source). Duplicate a shared hotspot on each affected card with its same number and the other context names.
- Add a term memo: read each row left to right, from the aggregate and who or what asks for the command, to what happens and which policy follows. Card order is not a timeline.
- Create large sets a few cards at a time (about 100 items per create call on the measured Miro tools); check boundaries and confidence before checkpoint 2. Steps 8 and 9 fill the same cards in that frame.

## Context map

- A solid arrow is a synchronous call and a dashed arrow an asynchronous event. The arrow points from the context that calls or sends to the context that receives, and its label names the data.
- Every arrow to or from an external system names its relationship pattern, usually anticorruption layer or conformist. For links inside the product, add a pattern when it matters for the design: customer and supplier, conformist, anticorruption layer, open host service, published language, shared kernel, partnership or separate ways.

## NEXUS

On a project on NEXUS, NEXUS draws the DDD board from the domain document of the default branch: its contexts with their IDs, their command tables, the dependencies, the hotspots and the timeline. It opens in Context view, one card per context; the other view, Flow board, holds the timeline and context map. The step control opens Flow board for `1-b`, `2`, `3`, `4`, `5`, `6` and `7`, and Context view for `7-b`, `8` and `9`. Earlier links using `8-a` and `8-b–9` still open. The user can comment on items there. This is a document view, not a new step in the persistent NEXUS workshop.

- NEXUS draws a board only once the document has a context heading with its CTX ID, and it cannot be edited yet. So steps 0 to 9 run on the Miro board, and so does a team's live workshop. Once the contexts have their IDs, write the document with its timeline table, merge it and push it as the NEXUS work says, and ask for checkpoint 3 there.
- After the stage passes, NEXUS's board is the picture people look at. A later change goes into the document first, and NEXUS draws it after the merge and push. The Miro board stays as the record of how the model grew, and for a workshop that adds to it.
- Link a step as `<nexus.url>/p/<project>/<part>/01-domain#step=<step>`, with `_` as the part of a project without parts, and an item with `#item=<ID>` (`#item=CTX-###` opens that context card). Keep these addresses in the conversation and the project's records, as the NEXUS work says.

## Miro

Miro's official MCP server lets the AI read and write boards.

- Before step 0, check that this session has Miro's tools, from Miro's MCP server or the host's Miro connector. When it has none, say so once, with how to connect it below, and meanwhile draft the step in the conversation as lists the board can take later.
- Connect it once per host. In Claude Code: `claude mcp add --transport http miro https://mcp.miro.com/`. In Codex: `codex mcp add miro --url https://mcp.miro.com/`, then `codex mcp login miro`. Miro also publishes a plugin for both in its [miro-ai](https://github.com/miroapp/miro-ai) repository.
- Sign-in uses OAuth, and the server reaches only the boards of the team chosen at sign-in. On an Enterprise plan, an administrator may have to allow it first.
- Ask before creating a board: the tool cannot undo it. Then put the board's link in the stage's `link`.
- Search the board for the frame you need, then read only that area. Do not read the whole board.
- Write each step's stickies in the step's frame, with the legend's colours. Use the language people work in on the board; when the document is in another language, put the document's word on a second line of the sticky, so the board and the glossary use the same words.
- End each AI-made sticky with `[sure]` (supported by the user's words or a document), `[inferred]` or `[guess]`, in the board's language: `[확실]`, `[추론]` and `[추측]` on a Korean board. A guess is also a hotspot. Remove the label when a person corrects or confirms the item. Use text as the baseline; add Miro tags only when this session has verified that its MCP tools can write them.
- To copy a frame, read the preceding frame with `canvas_read_as_svg`. Remove its `data-miro-id` attributes and old item-ID references, shift the positions into the next frame in the recorded direction, and set the new title and one-line additions. Create fresh items in that frame's own group with `canvas_create_from_svg`, in batches of about 100 items. Before adding the next layer, read the copy back, compare the sticky count and text with the preceding frame and reconnect the connectors to the new items. Never send the old board item IDs as new item IDs or update the original frame while copying it.
- The server acts as the signed-in person, so what the AI adds shows that person's name. Keep the AI's proposals in a strip labelled as AI proposals until people accept them, and start the AI's comments with "AI:".
- Ask questions as comments on the sticky concerned. Before the next step, read the replies, carry each answer into the document, and resolve the comment.
- Never delete what people made. The AI can delete only items it created, and only after the user agrees to the list of items. Leave locked items alone.
- Link a frame or an item with the board's link followed by `?moveToWidget=<item id>`, in the conversation and in the document.

What held on Miro's canvas tools in October 2026:

- Add items to an existing frame only inside that frame's own group, the one that carries the frame's ID and its frame rectangle. Items written outside it land loose on the board, and a later update did not move them into the frame.
- One create call can hold a whole step's frame with about a hundred items.
- A table's width and height cannot be set. Create the table, read its rendered size, then move or scale it with its `data-scale`. When the table is too large for the board, the board may show command names only, with the full table in the domain document; keep the table's format there.
- A shape without a fill reads back as transparent, so a context boundary drawn after the stickies does not hide them.
- Write line breaks in a text area as `<br/>`; `<br>` is refused.

## Other boards and photos

A board the AI cannot reach, such as a board of another team, a board in another tool or a photo of a whiteboard, is a human view without an API. Work from a person's export, such as a PDF, an image or a list of the stickies, as step 5 of the procedure in [SKILL.md](../SKILL.md) says. Before reading kinds and order, write out each note (text, colour, position) and have the user confirm the transcript. Then read the kinds from the colours and the order from the positions, give the export's date when you report, and hand back each change as a list a person can apply on the board.
