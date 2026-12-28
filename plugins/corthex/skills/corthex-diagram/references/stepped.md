# Stepped figures

## 1. When a stepped figure fits

Use a stepped figure when a system grows or when explaining how one request crosses parts of a system: setup, a problem, a solution and its consequences. Keep each box in one position as it appears, changes or disappears. For an algorithm walking over points, use [concept.md](concept.md); for a flow that the reader can understand from one picture, use [grammar.md](grammar.md). For a single map of a system context, route, stack or matrix, use [forms.md](forms.md).

### Presentation default: focus one existing arrow

When narration explains an existing system or flow, do not introduce boxes one at a time or re-layout the graph. Start from one full fixed SVG with horizontal/vertical connectors only. All boxes, arrows, labels and role chips are present in the same places at every beat.

- Each narration beat has exactly one dark, single-headed arrow (4.5–5 px at a 1600 px canvas), its short centered label above the line, and the two participants it touches. Emphasize their cards and any one relevant internal step; the other tracks are quiet gray (about 2 px) with readable muted text. Keep role badges legible. Use stroke weight and role words as well as colour.
- For a two-way exchange, focus each of the parallel arrows separately. Use the narration order, not the row order; never create a curved transition or move any node or label.
- The last beat is the complete map: all actors, capabilities, arrows and labels dark/readable, with a short content summary if it helps the story. No operation instructions or production notes on the picture.
- For the context form this is built in: check [context-umbrella.json](../assets/context-umbrella.json), then `form-figure.py --steps -o '<out.svg>' -- '<spec.json>'`. Each numbered SVG is a narration beat and the last one is the complete map. Use the normal fixed SVG from that same spec for a static view.
- For another fixed diagram, generate the base SVG with the matching script in [the drawing step](../SKILL.md#2-draw-by-the-grammar). Use its geometry for the focus states, with separate groups for each arrow and label pair and each card. If the generator cannot produce the required focus frames, follow the drawing step's exception before handwriting or editing SVG. Render every state as a still. If using HTML for presenter-controlled reveals, keep that geometry and change only emphasis. The slide/deck and motion rules are in `corthex-uxui`.

The remaining sections describe **structural changes** (a box or connection genuinely appears, changes or is removed), not the default focus sequence for a presentation.

## 2. How to split steps

One step changes one thing and says why. Introduce zero or one new box by default, never more than three without a reason. Show the problem before the solution; finish with a recap that connects the choices to the original question. Use at most twelve steps; split a longer series into two.

Set `example: true` and a short `alternative` on a step or node that shows one of several viable ways. The generator adds `(예시)` or `(example)` to its visible title or label and writes the alternative in the step column whenever the example is shown.

This is guidance, not a universal learning threshold. The segmenting effect (A Meta-analysis of the Segmenting Effect), signalling (To See or not to See), and spatial contiguity (Spatial Contiguity and Spatial Split-Attention Effects in Multimedia Learning Environments) motivate short steps, explicit changes and the nearby step column. Animation alone is not a guarantee of learning.

## 3. What stays and what changes

Keep positions and box sizes fixed throughout; blank space is intentional. A box that has not appeared is not drawn. A removed box appears as an outline with a minus mark for one step only, at its original position. A plus marks an added box, a tilde a changed box. The first step establishes the baseline, without plus marks. Name the changes in the step column too, including added or removed links.

Give boxes on one row the same `y` coordinate. A clear track can align nearby horizontal ports. Adding or removing a box can change the route, while each card keeps its reserved position and size.

The kind supplies a default icon and badge tone. Give each actor and action a named role sticker. Read and write use the active theme's line colours. A move into a store writes, a move out reads, and a pass touches no store. A flow uses one line kind for all its moves, so split it where the kind changes. Inactive structural lines stay quiet. Active moves have numbered labels, source ports and arrows that end at the receiving card. Routes use horizontal and vertical segments with rounded right-angle turns. Keep crossings and overlaps clear. Status pills and borders distinguish added, changed, removed and stopped parts.

## 4. The step column

Use a short title, one or two sentences of reason and a list of changes. Choose one step kind from `setup`, `problem`, `solution`, `technique`, `tradeoff`, `insight` and `recap`. The current card expands for the reason and the change list. Past and future cards share one title size and use two lines when needed. Moves are numbered across all flows in a step in reading order. The legend stays the same throughout the series and lists the kinds, line styles and marks used in it.

## 5. Numbers

A metric chip keeps its size and place, even when the value changes. State the source of each number in the caption: a run of a script, the source document, or an invented value for explanation. The script does not calculate those values.

## 6. The script

Python 3.8 or later, standard library only. It reads one JSON spec and writes only the requested SVG path, or the numbered paths derived from it. It sends nothing. `--check` is read-only; warnings are advisory, errors prevent drawing. Exit codes: 0 no errors, 1 lint errors (including invalid coordinate values), 2 unreadable JSON or wrong field structure, bad output options or write failure. If a series write fails, discard the incomplete series; the message says how many outputs were written.

Before writing, the SVG generators reject symbolic links and reparse points in the output path, including directory components and derived numbered names. Use a verified, non-linked output directory; do not blindly follow an unexpected link. They write each SVG to an exclusive temporary sibling, then replace its destination without opening that destination for writing, and remove the temporary file. A series can still be incomplete on a write error.

Resolve the script in the skill, not the working folder. Use absolute paths and prefer an argument array with each path passed separately, without shell interpolation. In a POSIX shell or PowerShell, single-quote every path and encode an embedded single quote as `'\''` (in PowerShell as `''`); if unsure of the encoding, do not run the command. Put options before `--`, which ends option parsing for the spec path. This applies to the script, spec and output paths alike.

```text
python3 '<absolute skill directory>/scripts/stepped-figure.py' --check -- '<spec.json>'
python3 '<absolute skill directory>/scripts/stepped-figure.py' -o '<out.svg>' -- '<spec.json>'
python3 '<absolute skill directory>/scripts/stepped-figure.py' --step 3 -o '<out.svg>' -- '<spec.json>'
python3 '<absolute skill directory>/scripts/stepped-figure.py' --sheet 1,3,5 --cols 2 -o '<out.svg>' -- '<spec.json>'
python3 '<absolute skill directory>/scripts/stepped-figure.py' --theme stage --font '<local.woff2>' --step 3 -o '<out.svg>' -- '<spec.json>'
```

With no step or sheet selector, `-o figure.svg` writes `figure-1.svg`, `figure-2.svg`, and so on. `--sheet all` (or just `--sheet` before the `--` separator) combines every step. Select one-based step numbers; `--cols` sets the number of sheet columns, default 1. Neither this script nor its lint fetches anything. Keep [assets/request-path.json](../assets/request-path.json) as a worked example.

Use `--theme board` (the default) for the light workboard or `--theme stage` for a navy presentation. Both themes retain the same input fields. The sheet uses the chosen theme and shares one title across its tiles. Pass `--font` with a local WOFF2 to embed it in the SVG, for example `~/.corthex/fonts/PretendardVariable.woff2` if available. Otherwise the SVG uses the Pretendard font stack.

### Spec

**Minimal JSON**

```json
{
  "lang": "ko",
  "title": "서버 추가 (예시)",
  "summary": "두 번째 단계에서 서버 추가",
  "caption": "클라이언트만 있는 구조에 서버가 추가됩니다.",
  "nodes": [
    {
      "id": "client",
      "label": "클라이언트",
      "kind": "term",
      "x": 22,
      "y": 45,
      "actor_role": "system"
    },
    {
      "id": "server",
      "label": "서버",
      "kind": "proc",
      "x": 73,
      "y": 45,
      "actor_role": "system"
    }
  ],
  "steps": [
    {"title": "클라이언트", "kind": "setup", "note": "클라이언트가 요청을 보냅니다.", "show": ["client"]},
    {
      "title": "서버 추가",
      "kind": "recap",
      "note": "서버가 요청을 받습니다.",
      "add": ["server"],
      "changes": ["+ 서버"]
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `title`, `caption` | Title and description, also in SVG metadata. Put the caption beside the figure. |
| `summary`, `source`, `icon` | Optional one-line takeaway with no closing period, footer source and title icon. The title uses the shapes icon by default. |
| `lang`, `labels` | `en` or `ko`; optional overrides of words in the legend and step column |
| `size` | `stage_width`, `stage_height`, `column_width` in pixels. The scene can use spare width inside its existing panel if its connectors need more space. |
| `nodes` | Objects with unique `id`, `label`, optional actual name `sub`, `kind` (`term`, `doc`, `store`, `proc`, `decide`, `llm`), `x` and `y` in 0–100. Left to right, top to bottom. Set `actor_role` (`person`, `ai`, `automatic`, `system`) for each actor and action. Data nodes and older specs may omit it. |
| Node `icon`, `tone` | Optional overrides. `icon` uses a symbol from the [icon catalog](../scripts/figurekit/icons.py). Without it, the actor role supplies a user, bot, gear or server icon. A node without a role uses its kind's icon. `tone` accepts `green`, `pink`, `orange`, `blue`, `violet` or `gray` and defaults by node kind. |
| Node `detail` | Optional one-line description of what the node does. The node's state pills occupy this place during a state change. |
| Node `values`, `chips` | Optional card blocks. `values` lists objects with `label` and `value` strings. `chips` lists objects with a `label` and optional `tone` (`off`, `ok`, `warn`, `bad`, `info`, `file`, `key`, `person`, `ai` or `auto`). |
| `links` | Objects with unique `id`, `from`, `to`, optional `label`, `dash` boolean, and `steps` inclusive range [first,last] of visibility. Structural links are undirected; flows supply the direction. |
| `zones` | Optional objects with `label`, `nodes` list, optional `steps` inclusive range. Dotted rectangles around a group. |
| `metrics` | Optional ordered objects with unique `id` and `label`. |
| `steps` | Ordered step objects, below. |

| Step field | Meaning |
| --- | --- |
| `title`, `kind`, `note` | Short noun heading, step kind and reason |
| `show`, `add`, `remove` | `show` replaces the previous visible set; otherwise add/remove from the preceding step. Do not combine show with add/remove. |
| `flows` | Objects with `via` list of at least two connected node ids, optional `line` (pass by default, write, read), `label` for first move, `labels` per move. A nonempty first entry in `labels` overrides `label` with a warning. |
| `accent`, `key`, `down`, `dim`, `changed` | Lists of visible node IDs. `accent` selects highlighted borders for up to one third of the visible cards. `key` is the older spelling. `down`, `dim` and `changed` describe the card state. |
| `tags` | Map from visible node id to a short tag below the box |
| `metrics` | Map from metric id to displayed value; earlier values persist until replaced |
| `changes` | List of strings starting with `+ `, `~ ` or `- `; match additions and removals of boxes and links, and explain other changes |

### What it draws

| Part | Appearance |
| --- | --- |
| Nodes | Top-aligned cards with icon, name, actual name and a role badge beside the name. Roles and content chips shared by every card appear once above the panel. The tallest content over the series sets each card's height. |
| Connections | Straight paths between facing ports, including inactive connections, get room before bent paths. Same-row neighbors use a common height. When a label does not fit on the line between two close cards, it sits above a horizontal line or to the right of a vertical one, outside the gap when the gap is too small. Such a label can be closer to those cards than 16 px. Vertical labels sit 16 px beside their line. Labels stay clear of cards by at least 16 px and parallel runs stay clear by at least 24 px. Text already shown on an endpoint remains there. |
| Marks | Named pills for added (+), removed (−), changed (~) and stopped (×) states. Removed cards have dashed outlines. Cards listed in `dim` use a quiet fill and the Not used (미사용) label. Added cards use New (추가). Accent cards have highlighted borders. |
| Zones | Dotted group boundary with label, enclosing only members drawn in this step and their tags |
| Metrics | Value chips above the stage, reserved widths throughout |
| Column | A card for each step. The current card shows the kind, reason and list of changes. |
| Legend | Same used items along the series, below the stage |

### What it checks

| Rule | Level | Check |
| --- | --- | --- |
| S1 | error / warn | Readability and expected shape; unknown fields are warnings and ignored |
| S2 | error | Existing references, unique ids, known node and flow line kinds, valid icon and tone names, valid visibility ranges |
| S3 | error | Node coordinates within 0–100 |
| S4 | warn | Overlapping boxes or boxes outside the stage |
| S5 | error | A flow only follows an existing visible connection between visible nodes; active moves touching stores use read or write in the correct direction |
| S6 | error | Marks or tags only on visible nodes |
| S7 | warn | A reason is present and at most 220 characters |
| S8 | warn | At most three never-before-shown nodes added in a step after the first |
| S9 | warn | A short title is present and contains no manual line breaks |
| S10 | error / warn | Change prefix syntax; additions and removals of nodes or links agree with the plus/minus list after the first step |
| S11 | warn | Between two and twelve steps |
| S12 | warn | First step shows at most five nodes; last step is a recap |
| S13 | warn | At most twelve visible boxes |
| S14 | warn | Known step kind |
| S15 | error | Add only absent nodes, remove only present nodes; no conflicting visibility operations |
| S16 | error | Only declared metrics |
| S17 | error / warn | Every step must fit the canvas and admit a clear route with at least 20 px between turns. A routing error names the frame, link, and cards. It points to the link label and stage dimensions. If a card extends below an explicit `size.stage_height`, increase that value. Warnings cover label clearance, overlapping pills or tags, group fit, and metrics or legend outside the stage. |
| S18 | warn | A step should not repeat the same picture |
| S19 | warn | Each declared node appears at least once |
| S20 | warn | The example flag is a boolean, and a marked step or node and its one-line alternative go together |

The lint cannot judge truth, teaching order, wording, or whether every label avoids every line in a particular renderer. The size/teaching limits are advisory; fix geometry findings before publishing, then check the actual SVG and PNG. Compare the description with the source.

## 7. Fit the target

For Notion, render a sheet PNG at scale 2. For GitHub, use the individual SVG frames. Keep the spec beside the document. Interactive HTML is deferred; the current script produces only static SVG.

## 8. Check before showing

Run the spec lint and resolve its findings. Run `diagram-check.py --require-check` on each rendered SVG and inspect each PNG, including the sheet. Check rounded right angles, clear tracks, readable role stickers, fixed card positions and visible changes. On the board, labels sit above their own horizontal run. On stage, an opaque pill sits on its line with room on either side. For focus frames verify one emphasized directed exchange at a time and the complete final map. Compare metric values with their source.
