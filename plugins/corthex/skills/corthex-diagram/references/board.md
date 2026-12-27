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
