"""Tree figures and layered dependency diagrams."""
from collections import Counter, defaultdict

from .blocks import draw_blocks, draw_card, measure_blocks, measure_card, validate_card
from .draw import Canvas, footer_width, header_width, label_space, number_width, pill_width
from .icons import ICONS
from .form_spec import example_items, gap, schema, semantics
from .route import SIDES, Cell, Link, Port, Rect, RouteBudget, RouteError, RoutingSpace, link_order, link_tie, route
from .spec import (OBJECTS, LayoutError, WidthError, accepts, array, boolean, check_key_budget, choice,
                   error, example_label, failed, form_fields, identifier, mapping, record, string, unique)
from .theme import BADGE_NAME_GAP, NUMBER_GAP, NUMBER_SIDE, ROLE_ICONS, SMALL_PILL_SIZE, MINDMAP_TONES, ROLES, WIDTHS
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
        alternative = item.get("alternative", "")
        if "example" in item and type(example) is not bool:
            error(findings, "T14", where, "use a boolean example flag", "warn")
        elif example is True and len(alternative.strip().splitlines()) != 1:
            error(findings, "T14", where, "give the example a one-line alternative", "warn")
        elif "alternative" in item and example is not True:
            error(findings, "T14", where, "set example to true to show the alternative", "warn")
        elif example is True:
            notes.append("{} ({}): {}".format(item["label"], prefix, alternative))
    return {"summary": "", **data, "caption": " ".join([data["caption"], *notes])}, notes


def legacy_card(node, lang):
    """Translate a legacy node into a shared card without changing its evidence."""
    icon, tone, en, ko = LEGACY_KIND[node["kind"]]
    label = example_label(node["label"], node.get("example"), lang)
    chips = [{"label": ko if lang == "ko" else en, "tone": "off"}]
    chips.extend({"label": chip, "tone": "info"} for chip in node.get("chips", ()))
    if node.get("key"):
        chips.append({"label": "핵심 단계" if lang == "ko" else "Key step", "tone": "key"})
    if gap(node):
        chips.append({"label": "근거 없음" if lang == "ko" else "Missing evidence", "tone": "off"})
    if node.get("outside"):
        chips.append({"label": "외부 서비스" if lang == "ko" else "Outside service", "tone": "off"})
    blocks = [{"type": "chips", "items": chips}]
    icon = ROLE_ICONS.get(node.get("actor_role"), icon)
    return dict(id=node["id"], label=label, sub=node["sub"], icon=icon, tone=tone,
                key=node.get("key", False), gap=node.get("gap", False),
                outside=node.get("outside", False), role=node.get("actor_role"), blocks=blocks)


def badge_header_width(card, theme, lang):
    """Reserve one line for a title and its right-aligned role or category."""
    if card.get("badge"):
        label = card["badge"]["label"]
    elif card.get("role"):
        label = ROLES[card["role"]][int(lang == "ko")]
    else:
        return 0
    icon = theme["badge_size"]+10 if card.get("icon") else 0
    return (2*theme["card_padding"] + icon + BADGE_NAME_GAP + pill_width(theme, label, SMALL_PILL_SIZE, 600, reserve=True)
            + text_width(card["label"], theme["name_size"], 600))


def canvas_width(data, theme, need, legend=(), *, fields):
    header = header_width(data, theme)
    footer = footer_width(data, theme, legend)
    for where, measured in (("title, summary, tag or badge", header),
                            ("legend or source", footer), (fields, need)):
        if measured > max(WIDTHS):
            raise WidthError("{} need {:.1f} px more room; shorten those fields or split the figure"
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


def _layer_layout(data, theme, cards, legend, lang, space):
    t = theme
    margin, pad, col_gap = t["margin"], 16, 32
    layers = data["layers"]
    members = defaultdict(list)
    for index, node in enumerate(data["nodes"]):
        members[node["layer"]].append((index, node["id"]))
    # Keep the heading beside the cards and out of the routing corridors.
    title_width = min(214, max(124, *(max(text_width(layer["label"], t["name_size"], 600),
                                         text_width(layer["sub"], t["detail_size"]))
                                     for layer in layers)))
    cols = [0] * max(map(len, members.values()))
    full_chips = list(cols)
    for group in members.values():
        for col, (i, key) in enumerate(group):
            layout = measure_card(cards[key], t, lang=lang, min_width=180, where="nodes[{}]".format(i))
            cols[col] = max(cols[col], layout.min_width, badge_header_width(cards[key], t, lang))
            items = cards[key]["blocks"][-1]["items"]
            chip_width = sum(pill_width(t, item["label"], reserve=True)+t["pill_gap"] for item in items)-t["pill_gap"]
            full_chips[col] = max(full_chips[col], chip_width+2*t["card_padding"])
    dense = len(cols) >= 4
    if dense:
        col_gap = 20
        title_width = min(title_width, 94)
    start = margin + pad + title_width + (12 if dense else 24) + space.extra[0][0]
    column_gaps = space.gaps(0, col_gap)
    reserved = start + sum(column_gaps) + pad + margin + space.extra[0][-1]
    minimum = max(cols)
    single_row = max(minimum, *full_chips)
    if reserved+single_row*len(cols) <= max(WIDTHS):
        minimum = single_row
    width = canvas_width(data, t, reserved + minimum*len(cols), legend,
                         fields="nodes[].label, nodes[].sub or links[].note")
    cols = [(width-reserved)/len(cols)] * len(cols)
    layouts, rects, headings, tracks_y, bands = {}, {}, [], [], []
    heading_layouts = []
    traffic = defaultdict(int)
    ranks = {layer["id"]: i for i, layer in enumerate(layers)}
    depth = {node["id"]: ranks[node["layer"]] for node in data["nodes"]}
    for link in data["links"]:
        first, last = sorted((depth[link["from"]], depth[link["to"]]))
        for index in range(first, max(first+1, last)):
            traffic[index] += 1
    y = t["content_top"]+space.extra[1][0]
    for i, layer in enumerate(layers):
        group = members[layer["id"]]
        for col, (index, key) in enumerate(group):
            layouts[key] = measure_card(cards[key], t, cols[col], lang=lang, min_width=180,
                                        where="nodes[{}]".format(index))
        title = measure_blocks([{"type": "heading", "label": layer["label"]}],
                               dict(t, detail_size=t["name_size"]-.5, sub=t["on_background"]),
                               title_width, where="layers[{}].label".format(i))
        description = measure_blocks([{"type": "heading", "label": layer["sub"]}],
                                     dict(t, sub=t["on_background"]), title_width,
                                     where="layers[{}].sub".format(i))
        head_height = title.height+7+description.height
        height = max([head_height, *(layouts[key].height for _, key in group)])
        bands.append(Rect(margin, y, width-margin, y+height+2*pad))
        # These same rectangles are reserved as obstacles during routing.
        headings.append(Rect(margin+pad, y+pad, margin+pad+title_width, y+pad+head_height))
        heading_layouts.append((title, description))
        x = start
        for col, (_, key) in enumerate(group):
            rects[key] = Rect(x, y+pad, x+cols[col], y+pad+height)
            x += cols[col]+(column_gaps[col] if col < len(column_gaps) else 0)
        channel = max(48, 20+traffic[i]*15) if traffic[i] else 34
        channel += space.extra[1][i+1]
        tracks_y.append(bands[-1].bottom+channel/2)
        y = bands[-1].bottom+channel
    return width, bands, headings, heading_layouts, rects, layouts, depth, tracks_y


def _layer_links(data, theme, positions, flexible):
    t = theme
    labels, links = {}, []
    index = {id(link): i for i, link in enumerate(data["links"])}
    for link in link_order(data["links"], data["nodes"]):
        i, a, b = index[id(link)], link["from"], link["to"]
        col, row = positions[a]
        next_col, next_row = positions[b]
        if row == next_row:
            start, end = ("left", "right") if col > next_col else ("right", "left")
        else:
            start, end = ("top", "bottom") if row > next_row else ("bottom", "top")
        mark = str(link["n"]) if "n" in link else ""
        note = (number_width(mark),)*2 if mark else None
        label = " · ".join(link[key] for key in ("gate", "label") if key in link)
        key = "links[{}]".format(i)
        labels[key] = label
        source_sides = (start,) if not flexible else (start, *(side for side in SIDES if side != start))
        target_sides = (end,) if not flexible else (end, *(side for side in SIDES if side != end))
        links.append(Link(key, Port(a, source_sides, note=note), Port(b, target_sides),
                          label_space(t, label) if label else None, link_tie(link)))
    return links, labels


def layers(data, findings, theme, font):
    data, examples = legacy_header(data, findings)
    if data is None:
        return None
    data.setdefault("icon", "layers")
    lang = data.get("lang", "en")
    theme, legend, kinds = _layer_styles(theme, data["links"], lang)
    theme["source"] = theme["on_background"]
    cards = {}
    for node in data["nodes"]:
        card = legacy_card(node, lang)
        card["blocks"].insert(0, {"type": "list", "items": [node["role"]]})
        cards[node["id"]] = card
    counts = Counter()
    order = {layer["id"]: i for i, layer in enumerate(data["layers"])}
    positions = {}
    for node in data["nodes"]:
        row = order[node["layer"]]
        positions[node["id"]] = (counts[row], row)
        counts[row] += 1
    space = RoutingSpace([Cell(id, col, row, 1, 1) for id, (col, row) in positions.items()], rows=order.values())
    budget = RouteBudget()
    last_error = None
    routes = None
    m = theme["margin"]
    names = {id: card["label"] for id, card in cards.items()}
    for attempt in range(7):
        try:
            width, bands, headings, heading_layouts, rects, layouts, _, tracks = _layer_layout(
                data, theme, cards, legend, lang, space)
        except WidthError:
            if last_error is None:
                raise
            raise last_error
        boxes = {key: layouts[key].outer(rect) for key, rect in rects.items()}
        links, labels = _layer_links(data, theme, positions, flexible=bool(attempt))
        try:
            with budget.share(7-attempt):
                routes = route(boxes, links, bounds=Rect(m+3, theme["content_top"]-12, width-m+28, tracks[-1]+20),
                               obstacles=headings, tracks_x=(width-m+18,), tracks_y=tracks,
                               clearance=10, radius=theme["wire_radius"], head=theme["arrow_length"],
                               port=theme["port_radius"], note_offset=30, names=names, budget=budget,
                               priority=last_error.link_id if last_error else None)
        except RouteError as exc:
            last_error = exc
            if budget.spent:
                break
            if attempt:
                space.widen(exc, links)
        else:
            break
    if routes is None:
        raise last_error
    numbered = sorted((link["n"], link["note"]) for link in data["links"] if "n" in link)
    bottom = max(bands[-1].bottom, *(point[1] for wire in routes.values() for point in wire.points), 0)
    note_width = width-2*m-32
    badge_space = max((number_width(n) for n, _ in numbered), default=NUMBER_SIDE)
    longest = max((text_width(note, theme["detail_size"]) for _, note in numbered), default=0)
    cols = max(1, min(4, len(numbered), int((note_width+16)/(longest+badge_space+28))))
    rows = (len(numbered)+cols-1)//cols
    height = bottom + (40+30*rows if numbered else 0) + (20+21*len(examples) if examples else 0)
    canvas = Canvas(data, theme, width, height+theme["footer_space"], font)
    for band, head, (title, description) in zip(bands, headings, heading_layouts):
        canvas.panel(band)
        split = head.top+title.height
        draw_blocks(canvas, Rect(head.left, head.top, head.right, split), title)
        draw_blocks(canvas, Rect(head.left, split+7, head.right, head.bottom), description)
    for node in data["nodes"]:
        key = node["id"]
        draw_card(canvas, rects[key], dict(cards[key], gap=gap(node)), layouts[key])
    for i, (kind, link) in enumerate(zip(kinds, data["links"])):
        key = "links[{}]".format(i)
        wire = routes[key]
        canvas.wire(key, wire.points, kind)
        if wire.label:
            canvas.wire_label(key, wire.label, labels[key], kind, on_line=wire.on_line)
        if wire.start_note:
            canvas.number(wire.start_note.left, wire.start_note.top, link["n"])
    if numbered:
        heading = "층을 오가는 연결" if lang == "ko" else "Boundary crossings"
        y = bottom+23
        canvas.text(m+16, y, heading, weight=600, fill=theme["on_background"])
        cell_width = (note_width+16)/cols
        for i, (n, note) in enumerate(numbered):
            x, cy = m+16+i%cols*cell_width, y+28+i//cols*30
            canvas.number(x, cy-number_width(n)/2, n)
            canvas.text(x+badge_space+NUMBER_GAP, cy, note,
                        size=theme["detail_size"], fill=theme["on_background"],
                        limit=cell_width-badge_space-24, where="boundary note")
    for i, note in enumerate(examples):
        canvas.text(m+16, height-13-(len(examples)-1-i)*21, note, size=theme["detail_size"],
                    fill=theme["on_background"], limit=note_width, where="example note")
    canvas.footer(height+32, legend)
    return canvas


def _fan(canvas, name, box, targets, *, right=True, arrow=True, center_start=False):
    """Paint every segment of a shared trunk exactly once."""
    if not targets:
        return
    edge = box.right if right else box.left
    cy = box.center[1]
    tips = []
    for target in targets:
        target_y = target.center[1]
        if center_start and abs(target_y-cy) < 20 and target.top+16 <= cy <= target.bottom-16:
            target_y = cy
        tips.append((target.left if right else target.right, target_y))
    if not center_start:
        near = min(tips, key=lambda point: abs(point[1]-cy))[1]
        if abs(near-cy) < 20 and box.top+16 <= near <= box.bottom-16:
            cy = near
    origin = edge, cy
    if len(tips) == 1 and tips[0][1] == cy:
        canvas.wire(name, (origin, tips[0]), arrow=arrow)
        return
    x = (edge+(min if right else max)(point[0] for point in tips))/2
    joint = x, cy
    if len(tips) == 1:
        tip = tips[0]
        canvas.wire(name, (origin, joint, (x, tip[1]), tip), arrow=arrow)
        return
    canvas.wire(name+"-feed", (origin, joint), arrow=False)
    color = canvas.theme["wire"]["pass"][0]
    canvas.dot(*joint, 1.8, fill=color, layer="wires")
    for i, tip in enumerate(tips):
        if tip[1] == cy:
            canvas.wire(name+"-center-"+str(i), (joint, tip), start=False, arrow=arrow)
    for token, sign in (("upper", -1), ("lower", 1)):
        side = sorted((tip for tip in tips if (tip[1]-cy)*sign > 0),
                      key=lambda point: abs(point[1]-cy))
        previous = joint
        for i, tip in enumerate(side):
            next_joint = x, tip[1]
            part = "{}-{}-{}".format(name, token, i)
            if i+1 == len(side):
                canvas.wire(part, (previous, next_joint, tip), start=False, arrow=arrow)
            else:
                canvas.wire(part+"-stem", (previous, next_joint), start=False, arrow=False)
                canvas.wire(part, (next_joint, tip), start=False, arrow=arrow)
                canvas.dot(*next_joint, 1.8, fill=color, layer="wires")
            previous = next_joint


@accepts("a path that starts with one /")
def _path(value):
    return string(value) and value.startswith("/") and not value.startswith("//")


@accepts("text or an object")
def _section(value):
    return string(value) or isinstance(value, dict)


def _sitemap_tree(data, findings):
    form_fields(data, findings, {"screens": OBJECTS}, {"shells": OBJECTS})
    if failed(findings):
        return None
    for i, screen in enumerate(data["screens"]):
        record(screen, "screens[{}]".format(i), findings,
               {"id": identifier, "label": string, "path": _path, "sections": array(_section, 1),
                "status": string, "access": string},
               {"parent": identifier, "shell": identifier, "key": boolean})
        if isinstance(screen.get("sections"), list):
            for j, section in enumerate(screen["sections"]):
                if isinstance(section, dict):
                    record(section, "screens[{}].sections[{}]".format(i, j), findings,
                           {"label": string}, {"icon": choice(*ICONS)})
    shells = data.get("shells", ())
    for i, shell in enumerate(shells):
        record(shell, "shells[{}]".format(i), findings, {"id": identifier, "label": string},
               {"sub": string})
    if failed(findings):
        return None
    unique([screen["id"] for screen in data["screens"]], findings, "screens")
    unique([shell["id"] for shell in shells], findings, "shells")
    check_key_budget(data["screens"], findings, "screens")
    screens = {screen["id"]: screen for screen in data["screens"]}
    shell_ids = {shell["id"] for shell in shells}
    children = defaultdict(list)
    for i, screen in enumerate(screens.values()):
        parent = screen.get("parent")
        if parent is not None and parent not in screens:
            error(findings, "T2", "screens[{}].parent".format(i), "unknown parent screen ID")
        if "shell" in screen and screen["shell"] not in shell_ids:
            error(findings, "T2", "screens[{}].shell".format(i), "unknown shared shell ID")
        children[parent].append(screen["id"])
    for i, shell in enumerate(shells):
        if not any(screen.get("shell") == shell["id"] for screen in screens.values()):
            error(findings, "T2", "shells[{}]".format(i), "assign a screen to this shell")
    if failed(findings):
        return None
    levels = [children[None]]
    while levels[-1]:
        levels.append([child for key in levels[-1] for child in children[key]])
    levels.pop()
    if sum(map(len, levels)) != len(screens):
        error(findings, "T2", "screens.parent", "each screen must have a path to a root without a cycle")
        return None
    return screens, children, levels


def _screen_chips(values):
    chips = []
    if "access" in values:
        chips.append({"label": values["access"], "tone": "info"})
    if "status" in values:
        status = values["status"]
        chips.append({"label": status, "tone": "ok" if status.casefold() in ("active", "운영 중", "사용 중") else "off"})
    return chips


def _shared_screen_values(shells, screens):
    shared = {}
    for shell in shells:
        members = [screen for screen in screens.values() if screen.get("shell") == shell["id"]]
        common = {}
        for field in ("access", "status"):
            value, count = Counter(screen[field] for screen in members).most_common(1)[0]
            if count >= 2 and count*2 > len(members):
                common[field] = value
        shared[shell["id"]] = common
    return shared


def _screen_content(screen, shared, wide=False):
    values = shared.get(screen.get("shell"), {})
    chips = _screen_chips({field: screen[field] for field in ("access", "status")
                           if screen[field] != values.get(field)})
    content = [{"type": "chips", "items": chips}] if chips else []
    parts = []
    for i, section in enumerate(screen["sections"]):
        part = {"label": section} if isinstance(section, str) else section
        drawn = {"label": part["label"], "icon": part.get("icon", "list")}
        if not wide:
            drawn["id"] = "section-"+str(i)
        parts.append(drawn)
    return content + [{"type": "tiles" if wide else "parts", "items": parts}]


def _screen_layouts(data, theme, screens, levels, shared):
    t = theme
    pad, gap_width = t["card_padding"], 56
    edge = t["margin"] + (14 if data.get("shells") else 0)
    name_theme = dict(t, detail_size=17.5, sub=t["ink"])
    indexes = {screen["id"]: i for i, screen in enumerate(data["screens"])}
    content = {key: _screen_content(screen, shared) for key, screen in screens.items()}
    names = {key: [{"type": "heading", "label": screen["label"]}] for key, screen in screens.items()}
    widths, heights, layouts = [], {}, {}
    for level in levels:
        width = 216
        for key in level:
            screen = screens[key]
            where = "screens[{}]".format(indexes[key])
            path = text_width(screen["path"], t["source_size"])
            title = measure_blocks(names[key], name_theme, where=where).min_width
            body = measure_blocks(content[key], t, where=where).min_width
            width = max(width, max(path+16, title, body)+2*pad,
                        text_width(key, t["source_size"], 500)+2*pad+40)
        widths.append(width)
    legend = [("pass", "화면 이동" if data.get("lang") == "ko" else "Navigation")] if len(levels) > 1 else []
    needed = 2*edge+sum(widths)+gap_width*(len(widths)-1)
    width = canvas_width(data, t, needed, legend, fields="screens[].label or screens[].path")
    extra = (width-needed)/len(widths)
    widths = [w+min(extra, max(0, 320-w)) for w in widths]
    x = (width-sum(widths)-gap_width*(len(widths)-1))/2
    xpos = {}
    for level, column in zip(levels, widths):
        for key in level:
            where = "screens[{}]".format(indexes[key])
            title = measure_blocks(names[key], name_theme, column-2*pad, where=where+".label")
            body = measure_blocks(content[key], t, column-2*pad, where=where+".sections")
            layouts[key] = title, body
            heights[key] = 89+title.height+body.height
            xpos[key] = x, x+column
        x += column+gap_width
    return width, heights, layouts, xpos, legend


def _tree_positions(roots, children, levels, heights, xpos, top, spacing):
    spans, anchors, offsets, depth = {}, {}, {}, {}
    for level in reversed(levels):
        for key in level:
            branch = children[key]
            height = heights[key]
            center = height/2
            offsets[key] = {}
            depth[key] = 0
            if branch:
                main = max(branch, key=depth.__getitem__)
                center = max(center, anchors[main])
                offsets[key][main] = center-anchors[main]
                depth[key] = depth[main]+1
            bottom = max([center+height/2]+[y+spans[child] for child, y in offsets[key].items()])
            for child in branch:
                if child not in offsets[key]:
                    offsets[key][child] = bottom+spacing
                    bottom += spacing+spans[child]
            spans[key], anchors[key] = bottom, center
    rects = {}

    def place(key, y):
        height, cy = heights[key], y+anchors[key]
        for child, offset in offsets[key].items():
            place(child, y+offset)
        left, right = xpos[key]
        rects[key] = Rect(left, cy-height/2, right, cy+height/2)

    for key in roots:
        place(key, top)
        top += spans[key]+spacing
    return rects


def _widen_screen_leaves(screens, shared, levels, children, rects, xpos, layouts, heights, theme):
    """Use vacant columns beside short branches for pairs of screen sections."""
    pad = theme["card_padding"]
    name_theme = dict(theme, detail_size=17.5, sub=theme["ink"])
    for level, later in zip(levels, levels[1:]):
        right = xpos[later[0]][1]
        for key in level:
            if children[key] or len(screens[key]["sections"]) < 2:
                continue
            box = rects[key]
            reserve = Rect(box.right+2, box.top-14, right+2, box.bottom+14)
            if any(reserve.touches(other) for other in rects.values()):
                continue
            width = right-box.left-2*pad
            body = _screen_content(screens[key], shared, wide=True)
            if width < measure_blocks(body, theme).min_width:
                continue
            new_body = measure_blocks(body, theme, width)
            name = measure_blocks([{"type": "heading", "label": screens[key]["label"]}], name_theme, width)
            height = 89+name.height+new_body.height
            if height < heights[key]:
                xpos[key], layouts[key], heights[key] = (box.left, right), (name, new_body), height


def _shell_panels(shells, screens, rects, shared, theme, clearance=0):
    panels = []
    for shell in shells:
        members = {key for key, screen in screens.items() if screen.get("shell") == shell["id"]}
        boxes = [rects[key] for key in members]
        panel_width = max(box.right for box in boxes)-min(box.left for box in boxes)+28
        chips = _screen_chips(shared[shell["id"]])
        strip = sum(pill_width(theme, chip["label"], reserve=True)+theme["pill_gap"] for chip in chips)
        if strip > panel_width-56:
            raise WidthError("shared shell pills exceed the panel width by {:.1f} px"
                             .format(strip-panel_width+56))
        label = max(text_width(shell["label"], theme["name_size"], 600),
                    text_width(shell.get("sub", ""), theme["detail_size"]))
        same_line = label+strip+70 <= panel_width
        head = (74 if shell.get("sub") else 54) + (28 if chips and not same_line else 0)
        panel = Rect(min(box.left for box in boxes)-14, min(box.top for box in boxes)-head,
                     max(box.right for box in boxes)+14, max(box.bottom for box in boxes)+14)
        affected = [key for key, rect in rects.items() if key not in members and panel.expand(clearance).touches(rect)]
        affected += [other_shell["id"] for other_shell, other, _, _ in panels if panel.touches(other)]
        if affected:
            raise LayoutError(
                'shell "{}" ({}) around screens {} overlaps {}; place its members together in the '
                'screens array, or remove their shell field and draw the groups separately'
                .format(shell["label"], shell["id"], ", ".join(key for key in screens if key in members),
                        ", ".join(affected)))
        panels.append((shell, panel, chips, same_line))
    return panels


def _draw_screen(canvas, screen, rect, title, body):
    t = canvas.theme
    pad = t["card_padding"]
    left, y, right = rect.left+pad, rect.top, rect.right-pad
    outer = canvas.card(rect, id=screen["id"], key=screen.get("key", False))
    for i in range(3):
        canvas.dot(left+3+i*8, y+16, 2.3, fill=t["sub"])
    canvas.text(right, y+16, screen["id"], size=t["source_size"], fill=t["sub"], weight=500, anchor="end")
    canvas.hairline(rect.left, y+29, rect.right)
    y += 38
    draw_blocks(canvas, Rect(left, y, right, y+title.height), title)
    y += title.height+7
    canvas.inner(Rect(left, y, right, y+24), radius=6)
    canvas.text(left+8, y+12, screen["path"], size=t["source_size"], fill=t["sub"],
                limit=right-left-16, where="screen path")
    y += 32
    draw_blocks(canvas, Rect(left, y, right, y+body.height), body)
    return outer


def sitemap(data, findings, theme, font):
    tree = _sitemap_tree(data, findings)
    if tree is None:
        return None
    screens, children, levels = tree
    data = {"icon": "window", **data}
    t = dict(theme, source=theme["on_background"])
    shells = data.get("shells", ())
    shared = _shared_screen_values(shells, screens)
    width, heights, layouts, xpos, legend = _screen_layouts(data, t, screens, levels, shared)
    # A shell writes its name, description and shared chips above its screens.
    # One shell on the top branch already has that room.
    spacings = (28, 108) if len(shells) == 1 else (108 if shells else 28,)
    measured = dict(layouts), dict(heights)
    for spacing in spacings:
        layouts, heights = map(dict, measured)
        rects = _tree_positions(children[None], children, levels, heights, xpos, 0, spacing)
        _widen_screen_leaves(screens, shared, levels, children, rects, xpos, layouts, heights, t)
        rects = _tree_positions(children[None], children, levels, heights, xpos, 0, spacing)
        try:
            panels = _shell_panels(shells, screens, rects, shared, t, 0 if spacing == spacings[-1] else 12)
            break
        except LayoutError:
            if spacing == spacings[-1]:
                raise
    top = min([box.top for box in rects.values()]+[box.top for _, box, _, _ in panels])
    offset = t["content_top"]-top
    bottom = max([box.bottom for box in rects.values()] + [box.bottom for _, box, _, _ in panels])+offset
    canvas = Canvas(data, t, width, bottom+t["footer_space"], font)
    for shell, box, chips, same_line in panels:
        panel = Rect(box.left, box.top+offset, box.right, box.bottom+offset)
        canvas.panel(panel)
        canvas.icon("window", panel.left+14, panel.top+12, 20, stroke=t["on_background"])
        canvas.text(panel.left+42, panel.top+22, shell["label"], size=t["name_size"], weight=600,
                    fill=t["on_background"], limit=panel.width-56, where="shell label")
        if shell.get("sub"):
            canvas.text(panel.left+42, panel.top+40, shell["sub"], size=t["detail_size"],
                        fill=t["on_background"], limit=panel.width-56, where="shell description")
        painted = sum(canvas.pill_width(chip["label"])+theme["pill_gap"] for chip in chips)-theme["pill_gap"]
        x = panel.right-14-painted if same_line else panel.left+42
        cy = panel.top+(22 if same_line else 63 if shell.get("sub") else 47)
        for chip in chips:
            x += canvas.pill(x, cy, chip["label"], chip["tone"])+theme["pill_gap"]
    rects = {key: Rect(box.left, box.top+offset, box.right, box.bottom+offset) for key, box in rects.items()}
    outer = {key: _draw_screen(canvas, screen, rects[key], *layouts[key]) for key, screen in screens.items()}
    for i, key in enumerate(screens):
        _fan(canvas, "screen-{}".format(i), outer[key], [outer[child] for child in children[key]])
    canvas.footer(bottom+26, legend)
    return canvas


_BRANCH_ICONS = ("box", "table", "clock", "branch", "layers", "list", "idea", "folder",
                 "chart", "tag", "flag", "book", "globe", "target", "gear", "file")
_BRANCH_TONES = ("blue", "green", "teal", "orange", "violet", "pink", "gray")


def _mindmap_schema(data, findings):
    form_fields(data, findings, {"topic": mapping, "branches": OBJECTS},
                {"icon": choice(*ICONS), "display": choice("list", "chips")})
    if failed(findings):
        return
    topic = data["topic"]
    validate_card(topic, findings, "topic")
    if not (topic.get("sub") or topic.get("blocks")):
        error(findings, "T1", "topic", "give the topic a description or content blocks")
    ids = [topic["id"]] if identifier(topic.get("id")) else []
    for i, branch in enumerate(data["branches"]):
        record(branch, "branches[{}]".format(i), findings,
               {"id": identifier, "label": string, "items": array(string, 1)},
               {"sub": string, "icon": choice(*ICONS), "tone": choice(*_BRANCH_TONES),
                "display": choice("list", "chips")})
        if identifier(branch.get("id")):
            ids.append(branch["id"])
    unique(ids, findings, "topic and branches")


def _mindmap_branch(branch, index, lang, display):
    items = branch["items"]
    count = len(items)
    badge = "{}개".format(count) if lang == "ko" else "{} item{}".format(count, "" if count == 1 else "s")
    if display == "chips":
        items = [{"label": item} for item in items]
    return dict(branch, icon=branch.get("icon", _BRANCH_ICONS[index % len(_BRANCH_ICONS)]),
                tone=branch.get("tone", _BRANCH_TONES[index % len(_BRANCH_TONES)]),
                badge={"label": badge, "tone": "off"}, blocks=[{"type": display, "items": items}])


def _mindmap_columns(layouts, gap):
    """Balance measured heights, then restore source order within each column."""
    weights = [layout.height+gap for layout in layouts]
    if len(layouts) <= 16:
        # Find the closest measured stack to half the total, at pixel resolution.
        rounded = [round(weight) for weight in weights]
        half = sum(rounded)//2
        spans = {0: ()}
        for i, span in enumerate(rounded):
            for height, group in tuple(spans.items()):
                total = height+span
                if total <= half and total not in spans:
                    spans[total] = (*group, i)
        column = spans[max(spans)]
        columns = [list(column), [i for i in range(len(weights)) if i not in column]]
        if 0 not in column:
            columns.reverse()
    else:
        columns, loads = [[], []], [0, 0]
        for i in sorted(range(len(weights)), key=lambda i: -weights[i]):
            side = int(loads[1] < loads[0])
            columns[side].append(i)
            loads[side] += weights[i]
    return [sorted(column) for column in columns], [max(0, sum(weights[i] for i in col)-gap) for col in columns]


def mindmap(data, findings, theme, font):
    data = {"icon": "shapes", **data}
    _mindmap_schema(data, findings)
    if failed(findings):
        return None
    lang = data.get("lang", "en")
    t = dict(theme, tone=MINDMAP_TONES[theme["name"]], source=theme["on_background"])
    topic = {"icon": ROLE_ICONS.get(data["topic"].get("role"), "shapes"), **data["topic"]}
    branches = data["branches"]
    display = data.get("display") or next((branch["display"] for branch in branches if "display" in branch), "list")
    cards = [_mindmap_branch(branch, i, lang, display) for i, branch in enumerate(branches)]
    title_theme = dict(t, name_size=19, badge_size=38)
    min_topic = max(224, measure_card(topic, title_theme, lang=lang, where="topic").min_width,
                    badge_header_width(topic, title_theme, lang))
    min_branch = max(256, *(max(measure_card(card, t, lang=lang, where="branches[{}]".format(i)).min_width,
                                badge_header_width(card, t, lang)) for i, card in enumerate(cards)))
    m, channel, gap = t["margin"], 54, 22
    minimum = 2*(m+channel+min_branch)+min_topic
    width = canvas_width(data, t, minimum, fields="topic.label, branches[].label or branches[].items")
    topic_extra = min(36, (width-minimum)/3)
    topic_width = min_topic+topic_extra
    branch_width = min_branch+(width-minimum-topic_extra)/2
    root = measure_card(topic, title_theme, topic_width, lang=lang, where="topic")
    layouts = [measure_card(card, t, branch_width, lang=lang, where="branches[{}]".format(i))
               for i, card in enumerate(cards)]
    columns, heights = _mindmap_columns(layouts, gap)
    height = max(root.height, *heights)
    center = t["content_top"]+height/2
    bottom = center+height/2
    canvas = Canvas(data, t, width, bottom+t["footer_space"], font)
    topic_box = Rect((width-topic_width)/2, center-root.height/2, (width+topic_width)/2, center+root.height/2)
    origin, _ = draw_card(canvas, topic_box, topic, root)
    for right, column, h in zip((False, True), columns, heights):
        x = width-m-branch_width if right else m
        y = center-h/2
        ends = []
        for index in column:
            layout = layouts[index]
            box = Rect(x, y, x+branch_width, y+layout.height)
            outer, _ = draw_card(canvas, box, cards[index], layout)
            ends.append(outer)
            y = box.bottom+gap
        _fan(canvas, "right" if right else "left", origin, ends, right=right, arrow=False, center_start=True)
    canvas.footer(bottom+32)
    return canvas


FORMS = {"layers": layers, "sitemap": sitemap, "mindmap": mindmap}
