"""Tree figures and layered dependency diagrams."""
from collections import defaultdict

from .blocks import draw_card, measure_card
from .draw import Canvas, footer_width, header_width, label_space, pill_width
from .icons import ICONS
from .legacy import example_items, gap, schema, semantics
from .route import Link, Port, Rect, route
from .spec import WidthError, choice, error, failed, record, string
from .theme import WIDTHS
from .widths import text_width


LEGACY_KIND = {
    "term": ("play", "blue", "Start or end", "시작·끝"),
    "doc": ("file", "violet", "Document", "문서"),
    "store": ("db", "green", "Store", "저장소"),
    "proc": ("gear", "gray", "Process", "처리"),
    "decide": ("branch", "violet", "Decision", "결정"),
    "llm": ("bot", "pink", "LLM", "언어 모델"),
    "grade": ("check", "blue", "Grading", "채점"),
}
_LEGACY_HEADER = {"summary": string, "tag": string, "badge": string,
                  "icon": choice(*ICONS), "source": string}


def legacy_header(data, findings):
    """Read an old shape with the optional fields of the themed header."""
    header = {name: data[name] for name in _LEGACY_HEADER if name in data}
    record(header, "spec", findings, {}, _LEGACY_HEADER)
    schema({name: value for name, value in data.items() if name not in header}, findings)
    if failed(findings):
        return None, []
    semantics(data, findings)
    if failed(findings):
        return None, []
    prefix = "다른 방식" if data.get("lang") == "ko" else "Alternative"
    notes = []
    for where, item in example_items(data):
        example = item.get("example")
        alternative = item.get("alternative", "").strip()
        if "example" in item and type(example) is not bool:
            error(findings, "T14", where, "use a boolean example flag", "warn")
        elif example is True and len(alternative.splitlines()) != 1:
            error(findings, "T14", where, "give the example a one-line alternative", "warn")
        elif "alternative" in item and example is not True:
            error(findings, "T14", where, "set example to true to show the alternative", "warn")
        elif example is True:
            notes.append("{} ({}): {}".format(item["label"], prefix, alternative))
    return {"summary": "", **data, "caption": " ".join([data["caption"], *notes])}, notes


def legacy_card(node, lang):
    """Translate a legacy node into a shared card without changing its evidence."""
    icon, tone, en, ko = LEGACY_KIND[node["kind"]]
    suffix = " (예시)" if lang == "ko" else " (example)"
    label = node["label"]
    if node.get("example") is True and not label.rstrip().endswith(suffix):
        label = label.rstrip() + suffix
    chips = [{"label": ko if lang == "ko" else en, "tone": "off"}]
    chips.extend({"label": chip, "tone": "info"} for chip in node.get("chips", ()))
    if node.get("key"):
        chips.append({"label": "주요 단계" if lang == "ko" else "Key step", "tone": "key"})
    if gap(node):
        chips.append({"label": "근거 부족" if lang == "ko" else "Missing evidence", "tone": "off"})
    if node.get("outside"):
        chips.append({"label": "바깥 서비스" if lang == "ko" else "Outside service", "tone": "off"})
    blocks = [{"type": "chips", "items": chips}]
    return dict(id=node["id"], label=label, sub=node["sub"], icon=icon, tone=tone,
                key=node.get("key", False), gap=node.get("gap", False),
                outside=node.get("outside", False), role=node.get("actor_role"), blocks=blocks)


def canvas_width(data, theme, need, legend=()):
    header = header_width(data, theme)
    footer = footer_width(data, theme, legend)
    for where, measured in (("title, summary, tag and badge", header),
                            ("legend and source", footer), ("cards and channels", need)):
        if measured > max(WIDTHS):
            raise WidthError("{} exceed the available width by {:.1f} px"
                             .format(where, measured-max(WIDTHS)))
    return next(width for width in WIDTHS if width >= max(header, footer, need))


def _layer_styles(theme, links, lang):
    names = {"main": ("pass", "Pass", "전달"), "aux": ("grade", "Auxiliary", "보조 전달"),
             "write": ("write", "Write", "쓰기"), "read": ("read", "Read", "읽기")}
    styles = dict(theme)
    for key in ("wire", "wire_ink", "wire_pill", "port_ring"):
        if key in styles:
            styles[key] = dict(styles[key])
    legend, kinds = {}, []
    for link in links:
        kind, en, ko = names[link["kind"]]
        word = ko if lang == "ko" else en
        if gap(link):
            missing = kind+"-unverified"
            stroke, weight, dash = theme["wire"][kind]
            styles["wire"][missing] = stroke, weight, "4 2 1 2" if dash else "2 3"
            for key in ("wire_ink", "wire_pill", "port_ring"):
                if key in styles:
                    styles[key][missing] = theme[key][kind]
            kind = missing
            word += " (미확인)" if lang == "ko" else " (unverified)"
        legend[kind] = word
        kinds.append(kind)
    return styles, list(legend.items()), kinds


def _layer_layout(data, theme, cards, legend, lang):
    t = theme
    margin, pad, col_gap, edge_track = t["margin"], 16, 36, 28
    layers = data["layers"]
    members = defaultdict(list)
    for index, node in enumerate(data["nodes"]):
        members[node["layer"]].append((index, node["id"]))
    # Keep the heading beside the cards and out of the routing corridors.
    title_width = min(214, max(124, *(max(text_width(layer["label"], t["name_size"], 600),
                                         text_width(layer["sub"], t["detail_size"]))
                                     for layer in layers)))
    cols = [0] * max(map(len, members.values()))
    for group in members.values():
        for col, (i, key) in enumerate(group):
            layout = measure_card(cards[key], t, lang=lang, where="nodes[{}]".format(i))
            cols[col] = max(cols[col], layout.min_width)
    start = margin + pad + title_width + 24
    reserved = start + col_gap*(len(cols)-1) + pad + margin + edge_track
    width = canvas_width(data, t, reserved + sum(cols), legend)
    extra = (width-reserved-sum(cols))/len(cols)
    cols = [size+min(extra, max(0, 338-size)) for size in cols]
    layouts, rects, headings, tracks_y, bands = {}, {}, [], [], []
    traffic = defaultdict(int)
    ranks = {layer["id"]: i for i, layer in enumerate(layers)}
    depth = {node["id"]: ranks[node["layer"]] for node in data["nodes"]}
    for link in data["links"]:
        first, last = sorted((depth[link["from"]], depth[link["to"]]))
        for index in range(first, max(first+1, last)):
            traffic[index] += 1
    y = t["content_top"]
    for i, layer in enumerate(layers):
        group = members[layer["id"]]
        for col, (index, key) in enumerate(group):
            layouts[key] = measure_card(cards[key], t, cols[col], lang=lang,
                                        where="nodes[{}]".format(index))
        height = max([42, *(layouts[key].height for _, key in group)])
        bands.append(Rect(margin, y, width-margin, y+height+2*pad))
        # These same rectangles are reserved as obstacles during routing.
        headings.append(Rect(margin+pad, y+pad, margin+pad+title_width, y+pad+42))
        x = start
        for col, (_, key) in enumerate(group):
            rects[key] = Rect(x, y+pad, x+cols[col], y+pad+height)
            x += cols[col]+col_gap
        channel = max(58, 20+traffic[i]*20) if traffic[i] else 36
        tracks_y.append(bands[-1].bottom+channel/2)
        y = bands[-1].bottom+channel
    return width, bands, headings, rects, layouts, depth, tracks_y


def _layer_routes(data, theme, width, bands, heads, boxes, depth, tracks):
    t = theme
    labels, links = {}, []
    for i, link in enumerate(data["links"]):
        a, b = link["from"], link["to"]
        start, end = ("top", "bottom") if depth[a] > depth[b] else ("bottom", "top")
        if depth[a] == depth[b]:
            start = end = "bottom"
        mark = str(link["n"]) if "n" in link else ""
        note = (pill_width(t, mark, 11, 600, reserve=True), 20) if mark else None
        label = " · ".join(link[key] for key in ("gate", "label") if key in link)
        key = "links[{}]".format(i)
        labels[key] = label
        links.append(Link(key, Port(a, (start,), note=note), Port(b, (end,)),
                          label_space(t, label) if label else None))
    m = t["margin"]
    result = route(boxes, links, bounds=Rect(m+3, bands[0].top-12, width-m-3, tracks[-1]+20),
                   obstacles=heads, tracks_x=(width-m-18,), tracks_y=tracks,
                   clearance=10, radius=t["wire_radius"], head=t["arrow_length"],
                   port=t["port_radius"], note_offset=24)
    return result, labels


def layers(data, findings, theme, font):
    data, examples = legacy_header(data, findings)
    if data is None:
        return None
    lang = data.get("lang", "en")
    theme, legend, kinds = _layer_styles(theme, data["links"], lang)
    theme["source"] = theme["on_background"]
    cards = {}
    for node in data["nodes"]:
        card = legacy_card(node, lang)
        card["blocks"].insert(0, {"type": "list", "items": [node["role"]]})
        cards[node["id"]] = card
    width, bands, headings, rects, layouts, depth, tracks = _layer_layout(data, theme, cards, legend, lang)
    boxes = {key: layouts[key].outer(rect) for key, rect in rects.items()}
    routes, labels = _layer_routes(data, theme, width, bands, headings, boxes, depth, tracks)
    numbered = sorted((link["n"], link["note"]) for link in data["links"] if "n" in link)
    bottom = max(bands[-1].bottom, *(point[1] for wire in routes.values() for point in wire.points), 0)
    m = theme["margin"]
    note_width = width-2*m-32
    notes = ["{}  {}".format(n, note) for n, note in numbered]
    two_up = len(notes) > 1 and all(text_width(note, theme["detail_size"]) <= (note_width-24)/2 for note in notes)
    cols = 2 if two_up else 1
    rows = (len(notes)+cols-1)//cols
    height = bottom + (36+21*rows if notes else 0) + (20+21*len(examples) if examples else 0)
    canvas = Canvas(data, theme, width, height+theme["footer_space"], font)
    for i, (band, head, layer) in enumerate(zip(bands, headings, data["layers"])):
        canvas.panel(band)
        canvas.text(head.left, head.top+9, layer["label"], size=theme["name_size"],
                    weight=600, fill=theme["on_background"], limit=head.width,
                    where="layers[{}].label".format(i))
        canvas.text(head.left, head.top+32, layer["sub"], size=theme["detail_size"],
                    fill=theme["on_background"], limit=head.width,
                    where="layers[{}].sub".format(i))
    for node in data["nodes"]:
        key = node["id"]
        draw_card(canvas, rects[key], dict(cards[key], gap=gap(node)), layouts[key])
    for (key, wire), kind, link in zip(routes.items(), kinds, data["links"]):
        canvas.wire(key, wire.points, kind)
        if wire.label:
            canvas.wire_label(key, wire.label, labels[key], kind)
        if wire.start_note:
            x, y = wire.start_note.center
            canvas.pill(x, y, str(link["n"]), "off", size=11, height=19, weight=600, anchor="middle")
    if numbered:
        heading = "층을 오가는 연결" if lang == "ko" else "Boundary crossings"
        y = bottom+23
        canvas.text(m+16, y, heading, weight=600, fill=theme["on_background"])
        cell_width = (note_width+24)/cols
        for i, note in enumerate(notes):
            canvas.text(m+16+i%cols*cell_width, y+22+i//cols*21, note,
                        size=theme["detail_size"], fill=theme["on_background"],
                        limit=cell_width-24, where="boundary note")
    for i, note in enumerate(examples):
        canvas.text(m+16, height-13-(len(examples)-1-i)*21, note, size=theme["detail_size"],
                    fill=theme["on_background"], limit=note_width, where="example note")
    canvas.footer(height+32, legend)
    return canvas


FORMS = {"layers": layers}
