#!/usr/bin/env python3
"""Draw a concept figure: nodes kept in fixed places on stacked layers, walked step by step.

Reads a JSON spec (see ../references/concept.md), checks it, and writes SVG:
one file for the structure, one per frame, or every frame on one sheet.
Standard library only; Python 3.8 or later. It reads the spec and writes only
the output path it is given, or standard output.
"""

import argparse
import math
import re
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from figurekit.draw import (Canvas, StepColumn, _attrs, _fit_width, _n, footer_bottom, narrative_canvas_size,
                            narrative_sheet, wrap_legend)
from figurekit.route import Rect
from figurekit.spec import (LayoutError, OutputPathError, checked_output, example_label, font_style,
                            read_json, write_svg, xml_text)
from figurekit.theme import SMALL_PILL_HEIGHT, SMALL_PILL_SIZE, THEMES
from figurekit.widths import text_width

STATES = ("current", "candidates", "visited", "dropped", "result")
FRAME_KEYS = {"title", "note", "layer", "current", "candidates", "visited", "dropped", "result",
              "path", "descend", "distances", "list", "marks", "greedy", "example", "alternative"}
TOP_KEYS = {"title", "caption", "lang", "view", "layers", "nodes", "links", "relations", "query",
            "frames", "marks", "labels", "size", "source", "summary"}

WORDS = {
    "en": {"query": "Question", "current": "Node being checked", "candidates": "Kept in the list",
           "visited": "Checked", "dropped": "Dropped", "result": "Result", "path": "Move",
           "descend": "Down one layer, same node", "link": "Link for search", "relation": "Relation",
           "copy": "Same node on another layer", "distance": "Distance from the question",
           "list": "List, nearest first", "steps": "Steps", "made_up": "Distances come from the figure's own coordinates."},
    "ko": {"query": "질문", "current": "지금 보는 노드", "candidates": "목록에 남김",
           "visited": "확인함", "dropped": "제외", "result": "결과", "path": "이동",
           "descend": "같은 노드로 한 층 내려감", "link": "탐색용 연결", "relation": "관계",
           "copy": "다른 층의 같은 노드", "distance": "질문까지 거리",
           "list": "후보 목록 (가까운 순)", "steps": "단계", "made_up": "거리는 그림 좌표로 계산한 값입니다."},
}


def one_line(value):
    return xml_text(value) and len(value.strip().splitlines()) == 1


def invalid_text(value, where="spec"):
    if isinstance(value, str):
        return None if xml_text(value) else where
    if isinstance(value, dict):
        for i, (key, child) in enumerate(value.items()):
            if not xml_text(key):
                return "{}.field[{}]".format(where, i)
            location = where+"."+key if key in TOP_KEYS or key in FRAME_KEYS else "{}[{}]".format(where, i)
            invalid = invalid_text(child, location)
            if invalid:
                return invalid
    if isinstance(value, list):
        for i, child in enumerate(value):
            invalid = invalid_text(child, "{}[{}]".format(where, i))
            if invalid:
                return invalid
    return None


# ---------- spec ----------

class Spec:
    def __init__(self, data):
        self.data = data
        self.findings = []
        self.lang = data.get("lang", "en") if data.get("lang") in WORDS else "en"
        self.words = dict(WORDS[self.lang])
        self.words.update(data.get("labels") or {})
        layers = data.get("layers") or [{"id": "L0", "label": ""}]
        self.layers = [layer["id"] for layer in layers]
        self.layer_label = {layer["id"]: layer.get("label", layer["id"]) for layer in layers}
        self.layer_index = {lid: i for i, lid in enumerate(self.layers)}
        self.view = data.get("view") or ("flat" if len(self.layers) == 1 else "stack")
        if self.view not in ("stack", "flat"):
            raise ValueError("view must be stack or flat")
        self.nodes = {}
        for node in data.get("nodes") or []:
            self.nodes[node["id"]] = node
        self.links = data.get("links", {})
        self.relations = data.get("relations", {})
        self.query = data.get("query")
        self.frames = data.get("frames") or []

    def add(self, code, level, message):
        self.findings.append((code, level, message))

    def frame_title(self, frame):
        title = frame.get("title") or ""
        return example_label(title, frame.get("example") is True and bool(title.strip()), self.lang)

    def frame_notes(self, frame):
        notes = [frame["note"]] if frame.get("note") else []
        alternative = frame.get("alternative", "")
        if frame.get("example") is True and one_line(alternative):
            prefix = "다른 방식" if self.lang == "ko" else "Alternative"
            notes.append("{}: {}".format(prefix, alternative))
        return notes

    def top(self, nid):
        """Index of the highest layer a node reaches (0 is the top layer)."""
        node = self.nodes[nid]
        return self.layer_index.get(node.get("layer", self.layers[-1]), len(self.layers) - 1)

    def on_layer(self, nid, lid):
        return nid in self.nodes and self.top(nid) <= self.layer_index[lid]

    def dist(self, nid):
        node, q = self.nodes[nid], self.query
        return math.hypot(node["x"] - q["x"], node["y"] - q["y"]) / 100.0

    def edges(self, lid):
        pairs = [tuple(p) for p in self.links.get(lid, [])]
        pairs += [tuple(r[:2]) for r in self.relations.get(lid, [])]
        return pairs

    def neighbours(self, lid, nid):
        out = set()
        for a, b in self.edges(lid):
            if a == nid:
                out.add(b)
            if b == nid:
                out.add(a)
        return out


def check(spec):
    """Check the spec; return the findings as (code, level, message)."""
    s = spec
    location = invalid_text(s.data)
    if location:
        s.add("F1", "error", location+": remove characters not allowed in XML text")
        return s.findings
    for key in s.data:
        if key not in TOP_KEYS:
            s.add("F1", "warn", "unknown key '{}' is ignored".format(key))
    if not s.nodes:
        s.add("F1", "error", "the spec has no nodes")
        return s.findings
    for nid, node in s.nodes.items():
        for axis in ("x", "y"):
            value = node.get(axis)
            if not isinstance(value, (int, float)) or not 0 <= value <= 100:
                s.add("F3", "error", "node {} needs {} between 0 and 100".format(nid, axis))
        if node.get("layer", s.layers[-1]) not in s.layer_index:
            s.add("F2", "error", "node {} names an unknown layer '{}'".format(nid, node.get("layer")))
    if s.query and not all(isinstance(s.query.get(a), (int, float)) and 0 <= s.query.get(a) <= 100 for a in ("x", "y")):
        s.add("F3", "error", "the question needs x and y between 0 and 100")
    if any(f[1] == "error" for f in s.findings):
        return s.findings
    for kind, table in (("link", s.links), ("relation", s.relations)):
        if not isinstance(table, dict):
            s.add("F1", "error", "{}s: use an object of layer IDs".format(kind))
            continue
        for lid, pairs in table.items():
            if lid not in s.layer_index:
                s.add("F2", "error", "{}s name an unknown layer '{}'".format(kind, lid))
                continue
            location = "{}s.{}".format(kind, lid)
            if not isinstance(pairs, list):
                s.add("F1", "error", location+": use a list of pairs")
                continue
            counts = (2, 3) if kind == "relation" else (2,)
            for i, pair in enumerate(pairs):
                if (not isinstance(pair, list) or len(pair) not in counts
                        or not all(isinstance(value, str) for value in pair)):
                    s.add("F1", "error", "{}[{}]: use two node IDs{}".format(
                        location, i, " and an optional label" if kind == "relation" else ""))
                    continue
                for nid in pair[:2]:
                    if nid not in s.nodes:
                        s.add("F2", "error", "{} {}-{} on {} names an unknown node {}".format(kind, pair[0], pair[1], lid, nid))
                    elif not s.on_layer(nid, lid):
                        s.add("F4", "error", "{} {}-{} is on {}, but {} does not reach that layer".format(kind, pair[0], pair[1], lid, nid))
    if any(level == "error" for _, level, _ in s.findings):
        return s.findings
    # Nodes too close to read on one layer.
    for lid in s.layers:
        here = [n for n in s.nodes if s.on_layer(n, lid)]
        for i, a in enumerate(here):
            for b in here[i + 1:]:
                pa, pb = s.nodes[a], s.nodes[b]
                if abs(pa["x"] - pb["x"]) < 6 and abs(pa["y"] - pb["y"]) < 12:
                    s.add("F8", "warn", "nodes {} and {} overlap on {}; move one".format(a, b, lid))
        if len(here) > 20:
            s.add("F10", "warn", "{} nodes on {}; above about 20 a reader cannot follow a walk".format(len(here), lid))
    if len(s.frames) > 8:
        s.add("F10", "warn", "{} frames; split a series longer than about 8".format(len(s.frames)))
    for no, frame in enumerate(s.frames, 1):
        check_frame(s, no, frame)
    return s.findings


def check_frame(s, no, frame):
    where = "frame {}".format(no)
    for key in frame:
        if key not in FRAME_KEYS:
            s.add("F1", "warn", "{}: unknown key '{}' is ignored".format(where, key))
    if "example" in frame and type(frame["example"]) is not bool:
        s.add("F13", "warn", "{}: use a boolean example flag".format(where))
    elif frame.get("example") is True:
        alternative = frame.get("alternative", "")
        if not one_line(alternative):
            s.add("F13", "warn", "{}: give the example a one-line alternative".format(where))
    elif "alternative" in frame:
        s.add("F13", "warn", "{}: set example to true to show the alternative".format(where))
    if not frame.get("title"):
        s.add("F9", "warn", "{} needs a short title".format(where))
    lid = frame.get("layer")
    if lid is not None and lid not in s.layer_index:
        s.add("F2", "error", "{} names an unknown layer '{}'".format(where, lid))
        return
    named = []
    for state in STATES:
        value = frame.get(state)
        named += [value] if isinstance(value, str) else list(value or [])
    named += list(frame.get("distances") or []) + list(frame.get("list") or []) + list((frame.get("marks") or {}).keys())
    for pair in frame.get("path") or []:
        named += list(pair)
    if frame.get("descend"):
        named.append(frame["descend"])
    for nid in named:
        if nid not in s.nodes:
            s.add("F2", "error", "{} names an unknown node {}".format(where, nid))
        elif lid is not None and not s.on_layer(nid, lid):
            s.add("F6", "error", "{} shows {} on {}, but {} does not reach that layer".format(where, nid, lid, nid))
    if any(f[1] == "error" and f[2].startswith((where + " ", where + ":")) for f in s.findings):
        return
    if (frame.get("path") or frame.get("descend") or any(frame.get(k) for k in STATES)) and lid is None:
        s.add("F6", "error", "{} marks nodes but names no layer".format(where))
        return
    for a, b in frame.get("path") or []:
        if b not in s.neighbours(lid, a):
            s.add("F5", "error", "{}: the move {}->{} follows no link on {}".format(where, a, b, lid))
        elif frame.get("greedy") and s.query and s.dist(b) >= s.dist(a):
            s.add("F7", "error", "{}: a greedy move must get closer to the question, but {} ({:.2f}) is not closer than {} ({:.2f})".format(
                where, b, s.dist(b), a, s.dist(a)))
    down = frame.get("descend")
    if down:
        below = s.layer_index[lid] + 1
        if below >= len(s.layers):
            s.add("F11", "error", "{}: cannot go down from the lowest layer".format(where))
        elif not s.on_layer(down, s.layers[below]):
            s.add("F11", "error", "{}: {} is not on the layer below".format(where, down))
    if frame.get("list") and s.query:
        dists = [s.dist(n) for n in frame["list"]]
        if dists != sorted(dists):
            s.add("F12", "warn", "{}: keep the list nearest first: {}".format(where, ", ".join(frame["list"])))
    if (frame.get("distances") or frame.get("list") or frame.get("greedy")) and not s.query:
        s.add("F2", "error", "{} measures distances, but the spec has no question".format(where))


# ---------- layout ----------

class Layout:
    LABEL_W = 96
    MARGIN = 28
    R = 13

    def __init__(self, spec, active=None, *, left=0, top=0):
        s = spec
        size = s.data.get("size") or {}
        self.stack = s.view == "stack"
        if self.stack:
            self.pw = size.get("width", 540)
            self.skew = size.get("skew", 90)
            self.gap = size.get("gap", 40)
            plain = size.get("depth", 180)
            focus = size.get("focus_depth", 250)
            context = size.get("context_depth", 96)
            self.depths = [plain if active is None else (focus if lid == active else context) for lid in s.layers]
        else:
            self.pw = size.get("width", 440)
            self.skew = 0
            self.gap = size.get("gap", 40) if len(s.layers) > 1 else 0
            self.depths = [size.get("depth", 400)] * len(s.layers)
        self.x0 = left + self.MARGIN + self.LABEL_W
        self.y0 = top + self.MARGIN + 8
        self.tops = []
        y = self.y0
        for depth in self.depths:
            self.tops.append(y)
            y += depth + self.gap
        self.planes_bottom = y - self.gap
        self.plane_right = self.x0 + self.pw + self.skew
        self.width = self.plane_right - left + self.MARGIN

    def point(self, li, x, y):
        depth = self.depths[li]
        pad = min(14, depth * 0.12)
        px = self.x0 + x / 100.0 * self.pw + (1 - y / 100.0) * self.skew
        py = self.tops[li] + pad + y / 100.0 * (depth - 2 * pad)
        return px, py

    def corners(self, li):
        top, depth = self.tops[li], self.depths[li]
        return [(self.x0 + self.skew, top), (self.x0 + self.pw + self.skew, top),
                (self.x0 + self.pw, top + depth), (self.x0, top + depth)]

    def inset_label(self, li, box):
        """Fit the whole label between the plane's sloping boundaries."""
        inset = 4
        top, depth = self.tops[li], self.depths[li]
        if box.height+2*inset > depth:
            return None
        y = min(max(box.top, top+inset), top+depth-inset-box.height)
        left = self.x0+self.skew*(1-(y-top)/depth)+inset
        right = self.x0+self.pw+self.skew*(1-(y+box.height-top)/depth)-inset
        if box.width > right-left:
            return None
        x = min(max(box.left, left), right-box.width)
        return box if (x, y) == (box.left, box.top) else Rect(x, y, x+box.width, y+box.height)


# ---------- drawing ----------

STATE_TONE = {None: "file", "current": "key", "candidates": "info",
              "visited": "off", "dropped": "bad", "result": "ok", "query": "bad"}
LEGEND = ("query", *STATES, "path", "descend", "link", "relation", "copy", "distance")


def frame_states(frame):
    state = {}
    for key in ("visited", "dropped", "candidates", "current", "result"):
        value = frame.get(key)
        for nid in ([value] if isinstance(value, str) else (value or [])):
            state[nid] = key
    return state


def coords(points):
    return " ".join("{},{}".format(_n(x), _n(y)) for x, y in points)


def marker(canvas, x, y, r, state, *, quiet=False, layer="cards"):
    t = canvas.theme
    fill, ink, _ = t["pill"][STATE_TONE[state]]
    stroke = t["card_border"] if quiet and t["name"] == "board" else t["sub"] if quiet or state is None else ink
    sw = 1 if quiet else 1.5
    attrs = dict(fill=fill, stroke=stroke, stroke_width=sw, data_diagram_decoration="true",
                 data_point_state=state or "plain")
    if state in ("result", "query", "candidates"):
        sides = {"result": 4, "query": 10, "candidates": 6}[state]
        vertices = []
        for j in range(sides):
            angle = -math.pi/2 + j*math.tau/sides
            scale = .45 if state == "query" and j % 2 else 1
            vertices.append((x+r*math.cos(angle)*scale, y+r*math.sin(angle)*scale))
        svg = "<polygon" + _attrs(points=coords(vertices), **attrs) + "/>"
    elif state == "current":
        svg = "<rect" + _attrs(x=_n(x-r), y=_n(y-r), width=2*r, height=2*r, rx=5, **attrs) + "/>"
    else:
        svg = "<circle" + _attrs(cx=_n(x), cy=_n(y), r=r, **attrs,
                                 stroke_dasharray="3 2" if state == "dropped" else None) + "/>"
    canvas.add(svg, layer)
    if state == "dropped":
        canvas.icon("x", x+r*.48, y-r, 11, stroke=ink, layer=layer)
    elif state == "visited":
        canvas.add("<circle" + _attrs(cx=_n(x), cy=_n(y), r=r-3, fill="none", stroke=ink, opacity=.28,
                                      data_diagram_decoration="true") + "/>", layer)
    return ink


def trim(a, b, start, end):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx, dy)
    if not length:
        return a, b
    # Leave a direction even for a span shorter than both marker margins.
    scale = min(1, length*.85/(start+end))
    return ((a[0]+dx*start*scale/length, a[1]+dy*start*scale/length),
            (b[0]-dx*end*scale/length, b[1]-dy*end*scale/length))


def plot_line(canvas, a, b, kind, *, quiet=False, sample=False):
    t = canvas.theme
    pass_ = t["wire"]["pass"][0] if sample else THEMES["board"]["wire"]["pass"][0]
    hot = t["wire"]["key"][0] if sample else t["pill"]["key"][1]
    stage = t["name"] == "stage"
    color, sw, dash = {
        "link": (pass_, 1.45, None), "copy": (pass_, 1.1, "2 4"),
        "relation": (t["tone"]["violet"][1], 2.1, None),
        "distance": (t["wire"]["block"][0] if sample and stage else t["pill"]["bad"][1], 1.25, "4 3"),
        "query-copy": (t["pill"]["bad"][1], 1.1, "2 4"),
        "path": (hot, 3, None), "descend": (hot, 2.5, "6 4"),
    }[kind]
    layer = "labels" if sample else "under"
    opacity = (.27 if kind in ("copy", "query-copy") else .38) if quiet else 1
    end = b
    length = math.hypot(b[0]-a[0], b[1]-a[1])
    if length and not sample:
        canvas.has_connectors = True
    arrow = kind in ("path", "descend") and length > 0
    if arrow:
        head = min(t["arrow_length"], length*.8)
        dx, dy = (b[0]-a[0])/length, (b[1]-a[1])/length
        end = (b[0]-dx*head, b[1]-dy*head)
    stop = end if t["arrow_filled"] else b
    line_attrs = dict(x1=_n(a[0]), y1=_n(a[1]), x2=_n(stop[0]), y2=_n(stop[1]),
                      stroke_dasharray=dash, opacity=opacity)
    if stage and arrow and not sample:
        # A dark outline keeps the path legible on both the plane and the navy gap.
        canvas.add("<line" + _attrs(**line_attrs, stroke=color, stroke_width=sw+2,
                                    data_diagram_decoration="true") + "/>", layer)
        color, head_stroke = t["wire"]["key"][0], color
    else:
        head_stroke = color
    canvas.add("<line" + _attrs(**line_attrs, stroke=color, stroke_width=sw,
                                data_diagram_geometry=None if sample else "true",
                                data_diagram_decoration="true" if sample else None) + "/>", layer)
    if arrow:
        side = head*.55
        points = [(end[0]-dy*side, end[1]+dx*side), b, (end[0]+dy*side, end[1]-dx*side)]
        filled = t["arrow_filled"]
        tag = "polygon" if filled else "polyline"
        canvas.add("<" + tag + _attrs(points=coords(points), fill=color if filled else "none", stroke=head_stroke,
                                      stroke_width=1.8, stroke_linejoin="round",
                                      data_diagram_decoration="true") + "/>", layer)


def line_hits(a, b, box):
    lo, hi = 0, 1
    for start, end, low, high in zip(a, b, (box.left, box.top), (box.right, box.bottom)):
        delta = end-start
        if not delta:
            if not low <= start <= high:
                return False
        else:
            u, v = sorted(((low-start)/delta, (high-start)/delta))
            lo, hi = max(lo, u), min(hi, v)
    return lo <= hi


class Placer:
    """Place annotation labels clear of points, other text and plotted segments."""

    def __init__(self, canvas, bounds):
        self.canvas, self.bounds = canvas, bounds
        self.boxes, self.lines = [], []

    def label(self, value, candidates, tone="file", *, fit=None, kind=None):
        if not value:
            return
        height = SMALL_PILL_HEIGHT
        width = self.canvas.pill_width(value, size=SMALL_PILL_SIZE)
        _fit_width(width, self.bounds.width, "plot label")
        boxes, adjusted = [], []
        for x, y, anchor in candidates:
            left = x-width*{"start": 0, "middle": .5, "end": 1}[anchor]
            box = Rect(left, y-height/2, left+width, y+height/2)
            chosen = fit(box) if fit else box
            if chosen is not None and self.bounds.contains(chosen):
                (boxes if chosen == box else adjusted).append(chosen)
        boxes.extend(adjusted)
        if not boxes:
            if fit:
                raise LayoutError("plot label needs more room inside the plane")
            x, y, _ = candidates[0]
            left = max(self.bounds.left, min(x-width/2, self.bounds.right-width))
            top = max(self.bounds.top, min(y-height/2, self.bounds.bottom-height))
            boxes.append(Rect(left, top, left+width, top+height))

        def cost(box):
            return (sum(box.touches(other) for other in self.boxes),
                    sum(line_hits(a, b, box.expand(1)) for a, b in self.lines))

        box = min(boxes, key=cost)
        self.boxes.append(box.expand(2))
        if kind:
            self.canvas.add("<g"+_attrs(data_plot_label=kind)+">", "labels")
        self.canvas.pill(box.left, box.center[1], value, tone, size=SMALL_PILL_SIZE, height=height, layer="labels")
        if kind:
            self.canvas.add("</g>", "labels")


def around(point, gap):
    x, y = point
    return [(x, y-gap-11, "middle"), (x+gap+4, y, "start"), (x-gap-4, y, "end"),
            (x, y+gap+11, "middle"), (x+gap, y-gap, "start"), (x-gap, y-gap, "end"),
            (x+gap, y+gap, "start"), (x-gap, y+gap, "end")]


def distance_locations(a, b, width, height):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx, dy)
    nx, ny = (-dy/length, dx/length) if length else (0, 1)
    clearance = (abs(nx)*width+abs(ny)*height)/2+4
    # Try both sides of the midpoint before shifting the label along the line.
    return [(a[0]+dx*f+nx*offset, a[1]+dy*f+ny*offset, "middle")
            for f in (.5, .4, .6, .3, .7, .2, .8, .1, .9) for extra in (0, 4, 8, 13, 20, 30, 42)
            for offset in (clearance+extra, -clearance-extra)]


def plot(canvas, spec, lay, active, frame, bounds):
    s, t = spec, canvas.theme
    on = [active is None or lid == active for lid in s.layers]
    radii = [lay.R if focused else 9.5 for focused in on]
    points = [{nid: lay.point(i, n["x"], n["y"]) for nid, n in s.nodes.items() if s.on_layer(nid, lid)}
              for i, lid in enumerate(s.layers)]
    questions = [lay.point(i, s.query["x"], s.query["y"]) for i in range(len(on))] if s.query else []
    annotations, distances = [], []
    placer = Placer(canvas, bounds)
    canvas.panel(bounds)

    def connect(a, b, kind, quiet=False):
        plot_line(canvas, a, b, kind, quiet=quiet)
        placer.lines.append((a, b))

    for i, lid in enumerate(s.layers):
        focus = lid == active
        canvas.add("<polygon" + _attrs(points=coords(lay.corners(i)), fill=t["card"] if on[i] else t["inner"],
                                      opacity=1 if on[i] else .62, data_layer=i, data_diagram_decoration="true",
                                      stroke=(t["wire"]["key"][0] if t["name"] == "stage" else t["key_border"])
                                      if focus else t["panel_border"], stroke_width=1.7 if focus else 1) + "/>", "panels")
        y = lay.tops[i]+lay.depths[i]/2
        x = lay.x0-14
        name = s.layer_label[lid]
        if name:
            canvas.text(x, y-8 if lay.stack else y, name, size=t["name_size"] if on[i] else t["body_size"],
                        weight=600, fill=t["on_background"], anchor="end", limit=x-bounds.left-8,
                        where="layer label", layer="labels")
        if lay.stack:
            count = len(points[i])
            noun = "개" if s.lang == "ko" else " node" if count == 1 else " nodes"
            canvas.text(x, y+12 if name else y, str(count)+noun, size=t["detail_size"],
                        fill=t["on_background"], anchor="end", layer="labels")
        placer.boxes.append(Rect(bounds.left, y-22, x+6, y+24))
        for px, py in points[i].values():
            r = radii[i]+2
            placer.boxes.append(Rect(px-r, py-r, px+r, py+r))
        if questions:
            px, py = questions[i]
            placer.boxes.append(Rect(px-13, py-13, px+13, py+13))

    if lay.stack:
        for nid in s.nodes:
            first = s.top(nid)
            if first < len(on)-1:
                a, b = points[first][nid], points[-1][nid]
                connect((a[0], a[1]+lay.R), (b[0], b[1]-lay.R), "copy", True)
        if questions and len(questions) > 1:
            connect(questions[0], questions[-1], "query-copy", True)

    for i, lid in enumerate(s.layers):
        for a, b in s.links.get(lid, []):
            connect(points[i][a], points[i][b], "link", not on[i])
        for a, b, *label in s.relations.get(lid, []):
            pa, pb = points[i][a], points[i][b]
            connect(pa, pb, "relation", not on[i])
            if label and on[i]:
                midpoint = ((pa[0]+pb[0])/2, (pa[1]+pb[1])/2)
                annotations.append((label[0], around(midpoint, 5), "file"))

    if active is not None:
        i = s.layer_index[active]
        for nid in frame.get("distances") or []:
            a, b = trim(questions[i], points[i][nid], 10, lay.R+2)
            connect(a, b, "distance")
            distances.append((a, b, nid))
        for a, b in frame.get("path") or []:
            connect(*trim(points[i][a], points[i][b], lay.R+2, lay.R+3), "path")
        down = frame.get("descend")
        if down:
            a, b = points[i][down], points[i+1][down]
            connect((a[0], a[1]+lay.R+2), (b[0], b[1]-lay.R-3), "descend")

    if distances:
        level = s.layer_index[active]
        # A short segment has fewer free positions. Reserve its label first.
        for a, b, nid in sorted(distances, key=lambda item: math.dist(*item[:2])):
            value = "{:.2f}".format(s.dist(nid))
            width = canvas.pill_width(value, size=SMALL_PILL_SIZE)
            placer.label(value, distance_locations(a, b, width, SMALL_PILL_HEIGHT), "bad",
                         fit=lambda box: lay.inset_label(level, box), kind="distance")

    for i, (x, y) in enumerate(questions):
        if (active is None and i == 0) or (active is not None and on[i]):
            spots = [(x-gap, y+dy, "end") for dy in (0, -12, 12, -24, 24, -36, 36, -48, 48)
                     for gap in (17, 25, 35)]
            spots += [(x+dx, y-rise, "middle") for rise in (24, 33, 45, 57, 70)
                      for dx in (0, -14, 14, -28, 28, -42, 42, -56, 56)]
            placer.label(s.query.get("label", s.words["query"]), spots, "bad",
                         fit=lambda box: lay.inset_label(i, box), kind="query")

    states = frame_states(frame)
    for i, lid in enumerate(s.layers):
        for nid, (px, py) in points[i].items():
            state = states.get(nid) if lid == active else None
            r = radii[i]
            ink = marker(canvas, px, py, r, state, quiet=not on[i])
            label = s.nodes[nid].get("label", nid)
            size = t["body_size"] if on[i] else 11
            if text_width(label, size, 600) <= 2*r-6:
                canvas.text(px, py, label, size=size, weight=600, fill=ink, anchor="middle")
            else:
                placer.label(label, around((px, py), r), STATE_TONE[state])
        if questions:
            marker(canvas, *questions[i], 12 if on[i] else 7, "query", quiet=not on[i])

    for value, spots, tone in annotations:
        placer.label(value, spots, tone)
    marks = [(nid, word, s.top(nid)) for nid, word in (s.data.get("marks") or {}).items() if nid in s.nodes]
    if active is not None:
        marks += [(nid, word, s.layer_index[active]) for nid, word in (frame.get("marks") or {}).items() if nid in s.nodes]
    for nid, word, i in marks:
        placer.label(word, around(points[i][nid], radii[i]), "file" if on[i] else "off")


def legend_items(s, frame, lay):
    used = set(frame_states(frame).values())
    used.update(kind for key, kind in (("path", "path"), ("descend", "descend"), ("distances", "distance"))
                if frame.get(key))
    used.update(kind for table, kind in ((s.links, "link"), (s.relations, "relation")) if any(table.values()))
    if s.query:
        used.add("query")
    if lay.stack and any(s.top(n) < len(s.layers)-1 for n in s.nodes):
        used.add("copy")
    return [(kind, s.words[kind]) for kind in LEGEND if kind in used]


def legend_sample(canvas, x, y, kind):
    t = canvas.theme
    right = x+t["legend_sample"]
    if kind in STATE_TONE:
        marker(canvas, (x+right)/2, y, 8, kind, layer="labels")
    else:
        plot_line(canvas, (x, y), (right, y), kind, sample=True)
    return right+t["legend_label_gap"]


def render(s, frame_no=None, theme="board", font=""):
    frame = s.frames[frame_no-1] if frame_no else {}
    active = frame.get("layer")
    data = {key: s.data.get(key) or "" for key in ("title", "caption", "summary", "source")}
    data["lang"] = s.lang
    if data["title"] and theme == "board":
        data["icon"] = "layers" if s.view == "stack" else "search"
    titles = [s.frame_title(item) for item in s.frames] if frame_no else []
    t, lay = THEMES[theme], Layout(s, active)
    column = max(300, StepColumn.min_width(t, titles)) if titles else 0
    gap, margin = 20 if column else 0, t["margin"]
    legacy_width = lay.width+gap+2*margin+(300 if column else 0)
    width, t = narrative_canvas_size(data, t, lay.width+column+gap+2*margin, custom_width=legacy_width)
    # Move the entire plot into its panel. The projection and distances stay in plot coordinates.
    plot_width = width-2*margin-column-gap
    top = t["content_top"]
    lay = Layout(s, active, left=margin+(plot_width-lay.width)/2, top=top-14)
    column_data = None
    if column:
        listed = [(s.nodes[nid].get("label", nid), "{:.2f}".format(s.dist(nid)), "info")
                  for nid in frame.get("list") or []]
        column_data = StepColumn(t, column, titles, frame_no-1, notes=s.frame_notes(frame),
                                 heading=s.words["list"] if listed else "", rows=listed)
    bottom = max(lay.planes_bottom+25, top+(column_data.height if column_data else 0))
    rows = wrap_legend(data, t, width, legend_items(s, frame, lay))
    note = bool(frame.get("list") or frame.get("distances"))
    legend_y = bottom+26+22*note
    height = legend_y+t["legend_row_gap"]*(len(rows)-1)+footer_bottom(t)
    canvas = Canvas(data, t, width, height, font)
    if frame_no:
        canvas.title = " · ".join(part for part in (data["title"], titles[frame_no-1]) if part)
        canvas.caption = " ".join(part for part in (data["caption"], *s.frame_notes(frame)) if part)
    plot(canvas, s, lay, active, frame, Rect(margin, top, margin+plot_width, bottom))
    if column_data:
        column_data.draw(canvas, width-margin-column, top, s.words["steps"])
    if note:
        canvas.text(t["margin"], legend_y-22, s.words["made_up"], size=t["source_size"],
                    fill=t["on_background"], limit=width-2*t["margin"], where="distance note", layer="labels")
    canvas.footer(legend_y, rows=rows, sample=legend_sample)
    return canvas


def draw(spec, frame_no=None, theme="board", font=""):
    return render(spec, frame_no, theme, font).svg()


def sheet(spec, numbers, theme="board", font=""):
    return narrative_sheet([render(spec, n, theme, font) for n in numbers], min(2, len(numbers)))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Draw and check a concept figure from a JSON spec.")
    parser.add_argument("spec", help="the JSON spec, or - for standard input")
    parser.add_argument("-o", "--out", help="output SVG path; with frames, -1, -2 ... are added before .svg")
    parser.add_argument("--frame", type=int, help="draw only this frame (1 is the first)")
    parser.add_argument("--structure", action="store_true", help="draw only the structure, with no frame")
    parser.add_argument("--sheet", nargs="?", const="all",
                        help="draw all frames or a comma-separated selection on one sheet")
    parser.add_argument("--check", action="store_true", help="measure the structure and all frames without writing")
    parser.add_argument("--theme", choices=THEMES, default="board", help="board (default) or stage")
    parser.add_argument("--font", help="embed a local WOFF2 font")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        data = read_json(args.spec, stdin=True, reject_duplicates=False)
        if not isinstance(data, dict):
            raise ValueError("the spec is not a JSON object")
        font = font_style(args.font) if args.font else ""
    except (OSError, ValueError) as exc:
        print("{}: cannot read: {}".format(args.spec, exc), file=sys.stderr)
        return 2
    try:
        spec = Spec(data)
        findings = check(spec)
        if args.frame is not None and not 1 <= args.frame <= len(spec.frames):
            print("F1 error: select existing frame numbers, starting at 1")
            return 1
        if args.check and not any(level == "error" for _, level, _ in findings):
            for no in (None, *range(1, len(spec.frames)+1)):
                render(spec, no, args.theme).check_layout()
    except LayoutError as exc:
        print("F1 error: {}".format(exc))
        return 1
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        print("F1 error: the spec does not have the expected shape ({}: {}); see references/concept.md".format(type(exc).__name__, exc))
        return 1
    for code, level, message in findings:
        print("{} {}: {}".format(code, level, message))
    errors = sum(1 for f in findings if f[1] == "error")
    print("{}: {} nodes, {} layers, {} frames, {} findings".format(
        args.spec, len(spec.nodes), len(spec.layers), len(spec.frames), len(findings)))
    if errors or args.check:
        return 1 if errors else 0
    options = args.theme, font
    try:
        if args.sheet is not None:
            numbers = list(range(1, len(spec.frames)+1)) if args.sheet == "all" else [
                int(n) for n in args.sheet.split(",")]
            if not numbers or any(not 1 <= n <= len(spec.frames) for n in numbers):
                raise ValueError
    except ValueError:
        print("F1 error: select existing frame numbers, starting at 1")
        return 1
    try:
        if args.sheet is not None:
            outputs = [(args.out, sheet(spec, numbers, *options))]
        elif args.frame or args.structure or not spec.frames:
            outputs = [(args.out, draw(spec, args.frame, *options))]
        else:
            outputs = [(re.sub(r"(\.svg)?$", "-{}.svg".format(no), args.out, count=1) if args.out else None,
                        draw(spec, no, *options)) for no in range(1, len(spec.frames)+1)]
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        print("F1 error: {}".format(exc))
        return 1
    written = 0
    try:
        if args.out:
            checked_output(args.out)
            for path, _ in outputs:
                checked_output(path)
        for path, svg in outputs:
            if path:
                write_svg(path, svg)
                print("wrote {}".format(path))
                written += 1
            else:
                sys.stdout.write(svg)
    except OutputPathError:
        print("Cannot write SVG: symbolic link or reparse point in output path; {} of {} outputs written.".format(
            written, len(outputs)), file=sys.stderr)
        return 2
    except (OSError, ValueError):
        print("Cannot write SVG; {} of {} outputs written; discard an incomplete series.".format(
            written, len(outputs)), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
