"""Screen journeys with browser chrome, action ports and background work."""
from dataclasses import dataclass

from .blocks import draw_blocks, measure_blocks
from .draw import boundary_text, pill_width
from .flow_layout import (Edge, channel_ports, draw_flow, draw_flow_label, flow_label_space,
                          flow_header, flow_legend, graph_positions, grid_for, limit_width, make_link,
                          object_record, primary_path, role_icon, snap_row_targets, validate_graph, word)
from .route import Cell, Grid, Rect
from .spec import array, boolean, choice, error, failed, identifier, string, unique
from .theme import ROLES
from .widths import text_width


DEVICES = {"pc": ("PC", "PC"), "phone": ("Phone", "휴대폰")}
BUTTONS = ("buttons", {"id": identifier, "label": string}, {"disabled": boolean})
FIELDS = {"kind": choice("screen", "dialog", "process"), "address": string, "sees": array(string),
          "devices": array(choice(*DEVICES), 1), "buttons": array(object_record),
          "notes": array(string)}
SCREEN_HEADER = 88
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
    blocks: tuple
    ports: dict
    selected: frozenset


def _validate(data, findings):
    validate_graph(data, findings, "screens", "links", {}, FIELDS,
                   {"kind": choice("pass", "back", "failure")}, row_fields=(BUTTONS,))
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
    header = PROCESS_HEADER if process else SCREEN_HEADER
    pad = theme["card_padding"]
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
            title += pill_width(theme, word(data, *ROLES[role][:2]), 11, 600, reserve=True)+8
        detail = node.get("sub", "")
        if process:
            detail = boundary_text(detail, node.get("gap"), node.get("outside"), data.get("lang"))
        sub = text_width(detail, theme["detail_size"])
        address = text_width(node.get("address", ""), theme["detail_size"])
        device_space = sum(pill_width(theme, word(data, *DEVICES[device]), 11, 600, reserve=True)+6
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
    return View(node, where, process, width, height, tuple(blocks), ports, frozenset(selected))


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
        y = box.top + PROCESS_HEADER
    else:
        canvas.card(box, id=node["id"], key=key, gap=node.get("gap", False),
                    outside=node.get("outside", False))
        frame = Rect(left, box.top+pad, right, box.top+SCREEN_HEADER-pad)
        canvas.inner(frame)
        chrome_y = frame.top+13
        canvas.icon(role_icon(node, "window"), frame.left+9, chrome_y-8, 16, stroke=t["sub"])
        badges = frame.right-9
        for device in reversed(node.get("devices", ())):
            badges -= canvas.pill(badges, chrome_y, word(canvas.data, *DEVICES[device]), "info",
                                   size=11, height=18, weight=600, anchor="end")+6
        canvas.text(frame.left+31, chrome_y, node.get("sub", ""), size=11.5, fill=t["sub"],
                    limit=badges-frame.left-31, where=view.where + ".sub")
        canvas.hairline(frame.left, frame.top+26, frame.right)
        name_y = frame.top+41
        role_space = canvas.role(frame.right-11, name_y, node["role"])+8 if node.get("role") else 0
        canvas.text(frame.left+11, name_y, _label(canvas.data, node), size=t["name_size"],
                    weight=600, limit=frame.width-22-role_space, where=view.where + ".label")
        canvas.text(frame.left+11, frame.top+57, node.get("address", ""), size=t["detail_size"],
                    fill=t["sub"], limit=frame.width-22, where=view.where + ".address")
        y = box.top + SCREEN_HEADER
    if view.blocks:
        body = measure_blocks(view.blocks, t, right-left, where=view.where + ".content")
        draw_blocks(canvas, Rect(left, y, right, y+body.height), body)
    for button in node.get("buttons", ()):
        hot = button["id"] in view.selected
        disabled = button.get("disabled", False)
        cy = y + view.ports[button["id"]]
        rect = Rect(left, cy-BUTTON_HEIGHT/2, right, cy+BUTTON_HEIGHT/2)
        active, active_ink, _ = t["pill"]["key"]
        canvas.rect(rect, active if hot else t["inner"] if disabled else "none",
                    t["key_border"] if hot and t["name"] == "board" else t["inner_border"],
                    radius=6, data_diagram_button=button["id"])
        canvas.text(left+12, cy, button["label"], size=13, weight=600,
                    fill=active_ink if hot else t["sub"] if disabled else t["ink"],
                    limit=rect.width-24, where=view.where + ".buttons")


def _pack_background_work(grid, positions, views):
    """Close the gap between successive compact cards in an otherwise empty row."""
    boxes = dict(grid.boxes)
    for card in sorted(boxes, key=lambda id: positions[id][1]):
        col, row = positions[card]
        if not views[card].process or sum(r == row for _, r in positions.values()) != 1:
            continue
        previous = [boxes[id] for id, pos in positions.items() if pos == (col, row-1)
                    and views[id].process]
        if previous:
            box = boxes[card]
            top = min(box.top, previous[0].bottom+52)
            boxes[card] = Rect(box.left, top, box.right, top+box.height)
    return Grid(boxes, grid.width, max(box.bottom for box in boxes.values()), grid.tracks_x, grid.tracks_y)


def user_flow(data, findings, theme, font):
    _validate(data, findings)
    if failed(findings):
        return None
    data = flow_header(data, "window")
    nodes = data["screens"]
    edges, failure, selected = [], set(), {}
    for item in data["links"]:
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
    positions = graph_positions(nodes, edges, spine, horizontal=len(spine) <= 3)
    keys = {n["id"] for n in nodes if n.get("key")}
    keys.update(card for edge in edges if edge.kind == "key" for card in (edge.source, edge.target))
    first = {n["id"]: _view(data, theme, n, i, selected.get(n["id"], ())) for i, n in enumerate(nodes)}
    columns = {col: max(first[id].width for id, pos in positions.items() if pos[0] == col)
               for col, _ in set(positions.values())}
    views = {id: _view(data, theme, view.node, i, selected.get(id, ()),
                       width=view.width if view.process else columns[positions[id][0]])
             for i, (id, view) in enumerate(first.items())}
    links, top_returns = [], False
    for i, edge in enumerate(edges):
        sides = channel_ports(edge, positions)
        offset = None
        if edge.row:
            if sides[0][0] in ("top", "bottom"):
                sides = (("right",), ("right",))
            offset = SCREEN_HEADER + views[edge.source].ports[edge.row]
            if edge.source in keys:
                offset += theme["key_radius"]
        elif edge.id in failure and positions[edge.source][1] == positions[edge.target][1]:
            sides = (("top",), ("top",))
            top_returns = True
        elif edge.id in failure and positions[edge.source][1] > positions[edge.target][1]:
            sides = (("top",), ("bottom",))
        label = flow_label_space(theme, edge) if edge.label else None
        if label:
            limit_width(label.width, 0, "links[{}].label".format(i))
        links.append(make_link(edge, sides, theme, offset=offset, label=label))
    legend = flow_legend(data, edges, {"key": ("Main journey", "주 흐름"), "pass": ("Next", "이동"),
                                     "back": ("Return", "돌아감"), "grade": ("Failure", "실패")})
    cells = [Cell(id, *positions[id], view.width, view.height) for id, view in views.items()]
    top = theme["content_top"] + (46 if top_returns else 0)
    grid = grid_for(data, theme, cells, links, legend, top=top, row_gap=86, spread=0,
                    compact={id for id, v in views.items() if v.process})
    grid = _pack_background_work(grid, positions, views)
    links = snap_row_targets(grid, links, keys, theme)

    def paint(canvas, card, box):
        _paint(canvas, views[card], box, card in keys)

    return draw_flow(data, theme, font, grid, links, edges, legend, keys, paint,
                     paint_label=draw_flow_label)
