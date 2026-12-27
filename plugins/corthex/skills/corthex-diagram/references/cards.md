# Card forms

Use [form-figure.py](../scripts/form-figure.py) with the shared header fields described in [forms.md](forms.md). Run `--check` on the JSON and `diagram-check.py --require-check` on each rendered SVG. The board is the default. Pass `--theme stage` for the presentation theme.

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

A link has an `id`, `from`, `to` and a form-specific `kind`. Refer to `card` to use a free side or `card.part` for the center of a named part or row. Supply optional `from_side` and `to_side` to constrain the sides. Named content ports use `left` or `right`. An optional short `label` belongs to the link. A `legend` can name and order used styles using `kind` and `label`.

A card's optional `align` names another card's content port, such as `backup.copy`, to set its vertical center. Use `below` to stack a card beneath one in an earlier row of the same column. A card's optional `scope` names a panel. Each panel has an `id` and `label`, and optional `parent`, `icon` and `chips`. Keep scoped cards in adjacent grid cells. Panels fit their members and can nest three levels deep. The layout supports up to 15 cards and 20 connectors.

## System architecture

Set `form` to `architecture`. Include an icon and a role for each card. Use `pass`, `read` and `write` to distinguish forwarding, reading and writing. `block` and `back` are available for restrictions and responses. Place actual module or service names in `sub`. Use the same row span for matching parts across columns and link to a specific part using its ID. When a card and a facing part overlap vertically by at least 32 px, their ports can use a shared height for a straight connector.

[Architecture example](../assets/architecture-nexus.json)

## Deployment

Set `form` to `deployment`. Use panels for the device and Docker boundary. A card's `kind` is `external`, `service` or `folder`. A service requires `image`, `user`, `memory` and `cpu` strings. Its optional `health` describes the service check. Use uppercase variable names in `environment`. Put the port name on the incoming network link. A horizontal ingress label sits between the outside card and the first panel boundary with at least 8 px of clearance on each side. Keep configuration and credential values in the environment or secret store.

Each `mounts` entry has an `id`, a container path in `label`, the ID of a `folder` card, and optional `read_only`. The volume row connects to that folder using the corresponding read or write style. For a folder directly below a service, set `from_side: "bottom"` on the mount. The connector runs from the bottom of the service to the top of the folder. `depends_on` contains objects with a service `id` and an optional `condition` label. A dotted arrow from each prerequisite to its dependent shows startup order. Startup dependencies must be acyclic. Add network requests as `pass` links.

[Deployment example](../assets/deployment-nexus.json)

## Classes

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

Set `form` to `context` and use the existing `system`, `actors` and `flows` fields described in [forms.md](forms.md#4-system-context-form). The same actor side, row, primary exchange and evidence rules apply. The exchange name appears next to its arrow. When an actor has two exchanges, its primary arrow is above its return arrow. The central system has numbered capabilities with optional `sub` and `icon`. An actor may supply an optional `icon` and explicit `outside` flag. The generator uses a role icon when none is supplied and defaults system and AI actors on the sides to outside services. Their header shows the outside and role badges together.

Use either theme with `--steps` or `--step N`. The figure keeps the same outline, rows and connector geometry through the narration. Each frame highlights one exchange, its actor and its named capability. The notes and example alternatives remain available as accessible descriptions. The last frame is the complete map.

[Context example](../assets/context-umbrella.json)

## Data flow

Set `form` to `data-flow`. Use panels for trust boundaries and set each card's `kind` to `actor`, `process` or `store`. A process has a unique `number` from 1 through 99, `work` and `change`. A store has a list of `contents` and a `retention` description. Use `pass` for a handoff, `read` from a store and `write` into a store. Give each link the data name in `label`. Both themes place that name in a pill on its line. For a request and response between cards in the same row, set both links' sides to the facing card edges to place them on parallel lines.

[Data flow example](../assets/data-flow-memory.json)
