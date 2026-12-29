"""Screen journeys with browser chrome, action ports and background work."""
from collections import defaultdict
from dataclasses import dataclass, replace
from math import ceil

from .blocks import draw_blocks, measure_blocks
from .draw import boundary_text, pill_width
from .flow_layout import (Edge, accent_cards, align_level_links, channel_ports, draw_flow, draw_flow_label, flow_label_space,
                          flow_header, flow_legend, graph_positions, grid_for, layer_columns, layered_positions,
                          limit_width, make_link,
                          object_record, primary_path, role_icon, snap_row_targets, validate_graph, word)
from .route import LINE_SEPARATION, Cell, Rect, RouteBudget, link_order
from .spec import LayoutError, array, boolean, choice, error, failed, identifier, string, unique
from .theme import BADGE_GAP, BADGE_NAME_GAP, SMALL_PILL_HEIGHT, SMALL_PILL_SIZE, ROLES
from .widths import text_width


DEVICES = {"pc": ("PC", "PC"), "phone": ("Phone", "휴대폰")}
LINK_KINDS = ("pass", "back", "failure")
BUTTONS = ("buttons", {"id": identifier, "label": string}, {"disabled": boolean})
FIELDS = {"kind": choice("screen", "dialog", "process"), "address": string, "sees": array(string),
          "devices": array(choice(*DEVICES), 1), "buttons": array(object_record),
          "notes": array(string), "accent": boolean}
WINDOW_NAME_Y = 41
WINDOW_ADDRESS_Y = 57
WINDOW_TEXT_PAD = 8
PROCESS_HEADER = 54
BUTTON_HEIGHT = 30
BUTTON_GAP = 6


@dataclass(frozen=True)
class View:
    node: dict
    where: str
    process: bool
    width: int
    height: float
    header: float
    blocks: tuple
    ports: dict
    selected: frozenset


def _validate(data, findings):
    validate_graph(data, findings, "screens", "links", {}, FIELDS,
                   {"kind": choice(*LINK_KINDS)}, row_fields=(BUTTONS,), legend_kinds=("key", *LINK_KINDS))
    if failed(findings):
        return
    for i, node in enumerate(data["screens"]):
        where = "screens[{}]".format(i)
        if node.get("kind") == "process":
            if not node.get("role"):
                error(findings, "T1", where + ".role", "name the role carrying out this process")
            if any(field in node for field in ("address", "devices", "sees", "buttons")):
                error(findings, "T1", where, "place screen content on a screen card")
        elif "notes" in node:
            error(findings, "T1", where + ".notes", "use sees for text visible on a screen")
        unique(node.get("devices", ()), findings, where + ".devices")
    by_id = {node["id"]: node for node in data["screens"]}
    for i, link in enumerate(data["links"]):
        source, _, slot = link["from"].partition(".")
        card = by_id[source]
        if card.get("kind") != "process":
            active = {button["id"] for button in card.get("buttons", ()) if not button.get("disabled")}
            if slot not in active:
                error(findings, "T2", "links[{}].from".format(i), "use the ID of an enabled button on the screen")
        if link.get("kind") == "failure" and link.get("path") == "key":
            error(findings, "T4", "links[{}]".format(i), "keep failure links outside the main path")


def _label(data, node):
    return boundary_text(node["label"], node.get("gap"), node.get("outside"), data.get("lang"))


def _view(data, theme, node, i, selected, width=None):
    where = "screens[{}]".format(i)
    process = node.get("kind") == "process"
    pad = theme["card_padding"]
    last_y, last_size = ((WINDOW_ADDRESS_Y, theme["detail_size"]) if node.get("address")
                         else (WINDOW_NAME_Y, theme["name_size"]))
    header = PROCESS_HEADER if process else 2*pad+last_y+ceil(last_size*.55)+WINDOW_TEXT_PAD
    if not process and "sub" not in node:
        chrome = word(data, "Dialog", "대화 창") if node.get("kind") == "dialog" else word(data, "Screen", "화면")
        node = {**node, "sub": chrome}
    rows = [{"label": value} for value in node.get("sees", ())]
    buttons = node.get("buttons", ())
    blocks = [{"type": "rows", "items": rows}] if rows else []
    if node.get("notes"):
        blocks.append({"type": "list", "items": node["notes"]})
    if width is None:
        title = text_width(_label(data, node) if not process else node["label"], theme["name_size"], 600)
        role = node.get("role")
        if role:
            title += pill_width(theme, word(data, *ROLES[role][:2]), SMALL_PILL_SIZE, 600, reserve=True)+BADGE_NAME_GAP
        detail = node.get("sub", "")
        if process:
            detail = boundary_text(detail, node.get("gap"), node.get("outside"), data.get("lang"))
        sub = text_width(detail, theme["detail_size"])
        address = text_width(node.get("address", ""), theme["detail_size"])
        device_space = sum(pill_width(theme, word(data, *DEVICES[device]), SMALL_PILL_SIZE, 600, reserve=True)+BADGE_GAP
                           for device in node.get("devices", ()))
        body = measure_blocks(blocks, theme, where=where + ".content").min_width
        buttons_min = max((text_width(button["label"], 13, 600)+24 for button in buttons), default=0)
        width = limit_width(2*pad+max(title+(42 if process else 22), address+22,
                                      sub+(42 if process else device_space+42), body, buttons_min),
                            212 if process else 276, where)
    body = measure_blocks(blocks, theme, width-2*pad, where=where + ".content")
    first = body.height + (BUTTON_GAP if blocks and buttons else 0)
    ports = {button["id"]: first+j*(BUTTON_HEIGHT+BUTTON_GAP)+BUTTON_HEIGHT/2
             for j, button in enumerate(buttons)}
    last = max(ports.values(), default=0) + BUTTON_HEIGHT/2 if buttons else body.height
    height = header + (last+pad if blocks or buttons else 0)
    return View(node, where, process, width, height, header, tuple(blocks), ports, frozenset(selected))


def _paint(canvas, view, box, key):
    node, t = view.node, canvas.theme
    pad = t["card_padding"]
    left, right = box.left+pad, box.right-pad
    if view.process:
        stroke = t["key_border"] if key and not t["key_radius"] else t["inner_border"]
        halo = t["key_radius"] if key else 0
        outer = box.expand(halo)
        if halo:
            canvas.rect(outer, t["key_border"], radius=19+halo)
        bounds = " ".join(str(v) for v in (outer.left, outer.top, outer.right, outer.bottom))
        canvas.rect(box, t["inner"], stroke, radius=19, obstacle=True, key=node["id"],
                    data_diagram_box=bounds)
        role = node["role"]
        canvas.card_header(box, node["label"], node.get("sub", ""), icon=role_icon(node, "server"),
                           tone=node.get("tone", "gray"), role=role, gap=node.get("gap", False),
                           outside=node.get("outside", False), where=view.where)
    else:
        canvas.card(box, id=node["id"], key=key, gap=node.get("gap", False),
                    outside=node.get("outside", False))
        frame = Rect(left, box.top+pad, right, box.top+view.header-pad)
        canvas.rect(frame, t["inner"], t["inner_border"], radius=8, data_diagram_window_for=node["id"])
        chrome_y = frame.top+13
        canvas.icon(role_icon(node, "window"), frame.left+9, chrome_y-8, 16, stroke=t["sub"])
        badges = frame.right-9
        for device in reversed(node.get("devices", ())):
            badges -= canvas.pill(badges, chrome_y, word(canvas.data, *DEVICES[device]), "info",
                                   size=SMALL_PILL_SIZE, height=SMALL_PILL_HEIGHT, weight=600, anchor="end")+BADGE_GAP
        canvas.text(frame.left+31, chrome_y, node.get("sub", ""), size=t["source_size"], fill=t["sub"],
                    limit=badges-frame.left-31, where=view.where + ".sub")
        canvas.hairline(frame.left, frame.top+26, frame.right)
        name_y = frame.top+WINDOW_NAME_Y
        role_space = canvas.role(frame.right-11, name_y, node["role"])+BADGE_NAME_GAP if node.get("role") else 0
        canvas.text(frame.left+11, name_y, _label(canvas.data, node), size=t["name_size"],
                    weight=600, limit=frame.width-22-role_space, where=view.where + ".label")
        if node.get("address"):
            canvas.add('<g data-diagram-address-for="{}">'.format(node["id"]))
            canvas.text(frame.left+11, frame.top+WINDOW_ADDRESS_Y, node["address"], size=t["detail_size"],
                        fill=t["sub"], limit=frame.width-22, where=view.where + ".address")
            canvas.add("</g>")
    y = box.top + view.header
    if view.blocks:
        body = measure_blocks(view.blocks, t, right-left, where=view.where + ".content")
        draw_blocks(canvas, Rect(left, y, right, y+body.height), body)
    for button in node.get("buttons", ()):
        hot = button["id"] in view.selected
        disabled = button.get("disabled", False)
        cy = y + view.ports[button["id"]]
        rect = Rect(left, cy-BUTTON_HEIGHT/2, right, cy+BUTTON_HEIGHT/2)
        active, active_ink, active_border = t["pill"]["status"]
        canvas.rect(rect, active if hot else "none", active_border if hot else t["sub"],
                    radius=6, stroke_opacity=None if hot else .55, data_diagram_button=button["id"])
        canvas.text(rect.center[0], cy, button["label"], size=13, weight=600, anchor="middle",
                    fill=active_ink if hot else t["sub"] if disabled else t["ink"],
                    limit=rect.width-24, where=view.where + ".buttons")


def _journey_positions(nodes, edges, spine, columns):
    """Give unpinned processes unused seats before opening another row."""
    if not any("col" in node or "row" in node for node in nodes):
        return [layered_positions(nodes, edges, nodes[0]["id"], columns, vertical=direction)
                for direction in (False, True)]
    base = graph_positions(nodes, edges, spine, horizontal=len(spine) <= 3)
    movable = [n for n in nodes if n.get("kind") == "process" and not {"col", "row"} <= n.keys()]
    movable_ids = {n["id"] for n in movable}
    pinned = {id: slot for id, slot in base.items() if id not in movable_ids}
    if not movable or not pinned:
        return [base]
    columns = sorted({col for col, _ in pinned.values()})
    bottom = max(row for _, row in pinned.values())
    rows = {row for _, row in base.values() if row <= bottom}

    def score(positions):
        occupied = set(positions.values())
        cols, used_rows = (len({p[i] for p in occupied}) for i in (0, 1))
        length = 0
        for edge in edges:
            if edge.source not in positions or edge.target not in positions:
                continue
            a, b = positions[edge.source], positions[edge.target]
            length += abs(a[0]-b[0])+abs(a[1]-b[1])
            if a[1] == b[1]:
                length += 2*sum(min(a[0], b[0]) < col < max(a[0], b[0]) and row == a[1]
                                for col, row in occupied)
        return max(row for _, row in occupied)-bottom, cols*used_rows-len(occupied), length

    candidates = [pinned]
    for node in movable:
        choices = []
        for positions in candidates:
            occupied = set(positions.values())
            occupied_rows = {row for _, row in occupied}
            available_rows = sorted(rows | occupied_rows | {max(occupied_rows)+1})
            for row in (node["row"],) if "row" in node else available_rows:
                for col in (node["col"],) if "col" in node else columns:
                    if (col, row) not in occupied:
                        choices.append({**positions, node["id"]: (col, row)})
        if not choices:
            return [base]
        candidates = sorted(choices, key=score)[:6]
    return candidates if base in candidates else [*candidates, base]


def user_flow(data, findings, theme, font):
    _validate(data, findings)
    if failed(findings):
        return None
    data = flow_header(data, "window")
    nodes = data["screens"]
    keys = accent_cards(nodes, findings, "screens")
    if failed(findings):
        return None
    edges, failure, selected = [], set(), {}
    for item in link_order(data["links"], nodes):
        source, _, slot = item["from"].partition(".")
        kind = item.get("kind", "pass")
        label = item.get("label", "")
        if slot:
            selected.setdefault(source, set()).add(slot)
        if kind == "failure":
            failure.add(item["id"])
            kind = "grade"
            label = word(data, "Failed", "실패") + (" · " + label if label else "")
        elif item.get("path") == "key":
            kind = "key"
        edges.append(Edge(item["id"], source, item["to"], kind, slot, label))
    spine = primary_path(nodes, edges, nodes[0]["id"])
    first = {n["id"]: _view(data, theme, n, i, selected.get(n["id"], ())) for i, n in enumerate(nodes)}
    candidates = _journey_positions(nodes, edges, spine,
                                    layer_columns(theme, max(view.width for view in first.values()),
                                                  theme["column_gap"]))
    budget = RouteBudget()
    for attempt, positions in enumerate(candidates):
        last = attempt+1 == len(candidates)
        try:
            with budget.share(len(candidates)-attempt):
                return _draw_journey(data, theme, font, first, edges, failure, selected, positions, keys, budget)
        except LayoutError:
            if last or budget.spent:
                raise


def _draw_journey(data, theme, font, first, edges, failure, selected, positions, keys, budget):
    columns = {col: max(first[id].width for id, pos in positions.items() if pos[0] == col)
               for col, _ in set(positions.values())}
    views = {id: _view(data, theme, view.node, i, selected.get(id, ()),
                       width=view.width if view.process else columns[positions[id][0]])
             for i, (id, view) in enumerate(first.items())}
    links, top_returns = [], False
    index = {item["id"]: i for i, item in enumerate(data["links"])}
    for edge in edges:
        sides = channel_ports(edge, positions)
        origin, target = positions[edge.source], positions[edge.target]
        offset = None
        if edge.row:
            # The facing sides admit a straight run within a row and at most two
            # turns across its gutter, before the router considers detours.
            if origin[1] != target[1]:
                sides = (("bottom",), ("top",)) if origin[1] < target[1] else (("top",), ("bottom",))
            else:
                offset = views[edge.source].header + views[edge.source].ports[edge.row]
                if edge.source in keys:
                    offset += theme["key_radius"]
        elif edge.id in failure and positions[edge.source][1] == positions[edge.target][1]:
            sides = (("top",), ("top",))
            top_returns = True
        elif edge.id in failure and positions[edge.source][1] > positions[edge.target][1]:
            sides = (("top",), ("bottom",))
        label = flow_label_space(theme, edge) if edge.label else None
        if label:
            limit_width(label.width, 0, "links[{}].label".format(index[edge.id]))
        links.append(make_link(edge, sides, theme, offset=offset, label=label))
    legend = flow_legend(data, edges, {"key": ("Main journey", "주 흐름"), "pass": ("Next", "이동"),
                                     "back": ("Return", "돌아감"), "grade": ("Failure", "실패")},
                         aliases={"failure": "grade"})
    cells = [Cell(id, *positions[id], view.width, view.height) for id, view in views.items()]
    top = theme["content_top"] + (56 if top_returns else 0)
    grid = grid_for(data, theme, cells, links, legend, top=top, row_gap=86, spread=0,
                    compact={id for id, v in views.items() if v.process}, center_compact=False)
    grid = _separate_action_ports(grid, links, positions, keys, theme)
    grid = _face_action_ports(grid, links, positions, keys, theme)
    links = _vertical_ports(grid, links, positions, keys, theme)
    links = align_level_links(grid, links, positions, keys, theme)
    links = snap_row_targets(grid, links, keys, theme)

    def paint(canvas, card, box):
        _paint(canvas, views[card], box, card in keys)

    return draw_flow(data, theme, font, grid, links, edges, legend, keys, paint,
                     paint_label=draw_flow_label, card_clearance=24, budget=budget,
                     positions=positions, names={id: view.node["label"] for id, view in views.items()})


def _separate_action_ports(grid, links, positions, keys, theme):
    """Stagger two screens whose opposing button ports have the same height."""
    boxes, seen = dict(grid.boxes), {}
    for link in links:
        start, end = link.start, link.end
        a, b = start.card, end.card
        if start.offset is None or a == b or positions[a][1] != positions[b][1]:
            continue
        halo = theme["key_radius"] if a in keys else 0
        y = boxes[a].top-halo+start.offset
        opposite = seen.get((b, a))
        seen[a, b] = y
        if opposite is None or abs(y-opposite) >= LINE_SEPARATION:
            continue
        box = boxes[a]
        delta = opposite-y+LINE_SEPARATION+1
        boxes[a] = Rect(box.left, box.top+delta, box.right, box.bottom+delta)
    return replace(grid, boxes=boxes, bottom=max(grid.bottom, *(box.bottom for box in boxes.values())))


def _face_action_ports(grid, links, positions, keys, theme):
    """Keep a short destination in the same row and in reach of the button port."""
    incoming = defaultdict(list)
    outgoing = {link.start.card for link in links if link.start.offset is not None}
    row_bottom = defaultdict(float)
    for id, box in grid.boxes.items():
        row = positions[id][1]
        row_bottom[row] = max(row_bottom[row], box.bottom)
    for link in links:
        start, end = link.start, link.end
        a, b = positions[start.card], positions[end.card]
        if start.offset is not None and a[1] == b[1] and end.card not in outgoing:
            halo = theme["key_radius"] if start.card in keys else 0
            incoming[end.card].append(grid.boxes[start.card].top-halo+start.offset)
    boxes = dict(grid.boxes)
    for id, heights in incoming.items():
        box = boxes[id]
        low = max(box.top, max(heights)-box.height+10)
        high = min(row_bottom[positions[id][1]]-box.height, min(heights)-10)
        if box.top < low <= high:
            center = (min(heights)+max(heights))/2
            top = max(low, min(high, center-box.height/2))
            boxes[id] = Rect(box.left, top, box.right, top+box.height)
    return replace(grid, boxes=boxes)


def _vertical_ports(grid, links, positions, keys, theme):
    """Order shared vertical ports by peer position and leave aligned ends free."""
    groups = defaultdict(list)
    for link in links:
        for end, port, peer in (("start", link.start, link.end), ("end", link.end, link.start)):
            if port.sides[0] in ("top", "bottom"):
                groups[port.card, port.sides[0]].append((grid.boxes[peer.card].center[0], link.id, end, port, peer))
    changes = defaultdict(dict)
    for (id, _), group in groups.items():
        halo = theme["key_radius"] if id in keys else 0
        width = grid.boxes[id].width+2*halo
        for i, (_, wire, end, port, peer) in enumerate(sorted(group), 1):
            if len(group) > 1:
                fraction = i/(len(group)+1)
            else:
                a, b = positions[id], positions[peer.card]
                if a[0] == b[0]:
                    continue
                fraction = .25 if b[0] < a[0] else .75
            changes[wire][end] = replace(port, offset=width*fraction, adjustable=True)
    return [replace(link, **changes[link.id]) for link in links]
