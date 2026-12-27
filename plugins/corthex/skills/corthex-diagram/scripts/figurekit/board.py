"""Comparison, event and file-access boards."""
from .blocks import draw_card, measure_card
from .draw import Canvas
from .legacy import gap
from .route import Rect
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


FORMS = {"matrix": matrix}
