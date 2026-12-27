# Card forms

Use [form-figure.py](../scripts/form-figure.py) with the shared header fields described in [forms.md](forms.md). Run `--check` on the JSON and `diagram-check.py --require-check` on each rendered SVG. The board is the default. Pass `--theme stage` for the presentation theme.

## Shared card graph

A card has an `id`, `label`, zero-based `col` and `row`, and optional `sub` for a file or implementation name. Use a line `icon`, a semantic `tone`, and a `role` of `person`, `ai`, `automatic` or `system`. A `span` gives the number of columns and rows occupied. Use `gap: true` for missing source evidence and `outside: true` for an external system. Use `key: true` to emphasize a card. A connected set of links with `path: "key"` counts as one highlight. Keep the total at three highlights.

The card's ordered `blocks` contain entries with a `type`.

| Type | Fields |
| --- | --- |
| `list` | `items` contains strings. |
| `values` | `items` contains objects with `label` and `value`. |
| `chips` | `items` contains pill objects with `label` and optional `tone`. |
| `choice` | `items` contains at least two objects with `id` and `label`. Set `active` to one of their IDs. |
| `parts` | `items` contains objects with `id`, `label` and optional `icon`, `tone`, `description`, `sub` and `chips`. |
| `tiles` | `items` contains objects with `icon`, `label` and optional `tone`. |
| `note` | `icon` and `text`. |
| `rows` | `items` contains objects with `label` and optional `id`, `keys` (PK/FK), `key`, and either `detail` or `values` (pill objects). |
| `progress` | `label`, display `value`, and a number from zero to one in `fraction`. Use optional `key` to emphasize the bar. |
| `heading` | `label` for a subsection. |

A link has an `id`, `from`, `to` and a form-specific `kind`. Refer to `card` to use a free side or `card.part` for the center of a named part or row. Supply optional `from_side` and `to_side` to constrain the sides. Named content ports use `left` or `right`. An optional short `label` belongs to the link. A `legend` can name and order used styles using `kind` and `label`.

A card's optional `scope` names a panel. Each panel has an `id` and `label`, and optional `parent`, `icon` and `chips`. Keep scoped cards in adjacent grid cells. Panels fit their members and can nest three levels deep. The layout supports up to 15 cards and 20 connectors.

## System architecture

Set `form` to `architecture`. Include an icon and a role for each card. Use `pass`, `read` and `write` to distinguish forwarding, reading and writing. `block` and `back` are available for restrictions and responses. Place actual module or service names in `sub`. Use the same row span for matching parts across columns and link to a specific part using its ID.

[Architecture example](../assets/architecture-nexus.json)

## Deployment

Set `form` to `deployment`. Nest the device, runtime and service scopes with panel `parent` IDs. Each service card requires `image`, `user`, `memory` and `cpu` strings. An optional `health` describes the service check. Use uppercase variable names in `environment`, `ports` and `volumes`. Ports sit on the entrance edge and volume bindings sit on the other edge. Keep configuration and credential values in the environment or secret store.

`depends_on` contains objects with a service `id` and an optional `condition` label. Each entry produces a dotted startup-order arrow from the prerequisite service to its dependent. The startup dependencies must be acyclic. Regular links use `pass`, `read` or `write`.

[Deployment example](../assets/deployment-nexus.json)

## Classes

Set `form` to `class`. Use `sub` for the defining file and `kind` for `class`, `interface` or `data`. Each `attributes` and `methods` entry has a `label`, `visibility` of `public` or `private`, and a display `type`. Set `more` to count omitted members. List inherited members with their origin when it helps readers.

Use these relationship kinds.

| Kind | Direction and end |
| --- | --- |
| `inherit` | Put the parent in `from` above the child in `to`. A solid line has an outlined triangle at the parent. |
| `implement` | Put the interface in `from` above its implementing class in `to`. A dashed line has an outlined triangle at the interface. |
| `contain` | Put the owner in `from`. A solid line has a filled diamond at the owner. |
| `depend` | Put the dependency's user in `from`. A dotted line has an open arrow at the dependency. |

[Class example](../assets/class-memory.json)
