# Card forms

Use [form-figure.py](../scripts/form-figure.py) with the [common generator options](forms.md).

## Common JSON fields

Use `form`, a short `title`, a one-line `summary` and an accessible `caption`. Existing `context`, `route`, `layers` and `matrix` inputs can omit `summary`. Optional fields are `tag`, `badge`, `icon`, `source`, `asof` (YYYY-MM-DD), and `lang` (`en` or `ko`). Use `public_names` only for exact public names that look like hosts. Keep IDs distinct and use letters, digits, hyphens or underscores. Set logical card positions with `row`, `col` and `span` where supported.

## Shared card graph

A card has an `id`, `label`, zero-based `col` and `row`, and optional `sub` for a file or implementation name. Use a line `icon`, a semantic `tone`, and a `role` of `person`, `ai`, `automatic` or `system`. A `span` gives the number of columns and rows occupied. Use `gap: true` for missing source evidence and `outside: true` for an external system. Use `accent: true` on up to one third of the cards for an emphasized border. The earlier card field `key` is an alias. A connected set of links with `path: "key"` emphasizes a flow and counts as one highlight. Keep the total at three highlights.

The card's ordered `blocks` contain entries with a `type`.

| Type | Fields |
| --- | --- |
| `list` | `items` contains strings. |
| `values` | `items` contains objects with `label` and `value`. `value_lines: 1` reserves enough width for single-line values. |
| `chips` | `items` contains pill objects with `label` and optional `tone`. Set `columns` to reserve enough width for that many chips per row. |
| `choice` | `items` contains at least two objects with `id` and `label`. Set `active` to one of their IDs. |
| `parts` | `items` contains objects with `id`, `label` and optional `icon`, `tone`, `description`, `sub` and `chips`. |
| `tiles` | `items` contains objects with `icon`, `label` and optional `tone`. |
| `note` | `icon` and `text`. |
| `rows` | `items` contains objects with `label` and optional `id`, `keys` (PK/FK), `key`, and either `detail` or `values` (pill objects). |
| `progress` | `label`, display `value`, and a number from zero to one in `fraction`. Use optional `key` to emphasize the bar. |
| `heading` | `label` for a subsection. |

A link has an `id`, `from`, `to` and a form-specific `kind`. Refer to `card` to use a free side or `card.part` for the center of a named part or row. Supply optional `from_side` and `to_side` to constrain the sides. Named content ports use `left` or `right`. An optional short `label` belongs to the link. A `legend` can name and order used styles using `kind` and `label`. The key path emphasizes `pass` connectors and keeps the styles of the other kinds. The order of `links` changes neither card positions nor routes.

Clear facing ports connect directly. A vertical label sits 8 px to the right of the connector when there is room and moves to the left when needed. Opposite horizontal connectors put the upper label above its line and the lower label below. The router can widen channels around blocked links, including outside the grid, while keeping parallel runs at least 16 px apart and using up to four turns. When a line runs outside the cards, the frame grows on that side to keep 16 px clear of the edge, legend and source; the cards stay in place. Describe a self-link inside its card when both ends would use the same port.

A card's optional `align` names another card's content port, such as `backup.copy`, to set its vertical center. Use `below` to stack a card beneath one in an earlier row of the same column. A card's optional `scope` names a panel. Each panel has an `id` and `label`, and optional `parent`, `icon` and `chips`. Keep scoped cards in adjacent grid cells. Panels fit their members and can nest three levels deep. Use up to 16 cards, 20 connectors, and eight panels.

## ERD

**Minimal JSON**

```json
{
  "form": "erd",
  "lang": "ko",
  "title": "댓글 소유 관계",
  "summary": "댓글마다 스레드 하나",
  "caption": "댓글의 thread_id가 스레드의 id를 참조합니다.",
  "tables": [
    {
      "id": "comments",
      "label": "댓글",
      "col": 0,
      "row": 0,
      "sub": "comments",
      "columns": [{"id": "thread_id", "type": "INTEGER", "keys": ["FK"]}]
    },
    {
      "id": "threads",
      "label": "스레드",
      "col": 1,
      "row": 0,
      "sub": "threads",
      "columns": [{"id": "id", "type": "INTEGER", "keys": ["PK"]}]
    }
  ],
  "links": [{"id": "owner", "from": "comments.thread_id", "to": "threads.id", "kind": "pass"}]
}
```

[NEXUS comment and drawing tables](../assets/erd-nexus.json) show how a comment connects to a commit. Use `form: erd` with a single-line `title`, `summary` and accessible `caption`. Optional fields are `tag`, `badge`, `icon`, `source`, `lang`, `asof` and `public_names`.

| Field | Meaning |
| --- | --- |
| `tables` | Each card has a unique `id`, reader-facing `label`, actual table name `sub`, zero-based `col` and `row`, and `columns`. Optional `span` holds the number of columns and rows occupied, for example `[2, 1]`. Use up to 16 tables. |
| Card details | Optional icon and tone identify the card type. Use `key: true` for an independent highlight, `role` for a named actor, `gap` for missing evidence and `outside` for an external table. |
| `columns` | Each row has a unique `id` within the table and either a `type` string or `values` pills with `label` and optional `tone`. Optional `keys` lists `PK` and/or `FK`, and `key: true` highlights this row. |
| `links` | Each relation has a unique `id`, `from`, `to` and `kind`. Use `table.column` to connect to a row or `table` to place a port on an available side. The default cardinality is `["N", "1"]` in source-to-target order. Override it with `cardinality` or add a short `label`. Use up to 20 links. |
| Link style and legend | `pass` and `block` distinguish the example's cascade and restrict relationships. The other line kinds are `read`, `write`, `back` and `grade`. Set `path: "key"` on the links in one connected highlight. Its cards count as one highlight toward the limit of three. Provide optional `legend` entries with `kind` and `label` to name and order the styles used. |

Repeated ports can move within their field row to separate connectors and cardinality notes. Leave a clear channel around tables if several relationships use the same field.

## System architecture

**Minimal JSON**

```json
{
  "form": "architecture",
  "lang": "ko",
  "title": "문서 조회 구조",
  "summary": "화면의 요청을 서버가 처리",
  "caption": "화면이 문서 조회 요청을 서버에 보냅니다.",
  "cards": [
    {
      "id": "web",
      "label": "문서 화면",
      "col": 0,
      "row": 0,
      "role": "system",
      "sub": "viewer.js"
    },
    {
      "id": "server",
      "label": "문서 서버",
      "col": 1,
      "row": 0,
      "role": "system",
      "sub": "documents.js"
    }
  ],
  "links": [{"id": "view", "from": "web", "to": "server", "kind": "pass", "label": "문서 조회"}]
}
```

Set `form` to `architecture`. Include an icon and a role for each card. Use `pass`, `read` and `write` to distinguish forwarding, reading and writing. `block` and `back` are available for restrictions and responses. Place actual module or service names in `sub`. Use the same row span for matching parts across columns and link to a specific part using its ID. When a card and a facing part overlap vertically by at least 32 px, their ports can use a shared height for a straight connector.

[Architecture example](../assets/architecture-nexus.json)

## Deployment

**Minimal JSON**

```json
{
  "form": "deployment",
  "lang": "ko",
  "title": "문서 서비스 배포",
  "summary": "서비스와 외부 요청",
  "caption": "서비스가 외부 브라우저의 요청을 받습니다.",
  "cards": [
    {"id": "web", "label": "외부 브라우저", "col": 0, "row": 0, "kind": "external"},
    {
      "id": "service",
      "label": "문서 서버",
      "col": 1,
      "row": 0,
      "kind": "service",
      "image": "documents:1",
      "user": "app",
      "memory": "512 MiB",
      "cpu": "1 vCPU"
    }
  ],
  "links": [{"id": "http", "from": "web", "to": "service", "kind": "pass", "label": "HTTPS"}]
}
```

Set `form` to `deployment`. Use panels for the device and Docker boundary. A card's `kind` is `external`, `service` or `folder`. A service requires `image`, `user`, `memory` and `cpu` strings. Its optional `health` describes the service check. Use uppercase variable names in `environment`. Put the port name on the incoming network link. A horizontal ingress label sits between the outside card and the first panel boundary with at least 8 px of clearance on each side. Keep configuration and credential values in the environment or secret store.

Each `mounts` entry has an `id`, a container path in `label`, the ID of a `folder` card, and optional `read_only`. The volume row connects to that folder using the corresponding read or write style. For a folder directly below a service, set `from_side: "bottom"` on the mount. The connector runs from the bottom of the service to the top of the folder. `depends_on` contains objects with a service `id` and an optional `condition` label. A dotted arrow from each prerequisite to its dependent shows startup order. Startup dependencies must be acyclic. Add network requests as `pass` links.

[Deployment example](../assets/deployment-nexus.json)

## Classes

**Minimal JSON**

```json
{
  "form": "class",
  "lang": "ko",
  "title": "저장소 구현",
  "summary": "인터페이스와 구현 클래스",
  "caption": "SQLite 저장소가 저장 인터페이스를 구현합니다.",
  "cards": [
    {
      "id": "store",
      "label": "저장 인터페이스",
      "col": 0,
      "row": 0,
      "sub": "store.py",
      "kind": "interface",
      "attributes": [],
      "methods": [{"label": "save", "visibility": "public", "type": "None"}]
    },
    {
      "id": "sqlite",
      "label": "SQLite 저장소",
      "col": 0,
      "row": 1,
      "sub": "sqlite_store.py",
      "kind": "class",
      "attributes": [],
      "methods": []
    }
  ],
  "links": [{"id": "impl", "from": "store", "to": "sqlite", "kind": "implement"}]
}
```

Set `form` to `class`. Use `sub` for the defining file and `kind` for `class`, `interface` or `data`. Each `attributes` and `methods` entry has a `label`, `visibility` of `public` or `private`, and a display `type`. List members on the card for their defining class. The diagram prefixes names with `+` or `−` and puts types on the right. Set `more` to count omitted members.

Use these relationship kinds.

| Kind | Direction and end |
| --- | --- |
| `inherit` | Put the parent in `from` above the child in `to`. A solid line has an outlined triangle at the parent. |
| `implement` | Put the interface in `from` above its implementing class in `to`. A dashed line has an outlined triangle at the interface. |
| `contain` | Put the owner in `from`. A solid line has a filled diamond at the owner. |
| `depend` | Put the dependency's user in `from`. A dotted line has an open arrow at the dependency. |

[Class example](../assets/class-memory.json)

## System context

**Minimal JSON**

```json
{
  "form": "context",
  "lang": "ko",
  "title": "대여 신청",
  "summary": "이용자가 대여를 신청",
  "caption": "이용자가 대여 시스템에 신청을 보냅니다.",
  "system": {"label": "대여 시스템"},
  "actors": [
    {
      "id": "reader",
      "label": "이용자",
      "sub": "대여 신청",
      "role": "person",
      "side": "in",
      "row": 1
    }
  ],
  "flows": [{"id": "apply", "actor": "reader", "direction": "in", "label": "신청서"}]
}
```

Set `form` to `context`. Put senders on the left and receivers on the right. Align their row slots around the system. The exchange name appears next to its arrow. When an actor has two exchanges, its primary arrow is above its return arrow. The central system has numbered capabilities with optional `sub` and `icon`. An actor may supply an optional `icon` and explicit `outside` flag. The generator uses a role icon when none is supplied and defaults system and AI actors on the sides to outside services. Their header shows the outside and role badges together.

| Field | Meaning |
| --- | --- |
| `title`, `caption` | Visible heading and accessible description |
| `lang` | `en` (default) or `ko`, for built-in role labels and column headings |
| `summary` | Optional short content sentence under the complete map; not an instruction for operating the slide |
| `system` | `label`, optional `sub` (purpose) and `icon`; optional `steps` with `id`, `label`, `role`, and optional `sub` and `icon`. The central actor gets the System chip. |
| `actors` | Each `id`, `label`, `sub` (responsibility), `role` (`person`, `ai`, `automatic`, `system`), `side` (`in` / `out`), `row` (1–3). A side/row slot is unique. Optional `icon`, `outside` and evidence fields. The header places the outside badge beside the role. |
| `flows` | Ordered `id`, `actor` (actor ID), `direction` (`in` means actor→system, `out` means system→actor), `label`; optional `async` (boolean), `step` (capability ID), `note` (one short content sentence for its narration frame), and evidence fields. At most one flow per actor/direction; the primary direction must match the actor side. |

Use up to six actors, four capabilities and eleven directed exchanges. Give the label an evidence mark when `verified` is `document` or `assumed` and use `gap` for absent source evidence.

Use either theme with `--steps` or `--step N`. The figure keeps the same outline, rows and connector geometry through the narration. Each frame highlights one exchange, its actor and its named capability. The notes and example alternatives remain available as accessible descriptions. The last frame is the complete map.

[Context example](../assets/context-umbrella.json)

## Data flow

**Minimal JSON**

```json
{
  "form": "data-flow",
  "lang": "ko",
  "title": "색인 생성",
  "summary": "문서에서 색인을 생성",
  "caption": "임베딩 단계가 벡터 색인에 문서 벡터를 씁니다.",
  "cards": [
    {
      "id": "embed",
      "label": "임베딩",
      "col": 0,
      "row": 0,
      "kind": "process",
      "number": 1,
      "work": "문서 임베딩",
      "change": "문서를 벡터로 변환"
    },
    {
      "id": "store",
      "label": "벡터 색인",
      "col": 1,
      "row": 0,
      "kind": "store",
      "contents": ["문서 벡터"],
      "retention": "다음 색인 갱신까지"
    }
  ],
  "links": [{"id": "save", "from": "embed", "to": "store", "kind": "write", "label": "문서 벡터"}]
}
```

Set `form` to `data-flow`. Use panels for trust boundaries and set each card's `kind` to `actor`, `process` or `store`. A process has a unique `number` from 1 through 99, `work` and `change`. A store has a list of `contents` and a `retention` description. Use `pass` for a handoff, `read` from a store and `write` into a store. Give each link the data name in `label`. Both themes place that name in a pill on its line. For a request and response between cards in the same row, set both links' sides to the facing card edges to place them on parallel lines.

[Data flow example](../assets/data-flow-memory.json)
