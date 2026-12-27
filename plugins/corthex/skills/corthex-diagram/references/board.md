# Board figures

## File-access matrix

**Minimal JSON**

```json
{
  "form": "matrix",
  "lang": "ko",
  "title": "문서 파일 (예시)",
  "summary": "파일을 쓰는 쪽과 읽는 쪽",
  "caption": "내보내기 작업이 문서 파일을 쓰고 목록 화면이 읽습니다.",
  "asof": "2026-12-06",
  "groups": [
    {
      "title": "문서",
      "rows": [
        {
          "item": {"id": "docs", "label": "문서", "sub": "docs.json", "kind": "doc"},
          "writers": [{"label": "내보내기", "actor_role": "automatic"}],
          "readers": [{"label": "목록 화면", "actor_role": "system"}]
        }
      ]
    }
  ]
}
```

Use `form: matrix` for files and stores with their writers on the left and
their readers on the right. [Search files](../assets/matrix-files.json) uses
the original matrix fields.

| Field | Content |
| --- | --- |
| Figure | `form`, `title` and accessible `caption` are required. `summary`, `tag`, `badge`, `icon`, `source`, `lang`, `asof` and `public_names` are optional. Give the verification date as `asof`. |
| `groups` | Ordered groups with a `title` and `rows`. The displayed group count comes from the number of rows. |
| `counts` | Optional legacy records with `label` equal to a group title and `n` equal to its row count. A mismatch is an error. |
| Row `item` | Unique `id`, display `label`, actual file or store name `sub` and `kind` (`doc` or `store`). The node marks and evidence levels of a [layer stack](tree.md#layer-stack) are also available. |
| Row `writers` and `readers` | One to three entries per side. An entry gives a `label` and `actor_role` (`person`, `ai`, `automatic` or `system`), or a `label` with `gap: true` when the source leaves that actor unknown. Older name strings also work. |

Use up to twelve file rows and three highlighted file cards. Connections
point from writers into each file and from the file to its readers. An
unknown writer or reader has a dashed card and connector. The file card
counts the named writers and readers from the row, leaving gaps out of the counts.

## Before and after

**Minimal JSON**

```json
{
  "form": "before-after",
  "lang": "ko",
  "title": "검토 범위 변경 (예시)",
  "summary": "검토 대상을 세 운영체제로 확대",
  "caption": "기존 Linux 검토에 Windows와 macOS를 추가합니다.",
  "rows": [
    {
      "id": "os",
      "label": "운영체제",
      "before": {"value": "Linux"},
      "after": {"value": "Linux · Windows · macOS"},
      "note": "대상 확대"
    }
  ]
}
```

Use `form: before-after` for corresponding rows that can be read across two
panels. [CORTHEX PR 302](../assets/before-after-release.json) compares release rules.

| Field | Content |
| --- | --- |
| Figure | Required `title`, `summary` and accessible `caption`. Optional `before_label` and `after_label` override the panel headings. The common fields `tag`, `badge`, `icon`, `source`, `lang`, `asof` and `public_names` are also available. |
| `rows` | An ordered list with a unique `id`, a shared `label` and an optional line `icon` for every aligned row. |
| Row `before` and `after` | Each has any combination of a prominent `value` (number or text), content `blocks` and an ordered `flow`. Give at least one side. Omitting one side marks a removal or an addition automatically. Different content on both sides marks a change. |
| Row `note` | Optional short explanation on a changed row. It appears on the arrow between the panels. |
| `flow` | Two or more small steps, each with a `label` and optional `sub`. Steps run across if they fit and down if they need a narrower column. |

Both panels keep the same row heights. Arrows and badges distinguish changed,
added and removed rows. Equal rows stay muted.

## Event storming

**Minimal JSON**

```json
{
  "form": "event-storming",
  "lang": "ko",
  "title": "문서 확정",
  "summary": "커맨드 다음에 확정 이벤트",
  "caption": "확정 커맨드가 처리되면 문서 확정 이벤트가 발생합니다.",
  "contexts": [
    {
      "id": "docs",
      "label": "문서",
      "cards": [
        {"id": "confirm", "label": "문서 확정", "kind": "command", "sub": "검토 결과 승인"},
        {"id": "confirmed", "label": "문서가 확정됨", "kind": "event", "sub": "버전 기록"}
      ]
    }
  ]
}
```

Use `form: event-storming` to read a domain timeline by context. The
[CORTHEX-MEMORY example](../assets/event-storming-memory.json) follows three
contexts from recording to recall.

| Field | Content |
| --- | --- |
| Figure | Required `title`, `summary` and accessible `caption`. Optional `tag`, `badge`, `icon`, `source`, `lang`, `asof` and `public_names`. |
| `contexts` | One or more panels with unique `id`, `label`, optional `sub` and ordered `cards`. |
| Card | Globally unique `id`, `label` and `kind`. Give a description in `sub`, content `blocks` or both. Optional `icon` overrides the icon for the kind or `role`. |
| `kind` | `actor`, `command`, `event`, `policy`, `read-model`, `external` or `question`. The card uses a labeled badge and tinted icon tile for the kind. |
| `role` | Optional `person`, `ai`, `automatic` or `system`. The role adds a label to the badge and supplies the default icon. |

Include cards in time order within each context. Cards run from left to right
and continue on the next row when needed. The default grid follows the most
populated row. A row with one fewer card divides its width evenly.
