"""Measured card placement, validation and routing shared by flow forms."""
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, replace
from math import ceil

from .blocks import measure_card
from .draw import (Canvas, boundary_text, connector_legend, footer_width, header_width, label_space,
                   pill_width)
from .icons import ICONS
from .route import (SIDES, Cell, Grid, LineLabel, Link, Port, Rect, RouteBudget, RouteError, RoutingSpace,
                    layout_grid, link_order, route, size_side_ports)
from .spec import (WidthError, accepts, array, boolean, check_key_budget, choice, endpoint, error, failed,
                   form_fields, identifier, integer, localized as word, record, string, unique)
from .theme import ROLE_ICONS, LINE_LABELS, ROLES, WIDTHS, WIRE_PILL_HEIGHT, WIRE_PILL_PADDING
from .widths import text_width


CARD_FIELDS = {
    "sub": string, "icon": choice(*ICONS),
    "tone": choice("green", "pink", "orange", "blue", "violet", "gray"), "role": choice(*ROLES),
    "col": integer, "row": integer, "key": boolean, "gap": boolean, "outside": boolean,
}
WIRES = tuple(kind for kind in LINE_LABELS if kind != "key")
EDGE_FIELDS = {"kind": choice(*WIRES), "path": choice("key"), "label": string}
MAX_CARD_WIDTH = 480


@dataclass(frozen=True)
class Edge:
    id: str
    source: str
    target: str
    kind: str = "pass"
    row: str = ""
    label: str = ""
    detail: str = ""


@accepts("an object")
def object_record(value):
    return isinstance(value, dict)


def role_icon(card, fallback):
    return card.get("icon", ROLE_ICONS.get(card.get("role"), fallback))


def accent_cards(cards, findings, where):
    ids = {card["id"] for card in cards if card.get("accent")}
    if 3*len(ids) > len(cards):
        error(findings, "T4", where, "use accent borders on at most one third of the cards")
    return ids


def flow_header(data, icon):
    return {**data, "icon": data.get("icon", icon)}


def io_blocks(data, inputs, outputs):
    """Use the same input and output rows on process cards and route stations."""
    rows = [{"label": label, "value": value}
            for label, values in ((word(data, "Input", "입력"), inputs),
                                  (word(data, "Output", "출력"), outputs))
            for value in values]
    return [{"type": "values", "items": rows}] if rows else []


def validate_graph(data, findings, cards, edges, card_required, card_options, edge_options,
                   *, row_fields=(), allow_labels=True, edge_required=None, legend_kinds=tuple(LINE_LABELS)):
    """Validate graph records and references before any geometry is computed."""
    form_fields(data, findings, {cards: array(object_record, 1), edges: array(object_record)},
                legend_kinds=legend_kinds)
    for i, node in enumerate(data.get(cards, ()) if isinstance(data.get(cards), list) else ()):
        where = "{}[{}]".format(cards, i)
        record(node, where, findings, {"id": identifier, "label": string, **card_required},
               {**CARD_FIELDS, **card_options})
        if not isinstance(node, dict):
            continue
        for field, required, optional in row_fields:
            if isinstance(node.get(field), list):
                for j, item in enumerate(node[field]):
                    record(item, "{}.{}[{}]".format(where, field, j), findings, required, optional)
    options = dict(EDGE_FIELDS, **edge_options)
    if not allow_labels:
        options.pop("label")
    for i, edge in enumerate(data.get(edges, ()) if isinstance(data.get(edges), list) else ()):
        record(edge, "{}[{}]".format(edges, i), findings, {
            "id": identifier, "from": endpoint, "to": identifier, **(edge_required or {}),
        }, options)
    if failed(findings):
        return
    unique([n["id"] for n in data[cards]], findings, cards)
    unique([e["id"] for e in data[edges]], findings, edges)
    by_id = {n["id"]: n for n in data[cards]}
    ports = {}
    for i, node in enumerate(data[cards]):
        rows = [item["id"] for field, _, _ in row_fields for item in node.get(field, ())]
        unique(rows, findings, "{}[{}] port IDs".format(cards, i))
        ports[node["id"]] = set(rows)
    used_ports = set()
    for i, edge in enumerate(data[edges]):
        source, _, slot = edge["from"].partition(".")
        target = edge["to"]
        where = "{}[{}]".format(edges, i)
        if source not in by_id:
            error(findings, "T2", where + ".from", "name an existing card ID")
        elif slot and slot not in ports[source]:
            error(findings, "T2", where + ".from", "name an existing row ID")
        if target not in by_id:
            error(findings, "T2", where + ".to", "name an existing card ID")
        if slot and edge["from"] in used_ports:
            error(findings, "T2", where + ".from", "give each outgoing link its own row port")
        used_ports.add(edge["from"])
    check_key_budget([*data[cards], *data[edges]], findings, cards)
    marked = [e for e in data[edges] if e.get("path") == "key"]
    if marked:
        check_path(marked, edges, findings)


def check_path(marked, where, findings):
    pairs = [(e["from"].split(".")[0], e["to"]) for e in marked]
    forward = dict(pairs)
    targets = {target for _, target in pairs}
    roots = forward.keys() - targets
    if len(roots) == 1 and len(forward) == len(targets) == len(pairs):
        current = next(iter(roots))
        for _ in pairs:
            current = forward.get(current)
        if current is not None and current not in forward:
            return
    error(findings, "T4", where, "join highlighted links into one directed path")


def edges_from(records, cards):
    for item in link_order(records, cards):
        source, _, row = item["from"].partition(".")
        kind = "key" if item.get("path") == "key" else item.get("kind", "pass")
        yield Edge(item["id"], source, item["to"], kind, row, item.get("label", ""))


def primary_path(nodes, edges, start):
    """Follow the marked path first and then the link to the next card in input order."""
    order = {node["id"]: i for i, node in enumerate(nodes)}
    outgoing = defaultdict(list)
    for edge in edges:
        if edge.kind != "back":
            outgoing[edge.source].append(edge)
    path = []
    while start is not None:
        path.append(start)
        next_edge = next((e for e in outgoing[start] if e.kind == "key" and e.target not in path), None)
        if next_edge is None:
            next_edge = next((e for e in outgoing[start] if order[e.target] > order[start] and
                              e.target not in path and e.kind not in ("block", "grade")), None)
        start = next_edge.target if next_edge else None
    return path


def graph_positions(nodes, edges, spine, *, horizontal=False):
    """Place the main run first and put each side run next to its point of departure."""
    by_id = {node["id"]: node for node in nodes}
    positions = {n["id"]: (n["col"], n["row"]) for n in nodes if "col" in n and "row" in n}
    occupied = set(positions.values())

    def place(card, along, across):
        if card in positions:
            return
        current = by_id[card]
        pos = (along, across) if horizontal else (across, along)
        col, row = current.get("col", pos[0]), current.get("row", pos[1])
        while (col, row) in occupied:
            if "col" in current or ("row" not in current and not horizontal):
                row += 1
            else:
                col += 1
        positions[card] = (col, row)
        occupied.add((col, row))

    for i, card in enumerate(spine):
        place(card, i, 0)
    outgoing = defaultdict(list)
    for edge in edges:
        outgoing[edge.source].append(edge.target)
    pending = deque(dict.fromkeys([*spine, *positions]))

    def visit():
        while pending:
            card = pending.popleft()
            col, row = positions[card]
            along, across = (col, row) if horizontal else (row, col)
            for target in outgoing[card]:
                if target not in positions:
                    place(target, along if card in spine else along + 1, across + int(card in spine))
                    pending.append(target)

    visit()
    for node in nodes:
        card = node["id"]
        if card not in positions:
            along = max((p[int(not horizontal)] for p in positions.values()), default=-1) + 1
            place(card, along, 0)
            pending.append(card)
            visit()
    return positions


def layer_columns(theme, card_width, gap):
    """Number of measured columns that fit when laying out an unplaced flow."""
    available = max(WIDTHS)-2*theme["margin"]
    return max(1, int((available+gap)//(card_width+gap)))


def layered_positions(nodes, edges, start, columns, *, vertical=False):
    """Group unplaced cards by hop distance and order siblings around their parent."""
    outgoing = defaultdict(list)
    for edge in edges:
        outgoing[edge.source].append(edge.target)
    layers = []
    parent = {}
    for root in dict.fromkeys((start, *(node["id"] for node in nodes))):
        if root in parent:
            continue
        parent[root] = None
        queue = deque((root,))
        while queue:
            layer = list(queue)
            queue.clear()
            layers.append(layer)
            for card in layer:
                for target in outgoing[card]:
                    if target not in parent:
                        parent[target] = card
                        queue.append(target)

    def arrange(layer, prior):
        groups = defaultdict(list)
        for id in layer:
            groups[prior.get(parent[id], 0)].append(id)
        slots = {}
        occupied = set()
        for center, siblings in sorted(groups.items()):
            for i, id in enumerate(siblings):
                # Aim one sibling at its parent's row and balance the others.
                offset = (i+1)//2 if i % 2 else -(i//2)
                desired = center+offset
                choices = (desired, *(n for distance in range(1, len(layer)+1)
                                      for n in (desired+distance, desired-distance)))
                slot = next(n for n in choices if n not in occupied)
                slots[id] = slot
                occupied.add(slot)
        return slots

    result = {}
    if vertical:
        row, previous = 0, {}
        for layer in layers:
            slots = arrange(layer, previous)
            for i, id in enumerate(sorted(slots, key=slots.get)):
                col = i % columns
                result[id] = (col if (i//columns)%2 == 0 else columns-col-1, row+i//columns)
            row += (len(slots)+columns-1)//columns
            previous = {id: result[id][0] for id in layer}
    else:
        row = 0
        for first in range(0, len(layers), columns):
            band, previous = {}, {}
            for column, layer in enumerate(layers[first:first+columns]):
                previous = arrange(layer, previous)
                col = column if (first//columns)%2 == 0 else columns-column-1
                band.update({id: (col, slot) for id, slot in previous.items()})
            top = min(slot for _, slot in band.values())
            result.update({id: (col, row+slot-top) for id, (col, slot) in band.items()})
            row += max(slot for _, slot in band.values())-top+1
    return result


def card_width(data, theme, node, where, *, icon=None, right=0, body=0, minimum=0):
    pad = theme["card_padding"]
    title = text_width(node["label"], theme["name_size"], 600)
    role = node.get("role")
    if role:
        title += ceil(text_width(word(data, *ROLES[role][:2]), 11, 600) +
                      2 * theme["pill_padding"]) + 6
    sub = boundary_text(node.get("sub", ""), node.get("gap"), node.get("outside"), data.get("lang"))
    width = max(body, 2 * pad + right + max(title, text_width(sub, theme["detail_size"])) +
                (theme["badge_size"] + 10 if icon else 0))
    return limit_width(width, minimum or theme["card_min_width"], where)


def limit_width(width, minimum, where):
    limit = MAX_CARD_WIDTH
    if width > limit:
        raise WidthError("{} exceeds its available card width by {:.1f} px".format(where, width - limit))
    return max(minimum, ceil(width))


def measured_cards(data, theme, cards, positions, where, *, minimum=None, equal_width=False, width=None,
                   single_line=True):
    """Measure content once at the minimum and again at its column's width."""
    language = data.get("lang", "en")
    widths = defaultdict(int)
    paths = {card["id"]: "{}[{}]".format(where, i) for i, card in enumerate(cards)}
    if width is None:
        for card in cards:
            id = card["id"]
            col, _ = positions[id]
            size = measure_card(card, theme, lang=language, min_width=minimum,
                                where=paths[id], single_line=single_line)
            widths[col] = max(widths[col], limit_width(size.min_width, 0, paths[id]))
        if equal_width:
            width = max(widths.values())
    layouts, cells = {}, []
    for card in cards:
        id = card["id"]
        col, row = positions[id]
        size = measure_card(card, theme, width if width is not None else widths[col], lang=language, where=paths[id],
                            min_width=minimum, single_line=single_line)
        layouts[id] = size
        cells.append(Cell(id, col, row, size.width, size.height))
    return layouts, cells


def channel_ports(edge, positions, *, return_side=None):
    """Choose facing edges for forward flow and outward edges for returns."""
    a, b = positions[edge.source], positions[edge.target]
    if a == b:
        return ("right",), ("right",)
    if return_side:
        return (return_side,), (return_side,)
    if a[0] == b[0]:
        return (("bottom",), ("top",)) if a[1] < b[1] else (("top",), ("bottom",))
    return (("right",), ("left",)) if a[0] < b[0] else (("left",), ("right",))


def make_link(edge, sides, theme, *, offset=None, end_offset=None, label=None):
    source, target = sides
    if edge.label and label is None:
        label = label_space(theme, edge.label)
    return Link(edge.id, Port(edge.source, source, offset), Port(edge.target, target, end_offset),
                label, (edge.kind, edge.label, edge.detail))


def flow_label_space(theme, edge):
    chip = pill_width(theme, edge.label, theme["line_label_size"], 600, WIRE_PILL_PADDING, reserve=True)
    note = text_width(edge.detail, theme["detail_size"])
    across = (chip/2, chip/2+(10+note if edge.detail else 0), WIRE_PILL_HEIGHT)
    return LineLabel(max(chip, note), WIRE_PILL_HEIGHT+(18 if edge.detail else 0),
                     rise=-9 if edge.detail else 0, visible=theme["line_space"]+4,
                     vertical=across, card_gap=16)


def draw_flow_label(canvas, edge, wire):
    """Keep the event pill on its wire and its guard in the reserved space."""
    if not edge.label:
        return
    t = canvas.theme
    size = t["line_label_size"]
    width = pill_width(t, edge.label, size, 600, WIRE_PILL_PADDING, reserve=True)
    bounds = wire.label
    x = bounds.left+width/2 if wire.vertical_label else bounds.center[0]
    half_height = WIRE_PILL_HEIGHT/2
    y = bounds.top+half_height
    box = Rect(x-width/2, bounds.top, x+width/2, bounds.top+WIRE_PILL_HEIGHT)
    if t["label_on_line"]:
        fill, ink, border = t["wire_pill"][edge.kind]
    else:
        tone = {"key": "key", "read": "info", "block": "bad"}.get(edge.kind, "off")
        fill, ink, border = t["pill"][tone]
    owner = ' data-diagram-label-for="wire-{}"'.format(edge.id) if wire.on_line else ""
    canvas.add('<g id="label-wire-{}"{}>'.format(edge.id, owner), "labels")
    canvas.rect(box, fill, border, radius=half_height, obstacle=True, layer="labels")
    canvas.text(x, y, edge.label, size=size, weight=600, fill=ink, anchor="middle",
                limit=width-16, where="link label", layer="labels")
    canvas.add("</g>", "labels")
    if edge.detail:
        ink = t["sub"] if t["name"] == "board" else t["on_background"]
        if wire.vertical_label:
            canvas.text(box.right+10, y, edge.detail, size=t["detail_size"], fill=ink,
                        limit=bounds.right-box.right-10, where="link condition", layer="labels")
        else:
            canvas.text(x, bounds.bottom-8, edge.detail, size=t["detail_size"], fill=ink,
                        anchor="middle", limit=bounds.width, where="link condition", layer="labels")


def flow_legend(data, edges, names, *, aliases=None):
    return connector_legend(data, (edge.kind for edge in edges),
                            {kind: word(data, *labels) for kind, labels in names.items()}, aliases=aliases)


def grid_for(data, theme, cells, links, legend, *, compact=(), top=None, margin=None,
             column_gap=None, row_gap=None, row_center=False, equal_height=False, spread=80,
             center_compact=True):
    """Give column peers matching widths and center short end caps in their cells."""
    margin = theme["margin"] if margin is None else margin
    top = theme["content_top"] if top is None else top
    cells = size_side_ports(cells, links)
    columns, rows = defaultdict(int), defaultdict(int)
    for cell in cells:
        columns[cell.col] = max(columns[cell.col], cell.width)
        rows[cell.row] = max(rows[cell.row], cell.height)
    regular = [Cell(c.id, c.col, c.row, columns[c.col], c.height) for c in cells]
    gaps = {"column_gap": column_gap or theme["column_gap"],
            "row_gap": row_gap or theme["row_gap"], "track_gap": theme["track_gap"]}
    min_width = max(header_width(data, theme), footer_width(data, theme, legend))
    grid = layout_grid(regular, links, top=top, margin=margin, widths=WIDTHS,
                       min_width=min_width, stretch=False, **gaps)
    available = grid.width - margin - max(box.right for box in grid.boxes.values())
    available_per_column = max(0, int(available / len(columns)))
    grow = available_per_column if spread is None else min(spread, available_per_column)
    if grow:
        regular = [Cell(c.id, c.col, c.row, c.width+grow, c.height) for c in regular]
        grid = layout_grid(regular, links, top=top, margin=margin, widths=(grid.width,),
                           min_width=min_width, stretch=False, **gaps)
    shift = (grid.width - margin - max(box.right for box in grid.boxes.values())) / 2
    boxes = {}
    for cell in cells:
        box = grid.boxes[cell.id]
        width = cell.width if cell.id in compact else columns[cell.col] + grow
        x = box.center[0] + shift
        y = box.top + ((rows[cell.row] - cell.height) / 2
                       if row_center or (center_compact and cell.id in compact) else 0)
        height = rows[cell.row] if equal_height else cell.height
        boxes[cell.id] = Rect(x-width/2, y, x+width/2, y+height)
    return Grid(boxes, grid.width, grid.bottom, tuple(x+shift for x in grid.tracks_x), grid.tracks_y)


def pack_columns(grid, positions, top, gap, fixed=()):
    """Space each column by its own card heights on an automatic layout."""
    columns = defaultdict(list)
    for card, (col, row) in positions.items():
        columns[col].append((row, card))
    boxes = dict(grid.boxes)
    tracks_y = list(grid.tracks_y)
    for cards in columns.values():
        if any(card in fixed for _, card in cards):
            continue
        y = top
        for _, card in sorted(cards):
            box = boxes[card]
            boxes[card] = Rect(box.left, y, box.right, y+box.height)
            y += box.height + gap
            tracks_y.append(y-gap/2)
    return Grid(boxes, grid.width, max(box.bottom for box in boxes.values()),
                grid.tracks_x, tuple(sorted(set(tracks_y))))


def align_branches(grid, positions, origins, top, gap):
    """Pack side cards around their source rows without changing the main column."""
    columns = defaultdict(list)
    for card, (col, _) in positions.items():
        columns[col].append(card)
    boxes = dict(grid.boxes)
    for cards in columns.values():
        if any(card not in origins for card in cards):
            continue
        groups = defaultdict(list)
        for card in cards:
            source, offset, depth = origins[card]
            groups[source].append((offset, depth, card))
        floor = top
        for source in sorted(groups, key=lambda name: boxes[name].top):
            ordered = sorted(groups[source])
            if any(depth for _, depth, _ in ordered):
                height = boxes[ordered[0][2]].height
                center = boxes[source].top + ordered[0][0]
            else:
                height = sum(boxes[card].height for _, _, card in ordered) + gap*(len(ordered)-1)
                center = boxes[source].top + (ordered[0][0]+ordered[-1][0])/2
            y = max(floor, center-height/2)
            for _, _, card in ordered:
                box = boxes[card]
                boxes[card] = Rect(box.left, y, box.right, y+box.height)
                y += box.height + gap
            floor = y
    return Grid(boxes, grid.width, max(b.bottom for b in boxes.values()), grid.tracks_x, grid.tracks_y)


def snap_row_targets(grid, links, keys, theme):
    """Align a free target port to its row source when the two nearly line up."""
    targets = Counter(link.end.card for link in links)
    horizontal = (("left",), ("right",))
    aligned = []
    for link in links:
        start, end = link.start, link.end
        if (start.offset is not None and end.offset is None and targets[end.card] == 1 and
                start.sides in horizontal and end.sides in horizontal and start.sides != end.sides):
            a, b = grid.boxes[start.card], grid.boxes[end.card]
            halo = theme["key_radius"]
            y = a.top - (halo if start.card in keys else 0) + start.offset
            if abs(b.center[1]-y) < 20 and b.top+14 <= y <= b.bottom-14:
                offset = y - b.top + (halo if end.card in keys else 0)
                link = replace(link, end=replace(end, offset=offset, adjustable=True))
        aligned.append(link)
    return aligned


def align_level_links(grid, links, positions, keys, theme):
    """Give facing ports in the same row a common y, including paired arrows."""
    pairs, automatic = defaultdict(list), defaultdict(list)
    horizontal = ("left", "right")
    boxes = {id: box.expand(theme["key_radius"]) if id in keys else box
             for id, box in grid.boxes.items()}
    for link in links:
        a, b = link.start, link.end
        if (a.card != b.card and positions[a.card][1] == positions[b.card][1] and
                len(a.sides) == len(b.sides) == 1 and a.sides[0] in horizontal and
                b.sides[0] in horizontal and a.offset is None and b.offset is None):
            pairs[tuple(sorted((a.card, b.card)))].append(link)
        else:
            for port in (a, b):
                for side in port.sides:
                    if side in horizontal:
                        automatic[port.card, side].append(port.offset)
    tracks = defaultdict(list)
    for key, ports in automatic.items():
        box = boxes[key[0]]
        tracks[key] = [box.top+(offset if offset is not None else box.height*(i+1)/(len(ports)+1))
                       for i, offset in enumerate(ports)]
    aligned = {}
    for (a, b), group in pairs.items():
        left, right = boxes[a], boxes[b]
        low, high = max(left.top, right.top)+12, min(left.bottom, right.bottom)-12
        for i, link in enumerate(group):
            a_side = (link.start.card, link.start.sides[0])
            b_side = (link.end.card, link.end.sides[0])
            avoid = tracks[a_side]+tracks[b_side]
            center = low+(high-low)*(i+1)/(len(group)+1)
            label = link.label
            above = max(20, label.height/2+label.rise+9) if label else 20
            below = max(20, label.height/2-label.rise+9) if label else 20
            choices = [center, low, high, *(y+delta for y in avoid for delta in (-below, above))]
            possible = [y for y in choices if low <= y <= high and
                        all(y-p >= above or p-y >= below for p in avoid)]
            if possible:
                y = min(possible, key=lambda p: (abs(center-p), p))
                tracks[a_side].append(y)
                tracks[b_side].append(y)
                start = replace(link.start, offset=y-boxes[link.start.card].top, adjustable=True)
                end = replace(link.end, offset=y-boxes[link.end.card].top, adjustable=True)
                aligned[link.id] = replace(link, start=start, end=end)
    return [aligned.get(link.id, link) for link in links]


def _route_flow(grid, links, keys, theme, budget, panels, obstacles, card_clearance, positions, names):
    def attempt(grid, links, priority=None):
        bounds = Rect(theme["board_inset"]+5, theme["content_top"]-19,
                      grid.width-theme["board_inset"]-5, grid.bottom+22)
        boxes = {card: box.expand(theme["key_radius"]) if card in keys else box
                 for card, box in grid.boxes.items()}
        return route(boxes, links, bounds=bounds, obstacles=obstacles, tracks_x=grid.tracks_x,
                     tracks_y=grid.tracks_y, radius=theme["wire_radius"], head=theme["arrow_length"],
                     port=theme["port_radius"], budget=budget, panels=panels, card_clearance=card_clearance,
                     names=names, priority=priority)

    try:
        with budget.share(7):
            return grid, attempt(grid, links)
    except RouteError as exc:
        if positions is None or panels or obstacles:
            raise
        failure = exc

    space = RoutingSpace([Cell(id, *positions[id], box.width, box.height) for id, box in grid.boxes.items()])
    for retry in range(6):
        if budget.spent:
            break
        if retry:
            space.widen(failure, links)
        candidate = space.adjust(grid) if retry else grid
        if candidate.width > 1920:
            break
        # Explicit button and decision ports stay on their axis. A free
        # terminal can go around a competing route on an adjacent face.
        flexible = [replace(link, start=_open_sides(link.start), end=_open_sides(link.end)) for link in links]
        try:
            with budget.share(6-retry):
                return candidate, attempt(candidate, flexible, failure.link_id)
        except RouteError as exc:
            failure = exc
    raise failure


def _open_sides(port):
    if port.offset is None or port.adjustable:
        return replace(port, sides=tuple(dict.fromkeys(port.sides+SIDES)), offset=None)
    if port.sides in (("left",), ("right",)):
        return replace(port, sides=("left", "right"))
    return port


def draw_flow(data, theme, font, grid, links, edges, legend, keys, paint,
              *, panels=(), obstacles=(), paint_panels=None, paint_label=None, budget=None,
              card_clearance=0, routes=None, positions=None, names=None):
    """Route against painted cards and then draw cards, connectors and the source."""
    if routes is None:
        grid, routes = _route_flow(grid, links, keys, theme, budget or RouteBudget(), panels, obstacles,
                                  card_clearance, positions, names)
    footer_y = grid.bottom + 36
    source_ink = theme["sub"] if theme["name"] == "board" else theme["on_background"]
    canvas = Canvas(data, {**theme, "source": source_ink}, grid.width,
                    grid.bottom + theme["footer_space"], font)
    for panel in panels:
        canvas.panel(panel)
    if paint_panels:
        paint_panels(canvas)
    for card, box in grid.boxes.items():
        paint(canvas, card, box)
    for edge in edges:
        wire = routes[edge.id]
        canvas.wire(edge.id, wire.points, edge.kind)
        if paint_label:
            paint_label(canvas, edge, wire)
        elif edge.label:
            canvas.wire_label(edge.id, wire.label, edge.label, edge.kind, on_line=wire.on_line)
    canvas.frame_routes(routes.values())
    canvas.footer(footer_y, legend)
    return canvas
