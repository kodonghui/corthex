# Visual grammar

Version 5. Mark a chosen way as an example so a reader can see that other ways exist. Version 4 fixed SVG arrowhead sizes and aligned tips with connector endpoints. Version 3 introduced straight and right-angle connectors, role stickers, aligned system context maps and narration focus frames. Version 2 introduced forms, evidence levels (`verified`) and an outside boundary mark. The kind and data-flow colours from versions 1–2 stay. `scripts/diagram-check.py` checks source routing settings and rendered SVG geometry. `scripts/form-figure.py` checks form specs.

A diagram in this grammar answers three questions at a glance: **what each box is** (shape), **who acts** (role sticker) and **what each arrow does to data** (direction, line style and label).

## 1. Boxes: the shape says what a box is

Every box has exactly one kind, given as a Mermaid class.

| Kind | Class | Mermaid | D2 | Use for |
| --- | --- | --- | --- | --- |
| Start or end | `term` | `@{ shape: stadium }` or `id([text])` | `shape: oval` | Where a flow begins or ends: a question, a request, an answer |
| Document | `doc` | `@{ shape: doc }` | `shape: document` | Text kept as a unit: pages, files, chunks |
| Store | `store` | `@{ shape: cyl }` or `id[(text)]` | `shape: cylinder` | Anything kept to be read later: an index, a database, a cache, a graph |
| Process | `proc` | `@{ shape: rect }` or `id[text]` | `shape: rectangle` | One action in code: embed, sort, merge |
| Decision | `decide` | `@{ shape: diam }` or `id{text}` | `shape: diamond` | A question whose branches are labelled |
| LLM | `llm` | `@{ shape: fr-rect }` or `id[[text]]` | `double-border: true` | A model call |
| Grading | `grade` | `@{ shape: rect }`, dashed by its class | `stroke-dash: 4` | A check against the source, by a person or a script |

Two marks go on top of a kind:

| Mark | Class | Drawn as | Use for |
| --- | --- | --- | --- |
| Key step | `key` | Thick red border | The one to three steps the caption or a comparison turns on |
| Not in the source | `gap` | Grey dotted box, and the label says "(not in the source)", in Korean "(원문에 없음)" | A part the source does not describe, drawn so the flow stays whole |

- Mermaid has no double-bordered box. The framed rectangle `fr-rect`, a box with a line inside each side, stands in for the LLM.
- Version 1 makes the key step a mark rather than an eighth kind, so a key store stays a cylinder and a key decision stays a diamond.
- `ghost` is a third class used only inside the legend, for the empty ends of a line sample and for tag samples.
- Write the shape with `@{ shape: ... }` (Mermaid 11.3 and later) or with the brackets above. A document box has no bracket form.
- A flowchart that draws a structure rather than a flow, such as a context map of bounded contexts or a screen tree, has no box kinds: its boxes are contexts or screens. Write `%% grammar: structure` in its source. It keeps the colours, legend, caption and real names; the source lint checks syntax, Korean line breaks, colours and routing settings. A system context diagram showing external actors around one system has its own fixed form, not a freely arranged context map.
- Form figures keep the same kinds; [forms.md](forms.md) defines what their positions mean.

## 2. Lines: the style says what happens to data

The four lines follow CRUD, the four things a program does to stored data (create, read, update, delete).

| Line | Class | Mermaid | Style | Use for |
| --- | --- | --- | --- | --- |
| Write | `write` | `==>` | Orange `#e8590c`, 3 px | Into a store: create or update |
| Read | `read` | `==>` | Blue `#1971c2`, 3 px | Out of a store |
| Pass | `pass` | `-->` | Grey `#868e96`, 1.5 px | Data handed on without a store |
| Grade | `gradeLine` | `-.->` | Grey dotted | What a grader compares with the source |

- A line into a store is a write and a line out of one is a read. A store that is written but never read usually means a read line is missing; drawing by this rule found missing read lines in two of the six diagrams it came from.
- Line colours mean CRUD only; the independent role sticker uses its own palette. Say which path a line belongs to, such as vector, BM25 or graph search, with the box names or a short label on the line, not with another colour.
- Draw a delete or an update as a write with a label ("delete", "update") until real diagrams show it needs a line of its own.
- Give every line an ID and a class: `A e1@==> B`, then `class e1 write`. Line IDs need Mermaid 11.10 or later. `linkStyle` counts lines by position, so it breaks when a line is added.
- Label every branch of a decision, such as "yes" and "no".

### Route and label rules

The board and stage themes on the [ERD form](forms.md#erd) use the same orthogonal routes with small tangent corners. Board labels sit above the line. Stage labels are opaque pills with a visible straight section on each side. See [the render checks](targets.md#check-the-render-not-just-the-config) for the geometry limits.

- Horizontal/vertical segments only. A one-segment straight arrow is preferred; turn at a square 90° corner only when necessary. Never draw a curved arrow, diagonal segment, rounded bend, jump, or painted-over crossing. Curves of box silhouettes, arrowhead triangles and actual plotted data geometry are not connectors.
- Leave air between boxes and tracks. Terminate a connector at its own box boundary, with the arrowhead pointing at the recipient. It cannot pass through any box, text or other connector; collinear shared tracks and crossings at bends also fail. An explicitly drawn branch/junction may share endpoints, not a track. A group boundary can be crossed when that is the meaning of the link, but its label is an obstacle.
- In fixed SVG, set `markerUnits="userSpaceOnUse"` and size arrowheads to about 10–11 px in the SVG coordinate system. Use `refX` and `refY` to align the tip with the receiving outline or just outside it. For a 10 px head with its tip at (10, 5), set `refX="10" refY="5"` if the shaft reaches the tip. For a thick shaft, set `refX="5" refY="5"` and end the shaft 5 px early so it stays inside the triangle and the tip still reaches its port. Use a smaller head when space is tight. An explicit triangle also works. The SVG lint warns (R5) when a referenced marker omits `markerUnits` or uses `strokeWidth`.
- Search for a layout with no crossings: align rows, swap siblings, reserve separate ports/tracks, widen the gap. If this still fails, split into an overview and details with the same names. Do not improve one edge by making the reader trace three others.
- A label names the actual data or message, such as "대여 신청", "반납 기록", "점검 결과". Use a short noun phrase in the reader's language; in Korean prefer ordinary Korean wording and standard technical terms over literal translations, sentences or vague labels such as "데이터 처리". Place it centered over its own horizontal segment, above the line with a visible gap and enough width. Reserve a horizontal run for each text label on an orthogonal route. For a purely vertical, numbered layer crossing, the small number sits beside the middle of the line and its description below the figure.
- For a two-way exchange, use separate parallel, single-headed arrows with distinct labels. Keep the usual/focal direction on the upper track and the return below, with enough separation for the lower label above its own line. Never combine two meanings into a double-headed arrow.
- In a system context map, a solid dark arrow means an exchange; a dashed arrow means an asynchronous or occasional exchange only when that distinction is in the source. Name the dashed style in the legend. Existing write/read/grade semantics remain for data-flow diagrams.
- Set explicit Mermaid `flowchart.curve: step` (or `linear` when endpoints are aligned). Check the actual rendered paths; a config value is not evidence of straight geometry. See [targets.md](targets.md).

### Role stickers

Every external actor and every action step has one small, legible named pill/chip on its box, not an icon or a colour alone. A person starts, decides or approves; AI generates, interprets or predicts; automatic work runs from a deterministic trigger without a person; a system is an application, device or service acting as a participant or handling a request. Use the source's actual responsibility, not a guess from the shape. Split a step where several roles act. If the source does not tell who acts, mark the gap and do not invent a role.

| Role word | Active chip fill / text | Quiet chip fill / text |
| --- | --- | --- |
| Person / 사람 | `#2d5bd3` / `#ffffff` | `#dce7ff` / `#233a82` |
| AI / AI | `#e8732a` / `#212529` | `#fbe7d9` / `#774019` |
| Automatic / 자동 | `#5e636b` / `#ffffff` | `#e6e7e8` / `#42464b` |
| System / 시스템 | `#5e636b` / `#ffffff` | `#e6e7e8` / `#42464b` |

Place the pill on the top-right or in a reserved row inside the actor/step, not in a connector corridor. In a dense row use an inline chip without hiding the label or shrinking it below the reading size. For presentation frames keep the same chip geometry throughout. Use the active and quiet palettes consistently; do not lower the opacity of the text until it becomes unreadable. Each text/background pair must have at least 4.5:1 contrast. Gray is shared intentionally: the words "Automatic" and "System", not hue, distinguish them. Check the figure in grayscale too. Chip hue does not change the arrow's CRUD meaning or the key/evidence mark.

Mermaid may use a short HTML span as a role chip in a node label (see the example). Use RGB values inside spans and an explicit text colour with `!important` to prevent class colours from overriding the chip; keep its role word even if the target sanitizes styling. Check that the actual target displays both the named chip and the colour. If it strips the chip or the role would conflict with box classes, keep the source and publish a fixed SVG instead. Do not recolour every box according to the actor and lose the meaning of its kind.

## 3. Lanes

- Separate what happens at different times or by different actors into lanes, one `subgraph` each, numbered ①, ②, ③ in reading order: for example "① Once, ahead: indexing", "② Per question", "③ Grading".
- Flow from top to bottom (`flowchart TB`) `[default]`. Put parallel paths of the same step side by side.
- One box, one action. When two things run apart, draw two branches; a chain reads as the first one's result feeding the second.

## 4. Legend

- A diagram that uses three or more kinds, any line other than pass, a mark or a tag has a legend. The legend shows only what the diagram uses.
- In Mermaid, the legend is a `subgraph` titled "Legend" (in Korean "범례") that links to nothing outside it. Put the shapes in one row joined by invisible links (`~~~`), each line kind as a short sample between two empty `ghost` boxes, and each tag as a `ghost` box with its meaning.
- When the legend inside the diagram makes the layout worse, put a legend table directly under the diagram and write `%% legend: below` in the source, so that the lint does not ask for one.
- A form figure puts its legend below the drawing, outside its boundaries. Its legend and source end 24 logical pixels above the bottom edge of the backdrop.

## 5. Tags (optional)

- A tag names the unit of data a box works on, such as `[chunk]` (a part of a page) and `[page]` (one whole page). In the diagram it came from, the tags showed that the graph step starts from pages while the rest works on chunks.
- Choose the axis for each diagram: rows and tables, nodes and relations, messages and conversations, synchronous and asynchronous.
- Write the tag at the start of the label in square brackets. Use at most three tag kinds in one diagram, and show each in the legend.

## 6. Colours

Copy these class definitions as they are:

```text
classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
classDef doc fill:#fff9db,stroke:#e67700,color:#212529
classDef store fill:#e6fcf5,stroke:#0c8599,color:#212529
classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
classDef decide fill:#f3f0ff,stroke:#7048e8,color:#212529
classDef llm fill:#fff0f6,stroke:#c2255c,stroke-width:2px,color:#212529
classDef grade fill:#ffffff,stroke:#868e96,stroke-dasharray:6 4,color:#212529
classDef key stroke:#e03131,stroke-width:4px
classDef gap fill:#f1f3f5,stroke:#adb5bd,stroke-dasharray:2 3,color:#495057
classDef ghost fill:none,stroke:none
classDef write stroke:#e8590c,stroke-width:3px
classDef read stroke:#1971c2,stroke-width:3px
classDef pass stroke:#868e96,stroke-width:1.5px
classDef gradeLine stroke:#868e96,stroke-width:1.5px,stroke-dasharray:4 4
```

- A class with a fill also sets the text colour, with a contrast of at least 4.5:1, because a dark theme changes the default text colour but keeps a fixed fill. `ghost` sets none, so its text follows the theme.
- In the dark theme the grey borders of the process, grading and not-in-the-source boxes fade, so their label and the legend carry the meaning. The red key border stays clear in both themes; a dark key border did not.
- A diagram about one mechanism may colour its own categories, such as node types or relation types, with arrowheads in the line's colour. Kept items are dark and solid, dropped ones faint and dashed. Every colour goes in the legend.

## 7. Worked example

Caption: *The request is recorded once, then the person can view the saved record.* A simple one-row pipeline whose nodes already name the data and steps; an arrow label is unnecessary here. For an exchange with meaningful message labels, use the context spec in [forms.md](forms.md).

```mermaid
---
config:
  flowchart:
    curve: step
    wrappingWidth: 240
---
flowchart LR
  %% legend: below
  A@{ shape: rect, label: "대여 신청<br/><span style='background-color:rgb(45,91,211);color:rgb(255,255,255) !important;padding:2px 6px;border-radius:4px;'>사람</span>" }
  B@{ shape: rect, label: "신청 접수<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;padding:2px 6px;border-radius:4px;'>자동</span>" }
  C@{ shape: cyl, label: "대여 기록" }
  D@{ shape: rect, label: "기록 조회<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;padding:2px 6px;border-radius:4px;'>시스템</span>" }
  E@{ shape: stadium, label: "대여 내역" }
  A e1@--> B
  B e2@==> C
  C e3@==> D
  D e4@--> E

  classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
  classDef doc fill:#fff9db,stroke:#e67700,color:#212529
  classDef store fill:#e6fcf5,stroke:#0c8599,color:#212529
  classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
  classDef decide fill:#f3f0ff,stroke:#7048e8,color:#212529
  classDef llm fill:#fff0f6,stroke:#c2255c,stroke-width:2px,color:#212529
  classDef grade fill:#ffffff,stroke:#868e96,stroke-dasharray:6 4,color:#212529
  classDef key stroke:#e03131,stroke-width:4px
  classDef gap fill:#f1f3f5,stroke:#adb5bd,stroke-dasharray:2 3,color:#495057
  classDef ghost fill:none,stroke:none
  classDef write stroke:#e8590c,stroke-width:3px
  classDef read stroke:#1971c2,stroke-width:3px
  classDef pass stroke:#868e96,stroke-width:1.5px
  classDef gradeLine stroke:#868e96,stroke-width:1.5px,stroke-dasharray:4 4

  class A,B,D proc
  class C store
  class E term
  class e1,e4 pass
  class e2 write
  class e3 read
```

Legend: process (rectangle); store (cylinder); end (stadium); gray pass, orange write, blue read. Role words: person, automatic, system.

The example is source for a simple layout, not approval of every target renderer. Verify that all links are horizontal and that the HTML chip survives on the target; otherwise use fixed SVG.

## 8. The same grammar in D2

For an image made with D2, as [targets.md](targets.md) describes, the classes are:

```text
classes: {
  term: {shape: oval; style: {fill: "#e7f5ff"; stroke: "#1c7ed6"}}
  doc: {shape: document; style: {fill: "#fff9db"; stroke: "#e67700"}}
  store: {shape: cylinder; style: {fill: "#e6fcf5"; stroke: "#0c8599"}}
  proc: {shape: rectangle; style: {fill: "#f8f9fa"; stroke: "#495057"}}
  decide: {shape: diamond; style: {fill: "#f3f0ff"; stroke: "#7048e8"}}
  llm: {shape: rectangle; style: {fill: "#fff0f6"; stroke: "#c2255c"; double-border: true}}
  grade: {shape: rectangle; style: {fill: "#ffffff"; stroke: "#868e96"; stroke-dash: 4}}
  write: {style: {stroke: "#e8590c"; stroke-width: 3}}
  read: {style: {stroke: "#1971c2"; stroke-width: 3}}
  pass: {style: {stroke: "#868e96"; stroke-width: 1}}
  gradeline: {style: {stroke: "#868e96"; stroke-dash: 3}}
}
```

D2 draws the LLM's double border exactly. For a key step add `style.stroke: "#e03131"` and `style.stroke-width: 4` to the box.

## 9. Questions from version 1

These come from the same retrospective and stay open until a real diagram answers them; each answer is a decision:

- Fix a few tag axes in the grammar, or choose one per diagram (version 1 chooses per diagram).
- Keep seven kinds and two marks, or merge some, such as the key step and the LLM.
- Give delete and update lines of their own, apart from write.
- In forms, outside services keep their box kind and use a dashed boundary labelled "Outside" ("외부"). The renderer also accepts the earlier Korean label "바깥".
- Show a path with a label beside the line or with a line style.

## 10. Forms

A form uses the positions of a familiar arrangement to answer a question that a free layout cannot show as clearly. Route maps follow a request, layer stacks show what runs on what, and write-read matrices show who writes and reads each file or store. See [forms.md](forms.md) for their budgets, JSON specs and checks.

## 11. Captions and examples

- Give a caption that says what to notice. Identify numbers invented for the explanation.
- If a step or box illustrates one viable way among several, append `(예시)` in Korean or `(example)` in English to its visible title or label. Use one line of the step note or caption to name the alternative. A memory-writing step can be labelled “Save with a tool call (example)” and its note can say “A background task can summarize and save the exchange after the reply.”
