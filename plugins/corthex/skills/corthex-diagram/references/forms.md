# Generator options

| Option | Use |
| --- | --- |
| `--theme board\|stage` | All three generators. Board is the default for documents and stage is for presentations. |
| `--font '<local.woff2>'` | Embed a local WOFF2 file. If `~/.corthex/fonts/PretendardVariable.woff2` exists, pass its resolved path. Otherwise the SVG uses the theme's font family list. |
| `--check` | Validate the JSON and layout without writing. |
| `--steps` | Context only, with `-o`. Write each numbered exchange and the recap. Use `--step N` to write just one frame. |

| Generator | Form references |
| --- | --- |
| [form-figure.py](../scripts/form-figure.py) | [Cards and ports](cards.md), [schedules and planning tables](table.md), [sequence](sequence.md), [flow](flow.md), [trees](tree.md), [boards](board.md) |
| [concept-figure.py](../scripts/concept-figure.py) | [Concept figures](concept.md) |
| [stepped-figure.py](../scripts/stepped-figure.py) | [Stepped figures](stepped.md) |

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
