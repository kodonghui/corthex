# Schedules and planning tables

Use [form-figure.py](../scripts/form-figure.py) with `--check`, then render with `-o`. The default `--theme board` fits documents and `--theme stage` fits slides. Run [diagram-check.py](../scripts/diagram-check.py) with `--require-check` on the SVG and inspect the rendered picture. The [common form fields](forms.md) include `title`, `summary`, and `caption`. Add a `source` for the data and set `lang` to `ko` for Korean labels. Each identifier is made of ASCII letters, digits, underscores or hyphens.

The default title icons are `calendar` for Gantt, `branch` for swimlanes, `table` for WBS, and `flag` for journeys. Participant and lane heads without an explicit icon use the role icon. A numbered step without an explicit icon uses the number badge in that position.

Use `key: true` for a highlighted item or `path: "key"` for items on one connected path. An illustration has room for at most three independent highlights. Every connector is orthogonal. If a link has no clear route, rearrange the logical rows or columns, or divide the illustration.

## Gantt

Use `"form": "gantt"` to show who does what and how a duration compares to the whole schedule. See [the PR 302 example](../assets/gantt-release.json).

| Field | Content |
| --- | --- |
| `axis` | Required `start` and `end`. An optional `today` draws a vertical marker and `label` names the time scale or zone. |
| `rows[]` | Required `id` and `label`. Optional `icon`, `tone`, `sub` and `role` describe the owner or task. Set `group: true` for a group row. |
| `rows[].checks` | Array of IDs of the checked columns. |
| `rows[].bars[]` | A unique global `id` with either `start` and `end` or a milestone `at`. An outlined milestone pill shows its `label` and time, with a vertical mark at the exact time. It extends to the right by default. Set `side: "left"` to prefer the left. Either preference can flip at the axis edge. A span can use `kind: "wait"` for hatching and `planned` with its own `start` and `end` for a comparison outline. |
| `columns` | Optional `icon`, `sub`, `role` and `duration` switches. The first three are inferred from the content when omitted, including role icons. The duration column defaults to visible and measures the span between a row's first and last actual events. |
| `columns.checks[]` | Ordered `id` and `label` for each check column. |
| `links[]` | `id`, bar IDs `from` and `to`, and optional connector `kind`. Optional `from_side` and `to_side` restrict attachment to a named edge (`left`, `right`, `top` or `bottom`). |
| `total` | Optional `label` and `bars`. Its summary is elapsed time from the first event to the last event in the total. |

Choose one time form for the whole axis and its entries. Use a date (`2026-12-23`), a same-day clock time (`09:17:29`), or an ISO date and time with an offset (`2026-12-23T09:17:29+09:00` or a UTC `Z` suffix). A date marks the start of that day. The offset of `axis.start` determines the displayed clock time. All events and plans fall within the axis. An overnight chart uses offset timestamps. Each duration uses its exact start and end coordinates. The renderer stacks conflicting labels and grouped bars, and places a short bar's name beside it.

## Swimlane

Use `"form": "swimlane"` for handoffs between owners. See [the merge procedure](../assets/swimlane-merge.json).

| Field | Content |
| --- | --- |
| `lanes[]` | Ordered lane heads. Give each an `id`, `label` and `role`. Add `icon`, `tone` and `sub` as needed. |
| `stages[]` | Ordered phase headings with `id`, `label` and optional `sub`. |
| `steps[]` | Give each card an `id`, `label`, `lane` ID and `stage` ID. A card gets its number from its position in this list. `sub` holds the result or actual name. `col` places it in a logical column within its stage when a phase needs more than one column. Unused column indices collapse. |
| `steps[].accent` | Optional border accent for up to one third of the cards. The older `key: true` field also requests a border. Use `path: "key"` on links to show the main route. |
| `steps[].blocks` | The shared card blocks. A `rows` or `parts` block with item IDs gives the card named ports. In a `rows` item, use `label_tone` such as `ok` or `bad` for a leading status pill with optional `detail`. A `values` block with `single_line: true` keeps each label and value together. |
| `links[]` | Give each handoff an `id`, `from`, and `to`. Use a card ID or `card-id.row-id` for a specific branch row. Use `kind: "back"` for a return or rework handoff. |

Card columns share their width across the lanes. Every lane starts with a 16 px gap to the next one and adds horizontal routing room as needed. When several branches leave one side of a card, the outer ports serve the more distant lanes. A lane head with more than 32 px of spare height shows its icon and name directly on the lane.

## WBS

Use `"form": "wbs"` for work packages, status and predecessors. See [selected work from memory C2](../assets/wbs-memory.json).

| Field | Content |
| --- | --- |
| `groups[]` | `id`, `label` and `tasks`. Add `sub`, `icon` and `tone` for context. |
| `groups[].tasks[]` | Global `id`, `label`, `role`, `size` and `status`. The ID is the visible task number. Keep status wording from the source. |
| `tasks[].depends` | Array of predecessor task IDs that can refer to other groups in the figure. List each ID once and keep the dependencies acyclic. |
| `external_tasks` | Optional list of predecessor IDs outside the displayed groups. Use it for a scoped view that keeps the original IDs. |
| `tasks[].done`, `tasks[].tone` | Optional completion flag and status pill tone. `done` and `done (#N)` count as complete by default. Set `done` explicitly for other completion wording. |

The group header shows done tasks over total tasks. The progress bar uses the same fraction. The renderer shares width between the work name and predecessors to minimize wrapping across rows. The last panel in each column distributes extra height across its rows to align the bottom edges. With `lang: "ko"`, `done (#N)`, `in progress`, and `todo` render as `완료 (#N)`, `진행 중`, and `예정`.

## Journey

Use `"form": "journey"` for a person's actions, questions, touchpoints and obstacles over ordered stages. See [the memory onboarding journey](../assets/journey-memory.json).

| Field | Content |
| --- | --- |
| `stages[]` | Ordered stage `id`, `label`, and optional `sub`, `icon` and `tone`. |
| `rows[]` | Ordered row `id`, `label`, and `cells`. Use any row names. An optional `kind` (`action`, `touchpoint`, `thought`, `pain`, `opportunity` or `text`) picks the default row icon and cell styling. Use `icon` to change the row icon. |
| `rows[].cells[]` | `stage` ID, `label`, and optional `sub`, `icon` and `chips`. A chip takes a `label` and optional `tone`. A touchpoint appears as a pill with an icon. An omitted cell displays a dash. |
| `emotions[]` | Optional `stage` ID, integer `value` from −2 to 2, optional short `label` beside the expression, and `evidence`. Use the label for context and record an observation or research reference as evidence for a measured value. |

Expression icons identify the sign of the score. Each step joins two consecutive stages with recorded scores. Without evidence for any score, the chart shows `Example` or `예시` and dashes the steps adjacent to the example value.
