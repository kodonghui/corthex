#!/usr/bin/env python3
"""Check and draw fixed-position system diagrams, one SVG per step or a sheet."""
import argparse
from collections import Counter, defaultdict
import math
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from figurekit.blocks import draw_blocks, measure_blocks, measure_card, validate_blocks
from figurekit.draw import (Canvas, StepColumn, _attrs, _fit_width, footer_bottom, label_space,
                            narrative_canvas_size, narrative_sheet, pill_width, wrap_legend)
from figurekit.icons import ICONS
from figurekit.route import MIN_STEP, Link, Port, Rect, RouteBudget, RouteError, link_order, route
from figurekit.spec import (ICON_HELP, DuplicateFieldError, LayoutError, OutputPathError, accepts, boolean, checked_output,
                            choice, error as finding, example_label, failed, field_name, font_style, invalid_field,
                            known_fields, read_json, rule, string as line_text, whole, write_svg, xml_text)
from figurekit.theme import BADGE_NAME_GAP, PILL_HEIGHT, ROLE_ICONS, ROLES, SMALL_PILL_SIZE, THEMES
from figurekit.widths import text_width

KINDS = {
    "term": ("flag", "blue"), "doc": ("file", "green"), "store": ("db", "blue"),
    "proc": ("server", "gray"), "decide": ("shapes", "orange"), "llm": ("bot", "violet"),
}
PANEL_INSET = 14
CARD_BODY_PADDING = 14
CARD_PARALLEL_GAP = 24
CARD_LABEL_GAP = 16
VERTICAL_LABEL_GAP = 16
LINES = ("pass", "write", "read")
STATUS = {
    "new": ("+", "ok"), "gone": ("−", "off"), "changed": ("~", "info"),
    "down": ("×", "bad"), "dim": ("", "off"),
}
STEP_TONES = tuple(THEMES["board"]["tone"])
STEP_KINDS = ("setup", "problem", "solution", "technique", "tradeoff", "insight", "recap")
MARKS = ("key", "accent", "down", "dim", "changed")
VISIBILITY = ("show", "add", "remove")
LIMIT = {"steps": 12, "first": 5, "nodes": 12, "new": 3, "note": 220}
WORDS = {
    "en": dict(zip(STEP_KINDS, ("Setup", "Problem", "Solution", "Technique", "Trade-off", "Insight", "Recap")),
               step="Step", steps="Steps", changes="What changed", term="Start or end", doc="Document",
               store="Store", proc="Process", decide="Decision", llm="LLM",
               pass_="Pass", write="Write", read="Read", inactive="Inactive connection",
               dashed="Dashed connection", zone="Group", new="New", gone="Removed",
               changed="Changed", key="Key step", down="Down", dim="Not used"),
    "ko": dict(zip(STEP_KINDS, ("준비", "문제", "해결", "기법", "절충", "핵심", "정리")),
               step="단계", steps="단계", changes="달라진 점", term="시작·끝", doc="문서", store="저장소",
               proc="처리", decide="판단", llm="LLM", pass_="전달", write="쓰기", read="읽기",
               inactive="사용하지 않는 연결", dashed="점선 연결", zone="그룹",
               new="추가", gone="빠짐", changed="변경", key="핵심 단계", down="멈춤", dim="미사용"),
}
for _words in WORDS.values():
    _words["pass"] = _words.pop("pass_")


class ShapeError(ValueError):
    """A spec is not shaped like the documented JSON model."""


string = rule("text", xml_text)


@accepts("text")
def name(value):
    return string(value) and bool(value.strip())


@accepts("a number")
def number(value):
    return type(value) in (int, float) and (type(value) is int or math.isfinite(value))


def array(test):
    return rule("a list, each "+test.expected, lambda value: isinstance(value, list) and all(test(v) for v in value))


def mapping(test):
    return rule("an object, each value "+test.expected,
                lambda value: isinstance(value, dict) and all(name(k) and test(v) for k, v in value.items()))


@accepts("an object")
def obj(value):
    return isinstance(value, dict)


@accepts("[first step, last step]")
def window(value):
    return isinstance(value, list) and len(value) == 2 and all(type(v) is int for v in value)


EXAMPLE_FIELDS = {"example": lambda v: True, "alternative": string}


def check_example(value, where, out):
    alternative = value.get("alternative", "")
    if "example" in value and type(value["example"]) is not bool:
        finding(out, "S20", where, "use a boolean example flag", "warn")
    elif value.get("example") is True and len(alternative.strip().splitlines()) != 1:
        finding(out, "S20", where, "give the example a one-line alternative", "warn")
    elif "alternative" in value and value.get("example") is not True:
        finding(out, "S20", where, "set example to true to show the alternative", "warn")


def record(value, where, out, required, optional=None):
    optional = optional or {}
    if not obj(value):
        raise ShapeError(where + ": expected an object")
    for field, test in required.items():
        if field not in value or not test(value[field]):
            raise ShapeError(where + "." + field + ": " + invalid_field(field, test, field in value))
    for field, test in optional.items():
        if field in value and not test(value[field]):
            raise ShapeError(where + "." + field + ": " + invalid_field(field, test, True))
    for i, field in enumerate(value):
        if field not in required and field not in optional:
            finding(out, "S1", "{}.{}".format(where, field_name(field, i)),
                    "unknown field; ignored; "+known_fields([*required, *optional]), "warn")


def chip_key(chip):
    return chip["label"], chip.get("tone", "off")


def node_blocks(node, shared=()):
    values = node.get("values", [])
    chips = [chip for chip in node.get("chips", []) if not shared or chip_key(chip) not in shared]
    return [{"type": kind, "items": items} for kind, items in (("values", values), ("chips", chips)) if items]


def structure(data, out):
    record(data, "spec", out, {"nodes": array(obj), "steps": array(obj)}, {
        "title": string, "caption": string, "lang": choice(*WORDS),
        "labels": mapping(string), "size": obj, "summary": string, "source": string, "icon": name,
        "links": array(obj), "zones": array(obj), "metrics": array(obj),
    })
    if not data["nodes"] or not data["steps"]:
        raise ShapeError("spec: nodes and steps must be nonempty")
    if "size" in data:
        size = whole(1, 10000)
        record(data["size"], "size", out, {}, {k: size for k in ("stage_width", "stage_height", "column_width")})
    for i, label in enumerate(data.get("labels", {})):
        if label not in WORDS["en"]:
            finding(out, "S1", "labels."+field_name(label, i),
                    "unknown label override; ignored; "+known_fields(WORDS["en"]), "warn")
    percent = rule("a number from 0 to 100", lambda v: True)
    for i, node in enumerate(data["nodes"]):
        where = "nodes[{}]".format(i)
        record(node, where, out, {"id": name, "label": name, "kind": name,
                                 "x": percent, "y": percent},
               dict(EXAMPLE_FIELDS, sub=string, actor_role=choice(*ROLES),
                    icon=name, tone=name, detail=line_text,
                    values=array(obj), chips=array(obj)))
        blocks = node_blocks(node)
        block_findings = []
        validate_blocks(blocks, block_findings, where+".content")
        for _, level, message in block_findings:
            for j, block in enumerate(blocks):
                message = message.replace(".content[{}].items".format(j), "."+block["type"], 1)
            if level == "error":
                raise ShapeError(message)
            out.append(("S1", level, message))
        check_example(node, where, out)
    for i, link in enumerate(data.get("links", [])):
        record(link, "links[{}]".format(i), out, {"id": name, "from": name, "to": name},
               {"label": string, "dash": boolean, "steps": window})
    for i, zone in enumerate(data.get("zones", [])):
        record(zone, "zones[{}]".format(i), out, {"label": name, "nodes": array(name)}, {"steps": window})
    for i, metric in enumerate(data.get("metrics", [])):
        record(metric, "metrics[{}]".format(i), out, {"id": name, "label": name})
    value = rule("text or a number", lambda v: string(v) or number(v))
    for i, step in enumerate(data["steps"]):
        where = "step {}".format(i+1)
        record(step, where, out, {}, dict(
            dict(EXAMPLE_FIELDS, **{k: array(name) for k in VISIBILITY + MARKS}),
            title=string, kind=string, note=string, flows=array(obj),
            tags=mapping(string), metrics=mapping(value), changes=array(string)))
        check_example(step, where, out)
        for j, flow in enumerate(step.get("flows", [])):
            place = "{}.flows[{}]".format(where, j)
            record(flow, place, out, {"via": array(name)},
                   {"line": name, "label": string, "labels": array(string)})
            labels = flow.get("labels", [])
            if len(labels) > max(0, len(flow["via"])-1):
                raise ShapeError(place + ": more labels than moves")
            if flow.get("label") and labels and labels[0]:
                finding(out, "S1", place, "labels[0] takes precedence over label", "warn")


def duplicates(values):
    return len(set(values)) != len(values)


def within(item, index):
    return "steps" not in item or item["steps"][0] <= index+1 <= item["steps"][1]


def references(data, out):
    nodes = data["nodes"]
    ids = {node["id"] for node in nodes}
    steps = data["steps"]
    links = data.get("links", [])
    metrics = data.get("metrics", [])
    if "icon" in data and data["icon"] not in ICONS:
        finding(out, "S2", "spec.icon", ICON_HELP)
    for items, loc in ((nodes, "nodes"), (links, "links"), (metrics, "metrics")):
        if duplicates([item["id"] for item in items]):
            finding(out, "S2", loc, "duplicate ids")
    for i, node in enumerate(nodes):
        where = "nodes[{}]".format(i)
        if node["kind"] not in KINDS:
            finding(out, "S2", where+".kind", "use one of: "+", ".join(KINDS))
        for field, catalog, hint in (("icon", ICONS, ICON_HELP),
                                     ("tone", STEP_TONES, "use one of: "+", ".join(STEP_TONES))):
            if field in node and node[field] not in catalog:
                finding(out, "S2", where+"."+field, hint)
        for axis in ("x", "y"):
            value = node[axis]
            if not number(value) or not 0 <= value <= 100:
                finding(out, "S3", where+"."+axis, "coordinate must be a number from 0 to 100")
    for group, items in (("links", links), ("zones", data.get("zones", []))):
        for i, item in enumerate(items):
            where = "{}[{}]".format(group, i)
            members = [item["from"], item["to"]] if group == "links" else item["nodes"]
            if not members or any(v not in ids for v in members) or duplicates(members):
                finding(out, "S2", where, "missing or repeated node reference")
            if "steps" in item and not 1 <= item["steps"][0] <= item["steps"][1] <= len(steps):
                finding(out, "S2", where, "visibility range must be inside the series")
    metric_ids = {item["id"] for item in metrics}
    for i, step in enumerate(steps):
        where = "step {}".format(i+1)
        for field in VISIBILITY + MARKS:
            values = step.get(field, [])
            if any(v not in ids for v in values):
                finding(out, "S2", where+"."+field, "unknown node")
            if duplicates(values):
                finding(out, "S15", where+"."+field, "repeated node")
        if any(v not in ids for v in step.get("tags", {})):
            finding(out, "S2", where+".tags", "unknown node")
        if any(v not in metric_ids for v in step.get("metrics", {})):
            finding(out, "S16", where+".metrics", "unknown metric")
        for j, flow in enumerate(step.get("flows", [])):
            place = "{}.flows[{}]".format(where, j)
            if flow.get("line", "pass") not in LINES or any(v not in ids for v in flow["via"]):
                finding(out, "S2", place, "unknown line kind or node")
            if len(flow["via"]) < 2:
                finding(out, "S5", place, "a flow needs at least two nodes")


def states(data, out):
    """Apply visibility and metric updates once; all checks and drawings use these states."""
    visible, shown, previous_links, metrics = set(), set(), set(), {}
    result = []
    links = data.get("links", [])
    kinds = {node["id"]: node["kind"] for node in data["nodes"]}
    for i, step in enumerate(data["steps"]):
        where = "step {}".format(i+1)
        before = visible.copy()
        adds, removes = set(step.get("add", [])), set(step.get("remove", []))
        if ("show" in step and (adds or removes)) or adds & removes or adds & before or removes-before:
            finding(out, "S15", where, "show replaces the set; add absent and remove present nodes only")
        visible = set(step["show"]) if "show" in step else (before | adds)-removes
        active = {j for j, link in enumerate(links) if within(link, i)
                  and link["from"] in visible and link["to"] in visible}
        for field in MARKS + ("tags",):
            if set(step.get(field, []))-visible:
                finding(out, "S6", where+"."+field, "mark or tag names a hidden node")
        accent = step.get("accent", step.get("key", []))
        accent_limit = len(visible)//3
        if len(accent) > accent_limit:
            finding(out, "S17", where+".accent", "use at most one highlighted border per three visible cards", "warn")
        moves = []
        for j, flow in enumerate(step.get("flows", [])):
            via = flow["via"]
            line_kind = flow.get("line", "pass")
            place = where+".flows[{}]".format(j)
            for k, (a, b) in enumerate(zip(via, via[1:])):
                matches = [q for q, link in enumerate(links) if {link["from"], link["to"]} == {a, b}]
                available = [q for q in matches if q in active]
                if not matches:
                    finding(out, "S5", where+".flows[{}]".format(j), "move {} follows no link".format(k+1))
                elif a not in visible or b not in visible or not available:
                    finding(out, "S5", where+".flows[{}]".format(j), "move {} uses a hidden node or link".format(k+1))
                elif len(available) > 1:
                    finding(out, "S5", where+".flows[{}]".format(j), "move has more than one visible connection")
                elif line_kind == "pass" and (kinds[a] == "store" or kinds[b] == "store"):
                    finding(out, "S5", place, "move {} touching a store needs read or write".format(k+1))
                elif ((line_kind == "write" and kinds[b] != "store") or
                      (line_kind == "read" and kinds[a] != "store")):
                    finding(out, "S5", place, "move {} must write into a store or read out of a store".format(k+1))
                else:
                    labels = flow.get("labels", [])
                    label = labels[k] if k < len(labels) and labels[k] else flow.get("label", "") if k == 0 else ""
                    moves.append((a, b, available[0], line_kind, label))
        old_metrics = metrics.copy()
        metrics.update({k: str(v) for k, v in step.get("metrics", {}).items()})
        result.append({
            "vis": visible.copy(), "added": visible-before, "removed": before-visible, "accent": set(accent[:accent_limit]),
            "fresh": visible-shown, "links": active, "new_links": active-previous_links,
            "removed_links": previous_links-active, "moves": moves, "metrics": metrics.copy(),
            "metric_changed": {k for k in metrics if metrics[k] != old_metrics.get(k)},
            "zones": [j for j, z in enumerate(data.get("zones", []))
                      if within(z, i) and (visible | (before-visible)).intersection(z["nodes"])],
        })
        previous_links = active
        shown |= visible
    return result


def overlap(a, b, pad=0):
    return a[0] < b[2]+pad and b[0] < a[2]+pad and a[1] < b[3]+pad and b[1] < a[3]+pad


def inside(rect, width, height):
    return 0 <= rect[0] <= rect[2] <= width and 0 <= rect[1] <= rect[3] <= height


def span(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


def track_segments(points):
    return list(zip(points, points[1:]))


def layout_rows(entries, width, start_y, h, pad=14, end_pad=None):
    x, y = pad, start_y
    edge = width-(pad if end_pad is None else end_pad)
    rows = []
    for entry, w in entries:
        if x != pad and x+w > edge:
            x, y = pad, y+h+8
        rows.append((entry, (x, y, x+w, y+h)))
        x += w+8
    return rows


def mid(box):
    return (box[0]+box[2])/2, (box[1]+box[3])/2


def facing(a, b):
    x, y = a.center
    u, v = b.center
    xgap = max(b.left-a.right, a.left-b.right)
    ygap = max(b.top-a.bottom, a.top-b.bottom)
    if xgap >= 0 > ygap:
        horizontal = True
    elif ygap >= 0 > xgap:
        horizontal = False
    else:
        horizontal = abs(u-x) >= abs(v-y)
    if horizontal:
        return ("right", "left") if u >= x else ("left", "right")
    return ("bottom", "top") if v >= y else ("top", "bottom")


def pin(box, side, offset):
    if side in ("left", "right"):
        return getattr(box, side), box.top+offset
    return box.left+offset, getattr(box, side)


def tracks_cross(a, b):
    # Bounding spans of axis-aligned segments: shared terminals are allowed.
    a_horizontal, b_horizontal = a[1] == a[3], b[1] == b[3]
    if a_horizontal == b_horizontal:
        axis = int(not a_horizontal)
        return a[1-axis] == b[1-axis] and max(a[axis], b[axis]) < min(a[axis+2], b[axis+2])
    if not a_horizontal:
        a, b = b, a
    x, y = b[0], a[1]
    return (a[0] <= x <= a[2] and b[1] <= y <= b[3] and
            (a[0] < x < a[2] or b[1] < y < b[3]))


class Model:
    def __init__(self, data, resolved, theme, *, stage_extra=0):
        self.data, self.states, self.steps = data, resolved, data["steps"]
        self.nodes = {n["id"]: n for n in data["nodes"]}
        self.ko = data.get("lang") == "ko"
        self.index = {n: i for i, n in enumerate(self.nodes)}
        self.links = data.get("links", [])
        self.words = dict(WORDS[data.get("lang", "en")])
        self.words.update({k: v for k, v in data.get("labels", {}).items() if k in self.words})
        self.header = {k: data.get(k, "") for k in ("title", "caption", "summary", "source", "lang")}
        if self.header["title"]:
            self.header["icon"] = data.get("icon", "shapes")
        size = data.get("size", {})
        self.sw, self.sh, self.cw = (size.get("stage_width", 720), size.get("stage_height", 400),
                                     size.get("column_width", 290))
        titles = [self.example_label(st, "title") for st in self.steps]
        kinds = [self.words[st["kind"]] if st.get("kind") in STEP_KINDS else st.get("kind", "") for st in self.steps]
        cw = max(self.cw, StepColumn.min_width(theme, titles, kinds))
        minimum = self.sw+cw+20+2*theme["margin"]
        custom_width = self.sw+self.cw+20+2*theme["margin"]
        self.width, self.theme = narrative_canvas_size(self.header, theme, minimum, custom_width=custom_width)
        t = self.theme
        self.left, self.top = t["margin"], t["content_top"]
        spare = self.width-minimum
        self.panel_width = self.sw+math.floor(spare*.7)
        self.column_width = self.width-2*self.left-20-self.panel_width
        if "stage_width" not in size:
            self.sw = self.panel_width
        else:
            self.sw = min(self.sw+stage_extra, self.panel_width)
        self.offset = self.left+(self.panel_width-self.sw)/2
        t["wire"] = dict(t["wire"], inactive=(t["faint"], 1.2, ""), dashed=(t["faint"], 1.3, "5 4"))
        t["wire_ink"] = dict(t["wire_ink"], inactive=t["on_background"], dashed=t["on_background"])
        if t.get("wire_pill"):
            t["wire_pill"] = dict(t["wire_pill"], inactive=t["wire_pill"]["pass"], dashed=t["wire_pill"]["pass"])
            # Leave the visible run clear of the backing and endpoint strokes.
            t["line_space"] += 2

        shown = [node for nid, node in self.nodes.items() if any(nid in s["vis"] for s in resolved)]
        self.shared_role, self.shared_chips = None, ()
        if len(shown) > 1:
            role = shown[0].get("actor_role")
            if all(node.get("actor_role") == role for node in shown):
                self.shared_role = role
            self.shared_chips = tuple(sorted(set.intersection(*(set(map(chip_key, node.get("chips", [])))
                                                               for node in shown))))

        # Measure all the cards and chip reservations once for the whole series.
        sizes, self.content = self.measure_nodes()
        self.box, self.chips, self.shared_badges = self.node_boxes(sizes)
        self.tags = [self.tag_boxes(i) for i in range(len(self.steps))]
        self.columns = [
            StepColumn(t, self.column_width, titles, i, notes=self.step_notes(i),
                       kind=kinds[i],
                       heading=self.words["changes"] if st.get("changes") else "",
                       rows=[(c[2:], "−" if c[0] == "-" else c[0], {"+": "ok", "~": "info", "-": "off"}[c[0]])
                             for c in st.get("changes", [])])
            for i, st in enumerate(self.steps)]
        self.legend = self.legend_layout()
        self.legend_top = max(self.sh, max(c.height for c in self.columns))+28
        last_legend = (len(self.legend)-1)*t["legend_row_gap"]
        self.height = math.ceil(self.top+self.legend_top+last_legend+footer_bottom(t))

    def example_label(self, item, field):
        label = item.get(field, "")
        return example_label(label, item.get("example") if label.strip() else False, self.data.get("lang"))

    def step_notes(self, i):
        step = self.steps[i]
        notes = [step["note"]] if step.get("note") else []
        prefix = "다른 방식" if self.ko else "Alternative"
        if step.get("example") is True and step.get("alternative", "").strip():
            notes.append("{}: {}".format(prefix, step["alternative"]))
        state = self.states[i]
        for nid, node in self.nodes.items():
            if (nid in state["vis"] | state["removed"] and node.get("example") is True
                    and node.get("alternative", "").strip()):
                notes.append("{} ({}): {}".format(node["label"], prefix, node["alternative"]))
        return notes

    def sub(self, nid):
        node = self.nodes[nid]
        return node.get("sub", nid if nid.casefold() != node["label"].casefold() else "")

    def status(self, i, nid):
        step, state = self.steps[i], self.states[i]
        if nid in state["removed"]:
            return ["gone"]
        return (["new"] if i and nid in state["added"] else []) + [
            k for k in ("changed", "down", "dim") if nid in step.get(k, [])]

    def status_label(self, key):
        glyph, _ = STATUS[key]
        return (glyph+" " if glyph else "")+self.words[key]

    def measure_nodes(self):
        t, sizes, content = self.theme, {}, {}
        pad = t["card_padding"]
        for nid, node in self.nodes.items():
            where = "nodes[{}]".format(self.index[nid])
            label = text_width(self.example_label(node, "label"), t["name_size"], 600)
            sub = text_width(self.sub(nid), t["detail_size"])
            role = node.get("actor_role")
            if role and role != self.shared_role:
                badge = ROLES[role][int(self.ko)]
                label += pill_width(t, badge, SMALL_PILL_SIZE, 600, reserve=True)+BADGE_NAME_GAP
            detail = node.get("detail", "")
            detail_width = text_width(detail, t["detail_size"]+.5, 500)
            values_width = max((text_width(row["label"], t["detail_size"]+.5) +
                                text_width(row["value"], t["detail_size"]+.5, 600)+36
                                for row in node.get("values", [])), default=0)
            chips_width = max((pill_width(t, chip["label"], reserve=True) for chip in node.get("chips", [])
                               if chip_key(chip) not in self.shared_chips), default=0)
            states = dict.fromkeys(tuple(self.status(i, nid)) for i in range(len(self.steps)))
            status_width = max((sum(pill_width(t, self.status_label(k), reserve=True)+t["pill_gap"] for k in state)
                                for state in states), default=0)
            width = math.ceil(max(t["card_min_width"], 2*pad+max(t["badge_size"]+10+max(label, sub),
                                                               detail_width, status_width, values_width, chips_width)))
            _fit_width(width+2*PANEL_INSET, self.sw, where+" card text and badges")
            icon, tone = KINDS[node["kind"]]
            header_card = {"label": self.example_label(node, "label"), "sub": self.sub(nid),
                           "role": role if role != self.shared_role else None,
                           "icon": node.get("icon", ROLE_ICONS.get(role, icon)), "tone": node.get("tone", tone)}
            lang = "ko" if self.ko else "en"
            header = measure_card(header_card, t, width, lang=lang, where=where)
            muted = measure_card(dict(header_card, tone="gray"), t, width, lang=lang, where=where)
            usable = width-2*pad
            layouts = {}
            for state in states:
                if state:
                    items = [{"label": self.status_label(k), "tone": STATUS[k][1]} for k in state]
                    block = {"type": "chips", "items": items}
                else:
                    block = {"type": "heading", "label": detail} if detail else None
                layouts[state] = measure_blocks([block], t, usable, where=where) if block else None
            slot = max((layout.height for layout in layouts.values() if layout), default=0)
            if slot:
                slot = max(22, slot)
            extras = measure_blocks(node_blocks(node, self.shared_chips), t, usable, where=where)
            body = slot+(10 if slot and extras.height else 0)+extras.height
            height = math.ceil(header.height+(body+CARD_BODY_PADDING if body else 0))
            sizes[nid] = (width, height)
            content[nid] = (header, muted, layouts, slot, extras, body)
        return sizes, content

    def node_boxes(self, sizes):
        px = max(w for w, _ in sizes.values())/2+23
        left = {nid: px+node["x"]/100*max(0, self.sw-2*px)-sizes[nid][0]/2
                for nid, node in self.nodes.items()}
        t, entries = self.theme, []
        for metric in self.data.get("metrics", []):
            mid = metric["id"]
            label_width = text_width(metric["label"], t["detail_size"], 500)
            value = max(text_width(s["metrics"].get(mid, "—"), t["name_size"], 600) for s in self.states)
            entries.append((metric, math.ceil(label_width+value+46)))
        badges = list(self.shared_chips)
        if self.shared_role:
            en, ko, tone = ROLES[self.shared_role]
            badges.insert(0, (ko if self.ko else en, tone))
        entries += [(item, pill_width(t, item[0], weight=600, reserve=True)) for item in dict.fromkeys(badges)]
        header = layout_rows(entries, self.sw, PANEL_INSET, 36, pad=min(left.values()), end_pad=PANEL_INSET)
        chips = [(item, box) for item, box in header if isinstance(item, dict)]
        shared_badges = [(item, box) for item, box in header if isinstance(item, tuple)]
        top = max((b[3] for _, b in header), default=0)+24
        row_heights = defaultdict(int)
        for nid, node in self.nodes.items():
            row_heights[node["y"]] = max(row_heights[node["y"]], sizes[nid][1])
        boxes = {}
        for nid, node in self.nodes.items():
            w, h = sizes[nid]
            row = node["y"]
            y = top+row/100*max(0, self.sh-top-row_heights[row]-40)
            boxes[nid] = (left[nid], y, left[nid]+w, y+h)

        # Keep the order of the specified positions when larger cards need more room.
        spaced = {}
        for nid in sorted(boxes, key=left.get):
            x, y, right, bottom = boxes[nid]
            shift = max((b[2]+20-x for other, b in spaced.items()
                         if self.nodes[nid]["x"] != self.nodes[other]["x"] and
                         y < b[3]+4 and b[1] < bottom+4), default=0)
            shift = max(0, shift)
            if right+shift > self.sw-PANEL_INSET:
                return boxes, chips, shared_badges
            spaced[nid] = (x+shift, y, right+shift, bottom)
        return {nid: spaced[nid] for nid in boxes}, chips, shared_badges

    def legend_layout(self):
        kinds, lines, marks = set(), set(), set()
        for i, state in enumerate(self.states):
            kinds.update(self.nodes[n]["kind"] for n in state["vis"]-set(self.steps[i].get("dim", []))
                         if not {"icon", "actor_role", "tone"}.intersection(self.nodes[n]))
            used = {m[2] for m in state["moves"]}
            lines.update(m[3] for m in state["moves"])
            for j in state["links"]-used:
                lines.add("dashed" if self.links[j].get("dash") else "inactive")
            if state["zones"]:
                marks.add("zone")
            if i and state["added"]:
                marks.add("new")
            if state["removed"]:
                marks.add("gone")
            if state["accent"]:
                marks.add("key")
            marks.update(m for m in ("down", "dim", "changed") if self.steps[i].get(m))
        labels = [(k, self.words[k]) for k in (*KINDS, *LINES, "inactive", "dashed",
                                               "new", "gone", "changed", "key", "down", "dim", "zone")
                  if k in kinds | lines | marks]
        return wrap_legend(self.header, self.theme, self.width, labels)

    def card_bounds(self, i, nid):
        halo = self.theme["key_radius"] if nid in self.states[i]["accent"] else 0
        return Rect(*self.box[nid]).expand(halo)

    def zone_box(self, zone, i):
        members = (self.states[i]["vis"] | self.states[i]["removed"]).intersection(zone["nodes"])
        boxes = [self.card_bounds(i, n) for n in members]
        boxes += [Rect(*box) for n, box in self.tags[i].items() if n in members]
        return (min(b.left for b in boxes)-12, min(b.top for b in boxes)-26,
                max(b.right for b in boxes)+12, max(b.bottom for b in boxes)+12)

    def zone_label_box(self, zone, i):
        x, y, _, _ = self.zone_box(zone, i)
        return (x+8, y+4, x+8+text_width(zone["label"], self.theme["detail_size"], 600), y+21)

    def tag_boxes(self, i):
        result = {}
        for nid, tag in self.steps[i].get("tags", {}).items():
            box = self.box[nid]
            cx, _ = mid(box)
            w = pill_width(self.theme, tag, reserve=True)
            top = box[3]+self.theme["pill_gap"]
            result[nid] = (cx-w/2, top, cx+w/2, top+PILL_HEIGHT)
        return result

    def quiet_links(self, i):
        """Indices of a frame's links that no numbered flow uses, ordered by the nodes they join."""
        state = self.states[i]
        used = {move[2] for move in state["moves"]}
        index = {id(link): j for j, link in enumerate(self.links)}
        return [index[id(link)] for link in link_order([self.links[j] for j in state["links"]-used], self.data["nodes"])]

    def moves(self, i):
        state = self.states[i]
        moves = [(a, b, kind, label, k+1) for k, (a, b, _, kind, label) in enumerate(state["moves"])]
        inactive = [(link["from"], link["to"], "dashed" if link.get("dash") else "inactive", link.get("label", ""), 0)
                    for link in (self.links[j] for j in self.quiet_links(i))]
        return [(a, b, kind, self.wire_text(i, label, a, b), number)
                for a, b, kind, label, number in moves+inactive]

    def wire_text(self, i, label, a, b):
        if not label:
            return ""
        known = set()
        for nid in (a, b):
            node = self.nodes[nid]
            if not self.status(i, nid):
                known.add(node.get("detail", ""))
            for row in node.get("values", []):
                known.update((row["label"], row["value"]))
            known.update(chip["label"] for chip in node.get("chips", []))
        return "" if label in known else label

    def plan_routes(self, i, budget):
        t, state = self.theme, self.states[i]
        moves = self.moves(i)
        ids = [str(j) for j in range(len(moves))]
        boxes = {nid: self.card_bounds(i, nid) for nid in self.nodes if nid in state["vis"] | state["removed"]}
        zones = self.data.get("zones", [])
        occupied = [b for _, b in self.chips]+list(self.tags[i].values())
        occupied += [b for _, b in self.shared_badges]
        occupied += [self.zone_label_box(zones[z], i) for z in state["zones"]]
        panels = [Rect(*self.zone_box(zones[z], i)) for z in state["zones"]]
        row_y = {}
        for nid, box in self.box.items():
            row = self.nodes[nid]["y"]
            center = mid(box)[1]
            row_y[row] = min(row_y.get(row, center), center)
        pair_count = Counter(frozenset((a, b)) for a, b, _, _, _ in moves)
        groups = defaultdict(list)
        sides = {}
        for edge, (a, b, _, _, _) in zip(ids, moves):
            sides[edge] = facing(boxes[a], boxes[b])
            for j, (nid, other) in enumerate(((a, b), (b, a))):
                side = sides[edge][j]
                axis = int(side in ("left", "right"))
                groups[nid, side].append((boxes[other].center[axis], edge, j))
        offsets = {}
        for (nid, side), edges in groups.items():
            box = boxes[nid]
            extent = box.height if side in ("left", "right") else box.width
            spacing = min(17, (extent-26)/max(1, len(edges)-1))
            for k, (_, edge, j) in enumerate(sorted(edges)):
                offsets[edge, j] = extent/2 + (k-(len(edges)-1)/2)*spacing
        links, labels = [], []
        for edge, (a, b, _, label, number) in zip(ids, moves):
            start, end = sides[edge]
            sa, sb = offsets[edge, 0], offsets[edge, 1]
            box_a, box_b = boxes[a], boxes[b]
            p, q = pin(box_a, start, sa), pin(box_b, end, sb)
            horizontal = start in ("left", "right")
            axis = int(horizontal)
            row = self.nodes[a]["y"]
            same_row = horizontal and row == self.nodes[b]["y"] and pair_count[frozenset((a, b))] == 1
            if same_row or abs(p[axis]-q[axis]) < MIN_STEP:
                line = row_y[row] if same_row else (p[axis]+q[axis])/2
                limits = [(box.top, box.bottom) if horizontal else (box.left, box.right) for box in (box_a, box_b)]
                if all(lo+13 <= line <= hi-13 for lo, hi in limits):
                    sa, sb = (line-lo for lo, _ in limits)
                    p, q = pin(box_a, start, sa), pin(box_b, end, sb)
            value = "{} · {}".format(number, label) if number and label else str(number) if number else label
            labels.append(value)
            # Cards keep the author's positions, so a label can be wider than the gap between neighbours.
            outer = ((min(box_a.top, box_b.top), max(box_a.bottom, box_b.bottom)) if horizontal
                     else (max(box_a.right, box_b.right), min(box_a.left, box_b.left)))
            space = label_space(t, value, side_gap=VERTICAL_LABEL_GAP, beside=outer) if value else None
            first, last = Port(a, (start,), sa), Port(b, (end,), sb)
            if abs(p[axis]-q[axis]) >= MIN_STEP:
                x, y = box_a.center
                u, v = box_b.center
                first = Port(a, ("right" if u >= x else "left", "bottom" if v >= y else "top"))
                last = Port(b, ("left" if u >= x else "right", "top" if v >= y else "bottom"))
            links.append(Link(edge, first, last, space))
        inset = PANEL_INSET
        options = dict(bounds=Rect(inset, inset, max(inset+1, self.sw-inset), max(inset+1, self.sh-inset)),
                       obstacles=[Rect(*b) for b in occupied], panels=panels, radius=t["wire_radius"],
                       head=t["arrow_length"], port=t["port_radius"], budget=budget,
                       card_clearance=CARD_PARALLEL_GAP, label_clearance=CARD_LABEL_GAP, straight_first=True)
        try:
            routed = route(boxes, links, **options)
        except RouteError:
            flexible = [Link(l.id, Port(l.start.card), Port(l.end.card), l.label) for l in links]
            try:
                routed = route(boxes, flexible, **options)
            except RouteError as exc:
                exc.step = i+1
                raise
        routes, pills = [], []
        for j, ((a, b, kind, _, number), label) in enumerate(zip(moves, labels)):
            wire = routed[ids[j]]
            points = wire.points
            routes.append((a, b, points, kind, label, number))
            if not label:
                continue
            on_line = t["label_on_line"] and any(wire.label.touches(Rect(*span(p, q)))
                                                 for p, q in track_segments(points))
            pills.append((j, wire.label, on_line))
        return routes, pills, occupied

    def frame_geometry(self, i):
        return self.routes[i]

    def offset_rect(self, box):
        x, y, r, b = box
        return Rect(self.offset+x, self.top+y, self.offset+r, self.top+b)


def lint_model(model, out):
    steps, resolved = model.steps, model.states
    boxes = list(model.box.items())
    for i, (_, chip) in enumerate(model.chips):
        if not inside(chip, model.sw, model.sh):
            finding(out, "S17", "metrics[{}]".format(i), "chip leaves the stage; shorten text or enlarge stage", "warn")
    for i, (_, box) in enumerate(boxes):
        if not inside(box, model.sw, model.sh):
            finding(out, "S4", "nodes[{}]".format(i), "box outside stage; increase the stage size", "warn")
        if any(overlap(box, chip, 4) for _, chip in model.chips):
            finding(out, "S4", "nodes[{}]".format(i), "box overlaps a metric chip; increase stage height", "warn")
        for j, (_, other) in enumerate(boxes[i+1:], i+1):
            if overlap(box, other, 4):
                finding(out, "S4", "nodes[{}], nodes[{}]".format(i, j), "boxes overlap; move their coordinates", "warn")
    if not 2 <= len(steps) <= LIMIT["steps"]:
        finding(out, "S11", "steps", "use 2 to 12 steps; split a longer series", "warn")
    if len(resolved[0]["vis"]) > LIMIT["first"]:
        finding(out, "S12", "step 1", "start with at most five boxes", "warn")
    if steps[-1].get("kind") != "recap":
        finding(out, "S12", "last step", "finish with a recap", "warn")
    previous = None
    for i, (st, state) in enumerate(zip(steps, resolved)):
        where = "step {}".format(i+1)
        note, title = st.get("note", ""), model.example_label(st, "title")
        if not note.strip() or len(note) > LIMIT["note"]:
            finding(out, "S7", where, "give a reason of 1 to 220 characters", "warn")
        if not title.strip() or "\n" in title or "\r" in title:
            finding(out, "S9", where, "give a short title without line breaks", "warn")
        if st.get("kind") not in STEP_KINDS:
            finding(out, "S14", where, "unknown step kind", "warn")
        if i and len(state["fresh"]) > LIMIT["new"]:
            finding(out, "S8", where, "introduce at most three new boxes", "warn")
        if len(state["vis"]) > LIMIT["nodes"]:
            finding(out, "S13", where, "show at most twelve boxes", "warn")
        prefixes = {c[0] for c in st.get("changes", [])}
        if i:
            grew = bool(state["added"] or state["new_links"])
            shrank = bool(state["removed"] or state["removed_links"])
            if grew != ("+" in prefixes):
                finding(out, "S10", where, "additions and '+' changes do not agree", "warn")
            if shrank != ("-" in prefixes):
                finding(out, "S10", where, "removals and '-' changes do not agree", "warn")
        sig = (state["vis"], state["links"], state["moves"], state["removed"], state["added"] if i else set(),
               state["metrics"], state["metric_changed"] if i else set(), state["zones"],
               state["accent"], *(set(st.get(k, [])) for k in ("down", "dim", "changed")), st.get("tags", {}))
        if sig == previous:
            finding(out, "S18", where, "same picture as the previous step", "warn")
        previous = sig
    if set(model.nodes)-set().union(*(s["vis"] for s in resolved)):
        finding(out, "S19", "nodes", "some boxes never appear", "warn")


def lint_frame_geometry(model, i, where, out):
    state = model.states[i]
    routes, pills, occupied = model.routes[i]
    drawn = state["vis"] | state["removed"]
    tags = model.tags[i]
    segments = [(a, b, span(p, q)) for a, b, points, _, _, _ in routes for p, q in track_segments(points)]
    zones = []
    for z in state["zones"]:
        zone = model.data["zones"][z]
        box, label = model.zone_box(zone, i), model.zone_label_box(zone, i)
        zones.append((box, label))
        others = drawn-set(zone["nodes"])
        if (not inside(box, model.sw, model.sh) or any(overlap(box, model.box[n]) for n in others) or
                any(overlap(box, tag) for n, tag in tags.items() if n in others)):
            finding(out, "S17", where+".zones[{}]".format(z),
                    "group outline leaves the stage or encloses a nonmember", "warn")
        if not inside(label, model.sw, model.sh) or label[2] > box[2]-4:
            finding(out, "S17", where+".zones[{}]".format(z),
                    "group label does not fit its outline; shorten the label or enlarge the group", "warn")
    for nid, box in tags.items():
        edges = [(x, y, r, y) for (x, y, r, b), _ in zones] + [(x, b, r, b) for (x, y, r, b), _ in zones]
        edges += [(x, y, x, b) for (x, y, r, b), _ in zones] + [(r, y, r, b) for (x, y, r, b), _ in zones]
        if (not inside(box, model.sw, model.sh)
                or any(overlap(box, model.box[n], 2) for n in drawn-{nid})
                or any(overlap(box, tag, 2) for n, tag in tags.items() if n != nid)
                or any(overlap(box, item, 1) for item in edges+[label for _, label in zones])
                or any(overlap(box, seg, 1) for _, _, seg in segments)):
            finding(out, "S17", where+".tags",
                    "tag for nodes[{}] leaves the stage or overlaps another drawing element".format(model.index[nid]), "warn")
    for j, (a, b, seg) in enumerate(segments):
        if any(overlap(seg, model.box[n], 1) for n in drawn-{a, b}):
            finding(out, "S17", where, "line {} crosses another box".format(j+1), "warn")
        if any(overlap(seg, item, 1) for item in occupied):
            finding(out, "S17", where, "connector {} crosses an annotation".format(j+1), "warn")
        if any(tracks_cross(seg, other) for _, _, other in segments[:j]):
            finding(out, "S17", where, "connector {} crosses or overlaps another connector".format(j+1), "warn")
    for j, (wire, label, on_line) in enumerate(pills):
        box = (label.left, label.top, label.right, label.bottom)
        if any(label.expand(2).touches(other) for _, other, _ in pills[:j]):
            finding(out, "S17", where, "flow labels overlap; shorten labels or move boxes", "warn")
        if not inside(box, model.sw, model.sh):
            finding(out, "S17", where, "flow label {} leaves the stage".format(j+1), "warn")
        if any(overlap(box, item, 2) for item in occupied+[model.box[n] for n in drawn]):
            finding(out, "S17", where, "flow label {} does not fit outside boxes or annotations".format(j+1), "warn")
        if any(overlap(box, span(p, q), 1) for k, (_, _, points, _, _, _) in enumerate(routes)
               if not (on_line and k == wire) for p, q in track_segments(points)):
            finding(out, "S17", where, "a line crosses flow label {}".format(j+1), "warn")


def evaluate(data, theme="board"):
    out = []
    structure(data, out)
    references(data, out)
    if failed(out):
        return out, None
    for i, step in enumerate(data["steps"]):
        for change in step.get("changes", []):
            if change[:2] not in ("+ ", "~ ", "- ") or not change[2:].strip():
                finding(out, "S10", "step {}".format(i+1), "change needs '+ ', '~ ' or '- ' and text")
    resolved = states(data, out)
    if failed(out):
        return out, None
    try:
        budget = RouteBudget()
        expansions = (0, 2*CARD_LABEL_GAP) if "stage_width" in data.get("size", {}) else (0,)
        for extra in expansions:
            model = Model(data, resolved, THEMES[theme], stage_extra=extra)
            try:
                model.routes = [model.plan_routes(i, budget) for i in range(len(model.steps))]
            except RouteError:
                if extra == expansions[-1] or budget.spent:
                    raise
            else:
                break
    except RouteError as exc:
        lint_model(model, out)
        step = exc.step-1
        state = model.states[step]
        index = int(exc.link_id)
        moves = state["moves"]
        a, b, _, _, _ = model.moves(step)[index]
        if index < len(moves):
            used_link = moves[index][2]
            field = "steps[{}].flows".format(step)
        else:
            used_link = model.quiet_links(step)[index-len(moves)]
            field = "links[{}].label".format(used_link)
        finding(out, "S17", field,
                'frame {} cannot route link {} ({} → {}). Shorten its label or increase '
                'size.stage_width or size.stage_height'.format(exc.step, model.links[used_link]["id"],
                                                               model.nodes[a]["label"], model.nodes[b]["label"]))
        return out, None
    except LayoutError as exc:
        finding(out, "S17", "layout", str(exc))
        return out, None
    lint_model(model, out)
    if "stage_height" in data.get("size", {}):
        node = max(model.box, key=lambda nid: model.box[nid][3])
        bottom = model.box[node][3]
        if bottom > model.sh:
            finding(out, "S17", "size.stage_height",
                    'increase the stage height to fit nodes[{}] "{}" (its card extends to {} px)'
                    .format(model.index[node], model.nodes[node]["label"], math.ceil(bottom)))
            return out, None
    for i in range(len(model.steps)):
        lint_frame_geometry(model, i, "step {}".format(i+1), out)
    return out, model


def check(data, theme="board"):
    try:
        return evaluate(data, theme)[0]
    except ShapeError as exc:
        return [("S1", "error", str(exc))]


def draw_node(canvas, m, i, nid):
    t, step, state = m.theme, m.steps[i], m.states[i]
    box = m.offset_rect(m.box[nid])
    status = tuple(m.status(i, nid))
    gone = nid in state["removed"]
    quiet = gone or "dim" in status
    key = nid in state["accent"]
    canvas.add("<g" + _attrs(data_node_index=m.index[nid], data_box=" ".join(map(str, m.box[nid])),
                             data_state="removed" if gone else "visible", data_accent="true" if key else None) + ">")
    canvas.card(box, key=key, gap=gone, id=str(m.index[nid]), soft=quiet)
    if quiet and not gone:
        canvas.rect(box, t["inner"], t["inner_border"], radius=t["card_radius"])
    header, muted, layouts, slot, extras, body = m.content[nid]
    header = muted if quiet else header
    content_top = box.top+header.height
    draw_blocks(canvas, Rect(box.left, box.top, box.right, content_top), header)
    left, right = box.left+t["card_padding"], box.right-t["card_padding"]
    layout = layouts[status]
    if layout:
        y = content_top+(slot-layout.height)/2
        draw_blocks(canvas, Rect(left, y, right, y+layout.height), layout)
    if extras.height:
        y = content_top+body-extras.height
        draw_blocks(canvas, Rect(left, y, right, y+extras.height), extras)
    canvas.add("</g>")
    if nid in m.tags[i]:
        tag = m.offset_rect(m.tags[i][nid])
        canvas.pill(*tag.center, step["tags"][nid], "file", anchor="middle", layer="labels")


def legend_sample(canvas, x, y, kind):
    t = canvas.theme
    right = x+t["legend_sample"]
    sample = Rect(x, y-7, right, y+7)
    if kind in KINDS:
        icon, tone = KINDS[kind]
        canvas.badge(icon, x, y-11, tone, size=22, layer="labels")
    elif kind in (*LINES, "inactive", "dashed"):
        return canvas.legend_wire(x, y, kind)
    elif kind in STATUS and STATUS[kind][0]:
        canvas.pill((x+right)/2, y, STATUS[kind][0], STATUS[kind][1],
                    anchor="middle", layer="labels")
    else:
        if kind == "key" and t["key_radius"]:
            canvas.rect(sample.expand(2), t["key_border"], radius=t["pill_radius"], layer="labels")
        canvas.rect(sample, t["inner"] if kind == "dim" else t["card"],
                    t["pill"]["key"][1] if kind == "key" else t["card_border"],
                    radius=4, dash=t["lane_dash"] if kind == "zone" else None, layer="labels")
    return right+t["legend_label_gap"]


def frame(m, i, font="", *, wire_prefix=""):
    t, state = m.theme, m.states[i]
    canvas = Canvas(m.header, t, m.width, m.height, font, wire_prefix=wire_prefix)
    canvas.title = "{} — {} {}: {}".format(m.header["title"], m.words["step"], i+1, m.example_label(m.steps[i], "title"))
    canvas.caption = " ".join(part for part in (m.header["caption"], *m.step_notes(i)) if part)
    canvas.panel(Rect(m.left, m.top, m.left+m.panel_width, m.top+m.sh))
    for z in state["zones"]:
        zone = m.data["zones"][z]
        box = m.offset_rect(m.zone_box(zone, i))
        canvas.rect(box, t["panel"], t["panel_border"], radius=t["panel_radius"], dash=t["lane_dash"],
                    layer="panels", data_zone_index=z)
        title = m.offset_rect(m.zone_label_box(zone, i))
        canvas.text(title.left, title.center[1], zone["label"], size=t["detail_size"], weight=600,
                    fill=t["on_background"], layer="labels")
    for nid in m.nodes:
        if nid in state["vis"] | state["removed"]:
            draw_node(canvas, m, i, nid)

    routes, pills, _ = m.frame_geometry(i)
    if any(math.dist(a, b) < MIN_STEP-.001 for _, _, points, _, _, _ in routes
           for a, b in track_segments(points[1:-1])):
        raise LayoutError("step {} needs more room for a {} px right-angle turn".format(i+1, MIN_STEP))
    for j, (_, _, points, kind, _, number) in sorted(enumerate(routes), key=lambda entry: bool(entry[1][-1])):
        if len(points) > 1:
            canvas.wire(str(j), [(x+m.offset, y+m.top) for x, y in points], kind, arrow=bool(number), start=bool(number))
    for j, rect, on_line in pills:
        _, _, _, kind, label, _ = routes[j]
        box = Rect(rect.left+m.offset, rect.top+m.top, rect.right+m.offset, rect.bottom+m.top)
        canvas.wire_label(str(j), box, label, kind, on_line=on_line)

    for j, (metric, bounds) in enumerate(m.chips):
        box = m.offset_rect(bounds)
        mid = metric["id"]
        hot = i > 0 and mid in state["metric_changed"]
        halo = t["key_radius"] if hot else 0
        if halo:
            canvas.rect(box.expand(halo), t["key_border"], radius=t["card_radius"]+halo)
        border = t["pill"]["key"][1] if hot and not halo else t["card_border"]
        canvas.rect(box, t["card"], border, stroke_width=1.4 if hot and not halo else 1,
                    radius=t["card_radius"], data_metric_index=j)
        label = canvas.text(box.left+12, box.center[1], metric["label"], size=t["detail_size"], weight=500, fill=t["sub"])
        canvas.text(box.right-12, box.center[1], state["metrics"].get(mid, "—"), size=t["name_size"], weight=600,
                    anchor="end", limit=box.right-label.right-28, where="metrics[{}] value".format(j))
    for (label, tone), bounds in m.shared_badges:
        box = m.offset_rect(bounds)
        canvas.pill(box.left, box.center[1], label, tone, weight=600)
    m.columns[i].draw(canvas, m.width-m.left-m.column_width, m.top, m.words["steps"])
    canvas.footer(m.top+m.legend_top, rows=m.legend, sample=legend_sample, legend_id="series")
    return canvas


def sheet(m, picks, cols, font=""):
    return narrative_sheet([frame(m, i, font, wire_prefix="{}-".format(j)) for j, i in enumerate(picks)], cols)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("-o", "--output")
    selection = ap.add_mutually_exclusive_group()
    selection.add_argument("--step", type=int)
    selection.add_argument("--sheet", nargs="?", const="all")
    ap.add_argument("--cols", type=int)
    ap.add_argument("--theme", choices=THEMES, default="board", help="board (default) or stage")
    ap.add_argument("--font", help="embed a local WOFF2 font")
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if (a.check and (a.step is not None or a.sheet is not None or a.cols is not None)
            or a.cols is not None and (a.sheet is None or a.cols < 1)):
        print("S1 error: incompatible output options")
        return 2
    try:
        data = read_json(a.spec)
        font = font_style(a.font) if a.font else ""
        findings, model = evaluate(data, a.theme)
        if a.check and not failed(findings):
            for i in range(len(model.steps)):
                frame(model, i, font).check_layout()
    except LayoutError as exc:
        print("S17 error: {}".format(exc))
        return 1
    except DuplicateFieldError:
        print("S1 error: duplicate JSON field")
        return 2
    except ShapeError as exc:
        print("S1 error: {}".format(exc))
        return 2
    except (OSError, ValueError, RecursionError, TypeError, KeyError, OverflowError):
        # Keep validation diagnostics free of untrusted values.
        print("S1 error: cannot read the JSON spec" if not a.font else
              "S1 error: cannot read the JSON spec or local WOFF2 font")
        return 2
    for code, level, message in findings:
        print("{} {}: {}".format(code, level, message))
    print("{}: {} nodes, {} steps, {} findings".format(a.spec, len(data["nodes"]), len(data["steps"]), len(findings)))
    if failed(findings):
        return 1
    if a.check:
        return 0
    count = len(model.steps)
    if a.step is not None:
        if not 1 <= a.step <= count:
            print("S1 error: step is outside the series")
            return 2
        picks = [a.step-1]
    elif a.sheet is not None:
        try:
            picks = list(range(count)) if a.sheet == "all" else [int(v)-1 for v in a.sheet.split(",")]
        except ValueError:
            print("S1 error: sheet needs comma-separated step numbers or all")
            return 2
        if not picks or any(v < 0 or v >= count for v in picks):
            print("S1 error: sheet step is outside the series")
            return 2
    else:
        picks = list(range(count))
    try:
        if a.sheet is not None:
            outputs = [(a.output, sheet(model, picks, min(a.cols or 1, len(picks)), font))]
        elif a.step is not None:
            outputs = [(a.output, frame(model, picks[0], font).svg())]
        else:
            stem = a.output[:-4] if a.output.lower().endswith(".svg") else a.output
            outputs = [("{}-{}.svg".format(stem, i+1), frame(model, i, font).svg()) for i in picks]
    except LayoutError as exc:
        print("S17 error: {}".format(exc))
        return 1
    written = 0
    try:
        checked_output(a.output)
        for path, _ in outputs:
            checked_output(path)
        for path, svg in outputs:
            write_svg(path, svg)
            written += 1
    except OutputPathError:
        print("S1 error: symbolic link or reparse point in SVG output path; {} of {} outputs written; discard an incomplete series".format(
            written, len(outputs)))
        return 2
    except (OSError, ValueError):
        print("S1 error: cannot write requested SVG; {} of {} outputs written; discard an incomplete series".format(
            written, len(outputs)))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
