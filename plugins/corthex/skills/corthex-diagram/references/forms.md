# Form figures

## 1. What a form is

A form borrows the arrangement of a familiar object. Position carries meaning: a stop on a route, a band in a stack, a row in a matrix. Pick one form for one question. For a series about a single system, keep the same names throughout.

## 2. Rules for context, route, layers and matrix

- Give each node two lines: its action or name in the reader's language above, and its actual file, command or component name in smaller monospace below. For context actors, the second line gives the actor's responsibility, not a technical identifier.
- Number links crossing layers; put the explanation in a list below the drawing, not a sentence across a line.
- The legend is below all the boundary boxes and names only the shapes, marks and lines used. The legend and source end 24 logical pixels above the bottom edge of the backdrop in both themes.
- Derive counts from the spec, not from a label typed into the picture. Mark made-up examples in the caption.
- At most three nodes are marked `key` in a figure. Keep an unknown part visible as a dotted `gap` box, labelled with the reason.
- An outside service keeps its kind and has a dashed boundary labelled "Outside" (Korean "외부"). Specs can still use the earlier Korean label "바깥". A dotted gap marks missing evidence.
- A node or link verified by a document rather than a command says "from a document" ("문서 기준"); an assumption says "assumed" ("추정"). Both get a gap mark. On a line, an unverified solid link is dotted and an unverified dashed link uses a dash-dot pattern; the legend names each combination actually used.
- For the original three document forms use type sizes 20, 14, 12 and 11 px. For the 1600×900 context form, labels are 19–34 px with a 40 px title and 17 px role stickers. Keep the grammar's palettes; no logos or icons. Put the named role sticker on each actor and action step.
- Every connector uses horizontal/vertical segments with square corners. Reroute or split if it crosses another connector, box or text; no background strokes or bridge gaps that hide a crossing.
- Set `example: true` and a one-line `alternative` on a context system, capability, actor or exchange, a route station, a layer node, or a matrix item when it shows one of several viable ways. The generator marks its label with `(예시)` or `(example)` and shows the alternative below the drawing. A context figure supports up to three example notes.

## 3. The original forms

| Form | Question | What position means | Budget per picture | Leave out |
| --- | --- | --- | --- | --- |
| System context (`context`) | Who sends what into one system, and who gets what from it? | One system in the center, senders to the left and receivers to the right, aligned by row. Every exchange is a straight horizontal single-headed arrow. Two-way exchanges have two parallel arrows. | 3 actors per side, up to 4 optional system capabilities and 11 directed exchanges | Call order, protocols and internal component dependencies |
| Route map (`route`) | Where does one request go, in what order, and where does it branch? | Left to right is order. The main route is horizontal; branches turn down and up at right angles, fallback paths are dashed. A station where three or more line segments meet is larger. | 12 main stations, 3 branch or fallback routes of at most 5 intermediate stations each | Time, distance and the inside of a step |
| Layer stack (`layers`) | What runs on what, and what crosses a boundary? | Top to bottom is the stack. Left to right inside a band has no meaning. Each crossing has a number and a note below. | 5 layers, 5 nodes per layer, 7 numbered links | Order within a layer |
| Write-read matrix (`matrix`) | Who writes each file and who reads it? | Each row is a file or store; writers on the left, readers on the right. Optional bars above count the rows in each group. | 12 rows, 3 names per writer or reader cell | Order and call relationships |

A route has numbered stations and two labels per station; only a station is a junction. A stack names both the layer and its actual environment. A matrix must show both sides of every row: if the writer or reader is unknown, put a gap there. Only in a matrix may write and read lines connect to document boxes as well as stores. A layer-band boundary crossing is meaningful, but no lines cross each other or the band name. If a routing arrangement cannot avoid intersections, change node order or split it.

When a budget is exceeded, do not shrink the text or drop facts to fit. Draw an overview, then a separate branch or layer in the series. These initial budgets leave some room beyond the diagrams that prompted the change; revisit them after real use.

## 4. System context form

Use the form for one system boundary, inspired by a C4 system context diagram's scope and actors. It is not a claim to strict C4 notation.

1. Name the system and put one central box around it. Its boundary is the endpoint of all external arrows. For a strict context diagram, leave its interior empty apart from name, role and purpose; for a presentation it may show up to four capability bars with role stickers, not component-to-component connections.
2. Senders go left (inputs); receivers go right (outputs). Align the card centers on the same row grid. A two-way actor appears once on the side of its primary exchange and gets two distinct, parallel horizontal arrows; the upper arrow is the primary exchange and the lower is the return. Do not duplicate a card to make the arrows easier to lay out.
3. Every card has a name, a short responsibility and a role badge. Give each arrow one short label, such as "대여 신청" or "반납 기록". The board centers the label above the connector. The stage places it on the connector. Keep neighboring arrows and their labels clear of each other. Use a dashed arrow for a documented asynchronous exchange and show that dash pattern in the legend.
4. Use `scripts/form-figure.py` with `form: context` and keep its JSON. The row and port layout is fixed for the complete map and every narration frame. A focus frame emphasizes its arrow, actor and any named capability. The final frame shows the complete map. See [stepped.md](stepped.md).

| Field | Meaning |
| --- | --- |
| `title`, `caption` | Visible heading and accessible description |
| `lang` | `en` (default) or `ko`, for built-in role labels and column headings |
| `summary` | Optional short content sentence under the complete map; not an instruction for operating the slide |
| `system` | `label`, optional `sub` (purpose) and `icon`; optional `steps` with `id`, `label`, `role`, and optional `sub` and `icon`. The central actor gets the System chip. |
| `actors` | Each `id`, `label`, `sub` (responsibility), `role` (`person`, `ai`, `automatic`, `system`), `side` (`in` / `out`), `row` (1–3). A side/row slot is unique. Optional `icon`, `outside` and evidence fields. The header places the outside badge beside the role. |
| `flows` | Ordered `id`, `actor` (actor ID), `direction` (`in` means actor→system, `out` means system→actor), `label`; optional `async` (boolean), `step` (capability ID), `note` (one short content sentence for its narration frame), and evidence fields. At most one flow per actor/direction; the primary direction must match the actor side. |

[context-umbrella.json](../assets/context-umbrella.json) is a worked umbrella-rental example. Use the same rows, card sizes, arrow endpoints and labels throughout; never re-run automatic layout between slides.

## 5. The other form specs

Keep the JSON beside the figure. The script computes the placement; no hand-entered coordinates. Use hyphens rather than dots in IDs. All text fields are single lines; split a long explanation into a caption or a separate figure. Give each node a unique ID.

| Common field | Meaning |
| --- | --- |
| `form` | `route`, `layers`, `matrix` or `context` (above) |
| `title`, `caption` | Title and one-sentence caption; also the SVG title and description |
| `asof` | Date of verification (YYYY-MM-DD); required for a picture of current state |
| `public_names` | Optional list of exact public product names that look like hosts; review this list in the diff. It does not permit other secret-like values. |
| Node: `id`, `label`, `sub`, `kind` | Unique ID, reader-facing name, actual name, and one of the seven kinds of the grammar |
| Node: `key`, `gap`, `outside` | Optional booleans; mark a key step, missing evidence or an outside service |
| Node: `actor_role` | Role sticker (`person`, `ai`, `automatic`, `system`) on every actor or action step; optional when the node is data or old specs are read. Fill this in from the source before publishing. `lang: ko` uses Korean role words. |
| Node or link: `verified` | `command` (default), `document` or `assumed`; the last two require the matching words in the label and a gap mark (drawn automatically) |

| Form | Additional fields |
| --- | --- |
| `route` | `stations` (nodes), `lines` with `id`, `kind` (exactly one `main`, other lines `branch` or `fallback`), and `stations` in traversal order (at least two on the main route). For a branch or fallback, `from` and `to` are distinct main stations, left to right; list only the intermediate stations in `stations`. Each station belongs to one list. Optional line `label`, `verified`, `gap`; the main route's label sits on the segment leaving its first branch junction, or its first segment when there is no branch. The shared endpoints and lines establish the order; station numbers identify stops, not distance. |
| `layers` | `layers` with `id`, `label`, `sub` in top-to-bottom order; `nodes` with the common fields plus `layer`, `role` (one line), optional `chips` (short strings); `links` with `from`, `to`, `kind` (`main`, `aux`, `write`, `read`), optional `gate` (short label), `label`, `verified`; each crossing requires a unique positive integer `n` and a `note`, only crossings may have these. |
| `matrix` | `groups` with `title` and `rows`; each row has `writers`, `item` (node, kind `doc` or `store`), and `readers`. Each known writer or reader is `{ "label": "...", "actor_role": "automatic" }` (use its actual role); an unknown one is `{ "label": "...", "gap": true }`. Older name strings are still read; add the role before publishing. Optional `counts`: entries `{ "label": group title, "n": row count }`; the script checks the count against the group and draws it from the rows. |

Examples from one invented search pipeline:
[route-request.json](../assets/route-request.json), [layers-runtime.json](../assets/layers-runtime.json), [matrix-files.json](../assets/matrix-files.json).

Resolve the script in the skill, not the working folder. Use absolute paths and prefer an argument array with each path passed separately, without shell interpolation. In a POSIX shell or PowerShell, single-quote every path and encode an embedded single quote as `'\''` (in PowerShell as `''`); if unsure of the encoding, do not run the command. Put options before `--`, which ends option parsing for the spec path. This applies to the script, spec and output paths alike.

`python3 '<absolute skill directory>/scripts/form-figure.py' --check -- '<spec.json>'`

`python3 '<absolute skill directory>/scripts/form-figure.py' -o '<out.svg>' -- '<spec.json>'`

For a context spec, `--steps -o '<out.svg>'` writes one numbered SVG per directed exchange plus the complete recap; `--step N -o '<out.svg>'` writes just that 1-based frame. With neither flag it writes the complete map.

Before writing, the SVG generators reject symbolic links and reparse points in the output path, including directory components and derived numbered names. Use a verified, non-linked output directory; do not blindly follow an unexpected link. They write each SVG to an exclusive temporary sibling, then replace its destination without opening that destination for writing, and remove the temporary file. A series can still be incomplete on a write error.

## 6. Checks

The script needs Python 3.8 or later, uses only the standard library, sends nothing and writes only the requested SVG. The check is read-only. Exit codes: 0 without errors (warnings may remain), 1 errors, 2 unreadable spec or output failure. Fix errors and account for warnings before drawing.

| Rule | Level | What it checks |
| --- | --- | --- |
| T1 | error (unknown fields: warn) | Spec shape, required fields, valid kinds and values; layer links touching a store must use read or write, in the correct direction |
| T2 | error | References to stations, nodes and layers, and unique IDs |
| T3 | error | The budget for the form; split a large picture into a series |
| T4 | error | No more than three key marks |
| T5 | error | Neither side of a matrix row is empty; show a gap instead |
| T6 | error | A document-based or assumed node or link says so in its label |
| T7 | error | IP, URL, email, home path, long token or hostname shapes in strings; only locations and rule names are reported, never the matched value |
| T8 | error | Text exceeds its available width, or a line label covers a node box |
| T9 | error | Text leaves the figure |
| T10 | error | Two text boxes overlap |
| T11 | error | A link segment crosses a text box |
| T12 | warn | A state figure (a stack or matrix) has no verification date |
| T13 | error | Diagonal, crossing or overlapping connector segments, or a link through an unrelated box; use separated routing or split |
| T14 | warn | The example flag is a boolean, and a marked item and its one-line alternative go together |

The width checks estimate glyph widths, with 5% tolerance, not a particular installed font. The host check looks for a small list of top-level domains so ordinary file names such as settings.json are not mistaken for hosts; this is not a complete secret scanner. A long identifier can resemble a token, and a qualified code name made of hexadecimal letters can resemble an IPv6 address. Do not exempt token-like or address-like values; display an unambiguous shorter name and keep the full name in the source beside the diagram. Review the actual contents, including any public names, before sharing. Lint cannot establish the truth, whether the form answers the question, whether the right detail was left out, or how an unfamiliar font renders.

## 7. Before drawing, after drawing

Before drawing, state the form, what it will include and what it will leave out in one line. After drawing, ask whether one node can go, two can become one, a line can go, or a label can go without losing the answer. Would the arrangement still tell the story without the words?

Run `diagram-check.py --require-check` on each actual SVG with connectors. Render it as a PNG and check its horizontal and vertical routes, clear labels, readable role stickers and marks, correct group labels, and unclipped contents. For a context series, confirm the fixed row positions, exactly one active arrow per focus frame and all arrows in the recap. Report the rendered checks.

Not yet included: wiring diagram, floor plan, before-and-after transition, decision ledger, reachability matrix, diagnostic matrix, verification scoreboard, process chart, genealogy, timetable, tournament bracket, floor directory and seating plan. Add a form when a real diagram needs it.

## ERD

[NEXUS comment and drawing tables](../assets/erd-nexus.json) show how a comment connects to a commit. Use `form: erd` with a single-line `title`, `summary` and accessible `caption`. Optional fields are `tag`, `badge`, `icon`, `source`, `lang`, `asof` and `public_names`.

| Field | Meaning |
| --- | --- |
| `tables` | Each card has a unique `id`, reader-facing `label`, actual table name `sub`, zero-based `col` and `row`, and `columns`. Optional `span` holds the number of columns and rows occupied, for example `[2, 1]`. Use up to 15 tables. |
| Card details | Optional icon and tone identify the card type. Use `key: true` for an independent highlight, `role` for a named actor, `gap` for missing evidence and `outside` for an external table. |
| `columns` | Each row has a unique `id` within the table and either a `type` string or `values` pills with `label` and optional `tone`. Optional `keys` lists `PK` and/or `FK`, and `key: true` highlights this row. |
| `links` | Each relation has a unique `id`, `from`, `to` and `kind`. Use `table.column` to connect to a row or `table` to place a port on an available side. The default cardinality is `["N", "1"]` in source-to-target order. Override it with `cardinality` or add a short `label`. Use up to 20 links. |
| Link style and legend | `pass` and `block` distinguish the example's cascade and restrict relationships. The other line kinds are `read`, `write`, `back` and `grade`. Set `path: "key"` on the links in one connected highlight. Its cards count as one highlight toward the limit of three. Provide optional `legend` entries with `kind` and `label` to name and order the styles used. |

Use `--theme board` for a document and `--theme stage` for a presentation. Board is the default. When `~/.corthex/fonts/PretendardVariable.woff2` exists, give its absolute path with `--font`. A font file is embedded only when passed explicitly. The current context, route, layers and matrix renderers use their original typography and layout.

The renderer measures text with Pretendard widths and 8% fallback space, picks the smallest canvas that fits the content, and routes each link through clear horizontal and vertical tracks. Adjust `col` or `row`, or split the figure, when the router names a relationship that cannot fit. Read [the render checks](targets.md#check-the-render-not-just-the-config) for rounded turns and stage labels.
