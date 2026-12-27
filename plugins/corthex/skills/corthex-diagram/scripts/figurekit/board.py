"""Comparison, event and file-access boards."""
import math

from .blocks import draw_blocks, draw_card, measure_blocks, measure_card, validate_blocks
from .draw import Canvas, pill_width
from .icons import ICONS
from .legacy import gap
from .route import Rect
from .spec import OBJECTS, array, choice, error, failed, form_fields, identifier, record, string, unique
from .tree import ROLE_ICONS, badge_header_width, canvas_width, legacy_card, legacy_header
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
    width = canvas_width(data, t, max(1200, needed), legend)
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
        legend.append(("grade", "근거 부족" if lang == "ko" else "Missing evidence"))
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
        caption = canvas.text(left, cy, group["title"], size=theme["name_size"], weight=600,
                              fill=theme["on_background"], limit=limit, where="groups[{}].title".format(i))
        canvas.pill(caption.right+12, cy, count, "off")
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
    obj = lambda v: isinstance(v, dict)
    value = lambda v: string(v) or type(v) is int or (type(v) is float and math.isfinite(v))
    form_fields(data, findings, {"rows": OBJECTS},
                {"before_label": string, "after_label": string, "icon": choice(*ICONS)})
    if failed(findings):
        return
    for i, row in enumerate(data["rows"]):
        where = "rows[{}]".format(i)
        record(row, where, findings, {"id": identifier, "label": string},
               {"before": obj, "after": obj, "note": string})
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


def _comparison_change(row, lang):
    labels = (("더함", "ok"), ("뺌", "bad"), ("바뀜", "info")) if lang == "ko" else (
        ("Added", "ok"), ("Removed", "bad"), ("Changed", "info"))
    if "before" not in row:
        return (*labels[0], "after")
    if "after" not in row:
        return (*labels[1], "before")
    return (*labels[2], "after") if row["before"] != row["after"] else ("", "off", None)


def _comparison_flow(state, theme, width, where, key):
    # Step headers use the same card machinery at the size of an inset item.
    theme = dict(theme, name_size=13, card_padding=9)
    cards = [dict(step, id=key+"-step-"+str(i)) for i, step in enumerate(state.get("flow", ()))]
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
        drawn, _ = draw_card(canvas, box, card, layout, soft=True, center="sub" not in card)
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
        canvas.wire(key+"-step-"+str(i), points, start=False)


def before_after(data, findings, theme, font):
    _comparison_schema(data, findings)
    if failed(findings):
        return None
    data = {"icon": "merge", **data}
    t = dict(theme, source=theme["on_background"])
    lang, rows = data.get("lang", "en"), data["rows"]
    sides = ("before", "after")
    changes = [_comparison_change(row, lang) for row in rows]
    title_theme = dict(t, detail_size=t["name_size"]-.5, sub=t["ink"])
    note_theme = dict(t, sub=t["on_background"])
    pad, m = 16, t["margin"]
    notes = [measure_blocks([{"type": "heading", "label": row["note"]}], note_theme,
                            where="rows[{}].note".format(i)) if row.get("note") and changes[i][2] else None
             for i, row in enumerate(rows)]
    with_notes = any(notes)
    note_width = max([154, *(n.min_width+4 for n in notes if n)]) if with_notes else 0
    gutter = note_width + (40 if with_notes else 24)
    titles, badge_space, content_min = [], [], 260
    for i, row in enumerate(rows):
        where = "rows[{}]".format(i)
        title = [{"type": "heading", "label": row["label"]}]
        title_min = measure_blocks(title, title_theme, where=where+".label").min_width
        mark = changes[i][0]
        badge = pill_width(t, mark, 11, 600, reserve=True)+10 if mark else 0
        titles.append(title)
        badge_space.append(badge)
        content_min = max(content_min, title_min+badge,
                          *(_comparison_state(row.get(side), t, None, where+"."+side, "") for side in sides))
    width = canvas_width(data, t, max(1200 if with_notes else 960, 2*(m+pad*2+content_min)+gutter))
    panel_width = (width-2*m-gutter)/2
    content_width = panel_width-pad*3
    x = (m, width-m-panel_width)
    top, layouts = t["content_top"], []
    y = top+50
    for i, row in enumerate(rows):
        where = "rows[{}]".format(i)
        title = measure_blocks(titles[i], title_theme, content_width-badge_space[i], where=where+".label")
        states = [_comparison_state(row.get(side), t, content_width, where+"."+side, side+"-"+row["id"])
                  for side in sides]
        note = measure_blocks([{"type": "heading", "label": row["note"]}], note_theme, note_width,
                              where=where+".note") if notes[i] else None
        height = max(28+title.height+max(state[3] for state in states), note.height+24 if note else 0)
        layouts.append((y, height, title, states, note))
        y += height+8
    bottom = y+6
    canvas = Canvas(data, t, width, bottom+t["footer_space"], font)
    headings = ("변경 전", "변경 후") if lang == "ko" else ("Before", "After")
    for left, side, heading in zip(x, sides, headings):
        canvas.panel(Rect(left, top, left+panel_width, bottom))
        canvas.text(left+pad, top+26, data.get(side+"_label", heading), size=t["name_size"],
                    weight=600, fill=t["on_background"], limit=panel_width-2*pad)
    if with_notes:
        canvas.text(width/2, top+26, "달라진 점" if lang == "ko" else "Changes",
                    size=t["name_size"], weight=600, fill=t["on_background"], anchor="middle")
    for row, change, (y, height, title, states, note) in zip(rows, changes, layouts):
        label, tone, marked = change
        for left, side, (blocks, number, flow, _) in zip(x, sides, states):
            outer = Rect(left+8, y, left+panel_width-8, y+height)
            missing = side not in row
            ink = t["pill"][tone][1]
            surface = t["inner"] if missing or not marked else t["card"]
            key = side+"-"+row["id"]
            canvas.rect(outer, surface, t["inner_border"], radius=t["card_radius"], obstacle=not flow,
                        key=key, dash=t["gap_dash"] if missing else None)
            start, stop = outer.left+pad, outer.right-pad
            if marked and not missing:
                canvas.rect(Rect(outer.left+5, y+12, outer.left+8, y+height-12), ink, radius=1.5)
            if side == marked:
                canvas.pill(stop, y+21, label, tone, size=11, height=19, anchor="end", weight=600)
            draw_blocks(canvas, Rect(start, y+12, start+title.width, y+12+title.height), title)
            line = y+19+title.height
            if missing:
                canvas.text(start, line+8, "—", size=t["detail_size"], fill=t["sub"])
            if number:
                canvas.text(start, line+17, number, size=29, weight=600,
                            fill=t["ink"] if marked else t["sub"], limit=content_width, where="comparison value")
                line += 41
            if blocks.height:
                draw_blocks(canvas, Rect(start, line, start+blocks.width, line+blocks.height), blocks)
                line += blocks.height+6
            if flow:
                _draw_comparison_flow(canvas, flow, start, line, key)
        if note:
            a = (width-note_width)/2
            b = y+(height-note.height)/2
            draw_blocks(canvas, Rect(a, b, a+note.width, b+note.height), note)
    canvas.footer(bottom+24)
    return canvas


FORMS = {"matrix": matrix, "before-after": before_after}
