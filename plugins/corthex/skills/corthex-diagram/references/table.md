# Schedules and planning tables

Use [form-figure.py](../scripts/form-figure.py) with `--check`, then render with `-o`. The default `--theme board` fits documents and `--theme stage` fits slides. Run [diagram-check.py](../scripts/diagram-check.py) with `--require-check` on the SVG and inspect the rendered picture. The [common form fields](cards.md#common-json-fields) include `title`, `summary`, and `caption`. Add a `source` for the data and set `lang` to `ko` for Korean labels. Each identifier is made of ASCII letters, digits, underscores or hyphens.

The default title icons are `calendar` for Gantt, `branch` for swimlanes, `table` for WBS, and `flag` for journeys. Participant and lane heads without an explicit icon use the role icon. A numbered step without an explicit icon uses the number badge in that position.

Use `key: true` for a highlighted item or `path: "key"` for items on one connected path. An illustration has room for at most three independent highlights. Every connector is orthogonal. If a link has no clear route, rearrange the logical rows or columns, or divide the illustration.

## Gantt

**Minimal JSON**

```json
{
  "form": "gantt",
  "lang": "ko",
  "title": "릴리스 점검 (예시)",
  "summary": "하루 일정의 테스트 구간",
  "caption": "테스트는 오전에 시작해 정오에 끝납니다.",
  "axis": {"start": "09:00:00", "end": "18:00:00"},
  "rows": [
    {
      "id": "test",
      "label": "테스트",
      "bars": [{"id": "run", "start": "10:00:00", "end": "12:00:00", "label": "전체 시험"}]
    }
  ]
}
```

Use `"form": "gantt"` to show who does what and how a duration compares to the whole schedule. See [the PR 302 example](../assets/gantt-release.json).

| Field | Content |
| --- | --- |
| `axis` | Required `start` and `end`. An optional `today` draws a vertical marker and `label` names the time scale or zone. |
| `rows[]` | Required `id` and `label`. Optional `icon`, `tone`, `sub` and `role` describe the owner or task. Set `group: true` for a group row. |
| `rows[].checks` | Array of IDs of the checked columns. |
| `rows[].bars[]` | A unique global `id` with either `start` and `end` or a milestone `at`. An outlined milestone pill shows its `label` and time, with a vertical mark at the exact time. It extends to the right by default. Set `side: "left"` to prefer the left. Either preference can flip at the axis edge. A span can use `kind: "wait"` for hatching and `planned` with its own `start` and `end` for a comparison outline. |
| `columns` | Optional `icon`, `sub`, `role` and `duration` switches. The first three are inferred from the content when omitted, including role icons. The duration column defaults to visible and measures the span between a row's first and last actual events. |
| `columns.checks[]` | Ordered `id` and `label` for each check column. |
| `links[]` | `id`, bar IDs `from` and `to`, and optional connector `kind`. Optional `from_side` and `to_side` restrict attachment to a named edge (`left`, `right`, `top` or `bottom`). Use the [connector legend](forms.md#connector-legend) to name a connector kind. |
| `total` | Optional `label` and `bars`. Its summary is elapsed time from the first event to the last event in the total. |

Choose one time form for the whole axis and its entries. Use a date (`2026-12-23`), a same-day clock time (`09:17:29`), or an ISO date and time with an offset (`2026-12-23T09:17:29+09:00` or a UTC `Z` suffix). A date marks the start of that day. The offset of `axis.start` determines the displayed clock time. All events and plans fall within the axis. An overnight chart uses offset timestamps. Each duration uses its exact start and end coordinates. The renderer stacks conflicting labels and grouped bars, and places a short bar's name beside it.

## Swimlane

**Minimal JSON**

```json
{
  "form": "swimlane",
  "lang": "ko",
  "title": "검토 의뢰",
  "summary": "작성자가 검토자에게 초안을 전달",
  "caption": "작성한 초안을 검토자가 확인합니다.",
  "lanes": [
    {"id": "author", "label": "작성자", "role": "person"},
    {"id": "reviewer", "label": "검토자", "role": "person"}
  ],
  "stages": [{"id": "prepare", "label": "작성"}, {"id": "review", "label": "검토"}],
  "steps": [
    {
      "id": "draft",
      "label": "초안 작성",
      "lane": "author",
      "stage": "prepare",
      "sub": "문서 초안"
    },
    {
      "id": "check",
      "label": "내용 확인",
      "lane": "reviewer",
      "stage": "review",
      "sub": "검토 결과"
    }
  ],
  "links": [{"id": "handoff", "from": "draft", "to": "check"}]
}
```

Use `"form": "swimlane"` for handoffs between owners. See [the merge procedure](../assets/swimlane-merge.json).

| Field | Content |
| --- | --- |
| `lanes[]` | Ordered lane heads. Give each an `id`, `label` and `role`. Add `icon`, `tone` and `sub` as needed. |
| `stages[]` | Ordered phase headings with `id`, `label` and optional `sub`. |
| `steps[]` | Give each card an `id`, `label`, `lane` ID and `stage` ID. A card gets its number from its position in this list. `sub` holds the result or actual name. `col` places it in a logical column within its stage when a phase needs more than one column. Unused column indices collapse. |
| `steps[].accent` | Optional border accent for up to one third of the cards. The older `key: true` field also requests a border. Use `path: "key"` on links to show the main route. |
| `steps[].blocks` | The shared card blocks. A `rows` or `parts` block with item IDs gives the card named ports. In a `rows` item, use `label_tone` such as `ok` or `bad` for a leading status pill with optional `detail`. A `values` block with `value_lines: 1` keeps each label and value together. |
| `links[]` | Give each handoff an `id`, `from`, and `to`. Use a card ID or `card-id.row-id` for a specific branch row. Use `kind: "back"` for a return, labeled "Return" or "되돌아감" in the default legend. Set `legend` to [name a connector kind](forms.md#connector-legend). A short `label` can give the reason for an individual handoff. |
| `links[].from_side`, `links[].to_side` | Optional departure and arrival sides. Use `left`, `right`, `top`, or `bottom` on a card, and `left` or `right` on a named row. |

Card columns share their width across the lanes. Every lane starts with a 16 px gap to the next one. If a handoff is blocked, the layout tries other channels at the original width before widening the gaps or advancing steps through a stage in handoff order. Cards with a `col` keep their authored column. Skips can use a channel beside the lanes, where the frame grows to keep 16 px clear. Parallel lines stay at least 16 px apart. When several branches leave one side of a card, the outer ports serve the more distant lanes. Lane heads use the same panel styling even when a lane has no steps. The checked examples include six lanes by seven stages with every cell filled.

A stage with many cards can widen the canvas. Splitting a crowded stage into smaller stages can give the handoffs room in a narrower layout.

If the error names a blocked handoff, split its stage into smaller stages, set `col` on the steps to make a clearer path, or choose or remove the handoff's `from_side` and `to_side`.

## WBS

**Minimal JSON**

```json
{
  "form": "wbs",
  "lang": "ko",
  "title": "문서 이관 작업 (예시)",
  "summary": "이관 준비 작업과 진행 상태",
  "caption": "내보내기가 끝나면 검증을 시작합니다.",
  "groups": [
    {
      "id": "migration",
      "label": "이관 준비",
      "tasks": [
        {
          "id": "export",
          "label": "문서 내보내기",
          "role": "automatic",
          "size": "1일",
          "status": "done"
        },
        {
          "id": "verify",
          "label": "내용 검증",
          "role": "person",
          "size": "1일",
          "status": "todo",
          "depends": ["export"]
        }
      ]
    }
  ]
}
```

Use `"form": "wbs"` for work packages, status and predecessors. See [selected work from memory C2](../assets/wbs-memory.json).

| Field | Content |
| --- | --- |
| `groups[]` | `id`, `label` and `tasks`. Add `sub`, `icon` and `tone` for context. |
| `groups[].tasks[]` | Global `id`, `label`, `role`, `size` and `status`. The ID is the visible task number. Keep status wording from the source. |
| `tasks[].depends` | Array of predecessor task IDs that can refer to other groups in the figure. List each ID once and keep the dependencies acyclic. |
| `external_tasks` | Optional list of predecessor IDs outside the displayed groups. Use it for a scoped view that keeps the original IDs. |
| `tasks[].done`, `tasks[].tone` | Optional completion flag and status pill tone. `done`, `완료` and either word followed by a parenthetical count as complete by default. Set `done` explicitly for other completion wording. |

The group header and progress bar show completed tasks out of the group total. Group cards use two columns with aligned bottom edges on a single figure. Each task starts with a bold name and a status pill on the right. Long names and statuses wrap at spaces or after separators such as slashes and hyphens. A word that still exceeds the column can wrap between characters, keeping combining marks and joined emoji together. The next line shows the ID, owner, size and predecessors. A longer predecessor list wraps across the card below that line. Task separators have equal padding on both sides, and the last task leaves a card inset below it.

For presentation slides use `--theme stage --pages`. Each 1200 × 675 page fills two columns by height. Cards keep their content height on numbered pages. A compact group can take the full slide width to keep the task ID, role, size and predecessors together. A tall group can continue in the next column or page. Continued cards add `(continued)` or `(계속)` to the name and repeat the group's overall progress. Task IDs and predecessors keep their original values across pages.

## Journey

**Minimal JSON**

```json
{
  "form": "journey",
  "lang": "ko",
  "title": "문서 열람",
  "summary": "목록에서 문서를 찾아 열기",
  "caption": "이용자가 목록에서 문서를 찾아 본문을 엽니다.",
  "stages": [{"id": "find", "label": "찾기"}, {"id": "read", "label": "읽기"}],
  "rows": [
    {
      "id": "action",
      "label": "사용자 행동",
      "kind": "action",
      "cells": [{"stage": "find", "label": "목록에서 선택"}, {"stage": "read", "label": "본문 열기"}]
    }
  ]
}
```

Use `"form": "journey"` for a person's actions, questions, touchpoints and obstacles over ordered stages. See [the memory onboarding journey](../assets/journey-memory.json).

| Field | Content |
| --- | --- |
| `stages[]` | Ordered stage `id`, `label`, and optional `sub`, `icon` and `tone`. |
| `rows[]` | Ordered row `id`, `label`, and `cells`. Use any row names. An optional `kind` (`action`, `touchpoint`, `thought`, `pain`, `opportunity` or `text`) picks the default row icon and cell styling. Use `icon` to change the row icon. |
| `rows[].cells[]` | `stage` ID, `label`, and optional `sub`, `icon` and `chips`. A chip takes a `label` and optional `tone`. A touchpoint appears as a pill with an icon. An omitted cell displays a dash. |
| `emotions[]` | Optional `stage` ID, integer `value` from −2 to 2, optional short `label` beside the expression, and `evidence`. Use the label for context and record an observation or research reference as evidence for a measured value. |

Expression icons identify the sign of the score. Each step joins two consecutive stages with recorded scores. Without evidence for any score, the chart shows `Example` or `예시` and dashes the steps adjacent to the example value.
