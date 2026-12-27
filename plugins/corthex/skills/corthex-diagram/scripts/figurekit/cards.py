"""Card forms. ERD cards give each table field an optional link port."""
from time import perf_counter

from .cards_class import class_diagram
from .cards_context import context
from .cards_data_flow import data_flow
from .cards_deployment import deployment
from .cards_graph import render_graph, validate_graph
from .draw import Canvas, boundary_text, footer_width, header_width, label_space, line_legend, pill_width, row_width
from .icons import ICONS
from .route import Cell, Link, Port, Rect, RouteError, layout_grid, route
from .spec import (OBJECTS, LayoutError, WidthError, array, boolean, check_key_budget, choice,
                   error, failed, form_fields, identifier, integer, record, string, unique)
from .theme import BADGE_NAME_GAP, LINE_LABELS, ROLES, SMALL_PILL_SIZE, THEMES, WIDTHS
from .widths import text_width


LINE_KINDS = tuple(kind for kind in LINE_LABELS if kind != "key")
VALUE_TONES = tuple(tone for tone in THEMES["board"]["pill"] if tone not in ("tag", "status"))


def _mapping(value):
    return isinstance(value, dict)


def _endpoint(value):
    return isinstance(value, str) and 1 <= len(value.split(".")) <= 2 and all(
        identifier(part) for part in value.split("."))


def _span(value):
    return isinstance(value, list) and len(value) == 2 and all(integer(n) and 1 <= n <= 15 for n in value)


def _cardinality(value):
    return isinstance(value, list) and len(value) == 2 and all(choice("1", "N")(mark) for mark in value)


def _schema(data, findings):
    form_fields(data, findings, {"tables": OBJECTS, "links": array(_mapping)}, {"legend": array(_mapping)})
    if "icon" in data and not choice(*ICONS)(data["icon"]):
        error(findings, "T1", "spec.icon", "use a listed line icon")
    if failed(findings):
        return
    for i, table in enumerate(data["tables"]):
        where = "tables[{}]".format(i)
        record(table, where, findings, {"id": identifier, "label": string, "sub": string,
                                       "col": integer, "row": integer, "columns": OBJECTS},
               {"span": _span, "icon": choice(*ICONS), "tone": choice(*THEMES["board"]["tone"]),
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
               {"id": identifier, "from": _endpoint, "to": _endpoint, "kind": choice(*LINE_KINDS)},
               {"path": choice("key"), "label": string, "cardinality": _cardinality})
    for i, item in enumerate(data.get("legend", ())):
        record(item, "legend[{}]".format(i), findings, {"kind": choice(*LINE_LABELS), "label": string})


def _parts(reference):
    card, _, column = reference.partition(".")
    return card, column


def _semantics(data, findings):
    tables, links = data["tables"], data["links"]
    if len(tables) > 15 or len(links) > 20:
        error(findings, "T3", "spec", "use at most 15 cards and 20 links; split an overview and a detail figure")
    unique([t["id"] for t in tables], findings, "tables")
    unique([link["id"] for link in links], findings, "links")
    unique([item["kind"] for item in data.get("legend", ())], findings, "legend")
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
        result.append(Link(item["id"], *ports, label=label))
    return result


def _kind(link):
    return "key" if link.get("path") == "key" else link["kind"]


def _layout(data, theme, keys, legend):
    t = theme
    deadline = perf_counter()+2.65
    cells = [_cell(table, i, t, data.get("lang")) for i, table in enumerate(data["tables"])]
    links = _links(data, t, keys)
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
    for extra in (0, 18, 36):
        try:
            grid = layout_grid(cells, links, top=t["content_top"], margin=margins, widths=WIDTHS,
                               min_width=min_width, column_gap=t["column_gap"]+extra,
                               row_gap=t["row_gap"]+extra, track_gap=t["track_gap"],
                               halos=dict.fromkeys(keys, t["key_radius"]))
        except LayoutError:
            if last_error is None:
                raise
            break
        boxes = {id: box.expand(t["key_radius"]) if id in keys else box for id, box in grid.boxes.items()}
        inset = t["board_inset"] + 3 if t["name"] == "board" else t["board_inset"]
        bounds = Rect(inset, t["content_top"]-23, grid.width-inset, grid.bottom+22)
        try:
            routed = route(boxes, links, bounds=bounds, tracks_x=grid.tracks_x, tracks_y=grid.tracks_y,
                           radius=t["wire_radius"], head=t["arrow_length"], port=t["port_radius"],
                           note_offset=t["note_offset"], note_rise=t["note_rise"], deadline=deadline)
        except RouteError as exc:
            last_error = exc
            if perf_counter() >= deadline:
                break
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
    legend = line_legend({_kind(link) for link in data["links"]}, data.get("lang"),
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
        id, kind = link["id"], _kind(link)
        drawn = routed[id]
        canvas.wire(id, drawn.points, kind)
        if drawn.label:
            canvas.wire_label(id, drawn.label, link["label"], kind)
        for note, value in zip((drawn.start_note, drawn.end_note), link.get("cardinality", ("N", "1"))):
            canvas.text(*note.center, value, size=t["note_size"], weight=600,
                        fill=t["wire_ink"][kind], anchor="middle", layer="labels")
    canvas.footer(grid.bottom+t["footer_space"]-42, legend)
    return canvas


def architecture(data, findings, theme, font):
    validate_graph(data, findings, kinds=("write", "read", "pass", "block", "back"),
                   card_required={"role": choice(*ROLES)})
    if failed(findings):
        return None
    columns = {i for card in data["cards"] for i in range(card["col"], card["col"]+card.get("span", (1, 1))[0])}
    # Leave space for the stage's opaque pills alongside the routing clearance.
    stage = theme["label_on_line"]
    gaps = (110, 88, 100, 140) if stage else (96, 74, 86, 126)
    return render_graph(data, theme, font, column_gap=gaps if len(columns) == 5 else 63, row_gap=40, align_parts=True)


FORMS = {"erd": erd, "architecture": architecture, "deployment": deployment,
         "class": class_diagram, "context": context, "data-flow": data_flow}
