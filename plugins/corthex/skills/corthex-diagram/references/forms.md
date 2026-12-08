# Form figures

## 1. What a form is

A form borrows the arrangement of a familiar object. Position carries meaning: a stop on a route, a band in a stack, a row in a matrix. Pick one form for one question. For a series about a single system, keep the same names throughout.

## 2. Rules every form keeps

- Give each node two lines: its action or name in the reader's language above, and its actual file, command or component name in smaller monospace below.
- Number links crossing layers; put the explanation in a list below the drawing, not a sentence across a line.
- The legend is below all the boundary boxes and names only the shapes, marks and lines used.
- Derive counts from the spec, not from a label typed into the picture. Mark made-up examples in the caption.
- At most three nodes are marked `key` in a figure. Keep an unknown part visible as a dotted `gap` box, labelled with the reason.
- An outside service keeps its kind and has a dashed boundary with the explicit word "outside" (Korean "바깥"). A dotted gap is about evidence, not location.
- A node or link verified by a document rather than a command says "from a document" ("문서 기준"); an assumption says "assumed" ("추정"). Both get a gap mark. On a line, an unverified solid link is dotted and an unverified dashed link uses a dash-dot pattern; the legend names each combination actually used.
- Use only the four type sizes 20, 14, 12 and 11 px. Keep the colours of [grammar.md](grammar.md), section 6; no logos or icons.

## 3. The forms

| Form | Question | What position means | Budget per picture | Leave out |
| --- | --- | --- | --- | --- |
| Route map (`route`) | Where does one request go, in what order, and where does it branch? | Left to right is order. The main route is horizontal; branches turn down at 45 degrees, fallback paths are dashed. A station where three or more line segments meet is larger. | 12 main stations, 3 branch or fallback routes of at most 5 intermediate stations each | Time, distance and the inside of a step |
| Layer stack (`layers`) | What runs on what, and what crosses a boundary? | Top to bottom is the stack. Left to right inside a band has no meaning. Each crossing has a number and a note below. | 5 layers, 5 nodes per layer, 7 numbered links | Order within a layer |
| Write-read matrix (`matrix`) | Who writes each file and who reads it? | Each row is a file or store; writers on the left, readers on the right. Optional bars above count the rows in each group. | 12 rows, 3 names per writer or reader cell | Order and call relationships |

A route has numbered stations and two labels per station; only a station is a junction. A stack names both the layer and its actual environment. A matrix must show both sides of every row: if the writer or reader is unknown, put a gap there. Only in a matrix may write and read lines connect to document boxes as well as stores. In each form, a break in one track at a crossing means the links do not join there; the legend shows that mark when it occurs.

When a budget is exceeded, do not shrink the text or drop facts to fit. Draw an overview, then a separate branch or layer in the series. These initial budgets leave some room beyond the diagrams that prompted the change; revisit them after real use.

## 4. The spec

Keep the JSON beside the figure. The script computes the placement; no hand-entered coordinates. Use hyphens rather than dots in IDs. All text fields are single lines; split a long explanation into a caption or a separate figure. Give each node a unique ID.

| Common field | Meaning |
| --- | --- |
| `form` | `route`, `layers` or `matrix` |
| `title`, `caption` | Title and one-sentence caption; also the SVG title and description |
| `asof` | Date of verification (YYYY-MM-DD); required for a picture of current state |
| `public_names` | Optional list of exact public product names that look like hosts; review this list in the diff. It does not permit other secret-like values. |
| Node: `id`, `label`, `sub`, `kind` | Unique ID, reader-facing name, actual name, and one of the seven kinds of the grammar |
| Node: `key`, `gap`, `outside` | Optional booleans; mark a key step, missing evidence or an outside service |
| Node or link: `verified` | `command` (default), `document` or `assumed`; the last two require the matching words in the label and a gap mark (drawn automatically) |

| Form | Additional fields |
| --- | --- |
| `route` | `stations` (nodes), `lines` with `id`, `kind` (exactly one `main`, other lines `branch` or `fallback`), and `stations` in traversal order (at least two on the main route). For a branch or fallback, `from` and `to` are distinct main stations, left to right; list only the intermediate stations in `stations`. Each station belongs to one list. Optional line `label`, `verified`, `gap`; the main route's label sits on the segment leaving its first branch junction, or its first segment when there is no branch. The shared endpoints and lines establish the order; station numbers identify stops, not distance. |
| `layers` | `layers` with `id`, `label`, `sub` in top-to-bottom order; `nodes` with the common fields plus `layer`, `role` (one line), optional `chips` (short strings); `links` with `from`, `to`, `kind` (`main`, `aux`, `write`, `read`), optional `gate` (short label), `label`, `verified`; each crossing requires a unique positive integer `n` and a `note`, only crossings may have these. |
| `matrix` | `groups` with `title` and `rows`; each row has `writers`, `item` (node, kind `doc` or `store`), and `readers`. Each writer or reader is a name string or `{ "label": "...", "gap": true }`. Optional `counts`: entries `{ "label": group title, "n": row count }`; the script checks the count against the group and draws it from the rows. |

Examples from one invented search pipeline (using the names in the grammar's worked example):
[route-request.json](../assets/route-request.json), [layers-runtime.json](../assets/layers-runtime.json), [matrix-files.json](../assets/matrix-files.json).

Resolve the script in the skill, not the working folder. Use absolute paths and prefer an argument array with each path passed separately, without shell interpolation. In a POSIX shell or PowerShell, single-quote every path and encode an embedded single quote as `'\''` (in PowerShell as `''`); if unsure of the encoding, do not run the command. Put options before `--`, which ends option parsing for the spec path. This applies to the script, spec and output paths alike.

`python3 '<absolute skill directory>/scripts/form-figure.py' --check -- '<spec.json>'`

`python3 '<absolute skill directory>/scripts/form-figure.py' -o '<out.svg>' -- '<spec.json>'`

Before writing, the SVG generators reject symbolic links and reparse points in the output path, including directory components and derived numbered names. Use a verified, non-linked output directory; do not blindly follow an unexpected link. They write each SVG to an exclusive temporary sibling, then replace its destination without opening that destination for writing, and remove the temporary file. A series can still be incomplete on a write error.

## 5. Checks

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

The width checks estimate glyph widths, with 5% tolerance, not a particular installed font. The host check looks for a small list of top-level domains so ordinary file names such as settings.json are not mistaken for hosts; this is not a complete secret scanner. A long identifier can resemble a token, and a qualified code name made of hexadecimal letters can resemble an IPv6 address. Do not exempt token-like or address-like values; display an unambiguous shorter name and keep the full name in the source beside the diagram. Review the actual contents, including any public names, before sharing. Lint cannot establish the truth, whether the form answers the question, whether the right detail was left out, or how an unfamiliar font renders.

## 6. Before drawing, after drawing

Before drawing, state the form, what it will include and what it will leave out in one line. After drawing, ask whether one node can go, two can become one, a line can go, or a label can go without losing the answer. Would the arrangement still tell the story without the words?

Render the SVG as a PNG and look: no link over text, legible link labels, all marks visible, group labels in the right place, and nothing escaping its group. Say what was and was not checked.

Not yet included: wiring diagram, floor plan, before-and-after transition, decision ledger, reachability matrix, diagnostic matrix, verification scoreboard, process chart, genealogy, timetable, tournament bracket, floor directory and seating plan. Add a form when a real diagram needs it.
