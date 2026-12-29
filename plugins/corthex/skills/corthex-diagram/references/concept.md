# Concept figures

A concept figure shows how something works inside: a search index, a data structure, an algorithm. In these pictures a node's position means something. The reader remembers where a node sits and follows it from layer to layer and from step to step. Generate fixed-position SVG with [concept-figure.py](../scripts/concept-figure.py) for the supported layouts.

Use the flowchart grammar in [grammar.md](grammar.md) for pipelines and the flow of data, and a concept figure for the mechanism inside one box.

Separate plotted geometry from schematic connectors. A measured point-to-point distance or a link drawn at its actual coordinates is geometric data; bending it to suggest a different distance would be false. For schematics of data structures, layers and stages (where positions are representational), use horizontal and vertical connectors with small rounded corners, clear tracks, role badges for actors/actions, and above-line labels. Split a cluttered geometric plot into detail views rather than masking its points or text. For a narrated system map, choose the fixed context/focus form instead of a point-space plot.

## 1. Which figure

| The reader asks | Figure | How |
| --- | --- | --- |
| How is it built, layer by layer? An HNSW index, a skip list, a cache hierarchy | Stacked layers. Each node keeps one place on every layer | The script, `view: stack` |
| What is near what? Vectors, nearest neighbours, clusters | One flat plane of points, with the question as a point | The script, `view: flat` |
| How does a walk go? A search, a graph expansion by hops, a traversal | A series of frames on the same picture, one per step | The script's `frames` |
| What does it hold? An array, table rows with pointers, a tree of pages | A fixed schematic outside the point layouts | Section 6 |
| How much, and how does it change? | A chart drawn from the data | Not a concept figure |

For a system explanation in which boxes appear, change or disappear across steps, use a [stepped figure](stepped.md).

## 2. What makes a concept figure teach

These rules come from the maintainer's retrospective of 2026-11-19, where HNSW was learned from pictures.

- **Draw layers as layers.** Put one plane per level, from the top level down, and keep every node in the same place on every level, joined by dotted lines. A label such as "layer 2" on a box does not show the structure.
- **Keep one example through the series.** Use the same nodes, positions and question in every picture. A new example in each picture makes the reader start again.
- **Draw one frame per step.** Draw the frame's layer large and the other layers small and faded, so the reader keeps the whole picture in view.
- **Put the current step below the picture.** Show its title, reason, and the list the algorithm keeps, nearest first. On a document board, list the other step titles below it in two columns. On a presentation stage, show the current step number and total in the card.
- **Show what distances are measured from.** The question is a point in the same place on every layer. Draw a distance as a line from the question, with its value.
- **Say which numbers are made up.** The script measures distances in the figure's own coordinates and says so under the picture. Use the source's numbers, and name the source, wherever it has them.
- **Show the comparison that makes the point,** such as a search that keeps one candidate beside one that keeps three.
- **Name links that look alike but mean different things.** HNSW keeps links for fast search, and a knowledge graph keeps relations that carry meaning. Draw them in different styles and say what each one is in the legend, with `labels`.
- **Run the algorithm before you draw it.** Write a few lines of code that run the real algorithm on the example, and copy each frame's states from its result. The script checks that the picture holds together, not that the algorithm is right.
- **Use an example from the reader's domain,** with names from it where a letter would not do.

## 3. The script

`scripts/concept-figure.py` reads a JSON spec, checks it, and writes SVG. Standard library only, Python 3.8 or later. It writes only the path given with `-o`, or standard output.

Before writing, the SVG generators reject symbolic links and reparse points in the output path, including directory components and derived numbered names. Use a verified, non-linked output directory; do not blindly follow an unexpected link. They write each SVG to an exclusive temporary sibling, then replace its destination without opening that destination for writing, and remove the temporary file. A series can still be incomplete on a write error.

```text
python3 '<skill>/scripts/concept-figure.py' --check -- '<spec.json>'
python3 '<skill>/scripts/concept-figure.py' -o '<out.svg>' -- '<spec.json>'
python3 '<skill>/scripts/concept-figure.py' --structure -o '<out.svg>' -- '<spec.json>'
python3 '<skill>/scripts/concept-figure.py' --sheet 5,6 -o '<out.svg>' -- '<spec.json>'
python3 '<skill>/scripts/concept-figure.py' --theme stage --font '<local.woff2>' --frame 1 -o '<out.svg>' -- '<spec.json>'
```

- With frames, `-o figure.svg` writes `figure-1.svg`, `figure-2.svg` and so on, one per frame. Use `--frame N` for one frame starting at 1, `--structure` for the picture with no frame, or `--sheet` to stack frames at full width under one title. Pass a comma-separated list to `--sheet` to select specific frames.
- `--check` measures the structure and every frame without writing.
- Use `--theme board` (the default) for a light workboard and `--theme stage` for a navy presentation. The sheet uses the same theme and shares one title across its tiles.
- The canvas is 900 px wide by default. Use the `size` fields to give a larger plane more room. A title uses up to two lines, a summary up to three, and a source up to two. The stage can reduce a title to 28 px. Errors name any field that still exceeds its available space.
- Pass `--font` to embed a local WOFF2, for example `~/.corthex/fonts/PretendardVariable.woff2` if available. For the known Pretendard Variable file, scene text uses its measured advances with a 2% width allowance. With no file supplied, the SVG uses the Pretendard font stack and keeps the wider wrapping allowance. Other WOFF2 files also keep the wider allowance.
- Use `-` as the spec path for UTF-8 input on standard input. Exit codes are 0 for success or warnings, 1 for spec, frame selection or layout errors, and 2 for unreadable input, command-line syntax errors or write errors.
- [assets/hnsw-search.json](../assets/hnsw-search.json) is a worked example: an HNSW search over three layers, with a comparison of `ef=3` and `ef=1`. Its frames were copied from a run of the HNSW search algorithm on the same points.

### The spec

**Minimal JSON**

```json
{
  "lang": "ko",
  "title": "그래프 탐색 (예시)",
  "summary": "두 노드 사이의 이동",
  "caption": "탐색이 진입점에서 이웃으로 이동합니다.",
  "nodes": [
    {"id": "a", "label": "진입점", "x": 20, "y": 35},
    {"id": "b", "label": "이웃", "x": 65, "y": 65}
  ],
  "links": {"L0": [["a", "b"]]}
}
```

| Field | What it holds |
| --- | --- |
| `title`, `caption` | The SVG's title and description, for readers who cannot see the picture. Show the caption under the picture as well |
| `summary`, `source` | Optional takeaway in the header and source in the footer |
| `lang` | `en` or `ko`: the language of the words the script writes itself, such as the legend |
| `labels` | Your words for legend items, such as `{"link": "Search link"}` |
| `view` | `stack` for layers (the default when there are two or more), `flat` for one plane |
| `layers` | `[{"id": "L2", "label": "Layer 2"}, ...]`, from the top layer down |
| `nodes` | `[{"id": "E", "x": 10, "y": 25, "layer": "L2", "label": "E"}]`. `x` runs left to right and `y` back to front, both from 0 to 100. `layer` is the highest layer the node reaches; it is on every layer below as well. Without `layer` a node is on the lowest layer only |
| `links` | Links kept for search, by layer: `{"L0": [["E", "A"], ...]}` |
| `relations` | Links that carry meaning, by layer, with an optional label: `{"L0": [["A", "B", "contains"]]}` |
| `query` | The question as a point: `{"x": 86, "y": 72, "label": "Question"}` |
| `marks` | Short words beside a node, on its highest layer, such as `{"E": "Entry point"}` |
| `frames` | The steps, in order (below) |
| `size` | Optional sizes in px: `width`, `depth`, `focus_depth`, `context_depth`, `skew`, `gap` |

A frame holds:

| Field | What it holds |
| --- | --- |
| `title` | A short name for the step. Current and other step names wrap within their cards at their respective font sizes. |
| `note` | The step's reason, shown only while the step is current |
| `example`, `alternative` | Set `example: true` when the frame shows one of several viable ways. The generator adds `(예시)` or `(example)` to the frame title and puts the one-line `alternative` in its current step note. |
| `layer` | The layer the step happens on, drawn large |
| `current`, `candidates`, `visited`, `dropped`, `result` | Node states on that layer |
| `path` | Moves along links: `[["M", "J"], ["J", "N"]]` |
| `descend` | The node the walk goes down from, to the same node one layer below |
| `distances` | Nodes to draw a distance line to from the question |
| `list` | The list the algorithm keeps, nearest first. The current step card shows each node with its distance. |
| `marks` | Words beside nodes in this frame only |
| `greedy` | `true` when every move must get closer to the question |

### What it draws

| Item | Drawn as |
| --- | --- |
| Question | Star, in the same place on every layer |
| Node being checked (`current`) | Rounded square in the theme's highlight |
| Kept in the list (`candidates`) | Blue hexagon |
| Checked (`visited`) | Grey double ring |
| Dropped (제외) | Dotted circle with a cross |
| Result | Green diamond |
| Move (`path`) | Highlighted arrow along a link |
| Down one layer (`descend`) | Dashed highlighted arrow to the same node below |
| Link kept for search | Thin grey line |
| Relation | Purple line, with its label |
| Same node on another layer | Dotted grey line |
| Distance from the question | Dashed red line with the value |

The focused plane sits above the panel background. The surrounding planes are shallower and their marks are quieter. A layer name can wrap to four lines. Its column grows for long words and can reduce the layer name to 14 px at its maximum width. Point marks sit inside the plane, and annotations leave more than 4 px between the label and the plane border.

An annotation can sit within 12 px of its point or segment when that anchor is closer than any other point or the question. Displaced annotations use a thin gray leader with the same color as the label border. Stage context planes use a darker gray for contrast. The generator tries a straight route, a nearby label and a single right-angle bend before using leaders longer than 80 px. An elbow has runs of at least 8 px. Leaders avoid other points, labels and plane edges and favor fewer crossings. A leader meets the label edge more than 6 px from the corner. For nearly overlapping points a distance annotation can attach at the edge of the two markers. The structure view labels the repeated question once. The legend uses the full footer width above its final row, which can share space with the source.

### What it checks

| Code | Level | Finding |
| --- | --- | --- |
| F1 | error, warn | The spec cannot be read or has no nodes; unknown keys are ignored with a warning |
| F2 | error | A link, frame or mark names an unknown node or layer, or a frame measures distances with no question |
| F3 | error | A node or the question is outside 0 to 100 |
| F4 | error | A link or relation is on a layer that one of its nodes does not reach |
| F5 | error | A move follows no link on the frame's layer |
| F6 | error | A frame shows a node on a layer it does not reach, or marks nodes without naming a layer |
| F7 | error | In a greedy frame, a move does not get closer to the question |
| F8 | warn | Two nodes overlap on a layer |
| F9 | warn | A frame has no title |
| F10 | warn | More than about 20 nodes on a layer, or more than 8 frames |
| F11 | error | `descend` from the lowest layer, or to a node that is not on the layer below |
| F12 | warn | The list is not nearest first |
| F13 | warn | The example flag is a boolean, and a marked frame and its one-line alternative go together |
| F14 | warn | The figure increased an authored `size` value to make room for its points or labels. The warning gives each original and effective size. |

Each view has a fixed budget for annotation candidates, leader candidates, and geometry checks across layout retries. If placement exceeds it or a label has no clear position, the error identifies the field or distance node. Shorten nearby labels or increase `size.width` or the relevant plane depth. Check the algorithm and the source values against the input yourself.

## 4. Fit the target

- **Notion:** attach a PNG rendered at twice the size (scale 2), and keep the spec and the SVG next to the document in the repository or the project's files. Notion does not draw the SVG source.
- **GitHub and Markdown:** commit the SVG next to the document and show it as an image, with the caption as its alternative text.
- **A page you publish, such as an artifact:** put the SVG in the page.
- **Rendering a PNG:** open the SVG in a local browser and take a screenshot at twice the size. Embed Pretendard with `--font` when the figure must carry its font with it.

## 5. Check

1. Run the script with `--check`. Fix every error, and fix each warning or say why it stays.
2. Run `diagram-check.py --require-check` on the rendered SVG, then look at every frame at its intended size. The generator marks straight segments that encode plot coordinates with `data-diagram-geometry="true"`. The checker recognizes those segments as plotted geometry. Inspect their intersections, nearby labels and point marks in the PNG. Schematic connectors still follow the orthogonal route checks.
3. Compare each frame's states with the run of the algorithm.
4. Say what you looked at and what you did not.

## 6. Other concept figures

For a structure the script does not draw, such as an array, table rows with pointers or a tree of pages, follow the exception in [the drawing step](../SKILL.md#2-draw-by-the-grammar). First tell the user which layout the generator cannot draw and why the figure needs it. If drawing by hand, keep fixed positions, one example through the series, the board or stage palette, text of at least 11 px, a legend and a step card for a walk. Then render and inspect it as in section 5.
