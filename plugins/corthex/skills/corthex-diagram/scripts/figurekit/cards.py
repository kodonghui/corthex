"""Card forms. ERD cards give each table field an optional link port."""
from collections import defaultdict
from dataclasses import replace

from .cards_class import class_diagram
from .cards_context import context
from .cards_data_flow import data_flow
from .cards_deployment import deployment
from .cards_graph import CARD_LIMIT, render_graph, validate_graph
from .draw import Canvas, boundary_text, footer_width, header_width, label_space, line_legend, pill_width, row_width
from .icons import ICONS
from .route import (LINE_SEPARATION, Cell, Link, Port, Rect, RouteBudget, RouteError, RoutingSpace,
                    label_channel_height, label_channel_width, layout_grid, link_order, link_tie, route)
from .spec import (OBJECTS, LayoutError, WidthError, accepts, array, boolean, check_key_budget, choice, endpoint,
                   error, failed, form_fields, identifier, integer, mapping, record, span, string, unique,
                   unique_legend_kinds, wire_kind)
from .theme import BADGE_NAME_GAP, LINE_LABELS, ROLES, SMALL_PILL_SIZE, THEMES, WIDTHS
from .widths import text_width


LINE_KINDS = tuple(kind for kind in LINE_LABELS if kind != "key")
VALUE_TONES = tuple(tone for tone in THEMES["board"]["pill"] if tone not in ("tag", "status"))


@accepts("a list of two marks, each 1 or N")
def _cardinality(value):
    return isinstance(value, list) and len(value) == 2 and all(choice("1", "N")(mark) for mark in value)


def _schema(data, findings):
    form_fields(data, findings, {"tables": OBJECTS, "links": array(mapping)}, {"legend": array(mapping)})
    if failed(findings):
        return
    for i, table in enumerate(data["tables"]):
        where = "tables[{}]".format(i)
        record(table, where, findings, {"id": identifier, "label": string, "sub": string,
                                       "col": integer, "row": integer, "columns": OBJECTS},
               {"span": span, "icon": choice(*ICONS), "tone": choice(*THEMES["board"]["tone"]),
                "role": choice(*ROLES), "key": boolean, "path": choice("key"),
                "gap": boolean, "outside": boolean})
        if not OBJECTS(table.get("columns")):
            continue
        for j, column in enumerate(table["columns"]):
            loc = "{}.columns[{}]".format(where, j)
            record(column, loc, findings, {"id": identifier},
                   {"type": string, "keys": array(choice("PK", "FK"), 1), "values": OBJECTS,
                    "key": boolean})
            if ("type" in column) == ("values" in column):
                error(findings, "T1", loc, "give the column a type or value pills")
            for k, value in enumerate(column["values"] if OBJECTS(column.get("values")) else ()):
                record(value, loc+".values[{}]".format(k), findings, {"label": string},
                       {"tone": choice(*VALUE_TONES)})
    for i, link in enumerate(data["links"]):
        record(link, "links[{}]".format(i), findings,
               {"id": identifier, "from": endpoint, "to": endpoint, "kind": choice(*LINE_KINDS)},
               {"path": choice("key"), "label": string, "cardinality": _cardinality})
    for i, item in enumerate(data.get("legend", ())):
        record(item, "legend[{}]".format(i), findings, {"kind": choice(*LINE_LABELS), "label": string})


def _parts(reference):
    card, _, column = reference.partition(".")
    return card, column


def _semantics(data, findings):
    tables, links = data["tables"], data["links"]
    if len(tables) > CARD_LIMIT:
        error(findings, "T3", "tables", "use at most {} tables; split the figure".format(CARD_LIMIT))
    if len(links) > 20:
        error(findings, "T3", "links", "use at most 20 links; split the figure")
    unique([t["id"] for t in tables], findings, "tables")
    unique([link["id"] for link in links], findings, "links")
    unique_legend_kinds(data.get("legend", ()), findings)
    fields, occupied = {}, set()
    for i, table in enumerate(tables):
        where = "tables[{}]".format(i)
        ids = [column["id"] for column in table["columns"]]
        unique(ids, findings, where+".columns")
        fields[table["id"]] = set(ids)
        cols, rows = table.get("span", (1, 1))
        slots = {(table["col"]+c, table["row"]+r) for c in range(cols) for r in range(rows)}
        if slots & occupied:
            error(findings, "T3", where, "grid cells overlap; change card col/row or span")
        occupied.update(slots)
        for j, column in enumerate(table["columns"]):
            unique(column.get("keys", ()), findings, where+".columns[{}].keys".format(j))
    graph = {}
    for i, link in enumerate(links):
        where = "links[{}]".format(i)
        for side in ("from", "to"):
            card, field = _parts(link[side])
            if card not in fields or (field and field not in fields[card]):
                error(findings, "T2", where+"."+side, "unknown table or column ID")
        if link["from"] == link["to"]:
            error(findings, "T2", where, "link must join distinct ports")
        if link.get("path") == "key":
            a, b = (_parts(link[side])[0] for side in ("from", "to"))
            graph.setdefault(a, set()).add(b)
            graph.setdefault(b, set()).add(a)
    if failed(findings):
        return
    if graph:
        seen = set()
        queue = [next(iter(graph))]
        while queue:
            card = queue.pop()
            if card not in seen:
                seen.add(card)
                queue.extend(graph[card]-seen)
        if seen != set(graph):
            error(findings, "T4", "links", "key links must make one connected path")
    for i, table in enumerate(tables):
        if table.get("path") == "key" and table["id"] not in graph:
            error(findings, "T4", "tables[{}].path".format(i), "join the card to the key path with a key link")
    highlights = [dict(table, path="key") if table["id"] in graph else table for table in tables]
    check_key_budget(highlights, findings, "tables")


def _row_options(column):
    return {"keys": column.get("keys", ()), "detail": column.get("type"),
            "values": [(v["label"], v.get("tone", "off")) for v in column.get("values", ())],
            "hot": column.get("key", False)}


def _key_cards(tables, links):
    return ({_parts(link[side])[0] for link in links if link.get("path") == "key" for side in ("from", "to")} |
            {table["id"] for table in tables if table.get("key")})


def _cell(table, i, theme, lang):
    t = theme
    where = "tables[{}]".format(i)
    pad = 2*t["card_padding"] + (t["badge_size"]+10 if table.get("icon") else 0)
    role = table.get("role")
    extra = 0
    if role:
        en, ko, _ = ROLES[role]
        extra = pill_width(t, ko if lang == "ko" else en, SMALL_PILL_SIZE, 600, reserve=True)+BADGE_NAME_GAP
    sub = boundary_text(table["sub"], table.get("gap"), table.get("outside"), lang)
    needs = [(pad+extra+text_width(table["label"], t["name_size"], 600), where+".label"),
             (pad+text_width(sub, t["detail_size"]), where+".sub")]
    needs.extend((row_width(t, col["id"], **_row_options(col)), where+".columns[{}]".format(j))
                 for j, col in enumerate(table["columns"]))
    width, field = max(needs)
    limit = max(WIDTHS) - 2*t["margin"]
    if width > limit:
        raise WidthError("{} exceeds its available width by {:.1f} px".format(field, width-limit))
    height = t["card_header"] + t["row_height"]*len(table["columns"]) + 10
    return Cell(table["id"], table["col"], table["row"], max(t["card_min_width"], width), height,
                tuple(table.get("span", (1, 1))))


def _links(data, theme, keys):
    t = theme
    offsets = {}
    for table in data["tables"]:
        halo = t["key_radius"] if table["id"] in keys else 0
        offsets[table["id"]] = {c["id"]: halo + t["card_header"] + 5 + t["row_height"]*(i+.5)
                                for i, c in enumerate(table["columns"])}
    result = []
    for item in data["links"]:
        ports = []
        for side, mark in zip(("from", "to"), item.get("cardinality", ("N", "1"))):
            table, col = _parts(item[side])
            note = (text_width(mark, t["note_size"], 600), t["note_size"]*1.1)
            if col:
                ports.append(Port(table, ("right", "left"), offsets[table][col], note=note))
            else:
                ports.append(Port(table, note=note))
        label = label_space(t, item["label"]) if "label" in item else None
        if label:
            limit = max(WIDTHS) - 2*t["margin"] - 2*(t["wire_radius"] + label.visible)
            if label.width > limit:
                raise WidthError("links[{}].label exceeds its available width by {:.1f} px"
                                 .format(len(result), label.width-limit))
        result.append(Link(item["id"], *ports, label=label, tie=link_tie(item)))
    by_id = {link.id: link for link in result}
    return [by_id[item["id"]] for item in link_order(data["links"], data["tables"])]


def _separate_column_ports(cells, links, *, facing):
    """Keep repeated endpoints inside their field row and ordered by the other table."""
    positions = {cell.id: (cell.col, cell.row) for cell in cells}
    groups = defaultdict(list)
    for link in links:
        for field, port, other in (("start", link.start, link.end), ("end", link.end, link.start)):
            if port.offset is not None:
                col, row = positions[other.card]
                groups[port.card, port.offset, col < positions[port.card][0]].append((row, col, link.id, field, port))
    changes = defaultdict(dict)
    for group in groups.values():
        if 1 < len(group) <= 3:
            for i, (_, _, id, field, port) in enumerate(sorted(group)):
                shift = (i-(len(group)-1)/2)*LINE_SEPARATION
                changes[id][field] = replace(port, offset=port.offset+shift, note_side=1 if shift > 0 else -1)
    arranged = [replace(link, **changes[link.id]) for link in links]
    if not facing:
        return arranged
    left = min(c.col for c in cells)
    for i, link in enumerate(arranged):
        start, end = link.start, link.end
        if start.offset is None or end.offset is None:
            continue
        a, b = positions[start.card][0], positions[end.card][0]
        if a == b:
            first = last = "left" if a == left else "right"
        else:
            first, last = ("right", "left") if a < b else ("left", "right")
        arranged[i] = replace(link, start=replace(start, sides=(first,)), end=replace(end, sides=(last,)))
    return arranged


def _layout(data, theme, keys, legend):
    t = theme
    budget = RouteBudget()
    cells = [_cell(table, i, t, data.get("lang")) for i, table in enumerate(data["tables"])]
    links = _links(data, t, keys)
    names = {table["id"]: table["label"] for table in data["tables"]}
    space = RoutingSpace(cells)
    header, footer = header_width(data, t), footer_width(data, t, legend)
    for where, need in (("spec.title, summary, tag and badge", header), ("legend and spec.source", footer)):
        if need > max(WIDTHS):
            raise WidthError("{} exceed their available width by {:.1f} px".format(where, need-max(WIDTHS)))
    min_width = max(header, footer)
    # Reserve an exterior track when a link can return to the same outer
    # column. This keeps its cardinality notes inside the board frame.
    right = max(cell.col+cell.span[0] for cell in cells)
    last = {cell.id for cell in cells if cell.col+cell.span[0] == right}
    extra_margin = t["outer_track"] if any(link.start.card in last and link.end.card in last
                                           for link in links) else 0
    margins = (t["margin"], t["margin"]+extra_margin)
    last_error = None

    def label_width(label):
        mark = max(text_width(value, t["note_size"], 600) for value in ("1", "N"))
        cardinality_clearance = t["note_offset"]+mark/2+2
        return label_channel_width(label, radius=t["wire_radius"], head=t["arrow_length"],
                                   port=t["port_radius"], clearance=cardinality_clearance)

    def label_height(label):
        return label_channel_height(label, head=t["arrow_length"], port=t["port_radius"])

    for attempt in range(7):
        try:
            arranged = _separate_column_ports(cells, links, facing=bool(attempt % 2)) if attempt else links
            grid = layout_grid(cells, arranged, top=t["content_top"]+space.extra[1][0],
                               margin=space.margins(margins), widths=WIDTHS,
                               min_width=min_width, column_gap=space.gaps(0, t["column_gap"]),
                               row_gap=space.gaps(1, t["row_gap"]), track_gap=t["track_gap"],
                               halos=dict.fromkeys(keys, t["key_radius"]), label_width=label_width,
                               label_height=label_height)
            grid = replace(grid, bottom=grid.bottom+space.extra[1][-1])
        except LayoutError:
            if last_error is None:
                raise
            break
        boxes = {id: box.expand(t["key_radius"]) if id in keys else box for id, box in grid.boxes.items()}
        inset = t["board_inset"] + 3 if t["name"] == "board" else t["board_inset"]
        bounds = Rect(inset, t["content_top"]-23, grid.width-inset, grid.bottom+22)
        try:
            with budget.share(7-attempt):
                routed = route(boxes, arranged, bounds=bounds, tracks_x=grid.tracks_x, tracks_y=grid.tracks_y,
                               radius=t["wire_radius"], head=t["arrow_length"], port=t["port_radius"],
                               note_offset=t["note_offset"], note_rise=t["note_rise"], budget=budget, names=names,
                               priority=last_error.link_id if last_error else None)
        except RouteError as exc:
            last_error = exc
            if budget.spent:
                break
            if attempt:
                space.widen(exc, links)
        else:
            return grid, routed
    raise last_error


def erd(data, findings, theme, font):
    _schema(data, findings)
    if not failed(findings):
        _semantics(data, findings)
    if failed(findings):
        return None
    t = theme
    keys = _key_cards(data["tables"], data["links"])
    legend = line_legend({wire_kind(link) for link in data["links"]}, data.get("lang"),
                         {item["kind"]: item["label"] for item in data.get("legend", ())})
    grid, routed = _layout(data, t, keys, legend)
    canvas = Canvas(data, t, grid.width, grid.bottom+t["footer_space"], font)
    for i, table in enumerate(data["tables"]):
        box = grid.boxes[table["id"]]
        where = "tables[{}]".format(i)
        canvas.card(box, id=table["id"], key=table["id"] in keys, gap=table.get("gap"),
                    outside=table.get("outside"))
        canvas.card_header(box, table["label"], table["sub"], icon=table.get("icon"),
                           tone=table.get("tone", "gray"), role=table.get("role"), gap=table.get("gap"),
                           outside=table.get("outside"), where=where)
        y = box.top + t["card_header"]
        canvas.hairline(box.left, y, box.right)
        for j, column in enumerate(table["columns"]):
            top = y+5+j*t["row_height"]
            canvas.row(Rect(box.left, top, box.right, top+t["row_height"]), column["id"],
                       where=where+".columns[{}]".format(j), **_row_options(column))
    for link in data["links"]:
        id, kind = link["id"], wire_kind(link)
        drawn = routed[id]
        canvas.wire(id, drawn.points, kind)
        if drawn.label:
            canvas.wire_label(id, drawn.label, link["label"], kind, on_line=drawn.on_line)
        for note, value in zip((drawn.start_note, drawn.end_note), link.get("cardinality", ("N", "1"))):
            canvas.text(*note.center, value, size=t["note_size"], weight=600,
                        fill=t["wire_ink"][kind], anchor="middle", layer="labels")
    canvas.frame_routes(routed.values())
    canvas.footer(grid.bottom+t["footer_space"]-42, legend)
    return canvas


def architecture(data, findings, theme, font):
    validate_graph(data, findings, kinds=("write", "read", "pass", "block", "back"),
                   card_required={"role": choice(*ROLES)})
    if failed(findings):
        return None
    return render_graph(data, theme, font, column_gap=63, row_gap=40, align_parts=True)


FORMS = {"erd": erd, "architecture": architecture, "deployment": deployment,
         "class": class_diagram, "context": context, "data-flow": data_flow}
