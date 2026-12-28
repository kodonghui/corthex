"""Comparison, event and file-access boards."""
import math

from .blocks import draw_blocks, draw_card, measure_blocks, measure_card, validate_blocks
from .draw import Canvas, label_space, pill_width
from .icons import ICONS
from .form_spec import gap
from .route import Rect
from .spec import OBJECTS, array, choice, error, failed, form_fields, identifier, mapping, record, rule, string, unique
from .theme import (BADGE_NAME_GAP, COMPARISON_COLORS, EVENT_STORMING_PILLS, ROLE_ICONS, ROLES,
                    SMALL_PILL_HEIGHT, SMALL_PILL_SIZE, WIDTHS)
from .tree import badge_header_width, canvas_width, legacy_card, legacy_header
from .widths import text_width


def _file_row(row, lang):
    node = row["item"]
    # The matrix has its own legacy schema; layer-only fields are ignored.
    item = legacy_card({key: value for key, value in node.items() if key != "chips"}, lang)
    actors = []
    for side, icon, en, ko in (("writers", "pen", "writer", "쓰기"),
                               ("readers", "search", "reader", "읽기")):
        cards = []
        uncertain = 0
        for i, actor in enumerate(row[side]):
            actor = {"label": actor} if isinstance(actor, str) else actor
            role = actor.get("actor_role")
            missing = actor.get("gap", False)
            uncertain += missing
            cards.append(dict(id="{}:{}.{}".format(side, item["id"], i), label=actor["label"],
                              role=role, gap=missing, icon="info" if missing else ROLE_ICONS.get(role, icon)))
        actors.append(cards)
        known = len(cards)-uncertain
        if lang == "ko":
            count = "{} {}곳{}".format(ko, known, " 확인" if uncertain else "")
        else:
            count = "{} {}{}{}".format(known, "known " if uncertain else "", en, "" if known == 1 else "s")
        item["blocks"][0]["items"].append({"label": count, "tone": "info" if side == "readers" else "off"})
    return item, *actors


def _matrix_width(data, groups, theme, legend, lang):
    t = theme
    sides, center = 180, t["card_min_width"]
    for i, rows in enumerate(groups):
        for j, (item, writers, readers) in enumerate(rows):
            where = "groups[{}].rows[{}]".format(i, j)
            center = max(center, measure_card(item, t, lang=lang, where=where+".item").min_width)
            sides = max(sides, *(max(measure_card(actor, t, lang=lang, min_width=180,
                                                where="{}.{}[{}]".format(where, side, k)).min_width,
                                     badge_header_width(actor, t, lang))
                                 for side, cards in (("writers", writers), ("readers", readers))
                                 for k, actor in enumerate(cards)))
    m, pad, gap_width = t["margin"], 16, 64
    needed = 2*(m+pad+sides+gap_width) + center
    width = canvas_width(data, t, max(1200, needed), legend,
                         fields="groups[].rows[].item, groups[].rows[].writers or groups[].rows[].readers")
    remainder = width-needed
    sides += remainder*.25
    mid = center+remainder*.5
    left = m+pad
    return width, sides, mid, (left, left+sides+gap_width, width-left-sides)


def _matrix_row(row, sizes, theme, top, where, lang):
    _, sides, center, xs = sizes
    item, writers, readers = row
    layout = measure_card(item, theme, center, lang=lang, where=where+".item")
    actors = [[measure_card(card, theme, sides, lang=lang, min_width=180,
                            where="{}.{}[{}]".format(where, side, i)) for i, card in enumerate(items)]
              for side, items in (("writers", writers), ("readers", readers))]
    stacks = [sum(measure.height+12 for measure in group)-12 for group in actors]
    height = max(layout.height+2*layout.halo, *stacks)
    cy = top+height/2
    file = Rect(xs[1], cy-layout.height/2, xs[1]+center, cy+layout.height/2)
    peers = []
    for x, side, measures, stack, kind in zip((xs[0], xs[2]), (writers, readers), actors, stacks, ("write", "read")):
        y = cy-stack/2
        for card, measure in zip(side, measures):
            box = Rect(x, y, x+sides, y+measure.height)
            peers.append((card, measure, box, kind))
            y = box.bottom+12
    return (item, layout, file, peers), top+height


def _matrix_line(actor, file, kind):
    source_x, target_x = (actor.right, file.left) if kind == "write" else (actor.left, file.right)
    y = actor.center[1]
    center = file.center[1]
    room = file.height/2-16
    delta = y-center
    if abs(delta) <= room:
        points = [(source_x, y), (target_x, y)]
    else:
        # Keep ports in the same order on each side. A bend must have room
        # for its full rounded corner on both sides of the vertical leg.
        rise = min(room, abs(delta)-22)
        target_y = center + (rise if delta > 0 else -rise)
        middle = (source_x+target_x)/2
        points = [(source_x, y), (middle, y), (middle, target_y), (target_x, target_y)]
    return points if kind == "write" else points[::-1]


def matrix(data, findings, theme, font):
    data, examples = legacy_header(data, findings)
    if data is None:
        return None
    lang = data.get("lang", "en")
    theme = dict(theme, source=theme["on_background"])
    legend = [("write", "쓰기"), ("read", "읽기")] if lang == "ko" else [("write", "Write"), ("read", "Read")]
    if any(gap(row["item"]) or any(isinstance(actor, dict) and actor.get("gap")
                                  for side in ("writers", "readers") for actor in row[side])
           for group in data["groups"] for row in group["rows"]):
        legend.append(("grade", "근거 없음" if lang == "ko" else "Missing evidence"))
    groups = [[_file_row(row, lang) for row in group["rows"]] for group in data["groups"]]
    sizes = _matrix_width(data, groups, theme, legend, lang)
    width, sides, center, xs = sizes
    m, t = theme["margin"], theme["content_top"]
    y, panels = t+50, []
    for i, rows in enumerate(groups):
        top, y = y, y+49
        painted = []
        for j, row in enumerate(rows):
            layout, y = _matrix_row(row, sizes, theme, y, "groups[{}].rows[{}]".format(i, j), lang)
            painted.append(layout)
            y += 20
        panels.append((Rect(m, top, width-m, y-6), painted))
        y += 10
    height = y+len(examples)*24
    canvas = Canvas(data, theme, width, height+theme["footer_space"], font)
    headings = ("쓰는 쪽", "파일과 저장소", "읽는 쪽") if lang == "ko" else ("Writers", "Files and stores", "Readers")
    canvas.rect(Rect(m, t, width-m, t+42), theme["strip"], theme["panel_border"],
                radius=theme["panel_radius"]-2, layer="panels")
    for x, w, value in zip(xs, (sides, center, sides), headings):
        canvas.text(x+w/2, t+21, value, size=theme["detail_size"], weight=600,
                    fill=theme["on_background"], anchor="middle")
    wire_id = 0
    for i, ((panel, rows), group) in enumerate(zip(panels, data["groups"])):
        canvas.panel(panel)
        left, cy = panel.left+16, panel.top+24
        unit = "개" if lang == "ko" else " file" if len(rows) == 1 else " files"
        count = str(len(rows)) + unit
        limit = panel.width-48-canvas.pill_width(count, reserve=True)
        canvas.text(left, cy, group["title"], size=theme["name_size"], weight=600,
                    fill=theme["on_background"], limit=limit, where="groups[{}].title".format(i))
        name_width = text_width(group["title"], theme["name_size"], 600)
        canvas.pill(left+name_width+BADGE_NAME_GAP, cy, count, "off")
        for j, ((item, layout, file, actors), row) in enumerate(zip(rows, group["rows"])):
            envelope, _ = draw_card(canvas, file, dict(item, gap=gap(row["item"])), layout)
            for card, measure, box, kind in actors:
                actor, _ = draw_card(canvas, box, card, measure, soft=True)
                canvas.wire("access-{}".format(wire_id), _matrix_line(actor, envelope, kind), kind,
                            dash=theme["gap_dash"] if card.get("gap") else None)
                wire_id += 1
            if j+1 < len(rows):
                bottom = max(file.bottom+layout.halo, *(box.bottom for _, _, box, _ in actors))
                canvas.hairline(m+16, bottom+10, width-m-16, layer="panels")
    for i, note in enumerate(examples):
        canvas.text(m+16, y+12+i*24, note, size=theme["detail_size"], fill=theme["on_background"],
                    limit=width-2*m-32, where="example note")
    canvas.footer(height+20, legend)
    return canvas


def _comparison_schema(data, findings):
    obj = mapping
    value = rule("text or a number", lambda v: string(v) or type(v) is int or (type(v) is float and math.isfinite(v)))
    form_fields(data, findings, {"rows": OBJECTS},
                {"before_label": string, "after_label": string, "icon": choice(*ICONS)})
    if failed(findings):
        return
    for i, row in enumerate(data["rows"]):
        where = "rows[{}]".format(i)
        record(row, where, findings, {"id": identifier, "label": string},
               {"before": obj, "after": obj, "note": string, "icon": choice(*ICONS)})
        if "before" not in row and "after" not in row:
            error(findings, "T1", where, "provide at least one side of the comparison")
        for side in ("before", "after"):
            state = row.get(side)
            if not obj(state):
                continue
            loc = where+"."+side
            record(state, loc, findings, {}, {"value": value, "blocks": OBJECTS, "flow": array(obj, 2)})
            if not {"value", "blocks", "flow"} & state.keys():
                error(findings, "T1", loc, "provide a value, content blocks or a small flow")
            if "blocks" in state:
                validate_blocks(state["blocks"], findings, loc+".blocks")
            if array(obj, 2)(state.get("flow")):
                for j, step in enumerate(state["flow"]):
                    record(step, "{}.flow[{}]".format(loc, j), findings, {"label": string}, {"sub": string})
    if not failed(findings):
        unique([row["id"] for row in data["rows"]], findings, "rows")


_COMPARISON_LABELS = {"changed": ("Changed", "바뀜"), "added": ("Added", "더함"), "removed": ("Removed", "뺌")}


def _comparison_change(row):
    if "before" not in row:
        return "added"
    if "after" not in row:
        return "removed"
    return "changed" if row["before"] != row["after"] else None


def _comparison_flow(state, theme, width, where, key):
    # Step headers use the same card machinery at the size of an inset item.
    theme = dict(theme, name_size=13, card_padding=9)
    cards = [dict(step, id=key+".step-"+str(i)) for i, step in enumerate(state.get("flow", ()))]
    names = ["{}.flow[{}]".format(where, i) for i in range(len(cards))]
    minimums = [measure_card(card, theme, min_width=74, where=loc).min_width for card, loc in zip(cards, names)]
    needed = sum(minimums)+22*max(0, len(cards)-1)
    if width is None or not cards:
        return max(minimums, default=0)
    horizontal = needed <= width
    widths = [w+(width-needed)/len(cards) for w in minimums] if horizontal else [width]*len(cards)
    layouts = [measure_card(card, theme, w, min_width=74, where=loc)
               for card, w, loc in zip(cards, widths, names)]
    height = max(item.height for item in layouts) if horizontal else sum(item.height+22 for item in layouts)-22
    return (cards, layouts, horizontal, height)


def _comparison_state(state, theme, width, where, key):
    state = state or {}
    blocks = measure_blocks(state.get("blocks", []), theme, width, where=where+".blocks")
    number = str(state["value"]) if "value" in state else ""
    flow = _comparison_flow(state, theme, width, where, key)
    if width is None:
        return max(blocks.min_width, text_width(number, 29, 600), flow)
    height = (41 if number else 0) + (blocks.height+6 if blocks.height else 0) + (flow[3] if flow else 0)
    return blocks, number, flow, max(16, height)


def _draw_comparison_flow(canvas, flow, x, y, key):
    cards, layouts, horizontal, height = flow
    boxes = []
    for card, layout in zip(cards, layouts):
        box = Rect(x, y, x+layout.width, y+(height if horizontal else layout.height))
        drawn, _ = draw_card(canvas, box, card, layout, soft=True, center_empty="sub" not in card)
        if canvas.theme["name"] == "stage":
            canvas.rect(box, stroke=canvas.theme["inner_border"], radius=canvas.theme["card_radius"])
        boxes.append(drawn)
        if horizontal:
            x = box.right+22
        else:
            y = box.bottom+22
    for i, (a, b) in enumerate(zip(boxes, boxes[1:])):
        points = ((a.right, a.center[1]), (b.left, b.center[1])) if horizontal else (
            (a.center[0], a.bottom), (b.center[0], b.top))
        canvas.wire(key+".step-"+str(i), points, start=False)


def before_after(data, findings, theme, font):
    _comparison_schema(data, findings)
    if failed(findings):
        return None
    data = {"icon": "merge", **data}
    colors = COMPARISON_COLORS[theme["name"]]
    pills = {kind: (fill, ink, "none") for kind, (fill, ink, _) in colors.items()}
    t = dict(theme, source=theme["on_background"], label_on_line=True,
             wire={**theme["wire"], **{kind: (stroke, 1.8, "") for kind, (_, _, stroke) in colors.items()}},
             wire_pill=pills, pill={**theme["pill"], **pills},
             tone={**theme["tone"], **{kind: style[:2] for kind, style in pills.items()}})
    lang, rows = data.get("lang", "en"), data["rows"]
    sides = ("before", "after")
    changes = [_comparison_change(row) for row in rows]
    labels = {kind: names[int(lang == "ko")] for kind, names in _COMPARISON_LABELS.items()}
    legend = [(kind, label) for kind, label in labels.items() if kind in changes]
    title_theme = dict(t, detail_size=t["name_size"]-.5, sub=t["ink"])
    pad, m, icon_space = 16, t["margin"], t["badge_size"]+10
    notes = [label_space(t, row["note"]) if row.get("note") and change else None
             for row, change in zip(rows, changes)]
    with_notes = any(notes)
    gutter = max([108 if legend else 32, *(note.width+52 for note in notes if note)])
    titles, badge_space, content_min = [], [], 260
    for i, row in enumerate(rows):
        where = "rows[{}]".format(i)
        title = [{"type": "heading", "label": row["label"]}]
        title_min = measure_blocks(title, title_theme, where=where+".label").min_width
        mark = labels.get(changes[i])
        badge = pill_width(t, mark, SMALL_PILL_SIZE, 600, reserve=True)+BADGE_NAME_GAP if mark else 0
        titles.append(title)
        badge_space.append(badge)
        content_min = max(content_min, icon_space+title_min+badge,
                          *(_comparison_state(row.get(side), t, None, where+"."+side, "") for side in sides))
    width = canvas_width(data, t, max(1200 if with_notes else 960, 2*(m+pad*2+content_min)+gutter), legend,
                         fields="rows[].label, rows[].before, rows[].after or rows[].note")
    panel_width = (width-2*m-gutter)/2
    content_width = panel_width-pad*3
    x = (m, width-m-panel_width)
    top, layouts = t["content_top"], []
    y = top+50
    for i, row in enumerate(rows):
        where = "rows[{}]".format(i)
        title = measure_blocks(titles[i], title_theme, content_width-badge_space[i]-icon_space,
                               where=where+".label")
        states = [_comparison_state(row.get(side), t, content_width, where+"."+side, side+"-"+row["id"])
                  for side in sides]
        head_height = max(t["badge_size"], title.height)
        height = 25+head_height+max(state[3] for state in states)
        layouts.append((y, height, title, head_height, states))
        y += height+8
    bottom = y+6
    canvas = Canvas(data, t, width, bottom, font)
    headings = ("변경 전", "변경 후") if lang == "ko" else ("Before", "After")
    for left, side, heading in zip(x, sides, headings):
        canvas.panel(Rect(left, top, left+panel_width, bottom))
        canvas.text(left+pad, top+26, data.get(side+"_label", heading), size=t["name_size"],
                    weight=600, fill=t["on_background"], limit=panel_width-2*pad)
    if with_notes:
        canvas.text(width/2, top+26, "달라진 점" if lang == "ko" else "Changes",
                    size=t["name_size"], weight=600, fill=t["on_background"], anchor="middle")
    for row, change, note, (y, height, title, head_height, states) in zip(rows, changes, notes, layouts):
        rects = []
        for left, side, (blocks, number, flow, _) in zip(x, sides, states):
            outer = Rect(left+8, y, left+panel_width-8, y+height)
            rects.append(outer)
            missing = side not in row
            surface = t["inner"] if missing or not change else t["card"]
            key = side+"-"+row["id"]
            canvas.rect(outer, surface, t["inner_border"], radius=t["card_radius"], obstacle=not flow,
                        key=key, dash=t["gap_dash"] if missing else None)
            start, stop = outer.left+pad, outer.right-pad
            cy = y+10+head_height/2
            tone = change if change and side == "after" else "gray"
            canvas.badge(row.get("icon", "file"), start, cy-t["badge_size"]/2, tone)
            if change and side == "after":
                canvas.pill(stop, cy, labels[change], change, size=SMALL_PILL_SIZE, height=SMALL_PILL_HEIGHT, anchor="end", weight=600)
            title_left = start+icon_space
            title_top = cy-title.height/2
            draw_blocks(canvas, Rect(title_left, title_top, title_left+title.width, title_top+title.height), title)
            line = y+16+head_height
            if missing:
                canvas.text(start, line+8, "—", size=t["detail_size"], fill=t["sub"])
            if number:
                canvas.text(start, line+17, number, size=29, weight=600,
                            fill=t["ink"] if change else t["sub"], limit=content_width, where="comparison value")
                line += 41
            if blocks.height:
                draw_blocks(canvas, Rect(start, line, start+blocks.width, line+blocks.height), blocks)
                line += blocks.height+6
            if flow:
                _draw_comparison_flow(canvas, flow, start, line, key)
        if change:
            cy = y+height/2
            key = "change-"+row["id"]
            canvas.wire(key, ((rects[0].right, cy), (rects[1].left, cy)), change)
            if note:
                a, b = (width-note.width)/2, cy-note.height/2
                canvas.wire_label(key, Rect(a, b, a+note.width, b+note.height), row["note"], change)
    canvas.footer(bottom+24, legend)
    return canvas


_EVENT_KINDS = {
    "actor": ("Actor", "액터", "user"),
    "command": ("Command", "커맨드", "terminal"),
    "event": ("Event", "이벤트", "flag"),
    "policy": ("Policy", "정책", "shield"),
    "read-model": ("Read model", "읽기 모델", "window"),
    "external": ("External system", "외부 시스템", "cloud"),
    "question": ("Hotspot", "핫스팟", "info"),
}


def _event_schema(data, findings):
    form_fields(data, findings, {"contexts": OBJECTS}, {"icon": choice(*ICONS)})
    if failed(findings):
        return
    contexts, cards = [], []
    for i, context in enumerate(data["contexts"]):
        where = "contexts[{}]".format(i)
        record(context, where, findings, {"id": identifier, "label": string, "cards": OBJECTS}, {"sub": string})
        if identifier(context.get("id")):
            contexts.append(context["id"])
        if not OBJECTS(context.get("cards")):
            continue
        for j, card in enumerate(context["cards"]):
            path = "{}.cards[{}]".format(where, j)
            record(card, path, findings, {"id": identifier, "label": string, "kind": choice(*_EVENT_KINDS)},
                   {"sub": string, "icon": choice(*ICONS), "role": choice(*ROLES), "blocks": OBJECTS})
            if identifier(card.get("id")):
                cards.append(card["id"])
            if "blocks" in card:
                validate_blocks(card["blocks"], findings, path+".blocks")
            if "sub" not in card and "blocks" not in card:
                error(findings, "T1", path, "give the card a description or content blocks")
    unique(contexts, findings, "contexts")
    unique(cards, findings, "context cards")


def _event_card(card, lang):
    en, ko, default_icon = _EVENT_KINDS[card["kind"]]
    label = ko if lang == "ko" else en
    role = card.get("role")
    if role:
        label += " · " + ROLES[role][int(lang == "ko")]
    return dict(card, icon=card.get("icon", ROLE_ICONS.get(role, default_icon)), tone=card["kind"],
                badge={"label": label, "tone": card["kind"]})


def _event_rows(cards, columns):
    rows = [cards[i:i+columns] for i in range(0, len(cards), columns)]
    if len(rows) > 1 and len(rows[-1]) == 1 and columns > 2:
        rows[-1].insert(0, rows[-2].pop())
    return rows


def _event_panel(context, entries, theme, width, top, lang, columns, gap):
    m, pad = theme["margin"], 16
    available = width-2*(m+pad)
    y = top+(68 if context.get("sub") else 48)
    placements = []
    for row in _event_rows(entries, columns):
        count = len(row) if len(row) == columns-1 else columns
        span = (available-gap*(count-1))/count
        layouts = [measure_card(card, theme, span, lang=lang, min_width=176, where=where)
                   for card, _, where in row]
        height = max(layout.height for layout in layouts)
        x = m+pad
        for layout, (card, _, _) in zip(layouts, row):
            h = height if height-layout.height <= 32 else layout.height
            placements.append((card, layout, Rect(x, y, x+span, y+h)))
            x += span+gap
        y += height+gap
    return Rect(m, top, width-m, y-gap+pad), placements


def _event_legend_sample(canvas, x, y, kind):
    fill, ink, _ = canvas.theme["pill"][kind]
    canvas.rect(Rect(x+6, y-7, x+20, y+7), fill, ink, radius=4, layer="labels")
    return x+canvas.theme["legend_sample"]+8


def event_storming(data, findings, theme, font):
    data = {"icon": "queue", **data}
    _event_schema(data, findings)
    if failed(findings):
        return None
    lang = data.get("lang", "en")
    palette = EVENT_STORMING_PILLS[theme["name"]]
    t = dict(theme, pill={**theme["pill"], **palette}, source=theme["on_background"],
             tone={**theme["tone"], **{kind: style[:2] for kind, style in palette.items()}})
    legend = [(kind, labels[int(lang == "ko")]) for kind, labels in _EVENT_KINDS.items()]
    contexts = data["contexts"]
    rows = []
    for i, context in enumerate(contexts):
        entries = []
        for j, source in enumerate(context["cards"]):
            card = _event_card(source, lang)
            where = "contexts[{}].cards[{}]".format(i, j)
            minimum = max(measure_card(card, t, lang=lang, min_width=176, where=where).min_width,
                          badge_header_width(card, t, lang))
            entries.append((card, minimum, where))
        rows.append(entries)
    frame, gap = 2*(t["margin"]+16), 14
    max_card = max(minimum for row in rows for _, minimum, _ in row)
    capacity = int((max(WIDTHS)-frame+gap)//(max_card+gap))
    columns = max(1, min(capacity, max(map(len, rows))))
    width = canvas_width(data, t, max(1200, frame+(max_card+gap)*columns-gap), legend,
                         fields="contexts[].cards[].label, contexts[].cards[].sub or contexts[].cards[].blocks")
    y, panels = t["content_top"], []
    for context, entries in zip(contexts, rows):
        panel, placements = _event_panel(context, entries, t, width, y, lang, columns, gap)
        panels.append((context, panel, placements))
        y = panel.bottom+22
    canvas = Canvas(data, t, width, y, font)
    direction = "시간 순서" if lang == "ko" else "Time order"
    x, cy = width-t["margin"], t["content_top"]-20
    canvas.text(x-28, cy, direction, size=t["detail_size"], fill=t["on_background"], anchor="end")
    canvas.icon("arrow-right", x-20, cy-10, 20, stroke=t["on_background"])
    for context, panel, placements in panels:
        canvas.panel(panel)
        canvas.text(panel.left+16, panel.top+24, context["label"], size=t["name_size"], weight=600,
                    fill=t["on_background"], limit=panel.width-32, where="context title")
        if context.get("sub"):
            canvas.text(panel.left+16, panel.top+47, context["sub"], size=t["detail_size"],
                        fill=t["on_background"], limit=panel.width-32, where="context description")
        for card, layout, box in placements:
            draw_card(canvas, box, card, layout, center_empty="sub" not in card)
    canvas.footer(y, legend, sample=_event_legend_sample)
    return canvas


FORMS = {"matrix": matrix, "before-after": before_after, "event-storming": event_storming}
