# Schedules and planning tables

Use [form-figure.py](../scripts/form-figure.py) with `--check`, then render with `-o`. The default `--theme board` fits documents and `--theme stage` fits slides. Run [diagram-check.py](../scripts/diagram-check.py) with `--require-check` on the SVG and inspect the rendered picture. The [common form fields](forms.md) include `title`, `summary`, and `caption`. Add a `source` for the data and set `lang` to `ko` for Korean labels. Each identifier is made of ASCII letters, digits, underscores or hyphens.

Use `key: true` for a highlighted item or `path: "key"` for items on one connected path. An illustration has room for at most three independent highlights. Every connector is orthogonal. If a link has no clear route, rearrange the logical rows or columns, or divide the illustration.

## Gantt

Use `"form": "gantt"` to show who does what and how a duration compares to the whole schedule. See [the PR 302 example](../assets/gantt-release.json).

| Field | Content |
| --- | --- |
| `axis` | Required `start` and `end`. An optional `today` draws a vertical marker and `label` names the time scale or zone. |
| `rows[]` | Required `id` and `label`. Optional `icon`, `tone`, `sub` and `role` describe the owner or task. Set `group: true` for a group row. |
| `rows[].checks` | Array of IDs of the checked columns. |
| `rows[].bars[]` | A unique global `id` with either `start` and `end` or a milestone `at`. Add a `label` and optionally `kind: "wait"` to hatch a waiting span. `planned` has its own `start` and `end` and draws an outline above the actual span. |
| `columns` | Optional `icon`, `sub`, `role` and `duration` switches. The first three are inferred from the content when omitted. The duration column defaults to visible and measures the span between a row's first and last actual events. |
| `columns.checks[]` | Ordered `id` and `label` for each check column. |
| `links[]` | `id`, bar IDs `from` and `to`, and optional connector `kind`. |
| `total` | Optional `label` and `bars`. Its summary is elapsed time from the first event to the last event in the total. |

Choose one time form for the whole axis and its entries. Use a date (`2026-12-23`), a same-day clock time (`09:17:29`), or an ISO date and time with an offset (`2026-12-23T09:17:29+09:00` or a UTC `Z` suffix). A date marks the start of that day. The offset of `axis.start` determines the displayed clock time. All events and plans fall within the axis. An overnight chart uses offset timestamps. Each duration uses its exact start and end coordinates. The renderer stacks conflicting labels and grouped bars, and places a short bar's name beside it.

## Swimlane

Use `"form": "swimlane"` for handoffs between owners. See [the merge procedure](../assets/swimlane-merge.json).

| Field | Content |
| --- | --- |
| `lanes[]` | Ordered lane heads. Give each an `id`, `label` and `role`. Add `icon`, `tone` and `sub` as needed. |
| `stages[]` | Ordered phase headings with `id`, `label` and optional `sub`. |
| `steps[]` | Give each card an `id`, `label`, `lane` ID and `stage` ID. A card gets its number from its position in this list. `sub` holds the result or actual name. `col` places it in a logical column within its stage when a phase needs more than one column. Unused column indices collapse. |
| `steps[].blocks` | The shared card blocks. A `rows` or `parts` block with item IDs gives the card named ports. |
| `links[]` | Give each handoff an `id`, `from`, and `to`. Use a card ID or `card-id.row-id` for a specific branch row. Use `kind: "back"` for a return or rework handoff. |

Card columns share their width across the lanes. When a phase has few cards, its columns reserve room for that content and the handoff tracks.

## WBS

Use `"form": "wbs"` for work packages, status and predecessors. See [the memory C1 work breakdown](../assets/wbs-memory.json).

| Field | Content |
| --- | --- |
| `groups[]` | `id`, `label` and `tasks`. Add `sub`, `icon` and `tone` for context. |
| `groups[].tasks[]` | Global `id`, `label`, `role`, `size` and `status`. The ID is the visible task number. Keep status wording from the source. |
| `tasks[].depends` | Array of predecessor task IDs that can refer to other groups in the figure. List each ID once and keep the dependencies acyclic. |
| `tasks[].done`, `tasks[].tone` | Optional completion flag and status pill tone. `done` and `done (#N)` count as complete by default. Set `done` explicitly for other completion wording. |

The group header shows done tasks over total tasks. The progress bar uses the same fraction. Task headings and statuses stay in consistent columns, and long task descriptions or predecessor lists wrap at spaces.

## Journey

Use `"form": "journey"` for a person's actions, questions, touchpoints and obstacles over ordered stages. See [the memory onboarding journey](../assets/journey-memory.json).

| Field | Content |
| --- | --- |
| `stages[]` | Ordered stage `id`, `label`, and optional `sub`, `icon` and `tone`. |
| `rows[]` | Ordered row `id`, `label`, and `cells`. Use any row names. An optional `kind` (`action`, `touchpoint`, `thought`, `pain`, `opportunity` or `text`) styles the head. |
| `rows[].cells[]` | `stage` ID, `label`, and optional `sub` for a cell. Omit a cell when the source gives no entry. |
| `emotions[]` | Optional `stage` ID, integer `value` from −2 to 2, optional `label`, and `evidence`. Record a short observation or research reference with measured values. |

Expression icons identify the sign of the score. Each step joins two consecutive stages with recorded scores. Without evidence for any score, the chart shows `Example` or `예시` and dashes the steps adjacent to the example value.
