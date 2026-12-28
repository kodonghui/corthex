---
name: corthex-diagram
description: "Use when a reply, document, record, study page, pull request or presentation needs a diagram of a flow, structure, schedule, comparison, change or mechanism. Generate checked SVG from JSON in 24 forms, with board for documents and stage for presentations. Use Mermaid for repository source or when another tool reads that source."
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.46.0"
---

# Diagrams

Draw a figure when it explains a question about a flow, a structure or a change more clearly than prose. Use the same names and positions across a series. Follow the user's and project's diagram rules.

### 1. Choose

Write the one thing the reader should understand. Use [choose.md](references/choose.md) to distinguish similar figures. Use a table for a comparison across several criteria and a chart for measurements over time.

### 2. Draw by the grammar

For replies, documents, records and presentations, write the content as JSON and use [form-figure.py](scripts/form-figure.py), [concept-figure.py](scripts/concept-figure.py) or [stepped-figure.py](scripts/stepped-figure.py). Follow the [visual grammar](references/grammar.md) and [generator options](references/forms.md). If a needed form is unsupported, explain the gap before writing the SVG by hand.

| Reader's question | Form | Generator |
| --- | --- | --- |
| Which records refer to which tables? | [ERD](references/cards.md#erd) (`erd`) | `form-figure.py` |
| How do code types relate? | [Class diagram](references/cards.md#classes) (`class`) | `form-figure.py` |
| Which components do the work and what do they exchange? | [System architecture](references/cards.md#system-architecture) (`architecture`) | `form-figure.py` |
| Where do services run and which volumes do they mount? | [Deployment diagram](references/cards.md#deployment) (`deployment`) | `form-figure.py` |
| Who exchanges what with this system? | [System context map](references/cards.md#system-context) (`context`) | `form-figure.py` |
| How does data move, change and get stored? | [Data flow diagram](references/cards.md#data-flow) (`data-flow`) | `form-figure.py` |
| When do tasks start, end and overlap? | [Gantt chart](references/table.md#gantt) (`gantt`) | `form-figure.py` |
| Who owns each step and where does work change hands? | [Swimlane](references/table.md#swimlane) (`swimlane`) | `form-figure.py` |
| What work packages, statuses and dependencies are there? | [WBS](references/table.md#wbs) (`wbs`) | `form-figure.py` |
| What does a person experience at each stage? | [Journey map](references/table.md#journey) (`journey`) | `form-figure.py` |
| Who sends each message and when does each participant run? | [Sequence diagram](references/sequence.md) (`sequence`) | `form-figure.py` |
| What happens after each decision? | [Flowchart](references/flow.md#flowchart) (`flowchart`) | `form-figure.py` |
| What does the user see and do on each screen? | [User flow](references/flow.md#user-flow) (`user-flow`) | `form-figure.py` |
| What events change this object's state? | [State transition diagram](references/flow.md#state-transition-diagram) (`state`) | `form-figure.py` |
| Which stations does a request visit? | [Request route](references/flow.md#request-route) (`route`) | `form-figure.py` |
| Which checkpoints and outputs lead to the next phase? | [Project stages](references/flow.md#project-stages) (`stages`) | `form-figure.py` |
| How are the screens organized? | [Sitemap](references/tree.md#sitemap) (`sitemap`) | `form-figure.py` |
| Which topics and items belong together? | [Mind map](references/tree.md#mind-map) (`mindmap`) | `form-figure.py` |
| What runs in each layer and what crosses a boundary? | [Layer stack](references/tree.md#layer-stack) (`layers`) | `form-figure.py` |
| Which commands and policies lead to which events? | [Event storming](references/board.md#event-storming) (`event-storming`) | `form-figure.py` |
| Who writes and reads each file or store? | [File-access matrix](references/board.md#file-access-matrix) (`matrix`) | `form-figure.py` |
| What changed between two versions? | [Before and after](references/board.md#before-and-after) (`before-after`) | `form-figure.py` |
| How does an algorithm or mechanism work inside? | [Concept figure](references/concept.md) | `concept-figure.py` |
| How does a system appear, grow, change or fail over time? | [Stepped figure](references/stepped.md) | `stepped-figure.py` |

### 3. Fit the target

Use `board` for documents and records and `stage` for presentations. Keep the JSON beside the image. Use Mermaid where a repository document needs renderable source or another tool reads that source, such as a stage 03 flow or a stage 05 ERD. Follow the source rules in [grammar.md](references/grammar.md#mermaid-source) and check the actual target against [targets.md](references/targets.md).

### 4. Check

Resolve scripts relative to this skill and invoke them by absolute path. Pass each path as one argument, preferably in an argument array. In POSIX shells use single quotes and escape an embedded quote as `'\''`. In PowerShell double an embedded single quote as `''`. Choose an output directory with regular path components.

```sh
python3 '<absolute skill directory>/scripts/form-figure.py' --check -- '<spec.json>'
python3 '<absolute skill directory>/scripts/form-figure.py' -o '<out.svg>' -- '<spec.json>'
python3 '<absolute skill directory>/scripts/diagram-check.py' --require-check -- '<out.svg>'
```

Use the matching generator for concept and stepped figures. Check every SVG in a series. The Mermaid source command is `python3 '<absolute skill directory>/scripts/diagram-check.py' -- '<file>'`. Render a local PNG, open it at viewing size and use the [visual checklist](references/grammar.md#look-at-the-png). Fix findings and check the resulting image again.

### 5. Caption

Give the reader one sentence to say what to notice. Identify illustrative numbers. Mark a chosen way with `(example)` or `(예시)`. Name the other way in a short note or the caption. Use actual names and trace IDs when the figure shows stage items.

## Changing the grammar

Record the design decision with `corthex-record`, update the grammar version, and change the lint and its tests together.
