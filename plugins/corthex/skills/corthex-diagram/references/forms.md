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
