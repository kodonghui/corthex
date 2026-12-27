# Tree figures

## Layer stack

Use `form: layers` for a system arranged in dependency bands from top to
bottom. Each crossing carries a number on the connector and an explanation
below the bands. [Search runtime](../assets/layers-runtime.json) uses the
original layer stack fields.

| Field | Content |
| --- | --- |
| Figure | `form`, `title` and accessible `caption` are required. `summary`, `tag`, `badge`, `icon`, `source`, `lang`, `asof` and `public_names` are optional. Give the verification date as `asof`. |
| `layers` | Ordered list of bands, each with a unique `id`, a display `label` and its responsibility or environment as `sub`. |
| `nodes` | Each has a unique `id`, `label`, actual name `sub`, `layer` ID, responsibility `role` and `kind` (`term`, `doc`, `store`, `proc`, `decide`, `llm` or `grade`). Optional `chips` is a list of short strings. |
| Node marks | Optional `actor_role` is `person`, `ai`, `automatic` or `system`. Use `key` for a highlight, `gap` for missing source evidence and `outside` for an explicitly named external boundary. For an illustrative choice, give `example: true` and a one-line `alternative`. |
| `links` | Each joins a `from` and `to` node ID with `kind` `main`, `aux`, `write` or `read`. A write points into a store and a read comes out of one. Optional `label` and `gate` describe the connection. |
| Boundary notes | Give every crossing a unique positive integer `n` and a `note`. Connections inside the same layer omit these fields. |
| Evidence | A node or connection may specify `verified` as `command`, `document` or `assumed`. Name the latter two levels in the label, using “from a document” or “assumed” in English, or “문서 기준” or “추정” in Korean. |

Use up to five layers, five nodes per layer, seven numbered crossings and
three highlighted nodes. The generator measures the content and keeps the
orthogonal connectors clear of cards, labels and each other.
