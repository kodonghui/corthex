"""Flowcharts with a straight main run and decision-row ports."""
from dataclasses import dataclass

from .blocks import draw_blocks, measure_blocks, validate_blocks
from .draw import boundary_text, number_width, pill_width
from .flow_layout import (align_branches, card_width, channel_ports, draw_flow, edges_from,
                          flow_header, flow_legend, graph_positions, grid_for, limit_width,
                          io_blocks, make_link, object_record, pack_columns, primary_path,
                          role_icon, snap_row_targets, validate_graph, word)
from .route import Cell, Rect
from .spec import array, choice, error, failed, identifier, integer, string
from .theme import BADGE_NAME_GAP, NUMBER_GAP, PILL_SIZE, ROLES, SMALL_PILL_SIZE
from .widths import text_width


TERMINALS = ("start", "end")
BRANCH = ("branches", {"id": identifier, "label": string}, {"detail": string})
CARD_OPTIONS = {"kind": choice("step", "decision", *TERMINALS), "number": integer,
                "inputs": array(string, 1), "outputs": array(string, 1),
                "blocks": array(object_record), "branches": array(object_record, 1)}
BRANCH_HEIGHT = 30


@dataclass(frozen=True)
class Step:
    node: dict
    where: str
    number: int
    icon: str
    tone: str
    width: int
    height: int
    body: tuple = ()
    branches: tuple = ()

    @property
    def terminal(self):
        return self.node.get("kind") in TERMINALS


def _validate(data, findings):
    validate_graph(data, findings, "nodes", "links", {}, CARD_OPTIONS, {},
                   row_fields=(BRANCH,), allow_labels=False)
    if failed(findings):
        return
    outgoing = {}
    for edge in data["links"]:
        card, _, row = edge["from"].partition(".")
        outgoing.setdefault(card, set()).add(row)
    for i, node in enumerate(data["nodes"]):
        where = "nodes[{}]".format(i)
        kind = node.get("kind", "step")
        linked = outgoing.get(node["id"], set())
        if kind == "decision":
            references = {item["id"] for item in node.get("branches", ())}
            if not references or references != linked:
                error(findings, "T2", where + ".branches",
                      "give each decision branch exactly one link from its row ID")
        elif "branches" in node:
            error(findings, "T1", where + ".branches", "use branches on a decision card")
        if kind == "end" and linked:
            error(findings, "T2", where, "end cards have no outgoing links")
        if kind in TERMINALS and any(name in node for name in ("inputs", "outputs", "blocks")):
            error(findings, "T1", where, "place body content on a step or decision card")
        if "blocks" in node:
            validate_blocks(node["blocks"], findings, where + ".blocks")


def _measure(data, theme, node, i, number, primary):
    where = "nodes[{}]".format(i)
    kind = node.get("kind", "step")
    icons = {"start": ("flag", "green"), "end": ("check", "gray"),
             "decision": ("shapes", "blue"), "step": ("queue", "violet")}
    default_icon, default_tone = icons[kind]
    icon = role_icon(node, default_icon) if kind in TERMINALS else node.get("icon")
    tone = node.get("tone", default_tone)
    pad = theme["card_padding"]
    if kind in TERMINALS:
        label = _terminal_label(data, node)
        text = text_width(label, theme["body_size"], 600)
        if node.get("role"):
            role_label = word(data, *ROLES[node["role"]][:2])
            text += pill_width(theme, role_label, SMALL_PILL_SIZE, 600, reserve=True)+BADGE_NAME_GAP
        return Step(node, where, 0, icon, tone, limit_width(text + 54, 104, where + ".label"), 36)

    blocks = tuple(io_blocks(data, node.get("inputs", ()), node.get("outputs", ())) +
                   node.get("blocks", []))
    branch_sizes = []
    branches = sorted(node.get("branches", ()), key=lambda row: row["id"] == primary)
    for row in branches:
        width = pill_width(theme, row["label"], PILL_SIZE, 600, reserve=True)+24
        if "detail" in row:
            width += text_width(row["detail"], 12)
        branch_sizes.append(width)
    min_body = measure_blocks(blocks, theme, where=where + ".blocks").min_width
    body = max(min_body, max(branch_sizes, default=0)) + 2*pad
    sequence = node.get("number", number)
    badge_space = number_width(sequence)+NUMBER_GAP
    width = card_width(data, theme, node, where, icon=icon, right=badge_space,
                       body=body, minimum=244)
    block_layout = measure_blocks(blocks, theme, width-2*pad, where=where + ".blocks")
    branch_top = theme["card_header"] + (pad+block_layout.height if blocks else 0)
    branch_ink = 24 + BRANCH_HEIGHT*(len(branches)-1) if branches else 0
    height = branch_top + (pad+branch_ink if branches else 0) + (pad if branches or blocks else 0)
    rows = tuple((row, branch_top + pad + 12 + j*BRANCH_HEIGHT)
                 for j, row in enumerate(branches))
    return Step(node, where, sequence, icon, tone, width, height, blocks, rows)


def _terminal_label(data, node):
    label = node["label"]
    state = word(data, "Start", "시작") if node["kind"] == "start" else word(data, "End", "끝")
    label = state if label == state else state + " · " + label
    if node.get("sub"):
        label += " · " + node["sub"]
    return boundary_text(label, node.get("gap"), node.get("outside"), data.get("lang"))


def _paint_terminal(canvas, step, box):
    t, node = canvas.theme, step.node
    tone = "key" if node.get("key") else "ok" if node["kind"] == "start" else "off"
    fill, ink, stroke = t["pill"][tone]
    dash = t["gap_dash"] if node.get("gap") else t["outside_dash"] if node.get("outside") else None
    canvas.rect(box, fill, stroke if stroke != "none" else t["card_border"],
                radius=box.height/2, obstacle=True, key=node["id"], dash=dash)
    canvas.icon(step.icon, box.left+14, box.top+10, 16, stroke=ink)
    role_space = canvas.role(box.right-12, box.center[1], node["role"]) + BADGE_NAME_GAP if node.get("role") else 0
    canvas.text(box.left+38, box.center[1], _terminal_label(canvas.data, node), size=t["body_size"],
                weight=600, fill=ink, limit=box.width-50-role_space, where=step.where + ".label")


def _paint(canvas, step, box, key, primary):
    if step.terminal:
        _paint_terminal(canvas, step, box)
        return
    node = step.node
    t = canvas.theme
    pad = t["card_padding"]
    left, right = box.left+pad, box.right-pad
    canvas.card(box, id=node["id"], key=key, gap=node.get("gap", False),
                outside=node.get("outside", False))
    canvas.card_header(box, node["label"],
                       node.get("sub", ""), icon=step.icon, tone=step.tone, role=node.get("role"),
                       gap=node.get("gap", False), outside=node.get("outside", False), where=step.where,
                       number=step.number, key=key)
    if step.body or step.branches:
        canvas.hairline(box.left, box.top+t["card_header"], box.right)
    if step.body:
        y = box.top + t["card_header"] + pad
        blocks = measure_blocks(step.body, t, right-left, where=step.where + ".blocks")
        draw_blocks(canvas, Rect(left, y, right, y+blocks.height), blocks)
    for row, offset in step.branches:
        cy = box.top+offset
        selected = row["id"] == primary
        fill = t["key_row"] if selected else t["inner"]
        canvas.rect(Rect(left, cy-12, right, cy+12), fill, radius=6)
        occupied = canvas.pill(left+6, cy, row["label"], "key" if selected else "off",
                               size=PILL_SIZE, weight=600, where=step.where + ".branches")
        if "detail" in row:
            canvas.text(left+occupied+14, cy, row["detail"], size=12, fill=t["sub"],
                        limit=right-left-occupied-24, where=step.where + ".branches")


def flowchart(data, findings, theme, font):
    _validate(data, findings)
    if failed(findings):
        return None
    data = flow_header(data, "shapes")
    nodes = data["nodes"]
    edges = list(edges_from(data["links"], nodes))
    start = next((n["id"] for n in nodes if n.get("kind") == "start"), nodes[0]["id"])
    spine = primary_path(nodes, edges, start)
    following = dict(zip(spine, spine[1:]))
    primary = {e.source: e.row for e in edges if e.row and following.get(e.source) == e.target}
    positions = graph_positions(nodes, edges, spine)
    steps, number = {}, 0
    for i, node in enumerate(nodes):
        number += node.get("kind") not in TERMINALS
        steps[node["id"]] = _measure(data, theme, node, i, number, primary.get(node["id"]))
    keys = {n["id"] for n in nodes if n.get("key") and not steps[n["id"]].terminal}
    keys.update(card for e in edges if e.kind == "key" for card in (e.source, e.target)
                if not steps[card].terminal)
    links, branch_origins = [], {}
    for edge in edges:
        a, b = positions[edge.source], positions[edge.target]
        outside = "left" if a[0] == 0 else "right"
        return_side = outside if edge.kind == "back" or (a[0] == b[0] and a[1] > b[1]) else None
        sides = channel_ports(edge, positions, return_side=return_side)
        if edge.source not in spine and edge.target in spine and a[0] != b[0]:
            # A branch turns below its card, or beside it when another card sits close below.
            near_side, branch_side = ("left", "right") if a[0] > b[0] else ("right", "left")
            exit_side = "top" if b[1] <= a[1] else "bottom"
            sides = ((exit_side, near_side), (branch_side,))
        offset = None
        if edge.row:
            step = steps[edge.source]
            if (primary.get(edge.source) != edge.row or following.get(edge.source) != edge.target or
                    sides[0] != ("bottom",)):
                if sides[0][0] in ("bottom", "top"):
                    sides = ((outside if return_side else "right",), sides[1])
                offset = next(y for row, y in step.branches if row["id"] == edge.row)
                if (b[0] != a[0] and edge.source in spine and edge.target not in spine and
                        "row" not in steps[edge.target].node):
                    branch_origins[edge.target] = (edge.source, offset, 0)
                if edge.source in keys:
                    offset += theme["key_radius"]
        links.append(make_link(edge, sides, theme, offset=offset))
    pending = list(branch_origins)
    while pending:
        card = pending.pop(0)
        origin, offset, depth = branch_origins[card]
        for edge in edges:
            target = edge.target
            if (edge.source == card and edge.kind != "back" and target not in spine and
                    target not in branch_origins and positions[target][0] == positions[card][0] and
                    "row" not in steps[target].node):
                branch_origins[target] = (origin, offset, depth+1)
                pending.append(target)
    legend = flow_legend(data, edges, {"key": ("Main path", "주 흐름"),
                                     "pass": ("Branch", "분기"),
                                     "back": ("Return", "되돌아감")})
    cells = [Cell(card, *positions[card], step.width, step.height) for card, step in steps.items()]
    grid = grid_for(data, theme, cells, links, legend,
                    compact={card for card, step in steps.items() if step.terminal}, row_gap=50, spread=38)
    grid = pack_columns(grid, positions, theme["content_top"], 48,
                        {node["id"] for node in nodes if "row" in node})
    grid = align_branches(grid, positions, branch_origins, theme["content_top"], 20)
    links = snap_row_targets(grid, links, keys, theme)

    def paint(canvas, card, box):
        _paint(canvas, steps[card], box, card in keys, primary.get(card))

    return draw_flow(data, theme, font, grid, links, edges, legend, keys, paint,
                     positions=positions, names={node["id"]: node["label"] for node in nodes})
