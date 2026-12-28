# Visual grammar

Version 6. Generated figures use one layout and two themes. Use [the generator chosen for the reader's question](choose.md) and check the SVG and PNG.

## Themes

| Element | Board for documents | Stage for presentations |
| --- | --- | --- |
| Surfaces | Light working board, translucent scope panels, white cards | Navy background, translucent scope panels, white cards |
| Titles | Left-aligned with a line icon available | Centered text |
| Write or main path | Orange `#d0622a` | Pale yellow `#fff0b8` |
| Read | Blue `#4368da` | Cyan `#6fe3e6` |
| Pass | Gray `#7d8693` | Lavender `#aeb4fb` |
| Grade | Dotted gray | Dotted lavender |
| Arrowheads | Open | Filled |

## Cards and labels

- Stack the name, actual name or responsibility, then content such as fields, items and values. Use a short noun phrase for the figure title and a one-line summary without a trailing period.
- Use the supplied 24 × 24 line icons. Choose icons for the meaning of a card or figure and keep logos out. Card icons default to the role where the form supports it.
- Name the role in a badge at the right of the card name. Use Person, AI, Automatic and System (사람, AI, 자동, 시스템). Keep numbered badges square and put the number in the leading position. Reuse the standard name size, badge size and chip spacing across forms.
- Use `accent` for selected card borders, up to a third of the cards where supported. Show the main flow with line styles. Keep emphasis on one flow and use at most three independent highlights where the spec accepts them.
- Use a dashed border and an Outside or 외부 label for an external system. The older Korean label 바깥 is accepted on input. Use a dashed evidence mark and the label `(not in the source)` or `(원문에 없음)` for gaps where supported.
- Use standard terms such as 외부 시스템, 액터, 커맨드, 이벤트, 읽기 모델, 핫스팟, 와이어프레임, ERD, WBS and QA. Keep names and sizes consistent within a list. Wrap long labels where the form supports wrapping.
- Name only the styles used in the legend. Keep its line samples consistent with the connectors. Align the legend and source 24 logical pixels above the backdrop's bottom edge.

## Routing

- Draw a straight horizontal or vertical segment first. Align facing ports where their sides overlap and keep consecutive same-row links level. Use turns only when needed and give consecutive turns at least 20 px of space. A tangent Q or quarter-circle A may round a right angle by at most 14 px. The checker restores the orthogonal spine for intersection tests.
- Put the arrow tip on the connector terminal at the outside edge of the card. The SVG checker allows up to 1 px of intrusion into a card for explicitly marked arrowheads. Reserve separate lanes for parallel exchanges. Keep routes clear of cards, text and other routes. For card layouts, aim for 24 px beside a parallel card edge and 14 px beside a panel edge. Cross a panel boundary where the link calls for it and leave at least 8 px from the boundary to its label.
- Name the data, event or message on its own segment. The board usually places the label beside the line. An on-line pill needs an opaque fill, the owning connector ID in `data-diagram-label-for`, and at least 10 px of visible straight line on both sides. Keep its text and endpoints clear and leave room between labels and cards.
- Connect decision branches from their named rows. Let separate arrows show opposite directions. A sequence arrow can cross an intermediate lifeline and ends at its recipient's activation bar when one is present.
- For a plot, reserve `data-diagram-geometry="true"` for measured segments such as distances and spatial graph edges. Label a distance beside its own segment. Keep the question label inside its plane.

Run `diagram-check.py --require-check` on the output. The checker measures text overlap and canvas clipping in SVGs with or without connectors.

## Look at the PNG

- Read the content in order. Check useful content under the card names, a short title, clear roles, and one emphasized flow. Check that repeated labels belong at the nearest shared heading and that the legend samples match the meaning of the lines.
- Look for unused space, ragged rows and inconsistent header alignment. Check gaps beside cards and panels, the horizontal alignment of facing ports, and how much room the labels leave around bends and tips.
- Read the smallest text at its delivery size. Look for clipping, bad wraps, unclear glyphs, weak contrast and labels obscured by borders or shadows. Read the role and emphasis without relying on color.
- Compare with other figures in the same theme. Check that the visual hierarchy, colors and use of icons are consistent. In a series, follow the positions across frames and confirm that the final frame shows the whole result.
- Compare the content against the source. Use `(example)` or `(예시)` on illustrative choices and name an alternative in the caption or note when one matters.

## Mermaid source

Keep Mermaid where repository source is rendered as part of the document or read by a downstream tool, such as the stage 03 flow or stage 05 ERD. Use `flowchart.curve: step` or `linear` for aligned nodes. Validate the source and inspect the exported SVG. See [targets.md](targets.md).

Use the classes below for Mermaid flowcharts. A structure diagram uses `%% grammar: structure` and may omit box kinds. Give every connector an ID and a class, for example `A e1@==> B` and `class e1 write`. Label decision branches and name roles in the node labels. Use a disconnected legend or `%% legend: below` with a legend directly below the diagram. Use `ghost` only in the legend.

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

| Line | Class | Mermaid | Style | Use for |
| --- | --- | --- | --- | --- |
| Write | `write` | `==>` | Orange `#e8590c`, 3 px | Into a store: create or update |
| Read | `read` | `==>` | Blue `#1971c2`, 3 px | Out of a store |
| Pass | `pass` | `-->` | Grey `#868e96`, 1.5 px | Data handed on without a store |
| Grade | `gradeLine` | `-.->` | Grey dotted | What a grader compares with the source |

Copy the source palette for Mermaid.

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

### Mermaid example

The request is recorded once and the person can view the saved record.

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

Legend: process, store, end, gray pass, orange write, blue read. Role words: person, automatic, system.
