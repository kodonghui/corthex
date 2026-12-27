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

## Sitemap

Use `form: sitemap` for the main navigation between screens. A screen joins
its parent through a shared trunk. Screens using the same site chrome can
sit in a shared panel. See the [NEXUS sitemap](../assets/sitemap-nexus.json).

| Field | Content |
| --- | --- |
| Figure | `title`, `summary` and accessible `caption` are required. `tag`, `badge`, `icon`, `source`, `lang`, `asof` and `public_names` are optional. |
| `screens` | Each screen gives its unique `id`, display `label`, site-relative `path` beginning with `/`, `access`, `status` and a list of `sections` in screen order. A section gives a `label` and optional line `icon`. A string section uses the list icon. |
| Screen relationships | `parent` is the ID of its parent screen. Omit it for a root. Each deepest branch runs straight from its parent. Other siblings sit below it in input order. Use optional `shell` to refer to shared chrome and `key: true` to highlight up to three screens. |
| `shells` | Optional list of shared chrome records with a unique `id`, a `label` and optional `sub` describing what is shared. Their screens must form groups whose panels fit without covering other screens. |

Every parent chain must reach a root. Columns grow with the measured screen
content. Sibling subtrees reserve their own rows so a deep branch does not
push lines through another screen. A shell header shows access or status
shared by a majority of its screens. A screen still shows its own exceptions.
A leaf with a vacant column beside it can span two columns and show paired
screen sections.

## Mind map

Use `form: mindmap` to group related items around a topic. The
[figure catalog](../assets/mindmap-forms.json) groups 24 figures into their
six layouts and a branch for principle diagrams.

| Field | Content |
| --- | --- |
| Figure | Required `title`, `summary` and accessible `caption`. Optional `tag`, `badge`, `icon`, `source`, `lang`, `asof` and `public_names`. |
| `display` | One style for all branch items. Use `chips` for short labels or `list` for lines of text. The default is `list`. For older input, the first branch with a `display` sets the default. |
| `topic` | A card with `id`, `label`, and a description as `sub`, content `blocks` or both. Optional `icon`, `tone` and `role` customize its header. |
| `branches` | One or more branches with unique `id`, `label` and a nonempty list of `items` as strings. The item count appears on each branch card. |
| Branch appearance | Optional `sub` adds context. Branch icons and tints are assigned by default. Override them with `icon` and `tone` (`blue`, `green`, `teal`, `orange`, `violet`, `pink` or `gray`). |

Branches are distributed across the two sides by their measured card heights.
Within each side they follow their input order. Both trunks start at the
vertical midpoint of the topic card.
