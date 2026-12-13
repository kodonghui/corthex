#!/usr/bin/env python3
"""Check and draw fixed-position system diagrams, one SVG per step or a sheet."""
import argparse
from collections import Counter, defaultdict
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import xml.etree.ElementTree as ET

FONT = "'IBM Plex Sans KR', 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans CJK KR', sans-serif"
CJK_RE = re.compile(r"[ᄀ-ᇿ　-鿿가-힯豈-﫿＀-￯]")
WHITE, INK, MUTED, FAINT, BORDER, KEY = "#ffffff", "#212529", "#495057", "#ced4da", "#adb5bd", "#e03131"
KINDS = {
    "term": ("#e7f5ff", "#1c7ed6"), "doc": ("#fff9db", "#e67700"),
    "store": ("#e6fcf5", "#0c8599"), "proc": ("#f8f9fa", "#495057"),
    "decide": ("#f3f0ff", "#7048e8"), "llm": ("#fff0f6", "#c2255c"),
}
LINES = {"pass": (MUTED, 2.2), "write": ("#e8590c", 3), "read": ("#1971c2", 3)}
ROLES = {
    "person": ("Person", "사람", "#2d5bd3", "#ffffff"),
    "ai": ("AI", "AI", "#e8732a", "#212529"),
    "automatic": ("Automatic", "자동", "#5e636b", "#ffffff"),
    "system": ("System", "시스템", "#5e636b", "#ffffff"),
}
QUIET_ROLES = {
    "person": ("#dce7ff", "#233a82"), "ai": ("#fbe7d9", "#774019"),
    "automatic": ("#e6e7e8", "#42464b"), "system": ("#e6e7e8", "#42464b"),
}
STEP_KINDS = ("setup", "problem", "solution", "technique", "tradeoff", "insight", "recap")
MARKS = ("key", "down", "dim", "changed")
VISIBILITY = ("show", "add", "remove")
LIMIT = {"steps": 12, "first": 5, "nodes": 12, "new": 3, "note": 220}
WORDS = {
    "en": dict(zip(STEP_KINDS, ("Setup", "Problem", "Solution", "Technique", "Trade-off", "Insight", "Recap")),
               step="Step", changes="What changed", term="Start or end", doc="Document",
               store="Store", proc="Process", decide="Decision", llm="LLM",
               pass_="Pass", write="Write", read="Read", inactive="Inactive connection",
               dashed="Dashed connection", zone="Group", new="New", gone="Removed",
               changed="Changed", key="Key step", down="Down", dim="Faded"),
    "ko": dict(zip(STEP_KINDS, ("준비", "문제", "해결", "기법", "절충", "핵심", "정리")),
               step="단계", changes="달라진 점", term="시작·끝", doc="문서", store="저장소",
               proc="처리", decide="판단", llm="LLM", pass_="전달", write="쓰기", read="읽기",
               inactive="사용하지 않는 연결", dashed="점선 연결", zone="그룹",
               new="등장", gone="빠짐", changed="변경", key="핵심 단계", down="멈춤", dim="흐리게"),
}
for _words in WORDS.values():
    _words["pass"] = _words.pop("pass_")


class ShapeError(ValueError):
    """A spec is not shaped like the documented JSON model."""


def finding(out, code, where, message, level="error"):
    out.append((code, level, "{}: {}".format(where, message)))


def string(value):
    return isinstance(value, str) and all(
        ch in "\n\r\t" or 32 <= ord(ch) <= 0xD7FF or 0xE000 <= ord(ch) <= 0xFFFD
        or 0x10000 <= ord(ch) <= 0x10FFFF for ch in value)


def name(value):
    return string(value) and bool(value.strip())


def number(value):
    return type(value) in (int, float) and (type(value) is int or math.isfinite(value))


def array(test):
    return lambda value: isinstance(value, list) and all(test(v) for v in value)


def mapping(test):
    return lambda value: isinstance(value, dict) and all(name(k) and test(v) for k, v in value.items())


def obj(value):
    return isinstance(value, dict)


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
            raise ShapeError(where + "." + field + ": missing or malformed field")
    for field, test in optional.items():
        if field in value and not test(value[field]):
            raise ShapeError(where + "." + field + ": malformed field")
    for i, field in enumerate(value):
        if field not in required and field not in optional:
            finding(out, "S1", "{}.field[{}]".format(where, i), "unknown field; ignored", "warn")


def structure(data, out):
    record(data, "spec", out, {"nodes": array(obj), "steps": array(obj)}, {
        "title": string, "caption": string, "lang": lambda v: isinstance(v, str) and v in WORDS,
        "labels": mapping(string), "size": obj, "links": array(obj), "zones": array(obj), "metrics": array(obj),
    })
    if not data["nodes"] or not data["steps"]:
        raise ShapeError("spec: nodes and steps must be nonempty")
    if "size" in data:
        size = lambda v: type(v) is int and 1 <= v <= 10000
        record(data["size"], "size", out, {}, {k: size for k in ("stage_width", "stage_height", "column_width")})
    for i, label in enumerate(data.get("labels", {})):
        if label not in WORDS["en"]:
            finding(out, "S1", "labels.field[{}]".format(i), "unknown label override; ignored", "warn")
    for i, node in enumerate(data["nodes"]):
        where = "nodes[{}]".format(i)
        record(node, where, out, {"id": name, "label": name, "kind": name,
                                 "x": lambda v: True, "y": lambda v: True},
               dict(EXAMPLE_FIELDS, sub=string, actor_role=lambda v: isinstance(v, str) and v in ROLES))
        check_example(node, where, out)
    for i, link in enumerate(data.get("links", [])):
        record(link, "links[{}]".format(i), out, {"id": name, "from": name, "to": name},
               {"label": string, "dash": lambda v: type(v) is bool, "steps": window})
    for i, zone in enumerate(data.get("zones", [])):
        record(zone, "zones[{}]".format(i), out, {"label": name, "nodes": array(name)}, {"steps": window})
    for i, metric in enumerate(data.get("metrics", [])):
        record(metric, "metrics[{}]".format(i), out, {"id": name, "label": name})
    for i, step in enumerate(data["steps"]):
        where = "step {}".format(i+1)
        record(step, where, out, {}, dict(
            dict(EXAMPLE_FIELDS, **{k: array(name) for k in VISIBILITY + MARKS}),
            title=string, kind=string, note=string, flows=array(obj),
            tags=mapping(string), metrics=mapping(lambda v: string(v) or number(v)), changes=array(string)))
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
    for items, loc in ((nodes, "nodes"), (links, "links"), (metrics, "metrics")):
        if duplicates([item["id"] for item in items]):
            finding(out, "S2", loc, "duplicate ids")
    for i, node in enumerate(nodes):
        where = "nodes[{}]".format(i)
        if node["kind"] not in KINDS:
            finding(out, "S2", where, "unknown box kind")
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
            "vis": visible.copy(), "added": visible-before, "removed": before-visible,
            "fresh": visible-shown, "links": active, "new_links": active-previous_links,
            "removed_links": previous_links-active, "moves": moves, "metrics": metrics.copy(),
            "metric_changed": {k for k in metrics if metrics[k] != old_metrics.get(k)},
            "zones": [j for j, z in enumerate(data.get("zones", []))
                      if within(z, i) and (visible | (before-visible)).intersection(z["nodes"])],
        })
        previous_links = active
        shown |= visible
    return result


def text_width(text, size):
    """Same estimate as concept-figure.py: CJK about 1 em, Latin about 0.56 em."""
    width = 0.0
    for ch in text:
        if CJK_RE.match(ch):
            width += size * 1.0
        elif ch == " ":
            width += size * 0.28
        elif ch in "il.,:;'|!()[]":
            width += size * 0.3
        else:
            width += size * 0.56
    return width


def wrap(text, size, width):
    lines, line = [], ""
    for word in text.split():
        trial = word if not line else line+" "+word
        if not line or text_width(trial, size) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def overlap(a, b, pad=0):
    return a[0] < b[2]+pad and b[0] < a[2]+pad and a[1] < b[3]+pad and b[1] < a[3]+pad


def inside(rect, width, height):
    return 0 <= rect[0] <= rect[2] <= width and 0 <= rect[1] <= rect[3] <= height


def crosses(a, b, rect, pad=0):
    """Clip a line segment against a rectangle, including diagonal moves."""
    lo, hi = 0.0, 1.0
    for start, end, low, high in zip(a, b, rect[:2], rect[2:]):
        low, high = low-pad, high+pad
        delta = end-start
        if not delta:
            if not low <= start <= high:
                return False
            continue
        p, q = sorted(((low-start)/delta, (high-start)/delta))
        lo, hi = max(lo, p), min(hi, q)
        if lo > hi:
            return False
    return True


def center(box):
    return ((box[0]+box[2])/2, (box[1]+box[3])/2)


def node_badges(model, i, nid):
    step, state = model.steps[i], model.states[i]
    x, y, r, _ = model.box[nid]
    if nid in state["removed"]:
        return [(r-3, y+3, "−", MUTED)]
    marks = (["+"] if i and nid in state["added"] else [])+(["~"] if nid in step.get("changed", []) else [])
    result = [(r-3-j*21, y+3, glyph, INK) for j, glyph in enumerate(marks)]
    if nid in step.get("down", []):
        result.append((x+3, y+3, "✕", KEY))
    return result


def contains_outline(box, kind, x, y):
    cx, cy = center(box)
    w, h = (box[2]-box[0])/2, (box[3]-box[1])/2
    dx, dy = abs(x-cx), abs(y-cy)
    if kind == "decide":
        return dx/w+dy/h <= 1
    if kind == "term":
        return max(0, dx-(w-h))**2+dy**2 <= h*h
    return dx <= w and dy <= h


def connection_axis(a, b):
    x, y = center(a)
    u, v = center(b)
    xgap = max(b[0]-a[2], a[0]-b[2])
    ygap = max(b[1]-a[3], a[1]-b[3])
    if xgap >= 0 > ygap:
        return 0
    if ygap >= 0 > xgap:
        return 1
    return 0 if abs(u-x) >= abs(v-y) else 1


def connection(a, b, shift=0, a_kind="proc", b_kind="proc", a_port=0, b_port=0, align=False):
    """Fixed horizontal/vertical track between two separate outline ports."""
    ax = connection_axis(a,b)
    k = 1-ax
    direction = 1 if center(b)[ax] >= center(a)[ax] else -1

    def port(box, kind, sign, offset, gap):
        p = list(center(box))
        available = max(0, (box[k+2]-box[k])/2-5)
        p[k] += max(-available, min(available, offset))
        # The diamond and stadium have narrower actual sides at an offset.
        lo, hi = 0., (box[ax+2]-box[ax])/2
        for _ in range(24):
            mid = (lo+hi)/2
            probe = list(p)
            probe[ax] += sign*mid
            if contains_outline(box, kind, *probe):
                lo = mid
            else:
                hi = mid
        p[ax] += sign*((lo+hi)/2+gap)
        return tuple(p)

    p, q = port(a,a_kind,direction,a_port+shift,2), port(b,b_kind,-direction,b_port+shift,4)
    if p[k] == q[k]:
        return [p,q]
    if align and ax == 0 and abs(p[1]-q[1]) <= 10:
        # A shared row removes a small jog without moving either box.
        row = (p[1]+q[1])/2
        margins = [(box[3]-box[1])/3 if kind in ("decide", "term") else 5
                   for box, kind in ((a, a_kind), (b, b_kind))]
        if all(box[1]+margin <= row <= box[3]-margin for box, margin in zip((a, b), margins)):
            start = port(a, a_kind, direction, row-center(a)[1], 2)
            end = port(b, b_kind, -direction, row-center(b)[1], 4)
            if (end[0]-start[0])*direction > 0:
                return [(start[0], row), (end[0], row)]
    # Separate the turns of parallel exchanges; do not share a riser.
    bend = (p[ax]+q[ax])/2-direction*(1 if q[k]>p[k] else -1)*shift
    u,v = list(p),list(q)
    u[ax] = v[ax] = bend
    return [p,tuple(u),tuple(v),q]


def track_segments(points):
    return [(a,b) for a,b in zip(points,points[1:]) if a != b]


def track_crosses(a,b,c,d):
    i,j = (0 if a[1]==b[1] else 1), (0 if c[1]==d[1] else 1)
    lo,hi = sorted((a[i],b[i]))
    low,high = sorted((c[j],d[j]))
    if i == j:
        return a[1-i]==c[1-i] and min(hi,high)>max(lo,low)
    return (lo <= c[i] <= hi and low <= a[j] <= high
            and (lo < c[i] < hi or low < a[j] < high))


def layout_rows(entries, width, start_y, h, pad=14):
    """Fixed rows of widths, reused on each frame."""
    x, y = pad, start_y
    result = []
    for entry, w in entries:
        if x != pad and x+w > width-pad:
            x, y = pad, y+h+8
        result.append((entry, (x, y, x+w, y+h)))
        x += w+8
    return result


class Model:
    def __init__(self, data, resolved):
        self.data, self.states, self.steps = data, resolved, data["steps"]
        self.nodes = {n["id"]: n for n in data["nodes"]}
        self.ko = data.get("lang") == "ko"
        self.index = {n: i for i, n in enumerate(self.nodes)}
        self.links = data.get("links", [])
        self.words = dict(WORDS[data.get("lang", "en")])
        self.words.update({k: v for k, v in data.get("labels", {}).items() if k in self.words})
        size = data.get("size", {})
        self.sw, self.sh, self.cw = (size.get("stage_width", 580), size.get("stage_height", 340),
                                     size.get("column_width", 290))
        entries = []
        for metric in data.get("metrics", []):
            label, mid = metric["label"], metric["id"]
            w = text_width(label, 12)*1.05+max(text_width(s["metrics"].get(mid, "—"), 13) for s in resolved)*1.15+36
            entries.append((metric, w))
        self.chips = layout_rows(entries, self.sw, 14, 26)
        top = max((b[3] for _, b in self.chips), default=0)+36
        sizes = {}
        for nid, node in self.nodes.items():
            w = max(90, text_width(self.example_label(node, "label"), 14)*1.05+28,
                    text_width(node.get("sub", ""), 12)*1.05+24)
            h = 54 if node.get("sub") else 42
            if node["kind"] == "decide":
                w, h = w*1.6, h+30
            elif node["kind"] == "store":
                h += 10
            if node.get("actor_role"):
                badge_w = text_width(ROLES[node["actor_role"]][int(self.ko)],11)+16
                w = max(w, badge_w+20 if node["kind"] != "decide" else badge_w*2)
                h += 22
            sizes[nid] = w, h
        px = max(w for w, _ in sizes.values())/2+24
        py = max(h for _, h in sizes.values())/2
        self.box = {}
        for nid, node in self.nodes.items():
            w, h = sizes[nid]
            cx = min(px, self.sw/2)+node["x"]/100*max(0, self.sw-2*px)
            cy = top+py+node["y"]/100*max(0, self.sh-top-2*py-42)
            self.box[nid] = (cx-w/2, cy-h/2, cx+w/2, cy+h/2)
        # Allocate distinct ports by all declared links, not a frame's
        # visible set, to keep the tracks stable as boxes are added/removed.
        groups = defaultdict(list)
        for i, link in enumerate(self.links):
            a,b = link["from"],link["to"]
            ax = connection_axis(self.box[a],self.box[b])
            for node,other in ((a,b),(b,a)):
                side = 1 if center(self.box[other])[ax] >= center(self.box[node])[ax] else -1
                groups[node,ax,side].append((center(self.box[other])[1-ax],i))
        self.ports = {}
        when = {j: {i for i,state in enumerate(self.states) if j in state["links"]}
                for j in range(len(self.links))}
        for (node,ax,_), group in groups.items():
            slots = []
            for _,link in sorted(group):
                for used,links in slots:
                    if not when[link] & used:
                        used.update(when[link])
                        links.append(link)
                        break
                else:
                    slots.append((set(when[link]),[link]))
            spacing = min(14,(self.box[node][3-ax]-self.box[node][1-ax]-12)/max(1,len(slots)))
            for j,(_,links) in enumerate(slots):
                for link in links:
                    self.ports[node,link] = (j-(len(slots)-1)/2)*spacing
        self.legend = self.legend_layout()
        self.columns = [self.column_layout(i) for i in range(len(self.steps))]
        self.height = math.ceil(max(self.sh+30, max((b[3]+14 for _, b in self.legend), default=0),
                                    max(c[-1] for c in self.columns)))
        self.obstacles = [self.frame_obstacles(i) for i in range(len(self.steps))]
        self.routes = self.plan_routes()

    def example_label(self, item, field):
        label = item.get(field, "").rstrip()
        suffix = " (예시)" if self.ko else " (example)"
        if label and item.get("example") is True and not label.endswith(suffix):
            return label + suffix
        return item.get(field, "")

    def step_notes(self, i):
        step = self.steps[i]
        notes = [step["note"]] if step.get("note") else []
        prefix = "다른 방식" if self.ko else "Alternative"
        if step.get("example") is True and step.get("alternative", "").strip():
            notes.append("{}: {}".format(prefix, step["alternative"].strip()))
        state = self.states[i]
        for nid, node in self.nodes.items():
            if (nid in state["vis"] | state["removed"] and node.get("example") is True
                    and node.get("alternative", "").strip()):
                notes.append("{} ({}): {}".format(node["label"], prefix, node["alternative"].strip()))
        return notes

    def legend_layout(self):
        kinds, lines, marks = set(), set(), set()
        for i, state in enumerate(self.states):
            st = self.steps[i]
            kinds.update(self.nodes[n]["kind"] for n in state["vis"] | state["removed"])
            used = {m[2] for m in state["moves"]}
            lines.update(m[3] for m in state["moves"])
            for link in state["links"]-used:
                lines.add("dashed" if self.links[link].get("dash") else "inactive")
            if state["zones"]:
                marks.add("zone")
            if i and state["added"]:
                marks.add("new")
            if state["removed"]:
                marks.add("gone")
            marks.update(m for m in MARKS if st.get(m))
        labels = [(k, self.words[k]) for k in KINDS if k in kinds]
        labels += [(k, self.words[k]) for k in (*LINES, "inactive", "dashed") if k in lines]
        labels += [(k, self.words[k]) for k in ("new", "gone", "changed", "key", "down", "dim", "zone") if k in marks]
        return layout_rows([(entry, 36+text_width(entry[1], 12)*1.05) for entry in labels], self.sw, self.sh+12, 22)

    def column_layout(self, i):
        step = self.steps[i]
        width = max(1, self.cw-36)
        count = max(1, int(width//24))
        progress_rows = math.ceil(len(self.steps)/count)
        title = wrap(self.example_label(step, "title"), 16, width)
        note = [line for paragraph in self.step_notes(i) for line in wrap(paragraph, 13, width)]
        changes = [(c[0], wrap(c[2:], 13, max(1, width-23))) for c in step.get("changes", [])]
        base = 16+progress_rows*24+38
        height = base+22*max(1, len(title))+12+19*max(1, len(note))+24+sum(19*max(1, len(ls))+4 for _, ls in changes)+40
        return count, progress_rows, base, title, note, changes, height

    def zone_box(self, zone, i):
        drawn = self.states[i]["vis"] | self.states[i]["removed"]
        members = drawn.intersection(zone["nodes"])
        boxes = [self.box[n] for n in members]
        boxes += [box for n, box in self.tag_boxes(i).items() if n in members]
        return (min(b[0] for b in boxes)-12, min(b[1] for b in boxes)-24,
                max(b[2] for b in boxes)+12, max(b[3] for b in boxes)+12)

    def zone_label_box(self, zone, i):
        box = self.zone_box(zone, i)
        return (box[0]+6, box[1]+2,
                box[0]+10+text_width(zone["label"], 12), box[1]+19)

    def tag_boxes(self, i):
        result = {}
        for nid, tag in self.steps[i].get("tags", {}).items():
            box = self.box[nid]
            cx, _ = center(box)
            w = text_width(tag, 12)*1.05+16
            result[nid] = (cx-w/2, box[3]+5, cx+w/2, box[3]+25)
        return result

    def badge_boxes(self, i):
        drawn = self.states[i]["vis"] | self.states[i]["removed"]
        return [(x-10, y-10, x+10, y+10) for nid in drawn
                for x, y, _, _ in node_badges(self, i, nid)]

    def frame_obstacles(self, i):
        state = self.states[i]
        occupied = self.badge_boxes(i)
        occupied += [b for _, b in self.chips]
        for z in state["zones"]:
            zone = self.data["zones"][z]
            occupied.append(self.zone_label_box(zone, i))
        occupied += list(self.tag_boxes(i).values())
        return occupied

    def link_points(self, link, offset=0, align=False):
        source, target = self.links[link]["from"], self.links[link]["to"]
        return connection(self.box[source], self.box[target], offset,
                          self.nodes[source]["kind"], self.nodes[target]["kind"],
                          self.ports[source,link], self.ports[target,link], align=align)

    def frame_routes(self, i):
        state = self.states[i]
        routes = []
        moves = state["moves"]
        counts = Counter(m[2] for m in moves)
        seen = defaultdict(int)

        def add_route(a, b, link, kind, label, number, offset=0):
            # Use the declared orientation to assign ports, even for a
            # reverse move. Keep separate ports for parallel flows.
            points = self.link_points(link, offset)
            if a != self.links[link]["from"]:
                points = points[::-1]
            routes.append((a, b, points, kind, label, number, link))

        for j, (a, b, link, kind, label) in enumerate(moves):
            offset = (seen[link]-(counts[link]-1)/2)*14
            seen[link] += 1
            add_route(a, b, link, kind, label, j+1, offset)
        for j in sorted(state["links"]-set(counts)):
            ln = self.links[j]
            add_route(ln["from"], ln["to"], j, "dashed" if ln.get("dash") else "inactive", ln.get("label",""), 0)
        return routes

    def plan_routes(self):
        frames = [self.frame_routes(i) for i in range(len(self.steps))]
        locations = defaultdict(list)
        for i, routes in enumerate(frames):
            for j, route in enumerate(routes):
                locations[route[-1]].append((i, j))

        for link, uses in locations.items():
            # Leave parallel flows on their allocated tracks. A link that
            # does straighten must use the same row in all of its frames.
            if len({i for i, _ in uses}) != len(uses):
                continue
            straight = self.link_points(link, align=True)
            if len(straight) != 2 or straight == self.link_points(link):
                continue
            p, q = straight
            source, target = self.links[link]["from"], self.links[link]["to"]
            # Reserve room for both arrows' heads when tracks approach.
            corridor = (min(p[0], q[0]), p[1]-5, max(p[0], q[0]), p[1]+5)
            if any(crosses(p, q, box, 5) for i, _ in uses for box in self.obstacles[i]):
                continue
            if any(crosses(p, q, self.box[n], 5) for i, _ in uses
                   for n in (self.states[i]["vis"] | self.states[i]["removed"])-{source, target}):
                continue
            if any(crosses(r, s, corridor, 5) for i, j in uses
                   for k, route in enumerate(frames[i]) if k != j for r, s in track_segments(route[2])):
                continue
            for i, j in uses:
                a, b, _, kind, label, number, _ = frames[i][j]
                points = straight if a == source else straight[::-1]
                frames[i][j] = (a, b, points, kind, label, number, link)
        return [[route[:-1] for route in frame] for frame in frames]

    def frame_geometry(self, i):
        state = self.states[i]
        routes = self.routes[i]
        occupied = [self.box[n] for n in state["vis"] | state["removed"]] + self.obstacles[i]
        segments = [(a,b,p,q) for a,b,pts,_,_,_ in routes for p,q in track_segments(pts)]
        pills = []
        for a,b,points,kind,label,num in routes:
            if not num and not label:
                continue
            w = (max(22, 14+text_width(str(num), 12)) if num else 0)+text_width(label, 12)*1.05+(10 if label else 0)
            h = 22 if num else 20
            options = []
            horizontal = [(p,q) for p,q in track_segments(points) if p[1]==q[1]]
            choices = horizontal or track_segments(points)
            for p,q in sorted(choices,key=lambda s:-math.hypot(s[1][0]-s[0][0],s[1][1]-s[0][1])):
                x,y = (p[0]+q[0])/2,(p[1]+q[1])/2
                if p[1]==q[1]:
                    options.append((x-w/2,y-h-5,x+w/2,y-5))
                else:
                    options += [(x+7,y-h/2,x+7+w,y+h/2),(x-7-w,y-h/2,x-7,y+h/2)]
            if not options:
                x,y = points[0]
                options = [(x-w/2,y-h-5,x+w/2,y-5)]
            rect = next((r for r in options if inside(r, self.sw, self.sh)
                         and not any(overlap(r, box, 3) for box in occupied+[p[0] for p in pills])
                         and not any(crosses(s[2], s[3], r, 2) for s in segments)), options[0])
            pills.append((rect, kind, label, num))
        return routes, pills, occupied


def lint_model(model, out):
    steps, resolved = model.steps, model.states
    boxes = list(model.box.items())
    for i, (_, chip) in enumerate(model.chips):
        if not inside(chip, model.sw, model.sh):
            finding(out, "S17", "metrics[{}]".format(i), "chip leaves the stage; shorten text or enlarge stage", "warn")
    for _, box in model.legend:
        if not inside(box, model.sw, model.height):
            finding(out, "S17", "legend", "legend entry leaves the stage; shorten text or enlarge stage", "warn")
    for i, (nid, box) in enumerate(boxes):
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
        if not title.strip() or "\n" in title or "\r" in title or text_width(title, 16) > model.cw-36:
            finding(out, "S9", where, "give a title that fits one line", "warn")
        if st.get("kind") not in STEP_KINDS:
            finding(out, "S14", where, "unknown step kind", "warn")
        if i and len(state["fresh"]) > LIMIT["new"]:
            finding(out, "S8", where, "introduce at most three new boxes", "warn")
        if len(state["vis"]) > LIMIT["nodes"]:
            finding(out, "S13", where, "show at most twelve boxes", "warn")
        changes = st.get("changes", [])
        prefixes = {c[:1] for c in changes}
        if i:
            grew = bool(state["added"] or state["new_links"])
            shrank = bool(state["removed"] or state["removed_links"])
            if grew != ("+" in prefixes):
                finding(out, "S10", where, "additions and '+' changes do not agree", "warn")
            if shrank != ("-" in prefixes):
                finding(out, "S10", where, "removals and '-' changes do not agree", "warn")
        # Compare visible geometry and annotations, not the teaching text.
        sig = (state["vis"], state["links"], state["moves"], state["removed"], state["added"] if i else set(),
               state["metrics"], state["metric_changed"] if i else set(), state["zones"],
               *(set(st.get(k, [])) for k in MARKS), st.get("tags", {}))
        if sig == previous:
            finding(out, "S18", where, "same picture as the previous step", "warn")
        previous = sig
        routes, pills, occupied = model.frame_geometry(i)
        segments = [(a,b,p,q) for a,b,pts,_,_,_ in routes for p,q in track_segments(pts)]
        drawn = state["vis"] | state["removed"]
        tags = model.tag_boxes(i)
        badges = model.badge_boxes(i)
        zone_rects, zone_labels = [], []
        for z in state["zones"]:
            zone = model.data["zones"][z]
            box = model.zone_box(zone, i)
            label = model.zone_label_box(zone, i)
            zone_rects.append(box)
            zone_labels.append(label)
            nonmembers = drawn-set(zone["nodes"])
            if (not inside(box, model.sw, model.sh)
                    or any(overlap(box, model.box[n]) for n in nonmembers)
                    or any(overlap(box, tag) for n, tag in tags.items() if n in nonmembers)):
                finding(out, "S17", where+".zones[{}]".format(z),
                        "group outline leaves the stage or encloses a nonmember", "warn")
            if (not inside(label, model.sw, model.sh) or label[2] > box[2]-4
                    or any(overlap(label, badge) for badge in badges)):
                finding(out, "S17", where+".zones[{}]".format(z),
                        "group label does not fit its outline; shorten the label or enlarge the group", "warn")
        zone_edges = []
        for x, y, r, b in zone_rects:
            corners = [(x, y), (r, y), (r, b), (x, b), (x, y)]
            zone_edges.extend(zip(corners, corners[1:]))
        for nid, box in tags.items():
            if (not inside(box, model.sw, model.sh)
                    or any(overlap(box, model.box[n], 2) for n in drawn-{nid})
                    or any(overlap(box, tag, 2) for n, tag in tags.items() if n != nid)
                    or any(overlap(box, other, 2) for other in badges+zone_labels)
                    or any(crosses(s[2], s[3], box, 1) for s in segments)
                    or any(crosses(a, b, box, 1) for a, b in zone_edges)):
                finding(out, "S17", where+".tags",
                        "tag for nodes[{}] leaves the stage or overlaps another drawing element".format(model.index[nid]), "warn")
        for j, (a,b,p,q) in enumerate(segments):
            if any(crosses(p, q, model.box[n], 1) for n in drawn-{a, b}):
                finding(out, "S17", where, "line {} crosses another box".format(j+1), "warn")
            if any(track_crosses(p,q,r,s) for _,_,r,s in segments[:j]):
                finding(out, "S17", where, "connector {} crosses or overlaps another connector".format(j+1), "warn")
            if any(crosses(p,q,r,1) for r in badges+zone_labels+[b for _,b in model.chips]):
                finding(out, "S17", where, "connector {} crosses an annotation".format(j+1), "warn")
        for j, (rect, _, _, _) in enumerate(pills):
            if not inside(rect, model.sw, model.sh) or any(overlap(rect, box, 2) for box in occupied):
                finding(out, "S17", where, "flow label {} does not fit outside boxes or annotations".format(j+1), "warn")
            if any(overlap(rect, other[0], 2) for other in pills[:j]):
                finding(out, "S17", where, "flow labels overlap; shorten labels or move boxes", "warn")
            if any(crosses(s[2], s[3], rect, 1) for s in segments):
                finding(out, "S17", where, "a line crosses flow label {}".format(j+1), "warn")
    if set(model.nodes)-set().union(*(s["vis"] for s in resolved)):
        finding(out, "S19", "nodes", "some boxes never appear", "warn")


def evaluate(data):
    out = []
    structure(data, out)
    references(data, out)
    if any(level == "error" for _, level, _ in out):
        return out, None
    for i, step in enumerate(data["steps"]):
        for change in step.get("changes", []):
            if change[:2] not in ("+ ", "~ ", "- ") or not change[2:].strip():
                finding(out, "S10", "step {}".format(i+1), "change needs '+ ', '~ ' or '- ' and text")
    resolved = states(data, out)
    if any(level == "error" for _, level, _ in out):
        return out, None
    model = Model(data, resolved)
    lint_model(model, out)
    return out, model


def check(data):
    try:
        return evaluate(data)[0]
    except ShapeError as exc:
        return [("S1", "error", str(exc))]


# SVG: all user strings are element text, never markup.
def element(parent, tag, **attributes):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attributes.items()})


def text(parent, x, y, value, size=12, weight=400, anchor="start", fill=INK):
    element(parent, "text", x=x, y=y, font_size=size, font_weight=weight,
            text_anchor=anchor, fill=fill).text = value


def rect(parent, box, fill=WHITE, stroke=BORDER, sw=1, rx=0, dash="none"):
    x, y, r, b = box
    return element(parent, "rect", x=x, y=y, width=r-x, height=b-y, fill=fill, stroke=stroke,
                   stroke_width=sw, rx=rx, stroke_dasharray=dash)


def line(parent, a, b, colour, width, dash="none"):
    element(parent, "line", x1=a[0], y1=a[1], x2=b[0], y2=b[1],
            stroke=colour, stroke_width=width, stroke_dasharray=dash)


def shape(parent, kind, box, fill, stroke, sw=1.5, dash="none"):
    x, y, r, b = box
    w, h = r-x, b-y
    style = dict(fill=fill, stroke=stroke, stroke_width=sw, stroke_dasharray=dash)
    if kind == "store":
        arc = min(8, h/4)
        element(parent, "path", d="M {} {} A {} {} 0 0 1 {} {} V {} A {} {} 0 0 1 {} {} Z".format(
            x, y+arc, w/2, arc, r, y+arc, b-arc, w/2, arc, x, b-arc),
                data_diagram_box=" ".join(map(str,box)), **style)
        element(parent, "path", d="M {} {} A {} {} 0 0 0 {} {}".format(x, y+arc, w/2, arc, r, y+arc),
                fill="none", stroke=stroke, stroke_width=sw, data_diagram_decoration="true")
    elif kind == "doc":
        element(parent, "path", d="M {} {} H {} V {} Q {} {} {} {} Z".format(
            x, y, r, b-6, x+w/2, b+6, x, b-6), data_diagram_box=" ".join(map(str,box)), **style)
    elif kind == "decide":
        element(parent, "polygon", points="{},{} {},{} {},{} {},{}".format(
            x+w/2, y, r, y+h/2, x+w/2, b, x, y+h/2), **style)
    else:
        rect(parent, box, fill, stroke, sw, h/2 if kind == "term" else 0, dash)
        if kind == "llm":
            rect(parent, (x+5, y+5, r-5, b-5), "none", stroke, 1.2, dash=dash)


def badge(parent, x, y, glyph, colour=INK):
    element(parent, "circle", cx=x, cy=y, r=9, fill=WHITE, stroke=colour, stroke_width=1.5)
    text(parent, x, y+5, glyph, 14, 700, "middle", colour)


def route_line(parent, points, colour, width, dash="none"):
    points = [points[0]]+[q for _,q in track_segments(points)]
    if len(points) < 2:
        return
    if len(points)==2:
        a,b=points
        element(parent,"line",x1=a[0],y1=a[1],x2=b[0],y2=b[1],stroke=colour,stroke_width=width,
                stroke_dasharray=dash,data_diagram_edge="true")
    else:
        element(parent,"polyline",points=" ".join("{},{}".format(*p) for p in points),
                fill="none",stroke=colour,stroke_width=width,stroke_dasharray=dash,
                stroke_linejoin="miter",data_diagram_edge="true")


def arrow(parent, points, colour, width):
    points = [points[0]]+[q for _,q in track_segments(points)]
    if len(points)<2:
        return
    a,b = points[-2:]
    length = math.hypot(b[0]-a[0], b[1]-a[1])
    if length < 2:
        return
    dx, dy = (b[0]-a[0])/length, (b[1]-a[1])/length
    head = min(10, length/2)
    p = (b[0]-dx*head, b[1]-dy*head)
    route_line(parent,points[:-1]+[p],colour,width)
    element(parent, "polygon", points="{},{} {},{} {},{}".format(
        b[0], b[1], p[0]-dy*head/2, p[1]+dx*head/2, p[0]+dy*head/2, p[1]-dx*head/2),
            fill=colour,data_diagram_decoration="true")


def draw_node(root, m, i, nid):
    step, state = m.steps[i], m.states[i]
    node, box = m.nodes[nid], m.box[nid]
    x, y, r, b = box
    cx, cy = center(box)
    ghost = nid in state["removed"]
    group = element(root, "g", data_node_index=m.index[nid], data_box=" ".join(map(str, box)),
                    data_state="removed" if ghost else "visible")
    kind = node["kind"]
    fill, stroke = KINDS[kind]
    faded = ghost or nid in step.get("dim", [])
    if faded:
        fill, stroke = WHITE, BORDER
    key = nid in step.get("key", []) and not ghost
    shape(group, kind, box, "none" if ghost else fill, KEY if key else stroke,
          4 if key else 1.5, "5 4" if ghost else "none")
    drop = 3 if kind == "store" else 0
    role = node.get("actor_role")
    lift = 11 if role else 0
    text(group, cx, cy+(5 if not node.get("sub") else -3)+drop-lift, m.example_label(node, "label"),
         14, 600, "middle", MUTED if faded else INK)
    if node.get("sub"):
        text(group, cx, cy+16+drop-lift, node["sub"], 12, anchor="middle", fill=MUTED)
    if role:
        word = ROLES[role][int(m.ko)]
        colour, ink = ROLES[role][2:]
        if faded:
            colour, ink = QUIET_ROLES[role]
        w = text_width(word,11)+16
        top = cy+(16 if node.get("sub") else 8)+drop
        rect(group,(cx-w/2,top,cx+w/2,top+17),colour,"none",rx=3)
        text(group,cx,top+12,word,11,700,"middle",ink)
    for bx, by, glyph, colour in node_badges(m, i, nid):
        badge(group, bx, by, glyph, colour)
    if not ghost:
        if nid in step.get("tags", {}):
            tag = step["tags"][nid]
            rect(group, m.tag_boxes(i)[nid], WHITE, MUTED, rx=4)
            text(group, cx, b+19, tag, 12, anchor="middle")


def draw_legend(root, m):
    group = element(root, "g", data_legend="series")
    for (kind, label), box in m.legend:
        x, y, _, b = box
        cy = (y+b)/2
        sample = (x, cy-7, x+22, cy+7)
        if kind in KINDS:
            shape(group, kind, sample, *KINDS[kind])
        elif kind in LINES:
            line(group, (x, cy), (x+22, cy), *LINES[kind])
        elif kind in ("inactive", "dashed"):
            line(group, (x, cy), (x+22, cy), FAINT, 1.5, "5 4" if kind == "dashed" else "none")
        elif kind in ("key", "dim", "zone"):
            rect(group, sample, WHITE, KEY if kind == "key" else BORDER, 3 if kind == "key" else 1.5,
                 dash="5 4" if kind == "zone" else "none")
        else:
            badge(group, x+11, cy, {"new": "+", "gone": "−", "changed": "~", "down": "✕"}[kind],
                  KEY if kind == "down" else INK)
        text(group, x+29, cy+4, label, 12, fill=MUTED)


def draw_column(root, m, i):
    st = m.steps[i]
    columns, rows, y, title, note, changes, _ = m.columns[i]
    x = m.sw+18
    group = element(root, "g", data_step_column="true")
    rect(group, (m.sw, 0, m.sw+m.cw, m.height), WHITE, BORDER)
    for j in range(len(m.steps)):
        cx, cy = x+10+(j%columns)*24, 22+(j//columns)*24
        element(group, "circle", cx=cx, cy=cy, r=10, fill=INK if i == j else WHITE,
                stroke=INK if i == j else BORDER)
        text(group, cx, cy+4, str(j+1), 11, 600, "middle", WHITE if i == j else MUTED)
    kind = m.words[st["kind"]] if st.get("kind") in STEP_KINDS else st.get("kind", "")
    text(group, x, 16+rows*24+16, kind, 12, 700)
    text(group, m.sw+m.cw-18, 16+rows*24+16,
         "{} {} / {}".format(m.words["step"], i+1, len(m.steps)), 12, anchor="end", fill=MUTED)
    for row in title or ["—"]:
        text(group, x, y, row, 16, 700)
        y += 22
    y += 4
    for row in note or ["—"]:
        text(group, x, y, row, 13)
        y += 19
    y += 12
    text(group, x, y, m.words["changes"], 12, 700, fill=MUTED)
    y += 21
    for mark, rows in changes or [("—", [])]:
        text(group, x, y, "−" if mark == "-" else mark, 14, 700)
        for row in rows:
            text(group, x+22, y, row, 13)
            y += 19
        y += 4


def svg_root(width, height, title, caption, **extra):
    root = ET.Element("svg", dict(xmlns="http://www.w3.org/2000/svg", width=str(width), height=str(height),
                                 viewBox="0 0 {} {}".format(width, height), role="img",
                                 **{"font-family": FONT}, **extra))
    element(root, "title").text = title
    element(root, "desc").text = caption
    return root


def frame(m, i, **extra):
    state = m.states[i]
    root = svg_root(m.sw+m.cw, m.height, "{} — {} {}: {}".format(
        m.data.get("title", ""), m.words["step"], i+1, m.example_label(m.steps[i], "title")),
        " ".join([m.data.get("caption", ""), *m.step_notes(i)]), **extra)
    rect(root, (0, 0, m.sw+m.cw, m.height), WHITE, BORDER).set("data-diagram-decoration", "true")
    for z in state["zones"]:
        zone = m.data["zones"][z]
        box = m.zone_box(zone, i)
        rect(root, box, "none", BORDER, 1.5, rx=4, dash="5 4").set("data-zone-index", str(z))
        text(root, box[0]+8, box[1]+15, zone["label"], 12, fill=MUTED)
    routes, pills, _ = m.frame_geometry(i)
    # Inactive links precede arrows; node shapes and labels are painted last.
    for _,_,points,kind,_,num in sorted(routes,key=lambda s: bool(s[-1])):
        if num:
            arrow(root,points,*LINES[kind])
        else:
            route_line(root,points,FAINT,1.5,"5 4" if kind == "dashed" else "none")
    for nid in m.nodes:
        if nid in state["vis"] or nid in state["removed"]:
            draw_node(root, m, i, nid)
    for box, kind, label, num in pills:
        x, y, r, _ = box
        colour = LINES[kind][0] if num else MUTED
        rect(root, box, WHITE, colour if num else "none", 1.2, rx=10 if num else 4)
        num_width = max(22, 14+text_width(str(num), 12)) if num else 0
        if num:
            text(root, x+num_width/2, y+15, str(num), 12, 700, "middle", colour)
        if label:
            text(root, x+num_width if num else (x+r)/2, y+15, label, 12,
                 anchor="start" if num else "middle")
    for index, (metric, box) in enumerate(m.chips):
        x, y, r, _ = box
        mid = metric["id"]
        hot = i > 0 and mid in state["metric_changed"]
        rect(root, box, WHITE, INK if hot else BORDER, 2 if hot else 1, rx=13).set("data-metric-index", str(index))
        text(root, x+12, y+17, metric["label"], 12, fill=MUTED)
        text(root, r-12, y+18, state["metrics"].get(mid, "—"), 13, 700 if hot else 500, "end")
    draw_legend(root, m)
    draw_column(root, m, i)
    return root


def sheet(m, picks, cols):
    w, h = m.sw+m.cw, m.height
    gap = 14
    rows = math.ceil(len(picks)/cols)
    root = svg_root(cols*w+(cols-1)*gap, rows*h+(rows-1)*gap,
                    m.data.get("title", ""), m.data.get("caption", ""))
    rect(root, (0, 0, cols*w+(cols-1)*gap, rows*h+(rows-1)*gap), WHITE, "none")
    for j, i in enumerate(picks):
        root.append(frame(m, i, x=str(j%cols*(w+gap)), y=str(j//cols*(h+gap))))
    return root


def serialize(root):
    return ET.tostring(root, encoding="unicode")+"\n"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ShapeError("duplicate JSON field")
        result[key] = value
    return result


class OutputPathError(OSError):
    """A symbolic link or reparse point is not a writable SVG destination."""


def checked_output(path):
    # Do not resolve links: inspect each existing component, including the leaf.
    target = Path(path).absolute()
    for part in reversed((target, *target.parents)):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if (stat.S_ISLNK(info.st_mode) or
                getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)):
            raise OutputPathError("symbolic link or reparse point in SVG output path")
    return target


def write_svg(path, svg):
    target = checked_output(path)
    # Exclusive temporary sibling; replace the directory entry, never open the
    # existing destination for writing. A late leaf symlink is not followed.
    fd, tmp = tempfile.mkstemp(prefix=".corthex-svg-", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(svg)
        checked_output(target)
        os.replace(tmp, target)
    finally:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass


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
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if (a.check and (a.step is not None or a.sheet is not None or a.cols is not None)
            or a.cols is not None and (a.sheet is None or a.cols < 1)):
        print("S1 error: incompatible output options")
        return 2
    try:
        with open(a.spec, encoding="utf-8-sig") as handle:
            data = json.load(handle, object_pairs_hook=unique_object)
        findings, model = evaluate(data)
    except ShapeError as exc:
        print("S1 error: {}".format(exc))
        return 2
    except (OSError, ValueError, RecursionError, TypeError, KeyError, OverflowError):
        print("S1 error: cannot read the JSON spec")
        return 2
    for code, level, message in findings:
        print("{} {}: {}".format(code, level, message))
    print("{}: {} nodes, {} steps, {} findings".format(a.spec, len(data["nodes"]), len(data["steps"]), len(findings)))
    if any(level == "error" for _, level, _ in findings):
        return 1
    if a.check:
        return 0
    outputs = []
    count = len(model.steps)
    if a.step is not None:
        if not 1 <= a.step <= count:
            print("S1 error: step is outside the series")
            return 2
        outputs.append((a.output, frame(model, a.step-1)))
    elif a.sheet is not None:
        try:
            picks = list(range(count)) if a.sheet == "all" else [int(v)-1 for v in a.sheet.split(",")]
        except ValueError:
            print("S1 error: sheet needs comma-separated step numbers or all")
            return 2
        if not picks or any(v < 0 or v >= count for v in picks):
            print("S1 error: sheet step is outside the series")
            return 2
        outputs.append((a.output, sheet(model, picks, min(a.cols or 1, len(picks)))))
    else:
        stem = a.output[:-4] if a.output.lower().endswith(".svg") else a.output
        outputs = [("{}-{}.svg".format(stem, i+1), frame(model, i)) for i in range(count)]
    written = 0
    try:
        checked_output(a.output)
        for path, _ in outputs:
            checked_output(path)
        for path, svg in [(path, serialize(root)) for path, root in outputs]:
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
