# Choosing a diagram

## 1. Start from the reader's question

Write the one sentence the reader should see first, then pick the type that shows it.

| The reader asks | Diagram | Mermaid |
| --- | --- | --- |
| What happens, in what order, with which branches? | Flowchart | `flowchart` |
| Who sends what to whom, and when? | Sequence diagram | `sequenceDiagram` |
| Who sends what into one system, and who receives what from it? | System context map, one system with aligned input and output columns | Fixed SVG, `form: context` in [forms.md](forms.md) |
| Which states does it pass through, and what moves it on? | State diagram | `stateDiagram-v2` |
| What holds what, and how do the tables relate? | ERD or class diagram | `erDiagram`, `classDiagram` |
| What is built from what, layer by layer? | Layers or contexts as lanes; use a layer stack when boundary crossings are the point | `flowchart` with `subgraph` |
| Where does one request go, in what order, and where does it branch? | Route map | Not Mermaid: SVG from `scripts/form-figure.py`, as [forms.md](forms.md) says |
| What runs on what, and what crosses a boundary? | Layer stack | Not Mermaid: the same script, `form: layers` |
| Who writes each file, and who reads it? | Write-read matrix | Not Mermaid: the same script, `form: matrix` |
| When, for how long, and what overlaps? | Timeline or Gantt chart | `timeline`, `gantt` |
| How does a topic divide? | Tree or mind map | `flowchart TB`, `mindmap` |
| How much, and how does it change? | A chart drawn from the data | `xychart-beta`, or a plot from the data |
| What changed? | Before and after, side by side | Two lanes in one `flowchart`, the changed boxes marked key |
| Where does the project stand? | Stage map | `flowchart LR` of the stages, the current one marked key |
| How does it work inside, layer by layer or step by step? | Concept figure, every node in a fixed place | Not Mermaid: SVG from `scripts/concept-figure.py`, as [concept.md](concept.md) says |
| How does a system grow, or what happens to one request step by step across parts? | Stepped figure, boxes appear as the steps need them and keep their positions | Not Mermaid: SVG from `scripts/stepped-figure.py`, as [stepped.md](stepped.md) says |
| How should the audience follow an existing system as it is narrated? | One fixed overview with one directed arrow and its participants emphasized per beat; full recap | Fixed SVG focus sequence, [stepped.md](stepped.md); for a context map use `form-figure.py --steps` |
| What is near what? | Points in one plane, with the question as a point | Not Mermaid: the same script with `view: flat` |
| What does the customer see, and what work stays hidden behind each stage? | Service blueprint: stages as columns, customer / frontstage / backstage rows, one line of visibility, no arrows | Fixed SVG; read [type-service-blueprint.md](../originals/diagram-design/references/type-service-blueprint.md) |
| How does a person feel at each stage, and where is the low point? | Journey map: one persona, at most 6 stages, named sentiment levels, one trough | Fixed SVG; [type-journey.md](../originals/diagram-design/references/type-journey.md) |
| What is the whole user story, and where do we cut the first release? | Story map: activities left to right, release slices top to bottom, one release-cut line | Fixed SVG; [type-story-map.md](../originals/diagram-design/references/type-story-map.md) |
| Which requirement has no design or no test? | Traceability rows: source, requirement, satisfied by, verified by; a missing link is printed | Table or fixed SVG; [type-requirement-traceability.md](../originals/diagram-design/references/type-requirement-traceability.md) |
| Which command makes which event, and which view shows it? | Event model: command / event / read-model lanes per ordered stage | Fixed SVG; [type-event-modeling.md](../originals/diagram-design/references/type-event-modeling.md) |
| Which option goes in which of four boxes? | Quadrant: two named axes, at most ~12 items, one focal item | Fixed SVG; [type-quadrant.md](../originals/diagram-design/references/type-quadrant.md) |
| How does a start total become the end total? | Waterfall: totals anchored, signed bridges with horizontal carry lines, sums reconcile | A chart from the data; [type-waterfall.md](../originals/diagram-design/references/type-waterfall.md) |

- For the seven types above, take the purpose, budget, anti-patterns and honesty rules from the original file and draw with this skill's grammar: straight horizontal and vertical connectors with square turns, role stickers, labels centred above their own segment. The no-diagonal rule covers connectors only: a journey's sentiment line and other lines plotted from measured values keep their straight point-to-point segments, never stairs. Ignore the original's rounded elbows, colours, fonts and paper; see [SOURCE.md](../originals/diagram-design/SOURCE.md).
- The grammar's shapes and lines apply in full to flowcharts of a flow: a pipeline, a request, a user flow. A flowchart of a structure, such as a bounded-context map or a screen tree, says `%% grammar: structure` and keeps the rest, as [grammar.md](grammar.md) section 1 says. All connector diagrams use the route, label and role rules; the source lint knows flowcharts, and the rendered SVG lint checks actual routes.
- A table shows many criteria side by side better than a diagram, and a list shows unordered items better.
- If a three-column table tells the same story as a matrix, prefer the table.
- For a slide, `corthex-present` picks a diagram from the approved slide message; for screen implementation and UI motion use `corthex-uxui`; for a timed video use `corthex-video`, with its rules for exact sourced overlays and the explicitly approved code-scene exception. Use fixed SVG for a system-context map or narrated relationship diagram by default.
- For an algorithm walking over points, choose a concept figure; for a system gaining or changing boxes over time, choose a stepped figure.

## 2. Draw or not

- Draw when a reply or a document explains a flow, a structure, a comparison or a change with more than about three steps or parts, also when nobody asked for a picture `[default]`.
- Do not draw for a one-sentence answer, a single number or a small edit, nor when the user asked for no pictures.
- In a chat reply, draw the one diagram that answers the question; keep a series for a document.

## 3. A series

- When one picture would hold more than about 15 boxes, make a series: the whole map first, then one lane enlarged, then what changed.
- To answer different questions about the same system, use one form per question and keep component names consistent across the series.
- Number the steps of a walk-through in a column beside the picture, with one line of reason for each, such as why a candidate was dropped.
- Show the comparison that makes a point next to it: for example a search that keeps one candidate beside one that keeps several, to show how one candidate can take a wrong turn.
- Draw layers as layers. For a concept with levels, such as the layers of a search index, stack one plane per level from top to bottom, keep each node in the same place on every level, and join the same node across levels with dotted lines. A number such as "layer 2" on a box does not show the structure. Mermaid cannot keep a node in place, so draw these as a concept figure ([concept.md](concept.md)).

## 4. Examples and numbers

- Keep one example through a series: the same names, numbers, positions and paths in every picture. A new example in each picture makes the reader start again.
- Use an example that could really exist, in the reader's domain. An odd example takes attention from the mechanism.
- Use the real numbers from the source and name it, such as "11 Notion pages, 359 chunks". Mark a score made up for the explanation as made up, and say what it measures between what, such as "similarity between the question and each menu item".
- When the diagram shows distances or scores, show what they are measured from, such as the question.

## 5. Colour and words on the picture

- Colour carries meaning only: the kinds and lines of the grammar, or the categories of the one mechanism being explained. Every colour goes in the legend.
- When two kinds of link look alike but mean different things, such as links kept for fast search and relations that carry meaning, say so in words on the picture.
- Keep titles outside the drawing area, each short noun-phrase arrow label centered above its own horizontal segment, and role stickers within cards. When a render shows a curve, diagonal or any crossing, reroute, move boxes or split the figure; do not hide it.

## 6. Diagrams from project files

- Draw a diagram of code or data from the code or data, so it cannot drift from it: the ERD from the DDL, an API flow from the OpenAPI file, a stage map from the hub's data.
- Stage outputs keep their stage's rules for files and IDs: user flows in `corthex-define`, the sitemap board in `corthex-screen`, the ERD in `corthex-contract`, the context map in `corthex-discover`. This grammar adds the shapes and lines where they fit, such as the start, decision and process shapes of a user flow.
- When a pull request changes a flow, put the flow before and after in its description, with the changed boxes marked key.

## 7. Captions

- Give each diagram a one-sentence caption that says what to notice, then, where it helps, one or two sentences that read the diagram in words. The words also serve a reader who cannot see the picture.
- When the diagram goes into a record, name the grammar version beside the caption.
