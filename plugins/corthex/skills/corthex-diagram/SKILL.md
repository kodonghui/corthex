---
name: corthex-diagram
description: "Use when a reply, document, record, study page or pull request explains a flow, structure, comparison, state change, algorithm or mechanism with a diagram, using horizontal and right-angle connectors, role stickers and checked render layouts; use Mermaid when the actual render passes, and fixed SVG for system context maps and narrated steps. Not for web/app screens or UI motion (corthex-uxui), slide content or presentation decisions (corthex-present), or video and MP4 production (corthex-video)."
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.44.0"
---

# Diagrams

A diagram earns its place when it shows a mechanism faster than text. This skill decides when to draw, draws in one grammar so that every picture reads the same way, fits the source to where it will be shown, and checks it before it goes out. It works on its own; inside a CORTHEX project it serves every stage, the records and the study documents.

- The user's own rules come first, then the project's, then this skill. A diagram rule the user set, for example in a retrospective, wins over the defaults here; record the change as a decision with `corthex-record`.
- `[default]` marks a choice this skill makes when nothing else decides it.

## When to draw

| Draw | Do not draw |
| --- | --- |
| How something flows: a pipeline, a request, a user flow, a build or a release | A one-sentence answer, one number or a small edit |
| What holds what: an architecture, contexts, a schema, a folder tree; forms such as a layer stack or a write-read matrix | A list with no order or relation; use a list |
| Who sends what to whom and when, and how a state changes | Many criteria compared side by side; use a table |
| What changed: before and after a pull request, a design or a decision | Screens and UI motion: `corthex-uxui`; slide visuals: `corthex-present`; video: `corthex-video` |
| How something works inside, layer by layer or step by step: a search index, a data structure, an algorithm | Numbers and how they change; draw a chart from the data |
| How a system grows or how one request travels, with boxes that appear step by step: a stepped figure | |

When a reply or a document explains a flow, a structure, a comparison or a change with more than about three steps or parts, draw it without being asked `[default]`. Do not when the user asked for no pictures or the place it goes cannot show one; then say in one line that a diagram was left out.

## Steps

### 1. Choose

- Write the one sentence the reader should see in the diagram first. Pick the diagram type for it with [references/choose.md](references/choose.md).
- When the reader asks how something works inside, such as a search index, use [scripts/concept-figure.py](scripts/concept-figure.py) to generate a fixed-position SVG from the [concept spec](references/concept.md).
- When the reader asks who sends what to a system and who receives what, generate the fixed **system context** form with [scripts/form-figure.py](scripts/form-figure.py). Use the same generator for request routes, runtime layers and file writers/readers.
- For relationships among tables and columns, use the **ERD** form of [scripts/form-figure.py](scripts/form-figure.py). Use the default board theme for documents and the stage theme for presentations. Keep an ERD in Mermaid where a Git document must render that source or another tool reads it.
- For narration that focuses on existing system exchanges, generate fixed-position SVG with [scripts/form-figure.py](scripts/form-figure.py) and a context spec with `--steps` by default. That option is for the context form. Follow the [focus-frame rules](references/stepped.md#presentation-default-focus-one-existing-arrow) for other forms too.
- When boxes appear, change or disappear as a system grows or a request travels, generate a stepped figure with [scripts/stepped-figure.py](scripts/stepped-figure.py). Keep every box in one position and explain one change in each step.
- Before drawing, state in one line the form, what belongs in it and what is left out.
- When one picture would hold more than about 15 boxes, plan a series: the whole map first, then one lane enlarged, then before and after.
- Keep one example through a series: the same names, numbers and positions in every picture.

### 2. Draw by the grammar

For a simple diagram, start with Mermaid as described in step 3. When the chosen figure calls for fixed-position SVG, always generate it with the matching script in `scripts/`. Write its JSON spec, run the generator with `--check`, then use that same generator to render the SVG. Write SVG by hand only if the generators do not support the required figure. Tell the user which feature is unsupported and why it is needed before writing the SVG by hand.

| Reader's question | Generator | JSON input |
| --- | --- | --- |
| How does one turn or request travel as parts appear, change or disappear? | [stepped-figure.py](scripts/stepped-figure.py) | Fixed node positions, links and ordered steps with visibility changes and flows. See [stepped.md](references/stepped.md). |
| Who exchanges what with a system? Where does a request go? What runs in each layer, or who writes and reads each item? | [form-figure.py](scripts/form-figure.py) | A `context`, `route`, `layers` or `matrix` spec with that form's actors and flows, stations and lines, layers and links, or writer/item/reader rows. See [forms.md](references/forms.md). |
| How do tables and their columns relate? | [form-figure.py](scripts/form-figure.py) | An `erd` spec with tables, columns and links. See [forms.md](references/forms.md#erd). |
| How does a mechanism work inside, such as an index or a search over points? | [concept-figure.py](scripts/concept-figure.py) | A flat or stacked point layout with nodes and links, an optional query point and optional walk frames. See [concept.md](references/concept.md). |

Follow [references/grammar.md](references/grammar.md):

- The **shape** says what a box is: start or end, document, store, process, decision, LLM or grading. A thick red border marks the key step, a grey dotted box marks what the source does not say.
- The **line** says what happens to data: write into a store, read from a store, pass on without a store, or grade against the source.
- **Route every connector horizontally or vertically.** Keep square turns in Mermaid and the original fixed forms. The board and stage themes round only the right-angle turn. Keep every route clear of other connectors, boxes and text. Move nodes, change ports or split the figure if the lint reports a crossing.
- Every actor and action step carries a **role sticker** with both its role word and the fixed role colour: person (blue), AI (orange), automatic/system (gray). Roles distinguish who acts, not what data moves; preserve contrast in quiet and active states. Read the sizes, palette and rules in the grammar.
- Center short data or message labels above their own horizontal segment. Stage-theme labels use an opaque pill on their own line, with 10 px of clear line on both sides. A Korean label is a natural Korean noun phrase. A two-way exchange uses two separate parallel arrows, one above the other.
- **Lanes** separate when or by whom things happen, and a **legend** names every shape, line and tag the diagram uses.
- A flowchart of a structure rather than a flow, such as a context map or a screen tree, uses no box kinds and says `%% grammar: structure` in its source.
- Use the real names and numbers from the source, with where they came from. Mark what the source does not say instead of filling it in.
- One box, one action. Two things that run apart are two branches side by side, never one chain.
- Put trace IDs such as REQ-, FL-, TBL- and API- in a box's label when it shows a stage item. Draw a diagram of code or data from the code or data, such as an ERD from the DDL, never from memory.
- A concept figure follows [references/concept.md](references/concept.md) instead of the box kinds: layers drawn as layers, one example through the series, one frame per step with a step column, and distances measured from the question. Run the algorithm on the example first and copy each frame from the run.
- A form figure keeps the kinds and colours of the grammar; its form assigns meaning to each position.

### 3. Fit the target

- Mermaid first for simple diagrams, because GitHub, Notion and most editors draw its source `[default]`. Use an explicit `flowchart.curve: step` (or `linear` for aligned nodes) and check the actual target SVG; ELK can help, but neither config nor algorithm ensures clean paths. Check versions and settings in [references/targets.md](references/targets.md).
- For the system context form, narrated pictures and any graph whose Mermaid render curves, slopes, crosses, covers labels or cannot show readable role stickers, generate fixed-position SVG with the matching script in step 2. Keep the JSON spec beside the result.
- Keep the source in the repository next to the document it explains, and show the same code in every view.
- Make an image only where the source cannot be drawn, or for a figure that must look the same everywhere; keep the source beside it.
- Ask before sending a diagram to a service that draws it on a remote server, since the diagram then leaves the user's machine.

### 4. Check

- For every generator and check command, resolve the script relative to this SKILL.md and use absolute paths. Prefer a tool that takes an argument array, passing each path as its own argument without shell interpolation. If using a POSIX shell or PowerShell, put every path in single quotes and encode an embedded single quote as `'\''` (in PowerShell as `''`). Never paste a path into a command without this encoding; if unsure, stop rather than run it. Put options before `--`, which ends option parsing for positional paths.
- Run [scripts/diagram-check.py](scripts/diagram-check.py) on the file: `python3 '<absolute skill directory>/scripts/diagram-check.py' -- '<file>'`, on Windows `py -3`. It reads Mermaid source, Mermaid blocks in Markdown, rendered `.svg` files, and Mermaid standard input (`-`). Fix every error; fix each non-geometry warning or say why it stays.
- After rendering **every** connector diagram (including every presentation frame), run `python3 '<absolute skill directory>/scripts/diagram-check.py' --require-check -- '<rendered.svg>'`. A source lint pass is not a render pass. The SVG lint checks exact connector coordinates against supported box bounds and estimated text bounds; see [references/targets.md](references/targets.md) for supported geometry and measuring actual text. "Not checked" is not a pass: for unsupported render geometry, inspect/measure it in the local browser or redraw as supported SVG.
- For a concept figure, run [scripts/concept-figure.py](scripts/concept-figure.py) with `--check` on its spec the same way, then render every frame.
- For a form figure, check its spec first: `python3 '<absolute skill directory>/scripts/form-figure.py' --check -- '<spec.json>'`, then draw with `-o '<out.svg>' -- '<spec.json>'`. For a narrated context diagram add `--steps` to make each focused SVG and the final map from the same spec.
- For ERDs, pass `--theme stage` to check and draw the presentation layout. If `~/.corthex/fonts/PretendardVariable.woff2` exists, resolve it to an absolute path and pass it with `--font` to embed it locally.
- For a stepped figure, run `python3 '<absolute skill directory>/scripts/stepped-figure.py' --check -- '<spec.json>'`, then render every step and the sheet. Check the changes, fixed positions, metric sources and line labels.
- SVG output paths, including numbered names and their directory components, must not be symbolic links or reparse points. Use a verified, non-linked output directory; a generator writes a temporary sibling and replaces the destination.
- Ask whether a node, a pair of nodes, a line or a label can be removed or combined without losing the answer.
- Render the actual SVG as a PNG and inspect at viewing size. Check horizontal and vertical routes, clear turns, labels clear of other geometry, readable role stickers, unclipped text, and clear group names and boundaries. In narration frames also check fixed positions, one active arrow per frame and the complete recap. Fix and rerender until it passes. Say what was actually checked.
- The lint checks the grammar, not the truth. Compare every box and line with the source.

### 5. Caption

- Give each diagram a one-sentence caption that says what to notice, and, where it helps, one or two sentences that read it in words. The caption also serves a reader who cannot see the picture.
- When a number in the diagram is made up for the explanation, say so in the caption.
- When a step or box shows one of several viable ways, append `(예시)` in Korean or `(example)` in English to its visible title or label. Name the other way in one line of the step note or caption. Use `example: true` and `alternative` where the generator supports them.

## Changing the grammar

The grammar has a version. A new kind of box, line or rule comes from a real diagram that needed it. Record the change as a decision with `corthex-record`, raise the version in [references/grammar.md](references/grammar.md), and change the lint and its tests in the same change.

## Files

| File | What it holds |
| --- | --- |
| [references/grammar.md](references/grammar.md) | The visual grammar: boxes, lines, lanes, legend, tags and colours, with Mermaid and D2 forms and a worked example |
| [references/choose.md](references/choose.md) | Which diagram answers which question, series, examples and captions |
| [references/targets.md](references/targets.md) | Mermaid versions in Notion and GitHub, Korean line breaks, dark mode, images and other tools |
| [references/concept.md](references/concept.md) | Concept figures: layers, spaces of points and walks step by step, drawn with fixed positions |
| [references/forms.md](references/forms.md) | System context, route maps, layer stacks and write-read matrices, their specs and checks |
| [references/stepped.md](references/stepped.md) | Narration focus frames and a system whose boxes appear or change |
| [scripts/diagram-check.py](scripts/diagram-check.py) | Source lint for Mermaid and rendered SVG geometry checks |
| [scripts/concept-figure.py](scripts/concept-figure.py) | Draws and checks a concept figure from a JSON spec, as SVG |
| [scripts/form-figure.py](scripts/form-figure.py) | Draws and checks form figures from JSON specs, as SVG |
| [scripts/stepped-figure.py](scripts/stepped-figure.py) | Draws and checks stepped figures from JSON specs, as individual SVGs or a sheet |
| [assets/hnsw-search.json](assets/hnsw-search.json) | A worked concept figure: an HNSW search over three layers |
| [assets/route-request.json](assets/route-request.json) | A route map for one search request |
| [assets/layers-runtime.json](assets/layers-runtime.json) | A layer stack for the same search |
| [assets/matrix-files.json](assets/matrix-files.json) | A write-read matrix for its files and stores |
| [assets/request-path.json](assets/request-path.json) | A six-step example of a request path growing into a cached service |
| [assets/context-umbrella.json](assets/context-umbrella.json) | An umbrella rental system: aligned inputs and outputs, return arrows, role stickers and narration order |
| [assets/erd-nexus.json](assets/erd-nexus.json) | NEXUS comment and drawing tables with the path from a comment to a commit |
