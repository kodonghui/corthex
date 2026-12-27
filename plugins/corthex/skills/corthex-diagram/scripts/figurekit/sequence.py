"""Interactions laid out in message order, with measured sequence lanes."""
from collections import defaultdict
from dataclasses import dataclass
import math

from figurekit import spec

from .blocks import CardLayout, draw_card, measure_card, validate_blocks
from .draw import Canvas, _attrs, _n, footer_width, header_width, label_space, line_legend, number_width, pill_width
from .icons import ICONS
from .route import Rect
from .theme import BADGE_NAME_GAP, ROLE_ICONS, SMALL_PILL_SIZE, BOARD, LINE_LABELS, ROLES, WIDTHS
from .widths import text_width


IDENTITY = {"id": spec.identifier, "label": spec.string}
APPEARANCE = {"icon": spec.choice(*ICONS), "tone": spec.choice(*BOARD["tone"]), "sub": spec.string}
HIGHLIGHT = {"key": spec.boolean, "path": spec.choice("key")}
ENDS = {"from": spec.identifier, "to": spec.identifier}
OBJECT_LIST = spec.array(lambda value: isinstance(value, dict))
NOTE_LOCATION = {"actor": spec.identifier, "at": spec.identifier}
NOTE_OPTIONS = {"side": spec.choice("left", "right"), "place": spec.choice("side", "after")}
ACTIVITY_HALF = 6
NOTE_INSET = 18
DETAIL_GAP = 14
NOTE_CLEARANCE = 12


def _local(data, en, ko):
    return ko if data.get("lang") == "ko" else en


def _kind(item):
    return "key" if item.get("key") or item.get("path") == "key" else item.get("kind", "pass")


def _schema(data, findings):
    spec.form_fields(data, findings, {"actors": spec.OBJECTS, "messages": spec.OBJECTS},
                     dict.fromkeys(("phases", "notes", "activations"), OBJECT_LIST))
    if "icon" in data and not APPEARANCE["icon"](data["icon"]):
        spec.error(findings, "T1", "spec.icon", "use a known icon")
    if spec.failed(findings):
        return
    for i, actor in enumerate(data["actors"]):
        spec.record(actor, "actors[{}]".format(i), findings, {**IDENTITY, "role": spec.choice(*ROLES)}, APPEARANCE)
    for i, message in enumerate(data["messages"]):
        spec.record(message, "messages[{}]".format(i), findings, {**IDENTITY, **ENDS}, {
            "sub": spec.string, "kind": spec.choice(*(kind for kind in LINE_LABELS if kind != "key")), **HIGHLIGHT,
        })
    for i, phase in enumerate(data.get("phases", [])):
        where = "phases[{}]".format(i)
        spec.record(phase, where, findings, {"label": spec.string, **ENDS}, {
            "sub": spec.string, "kind": spec.choice("phase", "condition", "loop"), "branches": OBJECT_LIST,
            **HIGHLIGHT,
        })
        if isinstance(phase.get("branches"), list):
            for j, branch in enumerate(phase["branches"]):
                spec.record(branch, "{}.branches[{}]".format(where, j), findings,
                            {"at": spec.identifier, "label": spec.string})
    for i, activation in enumerate(data.get("activations", [])):
        spec.record(activation, "activations[{}]".format(i), findings, {"actor": spec.identifier, **ENDS}, HIGHLIGHT)
    for i, note in enumerate(data.get("notes", [])):
        where = "notes[{}]".format(i)
        spec.record(note, where, findings, {**IDENTITY, **NOTE_LOCATION}, {
            **NOTE_OPTIONS, **APPEARANCE, **HIGHLIGHT, "blocks": OBJECT_LIST,
        })
        if isinstance(note.get("blocks"), list) and all(isinstance(block, dict) for block in note["blocks"]):
            validate_blocks(note["blocks"], findings, where + ".blocks")


def _index(items, findings, where):
    spec.unique([item["id"] for item in items], findings, where)
    return {item["id"]: i for i, item in enumerate(items)}


def _reference(item, keys, index, findings, where):
    found = []
    for key in keys:
        result = index.get(item[key])
        if result is None:
            spec.error(findings, "T2", where + "." + key, "ID does not exist")
        found.append(result)
    return found


def _ranges(items, index, findings, field):
    for i, item in enumerate(items):
        where = "{}[{}]".format(field, i)
        first, last = _reference(item, ENDS, index, findings, where)
        if first is not None and last is not None:
            if first <= last:
                yield item, first, last, where
            else:
                spec.error(findings, "T3", where, "from must precede or equal to")


def _key_exchanges(data, findings, ends, notes, phases, activity):
    keys = {i for i, item in enumerate(data["messages"]) if item.get("path") == "key"}
    graph = defaultdict(set)
    for i in keys:
        start, end = ends[i]
        graph[start].add(end)
        graph[end].add(start)
    if graph:
        reached = set()
        pending = [next(iter(graph))]
        while pending:
            actor = pending.pop()
            if actor not in reached:
                reached.add(actor)
                pending.extend(graph[actor]-reached)
        if len(reached) != len(graph):
            spec.error(findings, "T4", "messages", "join the marked messages into one connected exchange")
    for i, cards in notes.items():
        if i not in keys and any(card.get("path") == "key" for card, _, _, _ in cards):
            spec.error(findings, "T4", "notes", "attach a note on the key path to a message on that path")
    for phase, first, last, _ in phases:
        if phase and phase.get("path") == "key" and not any(first <= i <= last for i in keys):
            spec.error(findings, "T4", "phases", "include a key-path message within a phase on that path")
    for actor, spans in activity.items():
        for first, last, item in spans:
            if item.get("path") == "key" and not any(first <= i <= last and actor in ends[i] for i in keys):
                spec.error(findings, "T4", "activations", "include a key-path message on the activated actor")


def _resolve(data, findings):
    actors = _index(data["actors"], findings, "actors")
    messages = _index(data["messages"], findings, "messages")
    ends = [_reference(message, ENDS, actors, findings, "messages[{}]".format(i))
            for i, message in enumerate(data["messages"])]
    _index(data.get("notes", []), findings, "notes")
    notes = defaultdict(list)
    for i, note in enumerate(data.get("notes", [])):
        where = "notes[{}]".format(i)
        actor, = _reference(note, ("actor",), actors, findings, where)
        at, = _reference(note, ("at",), messages, findings, where)
        if actor is not None and at is not None:
            right = note.get("side", "right" if actor < len(actors)-1 or len(actors) == 1 else "left") == "right"
            card = dict(note, id="note-" + note["id"], key=_kind(note) == "key")
            notes[at].append((card, actor + int(right), right, where))
    phases = []
    end = -1
    for item, first, last, where in _ranges(data.get("phases", []), messages, findings, "phases"):
        if first <= end:
            spec.error(findings, "T3", where, "phases must be ordered and may not overlap")
        branches = {}
        if item.get("branches") and item.get("kind") != "condition":
            spec.error(findings, "T1", where + ".branches", "use branches only in a condition")
        for i, branch in enumerate(item.get("branches", [])):
            field = "{}.branches[{}]".format(where, i)
            at, = _reference(branch, ("at",), messages, findings, field)
            if at is not None:
                if not first < at <= last or at in branches:
                    spec.error(findings, "T3", field, "use a distinct message after the start and inside the condition")
                branches[at] = branch["label"]
        if first > end + 1:
            phases.append((None, end + 1, first - 1, {}))
        phases.append((item, first, last, branches))
        end = last
    if end < len(messages)-1:
        phases.append((None, end+1, len(messages)-1, {}))
    activity = defaultdict(list)
    for item, first, last, where in _ranges(data.get("activations", []), messages, findings, "activations"):
        actor, = _reference(item, ("actor",), actors, findings, where)
        if actor is not None:
            if any(first <= b and a <= last for a, b, _ in activity[actor]):
                spec.error(findings, "T3", where, "activations may not overlap on one actor")
            activity[actor].append((first, last, item))
    highlights = (data["messages"] + data.get("notes", []) + data.get("phases", []) + data.get("activations", []))
    spec.check_key_budget(highlights, findings, "messages, notes, phases and activations")
    if not spec.failed(findings):
        _key_exchanges(data, findings, ends, notes, phases, activity)
    return ends, notes, phases, activity


def _actor_width(data, theme, actor):
    name = text_width(actor["label"], theme["name_size"], 600)
    sub = text_width(actor.get("sub", ""), theme["detail_size"])
    role = ROLES[actor["role"]][int(data.get("lang") == "ko")]
    badge = pill_width(theme, role, SMALL_PILL_SIZE, 600, reserve=True)
    return math.ceil(max(166, 28+theme["badge_size"]+11+max(name+badge+BADGE_NAME_GAP, sub)))


def _message_gap(pair):
    start, end = pair
    return min(start, end) + (abs(end-start)+1)//2 if start != end else 0


def _self_gap(actor, count):
    return actor + 1 if actor < count-1 or count == 1 else actor


def _phase_name(item, data):
    kind = item.get("kind", "phase")
    if kind == "phase":
        return item["label"]
    category = _local(data, "If", "조건") if kind == "condition" else _local(data, "Loop", "반복")
    return category + " · " + item["label"]


@dataclass(frozen=True)
class Message:
    index: int
    points: tuple
    label: Rect
    detail_center: tuple


@dataclass(frozen=True)
class Note:
    item: dict
    box: Rect
    layout: CardLayout


def _measure(data, theme, ends, notes, phases, legend):
    actor_widths = [_actor_width(data, theme, actor) for actor in data["actors"]]
    count = len(actor_widths)
    gaps = [actor_widths[0]/2 + 12] + [
        max(130, (left+right)/2 + 18) for left, right in zip(actor_widths, actor_widths[1:])
    ] + [actor_widths[-1]/2 + 12]
    for number, (phase, _, _, branches) in enumerate(phases, 1):
        if phase:
            left = text_width(_phase_name(phase, data), theme["name_size"], 600)+40+number_width(number)
            note = text_width(phase.get("sub", ""), theme["detail_size"]) + 24
            branch = max((text_width(label, theme["body_size"], 600) for label in branches.values()), default=0)
            gaps[0] = max(gaps[0], left, note, branch + 24)
    measured_notes = defaultdict(list)
    for i, entries in notes.items():
        for note, gap, right, where in entries:
            card_width = measure_card(note, theme, min_width=188, where=where).min_width
            measured_notes[i].append((note, gap, right, where, card_width))
            gaps[gap] = max(gaps[gap], card_width + 2 * NOTE_INSET + 12)
    message_gaps = []
    for i, (start, end) in enumerate(ends):
        msg = data["messages"][i]
        length = max(label_space(theme, msg["label"]).width,
                     text_width(msg.get("sub", ""), theme["detail_size"]))
        gap = _self_gap(start, count) if start == end else _message_gap((start, end))
        message_gaps.append(gap)
        gaps[gap] = max(gaps[gap], length + (70 if start == end else 62))
    margin = theme["margin"]
    need = max(header_width(data, theme), footer_width(data, theme, legend), 2 * margin + sum(gaps))
    width = next((width for width in WIDTHS if width >= need), None)
    if width is None:
        raise spec.WidthError("actors, message labels and note cards exceed available width by {:.0f} px; "
                              "shorten a label or split the sequence".format(need - WIDTHS[-1]))
    extra = width - 2 * margin - sum(gaps)
    # Share remaining width across occupied gaps so card tops and lifelines align.
    internal = range(1, count) if count > 1 else range(1, 2)
    for i in internal:
        gaps[i] += extra/len(internal)
    edges = [margin]
    for gap in gaps:
        edges.append(edges[-1] + gap)
    return width, edges, actor_widths, message_gaps, measured_notes


def _message(index, pair, x, gap_bounds, y, item, theme):
    start, end = pair
    a, b = x[start], x[end]
    left, right = gap_bounds
    cy = y
    if start == end:
        sign = 1 if left == a else -1
        start_x = a + sign * ACTIVITY_HALF
        outer = right - 16 if sign > 0 else left + 16
        cy += 28
        points = ((start_x, y), (outer, y), (outer, cy), (start_x, cy))
        mid = (start_x + outer - sign * 4) / 2
    else:
        sign = 1 if a < b else -1
        points = ((a + sign * ACTIVITY_HALF, y), (b - sign * ACTIVITY_HALF, y))
        mid = (left+right)/2
    label = label_space(theme, item["label"])
    ly = y - label.rise
    box = Rect(mid - label.width/2, ly - label.height/2, mid + label.width/2, ly + label.height/2)
    detail_offset = 23 if theme["label_on_line"] else 18
    return Message(index, points, box, (mid, cy + detail_offset))


def _gaps_crossed(pair, count):
    start, end = sorted(pair)
    return range(start+1, end+1) if start != end else (_self_gap(start, count),)


def _place_notes(entries, edges, x, used_gaps, y, note_floor, cursor, theme, occupied):
    placed = []
    for item, gap, right, where, preferred in entries:
        low, high = edges[gap:gap+2]
        free = high - low - 2 * NOTE_INSET
        width = free if item.get("blocks") else min(free, max(preferred, 204))
        actor_x = x[gap-1] if right else x[gap]
        beside = item.get("place", "after") == "side" and gap not in used_gaps
        left = actor_x+NOTE_INSET if right else actor_x-NOTE_INSET-width
        layout = measure_card(item, theme, width, min_width=188, where=where)
        base = y if beside else note_floor
        top = max(base, occupied.get(gap, base-10)+10)+layout.halo
        box = Rect(left, top, left+width, top+layout.height)
        placed.append(Note(item, box, layout))
        occupied[gap] = layout.outer(box).bottom
        if not beside:
            cursor = max(cursor, occupied[gap]+9)
    return placed, cursor


def _sequence_rows(data, theme, edges, ends, message_gaps, note_defs, sections, top):
    y = top
    panels, notes, messages = [], [], []
    x = edges[1:-1]
    for phase, first, last, branches in sections:
        begin = y
        rules = []
        occupied = {}
        y += 12
        if phase and any(gap == 0 for _, gap, _, _, _ in note_defs[first]):
            y += 47 if phase.get("sub") else 27
        for index in range(first, last+1):
            item = data["messages"][index]
            gap = message_gaps[index]
            used_gaps = _gaps_crossed(ends[index], len(x))
            style = label_space(theme, item["label"])
            overhang = max(0, style.rise+style.height/2-18)
            y = max([y]+[occupied[slot]+NOTE_CLEARANCE+overhang for slot in used_gaps if slot in occupied])
            if index in branches:
                rules.append((y+1, branches[index]))
                y += 27
            msg = _message(index, ends[index], x, edges[gap:gap+2], y+18, item, theme)
            if item.get("sub"):
                detail_bottom = msg.detail_center[1]+theme["detail_size"]*.55
                foot = detail_bottom+DETAIL_GAP+overhang
                note_floor = detail_bottom+NOTE_CLEARANCE
            else:
                foot = msg.points[-1][1]+16
                note_floor = foot+4
            placed, y = _place_notes(note_defs[index], edges, x, used_gaps, y, note_floor, foot, theme, occupied)
            notes.extend(placed)
            messages.append(msg)
        if occupied:
            y = max(y, max(occupied.values())+7)
        if phase and phase.get("sub"):
            y = max(y, begin+64)
        panels.append((phase, Rect(edges[0], begin, edges[-1], y+6), rules))
        y += 14
    return panels, messages, notes, y-8


def _draw_actor(canvas, item, box, i):
    theme = canvas.theme
    canvas.card(box, id="actor-" + item["id"])
    x = box.left+13
    top = box.top
    name_y, sub_y = (top+22, top+43) if item.get("sub") else (box.center[1], box.center[1])
    icon = item.get("icon") or ROLE_ICONS[item["role"]]
    canvas.badge(icon, x, (top+box.bottom-theme["badge_size"])/2, item.get("tone", "gray"))
    x += theme["badge_size"]+11
    right = box.right-12
    sticker = canvas.role(right, name_y, item["role"])
    canvas.text(x, name_y, item["label"], size=theme["name_size"], weight=600, limit=right-x-sticker-BADGE_NAME_GAP,
                where="actors[{}].label".format(i))
    canvas.text(x, sub_y, item.get("sub"), size=theme["detail_size"], fill=theme["sub"],
                limit=right-x, where="actors[{}].sub".format(i))


def _draw_panel(canvas, item, box, number, rules, first_actor):
    theme = canvas.theme
    if item is None:
        canvas.panel(box)
        return
    hot = _kind(item) == "key"
    board = theme["name"] == "board"
    variant = item.get("kind", "phase") != "phase"
    border = theme["bar_key"][2] if hot else theme["panel_border"] if board or variant else "none"
    canvas.rect(box, theme["card"] if board else theme["panel"], border, radius=12,
                fill_opacity=".8" if board else None, dash=theme["lane_dash"] if variant else None, layer="panels")
    x, cy = box.left+14, box.top+26
    badge = canvas.number(x, cy-number_width(number)/2, number, tone="key" if hot else None)
    x += badge+10
    fill = theme["ink"] if board else theme["white"]
    canvas.text(x, cy, _phase_name(item, canvas.data), size=theme["name_size"], weight=600, fill=fill,
                limit=first_actor-x-12, where="phase label")
    if item.get("sub"):
        canvas.text(box.left+14, cy+23, item["sub"], size=theme["detail_size"], weight=500,
                    fill=(theme["wire_ink"]["key"] if hot and board else theme["on_background"]),
                    limit=first_actor-box.left-25, where="phase sub")
    for y, label in rules:
        canvas.text(box.left+14, y+4, label, size=theme["body_size"], weight=600, fill=fill,
                    limit=first_actor-box.left-25, where="condition branch")
        canvas.hairline(first_actor+14, y+4, box.right-14, layer="under")


def _draw_activities(canvas, x, start, bottom, messages, ends, intervals):
    t = canvas.theme
    for actor, xx in enumerate(x):
        active = [(first, last, _kind(item) == "key") for first, last, item in intervals[actor]]
        involved = [i for i, pair in enumerate(ends) if actor in pair]
        active += [(i, i, False) for i in involved if not any(a <= i <= b for a, b, _ in active)]
        cross = [messages[i].points[0][1] for i, (a, b) in enumerate(ends)
                 if min(a, b) < actor < max(a, b)]
        end = min(bottom-12, max([start+15] + [messages[b].points[-1][1]+24 for _, b, _ in active]))
        canvas.add("<line" + _attrs(x1=_n(xx), x2=_n(xx), y1=_n(start), y2=_n(end),
                                    stroke=t["panel_border"], stroke_width=1.4,
                                    data_diagram_decoration="true") + "/>", "under")
        for first, last, hot in sorted(active):
            y = messages[first].points[0][1]-12
            finish = messages[last].points[-1][1]+12
            # A through message may cross the lifeline. Keep the painted
            # activation clear of that crossing just as for any other box.
            cuts = [(p-5, p+5) for p in cross if y < p < finish] + [(finish, finish)]
            for before, after in cuts:
                if before > y:
                    canvas.rect(Rect(xx-ACTIVITY_HALF, y, xx+ACTIVITY_HALF, before),
                                t["activity"][int(hot)], t["card"] if t["name"] == "board" else "none",
                                radius=4, layer="under", obstacle=True)
                y = after


def sequence(data, findings, theme, font):
    _schema(data, findings)
    if spec.failed(findings):
        return None
    ends, note_defs, sections, intervals = _resolve(data, findings)
    if spec.failed(findings):
        return None
    theme = dict(theme, source=theme["sub"] if theme["name"] == "board" else theme["on_background"])
    legend = line_legend([_kind(message) for message in data["messages"]], data.get("lang"), {
        "key": _local(data, "Key exchange", "주요 요청"),
        "pass": _local(data, "Request", "요청"),
        "back": _local(data, "Response", "응답"),
    })
    width, edges, actor_widths, gaps, measured_notes = _measure(data, theme, ends, note_defs, sections, legend)
    actor_top, actor_height = theme["content_top"], 64
    top = actor_top + actor_height + 16
    panels, messages, notes, bottom = _sequence_rows(data, theme, edges, ends, gaps, measured_notes, sections, top)
    canvas = Canvas(data, theme, width, bottom+theme["footer_space"], font)
    x = edges[1:-1]
    for i, (actor, center, actor_width) in enumerate(zip(data["actors"], x, actor_widths)):
        box = Rect(center-actor_width/2, actor_top, center+actor_width/2, actor_top+actor_height)
        _draw_actor(canvas, actor, box, i)
    number = 0
    for phase, box, rules in panels:
        number += bool(phase)
        _draw_panel(canvas, phase, box, number, rules, x[0])
    _draw_activities(canvas, x, actor_top+actor_height, bottom, messages, ends, intervals)
    for note in notes:
        draw_card(canvas, note.box, note.item, note.layout)
    for msg in messages:
        item = data["messages"][msg.index]
        kind = _kind(item)
        id = "message-" + item["id"]
        canvas.wire(id, msg.points, kind)
        canvas.wire_label(id, msg.label, item["label"], kind)
        canvas.text(*msg.detail_center, item.get("sub"), size=theme["detail_size"],
                    fill=theme["source"] if theme["name"] == "stage" else theme["sub"],
                    anchor="middle", layer="labels", where="messages[{}].sub".format(msg.index))
    canvas.footer(bottom+29, legend)
    return canvas


FORMS = {"sequence": sequence}
