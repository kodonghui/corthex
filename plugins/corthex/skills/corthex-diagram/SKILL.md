---
name: corthex-diagram
description: Diagrams that explain a flow, a structure, a comparison or a change, drawn in one visual grammar and checked before they go out. Use whenever a reply, a document, a record, a study page or a pull request explains how something flows, what holds what, how a state changes, how an index, data structure or algorithm works inside, or what changed, and when the user asks for a flowchart, a pipeline, a sequence, an architecture or a before-and-after picture. Draws Mermaid first so GitHub and Notion show the source, and fixed-position SVG for layers and step-by-step walks, and checks both before showing them. Not for screens, motion or slides.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.22.0"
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
| What changed: before and after a pull request, a design or a decision | Screens, motion and slides; use `corthex-uxui` |
| How something works inside, layer by layer or step by step: a search index, a data structure, an algorithm | Numbers and how they change; draw a chart from the data |
| How a system grows or how one request travels, with boxes that appear step by step: a stepped figure | |

When a reply or a document explains a flow, a structure, a comparison or a change with more than about three steps or parts, draw it without being asked `[default]`. Do not when the user asked for no pictures or the place it goes cannot show one; then say in one line that a diagram was left out.

## Steps

### 1. Choose

- Write the one sentence the reader should see in the diagram first. Pick the diagram type for it with [references/choose.md](references/choose.md).
- When the reader asks how something works inside, such as a search index, a data structure or an algorithm, draw a concept figure by [references/concept.md](references/concept.md): SVG with every node in a fixed place, layer by layer and step by step. Mermaid places boxes by itself, so it cannot keep a node in one place across layers or steps.
- When the reader asks about a request's route, runtime layers or who writes and reads files, draw a form figure by [references/forms.md](references/forms.md).
- When boxes appear, change or disappear as a system grows or a request travels, draw a stepped figure by [references/stepped.md](references/stepped.md). Keep every box in one position and explain one change in each step.
- Before drawing, state in one line the form, what belongs in it and what is left out.
- When one picture would hold more than about 15 boxes, plan a series: the whole map first, then one lane enlarged, then before and after.
- Keep one example through a series: the same names, numbers and positions in every picture.

### 2. Draw by the grammar

Follow [references/grammar.md](references/grammar.md):

- The **shape** says what a box is: start or end, document, store, process, decision, LLM or grading. A thick red border marks the key step, a grey dotted box marks what the source does not say.
- The **line** says what happens to data: write into a store, read from a store, pass on without a store, or grade against the source.
- **Lanes** separate when or by whom things happen, and a **legend** names every shape, line and tag the diagram uses.
- A flowchart of a structure rather than a flow, such as a context map or a screen tree, uses no box kinds and says `%% grammar: structure` in its source.
- Use the real names and numbers from the source, with where they came from. Mark what the source does not say instead of filling it in.
- One box, one action. Two things that run apart are two branches side by side, never one chain.
- Put trace IDs such as REQ-, FL-, TBL- and API- in a box's label when it shows a stage item. Draw a diagram of code or data from the code or data, such as an ERD from the DDL, never from memory.
- A concept figure follows [references/concept.md](references/concept.md) instead of the box kinds: layers drawn as layers, one example through the series, one frame per step with a step column, and distances measured from the question. Run the algorithm on the example first and copy each frame from the run.
- A form figure keeps the kinds and colours of the grammar; its form assigns meaning to each position.

### 3. Fit the target

- Mermaid first, because GitHub, Notion and most editors draw its source `[default]`. Check the target's Mermaid version and its known limits in [references/targets.md](references/targets.md), and use no syntax newer than the target's.
- Keep the source in the repository next to the document it explains, and show the same code in every view.
- Make an image only where the source cannot be drawn, or for a figure that must look the same everywhere; keep the source beside it.
- Ask before sending a diagram to a service that draws it on a remote server, since the diagram then leaves the user's machine.

### 4. Check

- For every command below, resolve the script relative to this SKILL.md and use absolute paths. Prefer a tool that takes an argument array, passing each path as its own argument without shell interpolation. If using a POSIX shell or PowerShell, put every path in single quotes and encode an embedded single quote as `'\''` (in PowerShell as `''`). Never paste a path into a command without this encoding; if unsure, stop rather than run it. Put options before `--`, which ends option parsing for positional paths.
- Run [scripts/diagram-check.py](scripts/diagram-check.py) on the file: `python3 '<absolute skill directory>/scripts/diagram-check.py' -- '<file>'`, on Windows `py -3`. It reads `.mmd` and `.mermaid` files and the `mermaid` blocks of Markdown files, and `-` reads standard input. Fix every error; fix each warning or say why it stays.
- "Not checked" is not a pass. Use `--require-check` to fail when a file cannot be fully checked by the Mermaid lint.
- For a concept figure, run [scripts/concept-figure.py](scripts/concept-figure.py) with `--check` on its spec the same way, then render every frame.
- For a form figure, check its spec first: `python3 '<absolute skill directory>/scripts/form-figure.py' --check -- '<spec.json>'`, then draw it with `-o '<out.svg>' -- '<spec.json>'`.
- For a stepped figure, run `python3 '<absolute skill directory>/scripts/stepped-figure.py' --check -- '<spec.json>'`, then render every step and the sheet. Check the changes, fixed positions, metric sources and line labels.
- SVG output paths, including numbered names and their directory components, must not be symbolic links or reparse points. Use a verified, non-linked output directory; a generator writes a temporary sibling and replaces the destination.
- Ask whether a node, a pair of nodes, a line or a label can be removed or combined without losing the answer.
- Render the form as a PNG and inspect it: no line over text, readable line labels, visible marks, group names beside their groups and no content outside its group.
- Where you can render the diagram, look at it once: words broken mid-word, labels under lines, a crossing that reordering removes. Say what you looked at and what you did not.
- The lint checks the grammar, not the truth. Compare every box and line with the source.

### 5. Caption

- Give each diagram a one-sentence caption that says what to notice, and, where it helps, one or two sentences that read it in words. The caption also serves a reader who cannot see the picture.
- When a number in the diagram is made up for the explanation, say so in the caption.

## Changing the grammar

The grammar has a version. A new kind of box, line or rule comes from a real diagram that needed it. Record the change as a decision with `corthex-record`, raise the version in [references/grammar.md](references/grammar.md), and change the lint and its tests in the same change.

## Files

| File | What it holds |
| --- | --- |
| [references/grammar.md](references/grammar.md) | The visual grammar: boxes, lines, lanes, legend, tags and colours, with Mermaid and D2 forms and a worked example |
| [references/choose.md](references/choose.md) | Which diagram answers which question, series, examples and captions |
| [references/targets.md](references/targets.md) | Mermaid versions in Notion and GitHub, Korean line breaks, dark mode, images and other tools |
| [references/concept.md](references/concept.md) | Concept figures: layers, spaces of points and walks step by step, drawn with fixed positions |
| [references/forms.md](references/forms.md) | Route maps, layer stacks and write-read matrices, their specs and checks |
| [references/stepped.md](references/stepped.md) | Step-by-step explanation of a system whose boxes appear or change |
| [scripts/diagram-check.py](scripts/diagram-check.py) | The grammar lint for Mermaid flowcharts |
| [scripts/concept-figure.py](scripts/concept-figure.py) | Draws and checks a concept figure from a JSON spec, as SVG |
| [scripts/form-figure.py](scripts/form-figure.py) | Draws and checks form figures from JSON specs, as SVG |
| [scripts/stepped-figure.py](scripts/stepped-figure.py) | Draws and checks stepped figures from JSON specs, as individual SVGs or a sheet |
| [assets/hnsw-search.json](assets/hnsw-search.json) | A worked concept figure: an HNSW search over three layers |
| [assets/route-request.json](assets/route-request.json) | A route map for one search request |
| [assets/layers-runtime.json](assets/layers-runtime.json) | A layer stack for the same search |
| [assets/matrix-files.json](assets/matrix-files.json) | A write-read matrix for its files and stores |
| [assets/request-path.json](assets/request-path.json) | A six-step example of a request path growing into a cached service |
