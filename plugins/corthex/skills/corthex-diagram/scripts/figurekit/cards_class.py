"""Class diagrams with member rows and checked UML relationship ends."""
from .cards_graph import render_graph, validate_graph
from .draw import _attrs, _coords, _n, _source
from .route import Rect
from .spec import array, choice, error, failed, integer, record, string


_RELATIONS = {
    "inherit": ("pass", "solid", "triangle", "Inheritance", "상속"),
    "implement": ("pass", "5 4", "triangle", "Implementation", "구현"),
    "contain": ("key", "solid", "diamond", "Composition", "포함"),
    "depend": ("pass", "2 4", "open", "Dependency", "의존"),
}
_CATEGORIES = {"class": ("Class", "클래스", "off"), "interface": ("Interface", "인터페이스", "info"),
               "data": ("Data", "데이터", "ok")}
_MEMBERS = array(lambda value: isinstance(value, dict))


def _head(canvas, id, tip, next_point, shape, color, width):
    x, y = tip
    dx, dy = next_point[0]-x, next_point[1]-y
    distance = abs(dx)+abs(dy)
    length = min(12, distance*.52)
    ux, uy = dx/distance, dy/distance
    along = length/2 if shape == "diamond" else length
    half = length*.47
    side1 = (x+ux*along-uy*half, y+uy*along+ux*half)
    side2 = (x+ux*along+uy*half, y+uy*along-ux*half)
    points = [side1, tip, side2]
    if shape == "diamond":
        points.append((x+ux*length, y+uy*length))
    fill = {"triangle": canvas.theme["card"], "diamond": color, "open": "none"}[shape]
    path = "M" + " L".join(" ".join(_n(v) for v in p) for p in points)
    if shape != "open":
        path += " Z"
    xs, ys = zip(*points)
    box = _coords(Rect(min(xs), min(ys), max(xs), max(ys))) if id else None
    canvas.add("<path"+_attrs(d=path, fill=fill, stroke=color, stroke_width=width,
                              stroke_linejoin="round", stroke_linecap="round", data_diagram_box=box,
                              data_diagram_arrow_for="wire-"+id if id else None,
                              data_diagram_decoration=None if id else "true")+"/>", "wires" if id else "labels")


def _paint_wires(canvas, items, routed):
    for item in items:
        id, relation = item["id"], item["kind"]
        style, dash, shape, _, _ = _RELATIONS[relation]
        wire = routed[id]
        stroke, sw, _ = canvas.theme["wire"][style]
        canvas.wire(id, wire.points, style, start=False, arrow=False, dash="" if dash == "solid" else dash)
        a, b = wire.points[:2] if shape in ("triangle", "diamond") else tuple(reversed(wire.points[-2:]))
        _head(canvas, id, a, b, shape, stroke, sw)
        if wire.label:
            canvas.wire_label(id, wire.label, item["label"], style)


def _paint_footer(canvas, y, legend):
    t = canvas.theme
    x = t["margin"]
    for relation, text in legend:
        if relation == "sign":
            canvas.text(x, y, text, size=t["legend_size"], weight=500, fill=t["on_background"], layer="labels")
            continue
        style, dash, shape, _, _ = _RELATIONS[relation]
        color, sw, _ = t["wire"][style]
        right = x+t["legend_sample"]
        canvas.add("<line"+_attrs(x1=_n(x), y1=_n(y), x2=_n(right), y2=_n(y), stroke=color,
                                  stroke_width=sw, stroke_dasharray=dash if dash != "solid" else None,
                                  data_diagram_decoration="true")+"/>", "labels")
        tip, back = ((right, y), (x, y)) if shape == "open" else ((x, y), (right, y))
        _head(canvas, None, tip, back, shape, color, sw)
        x = canvas.text(right+8, y, text, size=t["legend_size"], weight=500,
                        fill=t["on_background"], layer="labels").right+t["legend_spacing"]
    canvas.text(canvas.width-t["margin"], y, _source(canvas.data), size=t["source_size"],
                fill=t["source"], anchor="end", layer="labels")


def class_diagram(data, findings, theme, font):
    validate_graph(data, findings, kinds=tuple(_RELATIONS), card_required={
        "kind": choice(*_CATEGORIES), "sub": string, "attributes": _MEMBERS, "methods": _MEMBERS,
    }, card_optional={"more": integer})
    if failed(findings):
        return None
    for i, card in enumerate(data["cards"]):
        for section in ("attributes", "methods"):
            for j, item in enumerate(card[section]):
                record(item, "cards[{}].{}[{}]".format(i, section, j), findings,
                       {"label": string, "visibility": choice("public", "private"), "type": string})
    by_id = {card["id"]: card for card in data["cards"]}
    for i, item in enumerate(data["links"]):
        if item["kind"] in ("inherit", "implement"):
            parent, child = (by_id[item[end].split(".")[0]] for end in ("from", "to"))
            if parent["row"] >= child["row"] or "." in item["from"] or "." in item["to"]:
                error(findings, "T3", "links[{}]".format(i), "place the parent above the child for inheritance")
    if failed(findings):
        return None

    ko = data.get("lang") == "ko"
    cards, links = [], []
    for card in data["cards"]:
        blocks = []
        for section, title in (("attributes", "속성" if ko else "Attributes"), ("methods", "메서드" if ko else "Methods")):
            if card[section]:
                items = [{"label": ("+ " if item["visibility"] == "public" else "− ")+item["label"],
                          "values": [{"label": item["type"], "tone": "info"}]} for item in card[section]]
                blocks.extend(({"type": "heading", "label": title}, {"type": "rows", "items": items}))
        if card.get("more"):
            blocks.append({"type": "heading", "label": "외 {}개".format(card["more"]) if ko else
                           "{} more members".format(card["more"])})
        en, kr, tone = _CATEGORIES[card["kind"]]
        cards.append(dict(card, blocks=blocks+card.get("blocks", []), compact=True,
                          badge={"label": kr if ko else en, "tone": tone}))
    def order(item):
        if item["kind"] in ("inherit", "implement"):
            child = by_id[item["to"]]
            return (0, item["from"], child["col"], child["row"])
        return (1, item["id"], 0, 0)

    for item in sorted(data["links"], key=order):
        links.append(dict(item, from_side="bottom", to_side="top")
                     if item["kind"] in ("inherit", "implement") else item)
    names = {item["kind"]: item["label"] for item in data.get("legend", ())}
    kinds = dict.fromkeys([*names, *(item["kind"] for item in links)])
    legend = [(kind, names.get(kind, _RELATIONS[kind][4 if ko else 3]))
              for kind in kinds if any(item["kind"] == kind for item in links)]
    legend.append(("sign", "+ 공개  ·  − 비공개" if ko else "+ Public  ·  − Private"))
    return render_graph(dict(data, cards=cards, links=links), theme, font, legend=legend,
                        paint_wires=_paint_wires, paint_footer=_paint_footer,
                        row_gap=53, target_width=1440)
