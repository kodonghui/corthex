# Flow figures

Generate these figures with [form-figure.py](../scripts/form-figure.py). Use a single
line each for `title`, `summary` and the accessible `caption`. Optional fields
are `tag`, `badge`, `icon`, `source`, `lang` (`en` or `ko`), `asof` and
`public_names`. Use the default `--theme board` for a document or `--theme stage`
for a presentation. Pass `--font` and an absolute path to a local WOFF2 file to
embed the font.

Use unique IDs made of letters, digits, hyphens and underscores. Use `--check`
before rendering, then run [diagram-check.py](../scripts/diagram-check.py) with
`--require-check` on the SVG. The layouts measure the text and route with up to
four turns and at least 16 px between parallel runs. A vertical label sits 8 px
beside its connector, on the right when there is room. Shorten a field that
exceeds its measured space. A routing error names the connection and the cards
to put in a separate figure. Use zero-based `col` and `row` to pin a position.

State diagrams, user flows, request routes and stage panels use `accent: true`
to outline selected cards. Up to one third of the cards can carry an accent.
Mark the main path on its connectors independently of the card accents.

## Flowchart

**Minimal JSON**

```json
{
  "form": "flowchart",
  "lang": "ko",
  "title": "검토 절차",
  "summary": "초안에는 검토를 요청",
  "caption": "작성한 초안을 검토에 보냅니다.",
  "nodes": [
    {"id": "start", "label": "초안 준비", "kind": "start"},
    {"id": "share", "label": "검토 요청", "role": "person", "outputs": ["검토 요청서"]}
  ],
  "links": [{"id": "send", "from": "start", "to": "share"}]
}
```

[When CORTHEX starts curation](../assets/flowchart-curate.json) shows the start
conditions and the exceptions from SPEC-010 and FL-005.

| Field | Meaning |
| --- | --- |
| `form` | `flowchart` |
| `nodes` | Cards with `id`, `label` and optional `kind` (`step` by default, `decision`, `start` or `end`). A decision label is its question. Start and end use compact caps. |
| Step or decision content | Optional actual name `sub`, explicit `number` (otherwise assigned in input order), and `inputs` and `outputs` with one string per row. Optional `blocks` add fields, lists or other card content below these rows. |
| Decision `branches` | Each row has `id`, a short condition `label` such as `Yes`, and an optional `detail`. Each row supplies one outgoing port. |
| Card appearance | Optional `icon`, `tone`, `role` (`person`, `ai`, `automatic` or `system`), `key`, `gap` or `outside`. |
| `links` | An array of `id`, `from` and `to` records. Start a decision link at `card.row`, for example `check.yes`. Use card IDs for other origins and for all destinations. |
| Link meaning | The default `kind` is `pass`. Use `back` for a return, or use `read`, `write`, `block` or `grade` where appropriate. `path: "key"` marks one connected, directed main path. Use the [connector legend](forms.md#connector-legend) to name a connector kind. |

With no coordinates, the first start card anchors the main column. Mark its
links with `path: "key"`, or place the main successor before the other
destinations in `nodes`. A branch starts beside the decision and continues down
its side column. When it rejoins a later card in the main column, the link
leaves the bottom of the branch card, or the side facing the main column when
another card sits close below, and goes down to the destination. Returns can
use outside channels. The order of `links` does not change the figure. The
primary decision row is placed last so it can leave the bottom of the card when
the next step is in the same column.

## State transition diagram

**Minimal JSON**

```json
{
  "form": "state",
  "lang": "ko",
  "title": "검토 상태",
  "summary": "제출하면 검토 대기로 전환",
  "caption": "제출 이벤트로 초안이 검토 대기 상태가 됩니다.",
  "states": [
    {"id": "draft", "label": "초안", "value": "draft", "initial": true},
    {"id": "review", "label": "검토 대기", "value": "pending"}
  ],
  "transitions": [{"id": "submit", "from": "draft", "to": "review", "event": "제출"}]
}
```

[NEXUS change sets](../assets/state-change-set.json) trace transitions among the
five values defined for `change_sets.state`.

| Field | Meaning |
| --- | --- |
| `form` | `state` |
| `states` | Each card has an `id`, reader-facing `label` and actual `value`. Optional `sub` follows the value. `invariants` describes what holds and `actions` lists what can happen in this state. Both are arrays of strings. |
| Starting and ending states | Set `initial: true` where an object can be created. Set `final: true` where the lifecycle ends. Both add a named badge. Cards support the same position and appearance fields as a flowchart step. |
| `transitions` | Each entry has `id`, `from`, `to` and `event`. For a horizontal link, the optional `condition` sits below its pill. Beside a vertical link, the event and condition share a row. An optional `source` records its evidence in the JSON. |

Use the same ID for `from` and `to` to draw a self-loop. Use two transitions
with separate IDs and events for a move in each direction. Use `path: "key"`
for one directed main path. The other connector kinds match flowchart links.
Use the [connector legend](forms.md#connector-legend) to name a connector kind.
Without coordinates, the initial state anchors the layout. States at the same
number of transitions from it share a level. Choices spread around their
source and levels wrap to the next row when the columns exceed the canvas.

## User flow

**Minimal JSON**

```json
{
  "form": "user-flow",
  "lang": "ko",
  "title": "문서 열기",
  "summary": "목록에서 본문으로 이동",
  "caption": "이용자가 목록의 열기 버튼을 눌러 본문 화면으로 이동합니다.",
  "screens": [
    {"id": "list", "label": "문서 목록", "buttons": [{"id": "open", "label": "열기"}]},
    {"id": "read", "label": "본문", "sees": ["문서 제목"]}
  ],
  "links": [{"id": "tap", "from": "list.open", "to": "read"}]
}
```

[Confirm a NEXUS diagram](../assets/user-flow-confirm.json) follows the
confirmation from the changes page through the record request.

| Field | Meaning |
| --- | --- |
| `form` | `user-flow` |
| `screens` | Each record has `id` and the displayed `label`. The default `kind` is `screen`. Use `dialog` for a confirmation or other window. Optional `sub` is a short screen identifier, `address` is the route pattern and `devices` lists `pc` or `phone`. |
| Screen rows | `sees` lists visible content. Each `buttons` entry has `id` and `label`. Set `disabled: true` when a control cannot be used. |
| Background work | Set `kind: "process"` and give it a `role`. Use optional `sub` for the API or job name and `notes` for the work performed. |
| `links` | Each link has `id`, `from` and `to`. Use `screen.button` to link from an enabled button. Use a plain card ID when linking from a process and for every destination. |
| Link meaning | Use `path: "key"` for one main journey. The other link kinds are `pass` (default), `back` and `failure`. Failure adds a named pill and uses a dashed neutral connector. Supply an optional `label` to explain the outcome. Use the [connector legend](forms.md#connector-legend) to name a connector kind. |

Without coordinates, the first screen anchors the layout. The number of links
from it sets each level. Sibling screens spread around their source and the
columns wrap to the next row when their measured widths exceed the canvas.
Use the same position fields as flowchart steps to pin screens. A process
without both coordinates can fill a vacant position in the screen grid. Buttons
named by outgoing links receive the filled style. An action stays level with
its button within a row and leaves through the facing edge when the next card
is in another row. Shared ports follow the positions of the cards they connect.
Use the visible name of a screen or control and the actual API or job name for
a background process.

## Request route

**Minimal JSON**

```json
{
  "form": "route",
  "lang": "ko",
  "title": "검색 요청 (예시)",
  "summary": "질문을 받아 답변을 반환",
  "caption": "검색 요청은 질문에서 임베딩을 거쳐 답변으로 이어집니다.",
  "stations": [
    {"id": "ask", "label": "질문", "sub": "query", "kind": "term", "actor_role": "person"},
    {
      "id": "embed",
      "label": "임베딩",
      "sub": "embed()",
      "kind": "proc",
      "actor_role": "automatic"
    },
    {
      "id": "answer",
      "label": "답변",
      "sub": "answer()",
      "kind": "term",
      "actor_role": "system"
    }
  ],
  "lines": [{"id": "main", "kind": "main", "stations": ["ask", "embed", "answer"]}]
}
```

[One search request](../assets/route-request.json) uses the original route
schema. A route without `summary` uses the first and last main station names in
its header. The `caption` remains the accessible description.

| Field | Meaning |
| --- | --- |
| `form` | `route` |
| `stations` | Each station has `id`, `label`, `sub` (the actual component or operation), and `kind` (`term`, `doc`, `store`, `proc`, `decide`, `llm` or `grade`). Station numbers follow the main route and then its branches. |
| Station content | Optional `actor_role` (`person`, `ai`, `automatic` or `system`), `duration` with its unit, and arrays of `inputs` and `outputs`. Existing `key`, `verified`, `gap`, `outside`, `example` and `alternative` marks keep their meaning. |
| `lines` | Each route has `id`, `kind`, and an ordered `stations` list. Give exactly one line `kind: "main"` with at least two stations. A `branch` or `fallback` also names its departure and rejoin stations with `from` and `to`. |
| Line evidence | Optional `label`, `verified` (`document` or `assumed`) and `gap`. A fallback is dashed, with a distinct dash pattern when its behavior has no code evidence. |

Use up to 12 main stations and three branches or fallbacks with up to five
intermediate stations each. The renderer fits stations into equal columns and switches
direction at row wraps. The key step and missing evidence badges sit on the
subtitle row. Long subtitles wrap in the space left by the badges.
Split interleaved branches whose endpoints alternate along the main
route.

## Project stages

**Minimal JSON**

```json
{
  "form": "stages",
  "lang": "ko",
  "title": "정의 단계",
  "summary": "요구사항과 사용자 흐름",
  "caption": "요구사항을 정하고 사용자 흐름을 작성합니다.",
  "groups": [
    {
      "id": "definition",
      "label": "제품 정의",
      "cadence": "once",
      "stages": [
        {"id": "req", "label": "요구사항", "number": 2, "creates": ["REQ"]},
        {"id": "flow", "label": "사용자 흐름", "number": 3, "creates": ["FL"]}
      ]
    }
  ]
}
```

[CORTHEX project stages](../assets/stages-corthex.json) follows the stage
contract from the opening conversation through presentation.

| Field | Meaning |
| --- | --- |
| `form` | `stages` |
| `groups` | Use up to six panels. Each has `id`, `label`, `cadence` (`once` per project or `repeat` per feature), and a nonempty `stages` array. Panel and card order follow their array order. |
| `stages` | Use up to 48 cards across the panels. Each has `id`, `label`, and a nonnegative display `number`. Use `stage_key` for the actual stage key when one exists. Known stage keys select a small icon beside the number. Set `icon` to choose another shape. |
| Outputs | Optional arrays `documents` for output paths or names and `creates` for trace ID prefixes. Each output name or path has a file icon. |
| Checkpoint policy | Set `checkpoint: true` on the figure to show the human review badge in the title. Give a stage its own `checkpoint` value when it differs from the figure policy. |
| Status | Optionally use `done`, `current` or `remaining` for the status badge. |

Read the stage numbers and arrows from top to bottom. Each card shows the name and key on the left, outputs in the middle, and trace IDs, status, role and checkpoint exceptions on the right where specified. The group heading shows its cadence. Use the [connector legend](forms.md#connector-legend) to name the stage order.

For presentation slides use `--theme stage --pages`. Each 1200 × 675 page shows up to seven stages. The generator keeps groups together when they fit and divides longer groups evenly, preserving stage numbers.
