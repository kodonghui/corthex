"""Measured card layouts with nested scopes and content ports."""
from dataclasses import replace
from math import ceil

from .blocks import draw_card, measure_card, validate_blocks, validate_card
from .draw import Canvas, footer_width, header_width, label_space, line_legend, pill_width
from .icons import ICONS
from .route import (SIDES, Cell, Link, Port, Rect, RouteBudget, RouteError, RoutingSpace,
                    label_channel_height, label_channel_width, layout_grid, link_order, link_tie, route)
from .spec import (OBJECTS, LayoutError, WidthError, array, boolean, check_key_budget, choice, error, failed,
                   endpoint, form_fields, identifier, integer, mapping, record, span, string, unique,
                   unique_legend_kinds, wire_kind)
from .theme import LINE_LABELS, WIDTHS
from .widths import text_width

CARD_LIMIT = 16


def card_text_theme(theme):
    """Keep small text readable over the board and stage backgrounds."""
    if theme["name"] == "board":
        ink = dict(theme["wire_ink"], write="#9b4018", key="#9b4018")
        return dict(theme, source="#535c69", wire_ink=ink)
    return dict(theme, source=theme["on_background"])


def _port_ids(card):
    return {item["id"] for block in card.get("blocks", ()) if block["type"] in ("parts", "rows")
            for item in block["items"] if "id" in item}


def ancestry(scope, panels):
    parents, seen = [], set()
    while scope:
        if scope not in panels or scope in seen:
            raise LayoutError("panels need existing parents and must form a tree")
        parents.append(scope)
        seen.add(scope)
        scope = panels[scope].get("parent")
    return parents


def validate_graph(data, findings, *, kinds=tuple(LINE_LABELS), form_required=None, card_required=None,
                   card_optional=None, content_ports=None):
    form_fields(data, findings, {"cards": OBJECTS, "links": array(mapping),
                                 **(form_required or {})},
                {"panels": array(mapping), "legend": array(mapping)})
    if failed(findings):
        return
    for i, card in enumerate(data["cards"]):
        validate_card(card, findings, "cards[{}]".format(i),
                      required={"col": integer, "row": integer, **(card_required or {})},
                      optional={"span": span, "scope": identifier, "path": choice("key"), "align": endpoint,
                                "accent": boolean, "below": identifier,
                                **(card_optional or {})})
    for i, item in enumerate(data["links"]):
        record(item, "links[{}]".format(i), findings,
               {"id": identifier, "from": endpoint, "to": endpoint, "kind": choice(*kinds)},
               {"from_side": choice(*SIDES), "to_side": choice(*SIDES), "label": string, "path": choice("key")})
    for i, panel in enumerate(data.get("panels", ())):
        where = "panels[{}]".format(i)
        record(panel, where, findings, {"id": identifier, "label": string},
               {"parent": identifier, "icon": choice(*ICONS), "chips": OBJECTS})
        if OBJECTS(panel.get("chips")):
            validate_blocks([{"type": "chips", "items": panel["chips"]}], findings, where+".chips")
    for i, item in enumerate(data.get("legend", ())):
        record(item, "legend[{}]".format(i), findings, {"kind": choice(*kinds, "key"), "label": string})
    if failed(findings):
        return

    cards, links = data["cards"], data["links"]
    panels = {item["id"]: item for item in data.get("panels", ())}
    for field, items, limit in (("cards", cards, CARD_LIMIT), ("links", links, 20), ("panels", panels, 8)):
        if len(items) > limit:
            error(findings, "T3", field, "use at most {}; split the figure".format(limit))
    unique([item["id"] for item in cards], findings, "cards")
    unique([item["id"] for item in links], findings, "links")
    unique([item["id"] for item in data.get("panels", ())], findings, "panels")
    unique_legend_kinds(data.get("legend", ()), findings)
    available, covered = {}, set()
    try:
        for id in panels:
            ancestry(id, panels)
        for i, card in enumerate(cards):
            where = "cards[{}]".format(i)
            c, r = card["col"], card["row"]
            cols, rows = card.get("span", (1, 1))
            slots = {(c+x, r+y) for x in range(cols) for y in range(rows)}
            available[card["id"]] = _port_ids(card)
            if content_ports:
                generated = content_ports(card)
                unique([*available[card["id"]], *generated], findings, where+".ports")
                available[card["id"]].update(generated)
            if slots & covered:
                error(findings, "T3", where, "grid cells overlap; change card col/row or span")
            covered.update(slots)
            if len(ancestry(card.get("scope"), panels)) > 3:
                error(findings, "T3", where+".scope", "nest at most three panels")
    except LayoutError as exc:
        error(findings, "T2", "panels", str(exc))
    by_id = {card["id"]: card for card in cards}
    for i, card in enumerate(cards):
        if card.get("align"):
            anchor, _, part = card["align"].partition(".")
            if anchor == card["id"] or part not in available.get(anchor, ()):
                error(findings, "T2", "cards[{}].align".format(i), "name another card's content port")
        if card.get("below"):
            above = by_id.get(card["below"])
            if (not above or above["col"] != card["col"] or above["row"] >= card["row"] or card.get("align")):
                error(findings, "T2", "cards[{}].below".format(i), "name a card in an earlier row of the same column")
    key_edges = []
    for i, item in enumerate(links):
        where = "links[{}]".format(i)
        for end in ("from", "to"):
            id, _, part = item[end].partition(".")
            if id not in available or (part and part not in available[id]):
                error(findings, "T2", where+"."+end, "unknown card or content port ID")
            if part and item.get(end+"_side") in ("top", "bottom"):
                error(findings, "T2", where+"."+end+"_side", "use a left or right side for a content port")
        if item["from"] == item["to"]:
            error(findings, "T2", where, "link must join distinct ports; describe a self-link inside its card")
        if item.get("path") == "key":
            key_edges.append({item[end].split(".")[0] for end in ("from", "to")})
    keys = set().union(*key_edges)
    if key_edges:
        seen = key_edges[0].copy()
        for _ in key_edges:
            seen.update(set().union(*(edge for edge in key_edges if edge & seen)))
        if seen != keys:
            error(findings, "T4", "links", "key links must make one connected path")
    for i, card in enumerate(cards):
        if card.get("path") == "key" and card["id"] not in keys:
            error(findings, "T4", "cards[{}].path".format(i), "join the card to the key path with a key link")
    styled = [dict(card, key=card.get("accent", card.get("key", False))) for card in cards]
    if sum(card["key"] for card in styled)*3 > len(cards):
        error(findings, "T4", "cards", "accent at most one third of the cards")
    check_key_budget([dict(card, path="key") if card["id"] in keys else card for card in styled], findings, "cards")


def _heading_width(panel, theme):
    badge = 30 if panel.get("icon") else 0
    return (badge+text_width(panel["label"], theme["name_size"], 600) +
            sum(8+pill_width(theme, item["label"], reserve=True) for item in panel.get("chips", ())))


def _panel_layout(panels, cards, boxes, theme, inset=16):
    areas = {}
    for id, panel in sorted(panels.items(), key=lambda item: -len(ancestry(item[0], panels))):
        members = ([boxes[card["id"]] for card in cards if card.get("scope") == id] +
                   [areas[child] for child, item in panels.items() if item.get("parent") == id])
        if not members:
            raise LayoutError("every panel needs a card or a child panel")
        need = _heading_width(panel, theme)
        left = min(r.left for r in members)-inset
        right = max(r.right for r in members)+inset
        if need > right-left-2*inset+.01:
            raise WidthError("a panel heading and its pills need {:.1f} px more room"
                             .format(need-(right-left-2*inset)))
        areas[id] = Rect(left, min(r.top for r in members)-40, right, max(r.bottom for r in members)+inset)
    for id, box in areas.items():
        for i, card in enumerate(cards):
            if id not in ancestry(card.get("scope"), panels) and box.touches(boxes[card["id"]]):
                raise LayoutError(
                    'panel "{}" ({}) overlaps card "{}" ({}); adjust cards[{}].col or .row to move it '
                    'outside the panel, or change its .scope to include it'
                    .format(panels[id]["label"], id, card["label"], card["id"], i))
        for other in areas:
            if id not in ancestry(other, panels) and other not in ancestry(id, panels) and box.touches(areas[other]):
                raise LayoutError("unrelated panels overlap; leave a grid channel between scopes")
    return areas


def _panel_row_gaps(panels, cards, gap):
    """Leave room for stacked panels' headings and lower edges."""
    rows = sorted({card["row"]+i for card in cards for i in range(card.get("span", (1, 1))[1])})
    tops, bottoms = {}, {}
    for id in panels:
        members = [(card, parents.index(id)+1) for card in cards
                   for parents in (ancestry(card.get("scope"), panels),) if id in parents]
        if not members:
            continue
        first = min(card["row"] for card, _ in members)
        last = max(card["row"]+card.get("span", (1, 1))[1]-1 for card, _ in members)
        top = max(depth for card, depth in members if card["row"] == first)
        bottom = max(depth for card, depth in members if card["row"]+card.get("span", (1, 1))[1]-1 == last)
        tops[first] = max(tops.get(first, 0), top)
        bottoms[last] = max(bottoms.get(last, 0), bottom)
    return tuple(max(gap, 16*bottoms[a]+40*tops[b]+8) if a in bottoms and b in tops else gap
                 for a, b in zip(rows, rows[1:]))


def _draw_panels(canvas, panels, areas):
    t = canvas.theme
    for id in reversed(tuple(areas)):
        panel, rect = panels[id], areas[id]
        canvas.panel(rect)
        x, cy = rect.left+16, rect.top+20
        if panel.get("icon"):
            canvas.icon(panel["icon"], x, cy-10, 20, stroke=t["on_background"], layer="panels")
            x += 30
        text = canvas.text(x, cy, panel["label"], size=t["name_size"], weight=600,
                           fill=t["on_background"], layer="panels")
        x = text.right+8
        for item in panel.get("chips", ()):
            x += canvas.pill(x, cy, item["label"], item.get("tone", "info"), layer="panels")+t["pill_gap"]


def _link(item, theme, layouts=None, label_measure=label_space, *, movable_parts=False):
    fixed = None
    if layouts and item.get("_lane"):
        left, right = (layouts[item[end].split(".")[0]] for end in ("from", "to"))
        fixed = min(left.height, right.height)*item["_lane"]

    def port(end):
        card, _, part = item[end].partition(".")
        side = item.get(end+"_side")
        sides = (side,) if side else ("left", "right") if part else SIDES
        offset = layouts[card].ports[part] if part and layouts else fixed
        span = layouts[card].port_spans.get(part) if part and layouts and movable_parts else None
        return Port(card, sides, offset, span=span)

    label = label_measure(theme, item["label"]) if item.get("label") else None
    return Link(item["id"], port("from"), port("to"), label, link_tie(item))


def _paint_wires(canvas, items, routed):
    for item in items:
        id = item["id"]
        wire, kind = routed[id], wire_kind(item)
        canvas.wire(id, wire.points, kind)
        if wire.label:
            canvas.wire_label(id, wire.label, item["label"], kind, on_line=wire.on_line)


def render_graph(data, theme, font, *, column_gap=None, row_gap=None, paint_wires=_paint_wires,
                 label_measure=label_space, legend=None, extra_margin=0,
                 align_parts=False, paint_footer=None, min_canvas_width=0,
                 minimum_card_width=196):
    """Render a validated card graph. All positions are derived from its logical grid."""
    t, lang = card_text_theme(theme), data.get("lang", "en")
    panels = {panel["id"]: panel for panel in data.get("panels", ())}
    cards = [dict(card, key=card.get("accent", card.get("key", False))) for card in data["cards"]]
    depth = max(len(ancestry(card.get("scope"), panels)) for card in cards)
    if legend is None:
        legend = line_legend({wire_kind(link) for link in data["links"]}, lang,
                             {item["kind"]: item["label"] for item in data.get("legend", ())})
    width_needed = max(header_width(data, t), footer_width(data, t, legend))
    top = t["content_top"]+depth*40
    left = min(card["col"] for card in cards)
    right = max(card["col"]+card.get("span", (1, 1))[0] for card in cards)
    edge_depth = [max(len(ancestry(card.get("scope"), panels)) for card in cards if at_edge(card))
                  for at_edge in (lambda c: c["col"] == left,
                                  lambda c: c["col"]+c.get("span", (1, 1))[0] == right)]
    margins = tuple(t["margin"]+n*16+extra_margin for n in edge_depth)
    allowed = tuple(width for width in (*WIDTHS, 1920, 2240) if width >= min_canvas_width)
    widths = {card["id"]: measure_card(card, t, lang=lang, min_width=minimum_card_width,
                                      where="cards[{}]".format(i)).min_width for i, card in enumerate(cards)}
    for id, panel in panels.items():
        members = [card for card in cards if id in ancestry(card.get("scope"), panels)]
        columns = {c for card in members for c in range(card["col"], card["col"]+card.get("span", (1, 1))[0])}
        if len(columns) == 1:
            first = members[0]["id"]
            widths[first] = max(widths[first], _heading_width(panel, t))
    for i, card in enumerate(cards):
        cap = max(allowed)-sum(margins)
        if widths[card["id"]] > cap:
            measure_card(card, t, cap, lang=lang, where="cards[{}]".format(i))

    def cells(formats=None):
        return [Cell(card["id"], card["col"], card["row"], widths[card["id"]],
                     formats[card["id"]].height if formats else 1,
                     tuple(card.get("span", (1, 1))))
                for card in cards]

    budget = RouteBudget()
    ordered = link_order(data["links"], cards)
    sketch = [_link(item, t, label_measure=label_measure) for item in ordered]
    space = RoutingSpace(cells())
    names = {card["id"]: card["label"] for card in cards}
    halos = {card["id"]: t["key_radius"] for card in cards if card.get("key")}
    last_error = None
    reserve = 0 if not panels else 2*min(depth, 2)*8

    def label_width(label):
        return label_channel_width(label, radius=t["wire_radius"], head=t["arrow_length"], port=t["port_radius"])

    def label_height(label):
        return label_channel_height(label, head=t["arrow_length"], port=t["port_radius"])

    for attempt in range(7):
        try:
            horizontal = column_gap if isinstance(column_gap, tuple) else (column_gap or t["column_gap"])+reserve
            layout_top = top+space.extra[1][0]
            config = dict(top=layout_top, margin=space.margins(margins), widths=allowed, min_width=width_needed,
                          column_gap=space.gaps(0, horizontal),
                          row_gap=space.gaps(1, _panel_row_gaps(panels, cards, row_gap or t["row_gap"])),
                          track_gap=t["track_gap"], label_width=label_width, label_height=label_height, halos=halos)
            draft = layout_grid(cells(), sketch, **config)
            layouts = {card["id"]: measure_card(card, t, draft.boxes[card["id"]].width, lang=lang,
                                                min_width=minimum_card_width,
                                                where="cards[{}]".format(i)) for i, card in enumerate(cards)}
            if align_parts:
                heights = {card["row"]: layouts[card["id"]].height for card in cards if card["col"] == 0}
                for i, card in enumerate(cards):
                    rows = card.get("span", (1, 1))[1]
                    parts = sum(len(b["items"]) for b in card.get("blocks", ()) if b["type"] == "parts")
                    adjacent = [heights.get(r, 0) for r in range(card["row"], card["row"]+rows)]
                    if rows > 1 and parts and all(adjacent):
                        id = card["id"]
                        base_gap = row_gap or t["row_gap"]
                        room = sum(adjacent)+(rows-1)*base_gap
                        pitch = max(adjacent)+base_gap
                        width, where = draft.boxes[id].width, "cards[{}]".format(i)
                        layout = measure_card(card, t, width, lang=lang, min_width=minimum_card_width,
                                              part_pitch=pitch, where=where)
                        # Reserve room for the spanning card's own header and padding.
                        if layout.height > room:
                            pitch = max(12, pitch-ceil((layout.height-room)/parts))
                            layout = measure_card(card, t, width, lang=lang, min_width=minimum_card_width,
                                                  part_pitch=pitch, where=where)
                        layouts[id] = layout
            links = [_link(item, t, layouts, label_measure, movable_parts=align_parts) for item in ordered]
            grid = layout_grid(cells(layouts), links, **config)

            def position(id, y):
                rect = grid.boxes[id]
                moved = Rect(rect.left, y, rect.right, y+rect.height)
                if moved.top < layout_top or any(moved.touches(box) for key, box in grid.boxes.items() if key != id):
                    raise LayoutError("card placement overlaps another card or the header; change col/row")
                grid.boxes[id] = moved

            for card in cards:
                if card.get("align"):
                    anchor, _, part = card["align"].partition(".")
                    y = layouts[anchor].outer(grid.boxes[anchor]).top+layouts[anchor].ports[part]
                    id = card["id"]
                    position(id, y-grid.boxes[id].height/2)
            for card in sorted(cards, key=lambda item: item["row"]):
                if card.get("below"):
                    position(card["id"], grid.boxes[card["below"]].bottom+22)
            grid = replace(grid, bottom=max(r.bottom for r in grid.boxes.values()))
            areas = _panel_layout(panels, cards, grid.boxes, t)
            bottom = max((grid.bottom, *(r.bottom for r in areas.values())))+space.extra[1][-1]
            headings = [Rect(r.left+14, r.top+7, r.right-14, r.top+32) for r in areas.values()]
            # Routes may cross panel boundaries. Headings occupy the top strip.
            outside = {card["id"]: layouts[card["id"]].outer(grid.boxes[card["id"]]) for card in cards}
            inset = t["board_inset"]+2
            with budget.share(7-attempt):
                routed = route(outside, links, bounds=Rect(inset, t["content_top"]-14, grid.width-inset, bottom+20),
                               obstacles=headings, tracks_x=grid.tracks_x, tracks_y=grid.tracks_y,
                               radius=t["wire_radius"], head=t["arrow_length"], port=t["port_radius"],
                               budget=budget, panels=tuple(areas.values()),
                               card_clearance=24, label_clearance=16, names=names,
                               priority=last_error.link_id if last_error else None)
            break
        except LayoutError as exc:
            if not isinstance(exc, RouteError):
                if last_error is None:
                    raise
                raise last_error from exc
            last_error = exc
            if budget.spent:
                raise last_error
            space.widen(exc, sketch)
    else:
        raise last_error
    canvas = Canvas(data, t, grid.width, bottom+t["footer_space"], font)
    _draw_panels(canvas, panels, areas)
    for card in cards:
        id = card["id"]
        draw_card(canvas, grid.boxes[id], card, layouts[id])
    paint_wires(canvas, data["links"], routed)
    canvas.frame_routes(routed.values())
    (paint_footer or Canvas.footer)(canvas, bottom+32, legend)
    return canvas
