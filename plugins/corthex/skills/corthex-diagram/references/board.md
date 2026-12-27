# Board figures

## File-access matrix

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
