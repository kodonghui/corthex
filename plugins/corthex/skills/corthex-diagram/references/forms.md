# Generator options

| Option | Use |
| --- | --- |
| `--theme board\|stage` | All three generators. Board is the default for documents and stage is for presentations. |
| `--font '<local.woff2>'` | Embed a local WOFF2 file. If `~/.corthex/fonts/PretendardVariable.woff2` exists, pass its resolved path. Otherwise the SVG uses the theme's font family list. |
| `--check` | Validate the JSON and layout without writing. |
| `--steps` | Context only, with `-o`. Write each numbered exchange and the recap. Use `--step N` to write just one frame. |
| `--pages` | WBS and project stages. Use `--theme stage --pages` for 1200 × 675 presentation slides. With `-o figure.svg`, write `figure-1.svg`, `figure-2.svg` and so on, including when the series fits in one page. Use with `--check` to measure the pages without writing. The page count sits on the title row in a board and on the badge row in a stage. |

WBS and project stages grow the header and footer as text wraps. The title uses up to two lines, the summary up to three, and the source up to two. A board moves its tag and badge below the title if they leave too little room. A presentation title can shrink to 28 px to fit its two lines. If a field still exceeds its available space, the error names it. The same rules apply to numbered pages and [concept figures](concept.md#3-the-script).

Typical English / Korean limits are about 110–140 / 75–95 title characters, 265–350 / 180–235 summary characters, and 250–270 / 165–180 source characters. The exact fit depends on the words, theme and canvas width.

| Generator | Form references |
| --- | --- |
| [form-figure.py](../scripts/form-figure.py) | [Cards and ports](cards.md), [schedules and planning tables](table.md), [sequence](sequence.md), [flow](flow.md), [trees](tree.md), [boards](board.md) |
| [concept-figure.py](../scripts/concept-figure.py) | [Concept figures](concept.md) |
| [stepped-figure.py](../scripts/stepped-figure.py) | [Stepped figures](stepped.md) |

## Connector legend

Use the optional top-level `legend` array in architecture, ERD, class, deployment, data flow, swimlane, flowchart, state, user flow, sequence, Gantt, and stage figures. Each entry has a distinct connector `kind` and a `label`.

```json
{
  "legend": [
    {"kind": "back", "label": "전표 다시 작성"},
    {"kind": "pass", "label": "다음 담당자에게 전달"}
  ]
}
```

The legend shows the supplied labels in array order for the kinds the figure draws. The remaining kinds keep their default labels and order. A supported kind with zero matching connectors is omitted. Use `key` for connectors drawn in the highlighted style, `failure` for failure links in user flows, and `key` for the stage order in project stages. In class figures use the relationship kinds `inherit`, `implement`, `contain`, or `depend`.

Swimlane, flowchart, state, user flow, sequence, Gantt, and stage figures wrap custom labels at spaces and continue onto additional legend rows as needed. Gantt's waiting hatch and plan outline keep their default labels after the connector entries.

## Form diagnostics

| Code | Level | What to check |
| --- | --- | --- |
| T1 | Error, or warning for unknown fields | Check required fields, types, and supported values. |
| T2 | Error | Give each item a unique ID and point references to existing IDs. |
| T3 | Error | Fit the form's layout and item limits. Split a dense figure into a series. |
| T4 | Error | Use at most three key marks. |
| T5 | Error | Fill both sides of a matrix row or mark the gap. |
| T6 | Error | State when evidence is assumed or comes from documentation. |
| T7 | Error | Remove private-looking addresses, paths, or tokens. The diagnostic gives the field and rule. |
| T8 | Error | Shorten text that exceeds the available width. |
| T9 | Error | Text extends outside the canvas. |
| T10 | Error | Two text boxes overlap. |
| T11 | Error in the SVG checker (R3) | A connector crosses text. |
| T12 | Warning | Give a verification date for a state figure such as a stack or a matrix. |
| T13 | Error | A connector cannot be routed with enough room. Adjust the layout or split the figure. |
| T14 | Warning | Use a boolean example flag and provide its one-line alternative. |
| T15 | Warning | Use `--pages` if task or stage names in a single stage-theme figure would be under 18 px on a 1920 × 1080 slide. |
