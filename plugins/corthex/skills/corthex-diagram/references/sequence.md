# Sequence figures

**Minimal JSON**

```json
{
  "form": "sequence",
  "lang": "ko",
  "title": "문서 조회",
  "summary": "요청 뒤 본문 응답",
  "caption": "서버가 문서 요청을 받고 본문을 반환합니다.",
  "actors": [
    {"id": "client", "label": "클라이언트", "role": "system"},
    {"id": "server", "label": "서버", "role": "system"}
  ],
  "messages": [
    {"id": "get", "from": "client", "to": "server", "label": "문서 요청"},
    {"id": "result", "from": "server", "to": "client", "label": "본문", "kind": "back"}
  ]
}
```

Use `"form": "sequence"` for exchanges ordered in time. Supply the [common form fields](cards.md#common-json-fields) and set `lang` to `ko` for Korean labels. [The snapshot push example](../assets/sequence-snapshot.json) traces the worker, hub, NEXUS server and SQLite. Use [form-figure.py](../scripts/form-figure.py) to check the spec and render the SVG with `--theme board` or `--theme stage`. Check the SVG with [diagram-check.py](../scripts/diagram-check.py) using `--require-check`.

| Field | Content |
| --- | --- |
| `actors[]` | Order determines the lifelines from left to right. Each actor needs `id`, `label` and `role` (`person`, `ai`, `automatic` or `system`). Add `sub`, `icon` and `tone` when useful. The role supplies the default icon and a badge beside the name. |
| `messages[]` | Order determines the timeline from top to bottom. Use `id`, `from` and `to` actor IDs, and the visible `label`. Optional `sub` shows the exact endpoint, status or data name below the line. `kind` defaults to `pass` for a request. Use `back` for a response. Set `from` and `to` to the same actor for a self-message. |
| `phases[]` | Optional numbered bands. Give each a `label` and inclusive `from` and `to` message IDs. Supply them in message order with no overlap. Optional `sub` describes the scope. |
| `phases[].kind` | Defaults to `phase`. Use `condition` for a conditional band or `loop` for a repeated band. Put the condition or repeat rule in the band label or subtitle. |
| `phases[].branches[]` | Optional on a condition. Give a `label` and an `at` message ID after the start of that band. The rule above the message marks where the alternate branch begins. |
| `activations[]` | Optional sustained execution bars with `actor`, `from` and `to` message IDs. Execution ranges on the same actor are disjoint. The renderer places short bars at message endpoints outside the supplied ranges. |
| `notes[]` | An annotation card has an `id`, `label`, `actor` ID and an `at` message ID. Add `sub`, `icon`, `tone` and any shared card `blocks`, such as `chips`, `values` and `rows`. |
| `notes[].side`, `notes[].place` | Optional `left` or `right` side of a lifeline. The default is its right side, or left for the last of several actors. Use `place: "side"` for a note beside a message where the gap is free. Notes beneath a message use `place: "after"`, the default. |

Use `key: true` for a highlighted item or `path: "key"` for items on one connected exchange. The canvas width grows with actor names, message labels and cards. A message detail has at least 14 pixels of clearance to the next label and 12 pixels to an annotation card beneath it, including the highlight border. Each arrow ends on an execution bar edge. At a through message, the renderer leaves a break in an intermediate execution bar so the arrow passes only the lifeline. The default title icon is `send`.

See the [connector legend](forms.md#connector-legend) to name the message styles.
