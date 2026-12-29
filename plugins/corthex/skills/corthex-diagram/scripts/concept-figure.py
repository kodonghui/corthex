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

from figurekit.blocks import draw_blocks, measure_blocks
from figurekit.draw import (Canvas, _attrs, _n, footer_bottom, narrative_sheet, number_width, readable_header, wrap_legend)
from figurekit.route import Rect, RouteBudget
from figurekit.spec import (LayoutError, OutputPathError, TextBoundsError, checked_output, example_label, font_style,
                            read_json, write_svg, xml_text)
from figurekit.theme import THEMES
from figurekit.widths import FALLBACK_SCALE, fit_lines, text_width, wrap

CANVAS_WIDTH = 900
LABEL_SIZE, LABEL_HEIGHT = 13, 22
# Include the thickest plane stroke and the pill border in the clearance.
PLANE_CLEARANCE = 5.6
LEADER_DISTANCE = 12
LEADER_INSET = 6.5
LEADER_LEG = 8
SHORT_LEADER = 80
LEADER_STROKE = "#a4adbc"
CONTEXT_LEADER_STROKE = "#596171"
PLACEMENT_LIMIT = 10_000_000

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
           "list": "List, nearest first", "made_up": "Distances come from the figure's own coordinates."},
    "ko": {"query": "질문", "current": "지금 보는 노드", "candidates": "목록에 남김",
           "visited": "확인함", "dropped": "제외", "result": "결과", "path": "이동",
           "descend": "같은 노드로 한 층 내려감", "link": "탐색용 연결", "relation": "관계",
           "copy": "다른 층의 같은 노드", "distance": "질문까지 거리",
           "list": "후보 목록 (가까운 순)", "made_up": "거리는 그림 좌표로 계산한 값입니다."},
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
        self.size_adjustments = {}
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

    def report_sizes(self):
        if self.size_adjustments:
            amounts = ["size.{} from {} to {} px".format(field, _n(self.data["size"][field]), _n(value))
                       for field, value in sorted(self.size_adjustments.items())]
            self.add("F14", "warn", "increased "+", ".join(amounts)+" to fit points and labels")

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
    if lid is None and any(frame.get(k) for k in (*STATES, "path", "descend", "distances", "marks")):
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
    MAX_LABEL_W = 168
    MARGIN = 28
    R = 13
    QUIET_R = 9.5

    def __init__(self, spec, active=None, *, left=0, top=0, extra_depth=0, widen=False):
        size = spec.data.get("size") or {}
        self.adjustments = {}

        def dimension(field, default, minimum, extra=0):
            value = size.get(field, default)
            if (type(value) not in (int, float) or not math.isfinite(value)
                    or value < 0):
                raise LayoutError("size.{} needs a nonnegative number in pixels".format(field))
            grown = max(value+extra, minimum)
            if field in size and grown > value:
                self.adjustments[field] = grown
            return grown

        self.stack = spec.view == "stack"
        standard_width = 540 if self.stack else 620
        self.skew = dimension("skew", 90, 0) if self.stack else 0
        self.gap = dimension("gap", 40, 0) if len(spec.layers) > 1 else 0
        self.radii = [self.R if active is None or lid == active else self.QUIET_R for lid in spec.layers]
        dimensions = [("depth", 400, 38) if not self.stack else
                      ("depth", 180, 38) if active is None else
                      ("focus_depth", 250, 38) if lid == active else ("context_depth", 96, 31)
                      for lid in spec.layers]
        self.depth_fields = [field for field, _, _ in dimensions]
        self.depths = [dimension(field, default, minimum, extra_depth) for field, default, minimum in dimensions]
        longest = max((text_width(word, 17, 600) for label in spec.layer_label.values() for word in label.split()),
                      default=0)
        self.label_width = min(self.MAX_LABEL_W, max(self.LABEL_W, math.ceil(longest+22-self.MARGIN)))
        self.pw = dimension("width", standard_width, standard_width if widen else 50)
        # Use the canvas room for longer labels without widening ordinary figures.
        if "width" not in size:
            self.pw -= self.label_width-self.LABEL_W

        # The same horizontal projection applies to every copy of a point.
        self.padding = [r+5 for r in self.radii]
        self.pad_x = max(pad*(math.hypot(1, self.skew/depth)+self.skew/depth)
                         for depth, pad in zip(self.depths, self.padding))
        minimum_width = math.ceil(2*self.pad_x)+32
        if self.pw < minimum_width:
            self.pw = max(minimum_width, self.pw)
            if "width" in size:
                self.adjustments["width"] = self.pw

        self.x0 = left+self.MARGIN+self.label_width
        self.tops = []
        y = top+self.MARGIN+8
        for depth in self.depths:
            self.tops.append(y)
            y += depth+self.gap
        self.planes_bottom = y-self.gap
        self.width = 2*self.MARGIN+self.label_width+self.pw+self.skew

    def layer_lines(self, label, room, index):
        longest = max((text_width(word, 17, 600) for word in label.split()), default=0)
        size = max(14, math.floor(17*room/longest)) if longest > room else 17
        return size, fit_lines(label, size, room, 600, where="layers[{}].label".format(index), maximum=4)

    def point(self, li, x, y):
        pad = self.padding[li]
        px = self.x0+self.pad_x+x/100*(self.pw-2*self.pad_x)+(1-y/100)*self.skew
        py = self.tops[li]+pad+y/100*(self.depths[li]-2*pad)
        return px, py

    def corners(self, li):
        top, depth = self.tops[li], self.depths[li]
        return [(self.x0+self.skew, top), (self.x0+self.pw+self.skew, top),
                (self.x0+self.pw, top+depth), (self.x0, top+depth)]

    def contains(self, li, point, clearance):
        x, y = point
        inset = y-self.tops[li]
        depth = self.depths[li]
        fraction = inset/depth
        left = self.x0+(1-fraction)*self.skew
        side = clearance*math.hypot(1, self.skew/depth)
        return clearance < inset < depth-clearance and left+side < x < left+self.pw-side

    def inset_label(self, li, box):
        """Clamp a label to the plane with perpendicular clearance on every edge."""
        top, depth = self.tops[li], self.depths[li]
        gap = PLANE_CLEARANCE
        if box.height+2*gap > depth:
            return None
        y = min(max(box.top, top+gap), top+depth-gap-box.height)
        slope = self.skew/depth
        side = gap*math.hypot(1, slope)
        left = self.x0+self.skew-(y-top)*slope+side
        right = self.x0+self.pw+self.skew-(y+box.height-top)*slope-side
        if box.width > right-left:
            return None
        x = min(max(box.left, left), right-box.width)
        return Rect(x, y, x+box.width, y+box.height)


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


def marker(canvas, x, y, r, state, *, quiet=False, layer="cards", plane=None, node=None):
    t = canvas.theme
    fill, ink, _ = t["pill"][STATE_TONE[state]]
    stroke = t["card_border"] if quiet and t["name"] == "board" else t["sub"] if quiet or state is None else ink
    sw = 1 if quiet else 1.5
    attrs = dict(fill=fill, stroke=stroke, stroke_width=sw, data_diagram_decoration="true",
                 data_point_state=state or "plain", data_point_layer=plane, data_point_node=node,
                 data_point_center=coords([(x, y)]) if plane is not None else None,
                 data_point_radius=r if plane is not None else None)
    vertices = []
    if state in ("result", "query", "candidates"):
        sides = {"result": 4, "query": 10, "candidates": 6}[state]
        for j in range(sides):
            angle = -math.pi/2 + j*math.tau/sides
            scale = .45 if state == "query" and j % 2 else 1
            vertices.append((x+r*math.cos(angle)*scale, y+r*math.sin(angle)*scale))
        svg = "<polygon" + _attrs(points=coords(vertices), **attrs) + "/>"
    elif state == "current":
        vertices = [(x-r, y-r), (x+r, y-r), (x+r, y+r), (x-r, y+r)]
        svg = "<rect" + _attrs(x=_n(x-r), y=_n(y-r), width=2*r, height=2*r, rx=5, **attrs) + "/>"
    else:
        svg = "<circle" + _attrs(cx=_n(x), cy=_n(y), r=r, **attrs,
                                 stroke_dasharray="3 2" if state == "dropped" else None) + "/>"
    canvas.add(svg, layer)
    if state == "dropped":
        canvas.icon("x", x+r*.25, y-r+1, 9, stroke=ink, layer=layer)
    elif state == "visited":
        canvas.add("<circle" + _attrs(cx=_n(x), cy=_n(y), r=r-3, fill="none", stroke=ink, opacity=.28,
                                      data_diagram_decoration="true") + "/>", layer)
    return ink, vertices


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


def point_gap(point, box):
    x, y = point
    return math.hypot(max(box.left-x, x-box.right, 0), max(box.top-y, y-box.bottom, 0))


def segment_box(a, b):
    x, y = a
    u, v = b
    return Rect(min(x, u), min(y, v), max(x, u), max(y, v))


def marker_hits(span, point, radius, outline):
    """Check a leader stroke against the marker silhouette."""
    if not outline:
        return point_gap(point, span) <= radius
    px, py = point
    if not span.touches(Rect(px-radius, py-radius, px+radius, py+radius)):
        return False
    if any(line_hits(a, b, span) for a, b in outline):
        return True
    x, y = span.center
    # With no edge intersection, testing the center detects an enclosed span.
    return sum((v > y) != (w > y) and x < a+(b-a)*(y-v)/(w-v)
               for (a, v), (b, w) in outline) % 2 == 1


def box_near(point, width, height, gap):
    """Try the sides of the anchor, including offsets that keep wide tags nearby."""
    x, y = point
    for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        for shift in (0, -.32, .32, -.5, .5):
            cx = x+dx*(width/2+gap)+(width*shift if not dx else 0)
            cy = y+dy*(height/2+gap)+(height*shift if not dy else 0)
            yield Rect(cx-width/2, cy-height/2, cx+width/2, cy+height/2)


class LabelPositionError(LayoutError):
    """No clear annotation position with the current plane depth."""


class LabelBudgetError(LayoutError):
    """The placement budget for this figure is exhausted."""


class Placer:
    """Fit annotation boxes and their leaders around the geometry on each plane."""

    def __init__(self, canvas, layout, budget, *, focused_layer=None):
        self.canvas, self.layout = canvas, layout
        self.budget = budget
        self.focused_layer = focused_layer
        self.points, self.labels, self.lines, self.guides = [], [], [], []
        self.markers = [[] for _ in layout.tops]

    def reserve(self, layer, point, radius, vertices):
        x, y = point
        self.points.append(Rect(x-radius, y-radius, x+radius, y+radius).expand(3))
        outline = list(zip(vertices, vertices[1:]+vertices[:1]))
        self.markers[layer].append((point, radius, outline))

    def _clear(self, box):
        return (not any(box.touches(other) for other in self.points+self.labels)
                and not any(line_hits(a, b, box.expand(pad)) for a, b, pad in self.lines))

    def distance_ports(self, layer, a, b, question, node, *, where):
        """Use the measured span, or its markers' outer edge when the span is hidden."""
        anchors = segment_anchors(a, b)
        self._visit(layer, where, len(anchors)*(1+len(self.markers[layer])))
        candidates = [p for p in anchors
                      if not any(marker_hits(segment_box(p, p).expand(1.25), *mark)
                                 for mark in self.markers[layer])]
        if candidates:
            return candidates, True
        x, y = node
        u, v = question
        r = self.layout.radii[layer]
        ports = [(min(x-r, u-12)-1.5, y), (max(x+r, u+12)+1.5, y),
                 (x, min(y-r, v-12)-1.5), (x, max(y+r, v+12)+1.5)]
        return [p for p in ports if self.layout.contains(layer, p, 1.25)], False

    def _space_hint(self, layer):
        return "shorten nearby labels or increase size.width or size."+self.layout.depth_fields[layer]

    def _visit(self, layer, where, count=1):
        # Reserve each batch of obstacle checks before searching it.
        if not self.budget.visit(count):
            raise LabelBudgetError(where+" exceeded the label placement search limit. "+self._space_hint(layer))

    def _unambiguous(self, layer, box, anchors, radius, distance):
        center = box.center
        center_distance = min(math.dist(point, center) for point in anchors)
        skipped_origin = False
        for i, markers in enumerate(self.markers):
            for point, _, _ in markers:
                if radius and i == layer and point == anchors[0] and not skipped_origin:
                    skipped_origin = True
                    continue
                if point_gap(point, box) <= distance+.001 or math.dist(point, center) <= center_distance+.001:
                    return False
        return True

    def _leader_paths(self, layer, point, box, radius, bent):
        x, y = point
        left, top, right, bottom = box.left, box.top, box.right, box.bottom
        cx, cy = box.center
        if not bent:
            if left+LEADER_INSET <= x <= right-LEADER_INSET and (y < top or y > bottom):
                yield point, (x, top if y < top else bottom)
            if top+LEADER_INSET <= y <= bottom-LEADER_INSET and (x < left or x > right):
                yield point, (left if x < left else right, y)
            return
        # An elbow and both endpoints inside a convex plane keep both runs
        # off its border. Reserve the part of the first leg behind a marker.
        for fraction in (0, -.25, .25, -.5, .5):
            end_x = left if x < left else right
            end_y = top if y < top else bottom
            if x < left-LEADER_LEG or x > right+LEADER_LEG:
                middle_y = cy+fraction*(box.height/2-LEADER_INSET)
                turn = (x, middle_y)
                if abs(middle_y-y) >= LEADER_LEG+radius and self.layout.contains(layer, turn, 2):
                    yield point, turn, (end_x, middle_y)
            if y < top-LEADER_LEG or y > bottom+LEADER_LEG:
                middle_x = cx+fraction*(box.width/2-LEADER_INSET)
                turn = (middle_x, y)
                if abs(middle_x-x) >= LEADER_LEG+radius and self.layout.contains(layer, turn, 2):
                    yield point, turn, (middle_x, end_y)

    def _crossings(self, path):
        runs = []
        for i, (a, b) in enumerate(zip(path, path[1:])):
            # A leader can start on a link it is labeling. Count crossings
            # along its run, including collinear overlaps further on.
            if not i:
                a, _ = trim(a, b, .02, 0)
            runs.append(segment_box(a, b))
        return sum(any(line_hits(a, b, run) for run in runs)
                   for a, b, _ in self.lines+self.guides)

    def _connection(self, layer, box, ports, radius, bent, maximum=math.inf, *, where):
        best = None
        for point, origin in ports:
            self._visit(layer, where)
            # Only the originating marker can cover the start of a leader.
            # A distance or relation attaches to the visible part of its line.
            for path in self._leader_paths(layer, point, box, radius, bent):
                self._visit(layer, where)
                segments = list(zip(path, path[1:]))
                legs = len(segments)
                length = sum(math.dist(a, b) for a, b in segments)
                if length > maximum:
                    continue
                self._visit(layer, where, legs*len(self.labels))
                if any(line_hits(a, b, obstacle) for a, b in segments for obstacle in self.labels):
                    continue
                self._visit(layer, where, legs*len(self.markers[layer]))
                spans = [segment_box(a, b).expand(1.25) for a, b in segments]
                if any(marker_hits(span, *mark) for span in spans for mark in self.markers[layer] if mark[0] != origin):
                    continue
                self._visit(layer, where, legs*(len(self.lines)+len(self.guides)))
                crossings = self._crossings(path)
                score = crossings, length
                if best is None or score < best[0]:
                    best = score, path
                if not crossings and not bent:
                    return best
        return best

    def _place(self, layer, anchors, width, painted_width, height, radius, kind, mode, maximum, allow_near, where):
        layout = self.layout
        seen = set()
        inset = (width-painted_width)/2
        best = None
        clearance_checks = len(self.points)+len(self.labels)+len(self.lines)

        def choose(candidates):
            nonlocal best
            choices = []
            for candidate in candidates:
                self._visit(layer, where)
                box = layout.inset_label(layer, candidate)
                if box is None or box.center in seen:
                    continue
                seen.add(box.center)
                paint_box = Rect(box.left+inset, box.top, box.right-inset, box.bottom)
                self._visit(layer, where, len(anchors))
                distance = min(point_gap(p, paint_box) for p in anchors)
                if distance-radius <= maximum:
                    self._visit(layer, where, clearance_checks)
                    if self._clear(box):
                        choices.append((distance, box, paint_box))
            for distance, box, paint_box in sorted(choices, key=lambda c: c[0]):
                self._visit(layer, where)
                may_omit = allow_near and (mode == "near" or (mode == "direct" and kind != "mark"))
                if may_omit and distance-radius <= LEADER_DISTANCE:
                    self._visit(layer, where, len(self.points)+len(anchors))
                    if self._unambiguous(layer, paint_box, anchors, radius, distance):
                        return box, ()
                if mode == "near":
                    continue
                self._visit(layer, where, len(anchors))
                nearest = sorted(anchors, key=lambda p: point_gap(p, paint_box))
                ports = [(point, point if radius else None) for point in nearest]
                if radius and mode == "direct":
                    for x, y in nearest:
                        for offset in (-radius/3, radius/3, -radius*.57, radius*.57):
                            ports.extend((((x+offset, y), (x, y)), ((x, y+offset), (x, y))))
                route = self._connection(layer, paint_box, ports, radius, mode == "bend", maximum, where=where)
                if route:
                    score, leader = route
                    if not score[0]:
                        return box, leader
                    if best is None or score < best[0]:
                        best = score, box, leader
            return None

        gaps = (5, 9, 14, 21, 31, 45, 65, 90, 122, 162, 220, 300, 440)
        for gap in gaps:
            if gap > maximum+15:
                break
            found = choose(candidate for point in anchors for candidate in box_near(point, width, height, radius+gap))
            if found is not None:
                return found
            if best is not None and gap >= LEADER_DISTANCE+best[0][1]:
                return best[1:]
        if mode == "near" or best is not None:
            return best[1:] if best is not None else None
        # With several annotations near a sloped edge, the nearest clear place
        # may be diagonally offset from every local candidate.
        top, depth = layout.tops[layer], layout.depths[layer]
        pitch = max(15, max(depth, layout.pw+layout.skew)/40)
        xs = [layout.x0+i*pitch for i in range(math.ceil((layout.pw+layout.skew)/pitch))]
        ys = [top+i*pitch for i in range(math.ceil(depth/pitch))]
        xs.extend(px-width/2 for px, _ in anchors)
        ys.extend(py-height/2 for _, py in anchors)
        if math.isfinite(maximum):
            padding = maximum+radius+PLANE_CLEARANCE
            xs = [x for x in xs if any(px-width-padding <= x <= px+padding for px, _ in anchors)]
            ys = [y for y in ys if any(py-height-padding <= y <= py+padding for _, py in anchors)]
        found = choose(Rect(x, y, x+width, y+height) for y in ys for x in xs)
        if found is not None:
            return found
        return best[1:] if best is not None else None

    def label(self, value, layer, anchors, *, where, kind, radius=0, tone="file", allow_near=True):
        if not value:
            return
        if not anchors:
            raise LabelPositionError(where+" has no visible anchor. "+self._space_hint(layer))
        canvas, lay = self.canvas, self.layout
        size = canvas.theme["annotation_size"]
        pad = canvas.theme["pill_padding"]
        # Allow a long name to wrap before it consumes the space for other points.
        room = min(lay.pw*.66, 360)
        lines = fit_lines(value, size, room-2*pad, 500, where=where, maximum=3)
        alternatives = [lines]
        for factor in (.7, .48, .35, .23):
            smaller = wrap(value, size, (room-2*pad)*factor, 500)
            if 1 < len(smaller) <= 4 and smaller not in alternatives:
                alternatives.append(smaller)
        choices = [(lines, max(canvas.pill_width(line, size, reserve=True) for line in lines),
                    max(canvas.pill_width(line, size) for line in lines),
                    LABEL_HEIGHT+(len(lines)-1)*(size+4)) for lines in alternatives]
        searches = [("direct", SHORT_LEADER), ("near", LEADER_DISTANCE), ("bend", SHORT_LEADER),
                    ("direct", math.inf), ("bend", math.inf)]
        for mode, maximum in searches:
            if mode == "near" and not allow_near:
                continue
            for lines, width, painted, height in choices:
                placed = self._place(layer, anchors, width, painted, height, radius, kind, mode, maximum,
                                     allow_near, where)
                if placed is not None:
                    break
            if placed is not None:
                break
        else:
            raise LabelPositionError(where+" has no clear label position. "+self._space_hint(layer))
        box, leader = placed
        self.labels.append(box.expand(5))
        label_id = len(self.labels)
        stroke = None
        if leader:
            on_context = (canvas.theme["name"] == "stage" and self.focused_layer is not None
                          and self.focused_layer != layer)
            stroke = CONTEXT_LEADER_STROKE if on_context else LEADER_STROKE
            style = _attrs(stroke=stroke, stroke_width=.75, data_plot_leader=label_id,
                           data_diagram_decoration="true")
            self.lines.extend((a, b, 1) for a, b in zip(leader, leader[1:]))
            if len(leader) == 2:
                a, b = leader
                canvas.add("<line"+_attrs(x1=_n(a[0]), y1=_n(a[1]), x2=_n(b[0]), y2=_n(b[1]))+style+"/>", "under")
            else:
                canvas.add("<polyline"+_attrs(points=coords(leader), fill="none", stroke_linejoin="round")
                           +style+"/>", "under")
        canvas.add("<g"+_attrs(data_plot_label=kind, data_plot_layer=layer, data_plot_label_id=label_id,
                               data_plot_anchor=coords(anchors))+">", "labels")
        canvas.pill(box.center[0], box.center[1], lines, tone, size=size, height=LABEL_HEIGHT,
                    anchor="middle", layer="labels", where=where, border=stroke)
        canvas.add("</g>", "labels")


def segment_anchors(a, b):
    """Start in the middle of the measured segment and allow room to either side."""
    steps = max(2, min(30, math.ceil(math.dist(a, b)/8)))
    fractions = sorted((i/steps for i in range(steps+1)), key=lambda f: abs(f-.5))
    return [(a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f) for f in fractions]


def draw_copy_guides(canvas, guides, obstructions):
    """Leave a break in a quiet guide where a crowded plane needs a label."""
    for (x, start), (_, end), kind in guides:
        gaps = sorted((box.top, box.bottom) for box in obstructions
                      if box.left <= x <= box.right and box.bottom > start and box.top < end)
        y = start
        for low, high in gaps:
            if low > y:
                plot_line(canvas, (x, y), (x, low), kind, quiet=True)
            y = max(y, high)
        if y < end:
            plot_line(canvas, (x, y), (x, end), kind, quiet=True)


def plot(canvas, spec, lay, active, frame, bounds, *, budget, break_copy_guides=False, names_first=False):
    s, t = spec, canvas.theme
    on = [active is None or lid == active for lid in s.layers]
    points = [{nid: lay.point(i, n["x"], n["y"]) for nid, n in s.nodes.items() if s.on_layer(nid, lid)}
              for i, lid in enumerate(s.layers)]
    questions = [lay.point(i, s.query["x"], s.query["y"]) for i in range(len(on))] if s.query else []
    relations, distances, node_labels = [], [], []
    placer = Placer(canvas, lay, budget, focused_layer=s.layer_index.get(active))
    canvas.panel(bounds)

    def connect(a, b, kind, quiet=False):
        if break_copy_guides and kind in ("copy", "query-copy"):
            placer.guides.append((a, b, kind))
        else:
            plot_line(canvas, a, b, kind, quiet=quiet)
            placer.lines.append((a, b, 4.5 if kind in ("path", "descend") else 1.5))

    states = frame_states(frame)
    node_fields = {nid: "nodes[{}].label (node {})".format(i, nid) for i, nid in enumerate(s.nodes)}
    for i, lid in enumerate(s.layers):
        focus = lid == active
        canvas.add("<polygon"+_attrs(points=coords(lay.corners(i)), fill=t["card"] if on[i] else t["inner"],
                                     opacity=1 if on[i] else .62, data_layer=i, data_diagram_decoration="true",
                                     stroke=(t["wire"]["key"][0] if t["name"] == "stage" else t["key_border"])
                                     if focus else t["panel_border"], stroke_width=1.7 if focus else 1)+"/>", "panels")
        y = lay.tops[i]+lay.depths[i]/2
        x = lay.x0-14
        layer_size, lines = lay.layer_lines(s.layer_label[lid], x-bounds.left-8, i)
        leading = math.ceil(1.2*layer_size)
        height = leading*len(lines)+17*lay.stack
        if height > lay.depths[i]:
            raise LabelPositionError("layers[{}].label needs a deeper plane or a shorter name".format(i))
        first = len(canvas.text_bounds)
        for j, line in enumerate(lines):
            canvas.text(x, y-height/2+leading*(j+.5), line, size=layer_size, weight=600, fill=t["on_background"],
                        anchor="end", layer="labels", where="layers[{}].label".format(i))
        if lay.stack:
            count = len(points[i])
            noun = "개" if s.lang == "ko" else " node" if count == 1 else " nodes"
            canvas.text(x, y+height/2-8.5, str(count)+noun, size=t["detail_size"],
                        fill=t["on_background"], anchor="end", layer="labels")
        placer.labels.extend(box.expand(3) for box in canvas.text_bounds[first:])
        for nid, (px, py) in points[i].items():
            state = states.get(nid) if focus else None
            r = lay.radii[i]
            ink, vertices = marker(canvas, px, py, r, state, quiet=not on[i], plane=i, node=nid)
            placer.reserve(i, (px, py), r, vertices)
            label = s.nodes[nid].get("label", nid)
            size = t["body_size"] if on[i] else t["quiet_node_size"]
            if text_width(label, size, 600) <= 2*r-6:
                canvas.text(px, py, label, size=size, weight=600, fill=ink, anchor="middle",
                            where=node_fields[nid])
            else:
                node_labels.append((label, i, (px, py), r, STATE_TONE[state], node_fields[nid]))
        if questions:
            r = 12 if on[i] else 7
            _, vertices = marker(canvas, *questions[i], r, "query", quiet=not on[i], plane=i)
            placer.reserve(i, questions[i], r, vertices)

    if lay.stack:
        for nid in s.nodes:
            first, last = s.top(nid), len(on)-1
            if first < last:
                a, b = points[first][nid], points[last][nid]
                connect((a[0], a[1]+lay.radii[first]), (b[0], b[1]-lay.radii[last]), "copy", True)
        if questions and len(questions) > 1:
            connect(questions[0], questions[-1], "query-copy", True)

    for i, lid in enumerate(s.layers):
        for a, b in s.links.get(lid, []):
            connect(points[i][a], points[i][b], "link", not on[i])
        for j, (a, b, *label) in enumerate(s.relations.get(lid, [])):
            pa, pb = points[i][a], points[i][b]
            connect(pa, pb, "relation", not on[i])
            if label and on[i]:
                relations.append((i, j, label[0], pa, pb))

    if active is not None:
        i = s.layer_index[active]
        for nid in frame.get("distances") or []:
            a, b = trim(questions[i], points[i][nid], 12, lay.R+2)
            connect(a, b, "distance")
            distances.append((a, b, nid))
        for a, b in frame.get("path") or []:
            connect(*trim(points[i][a], points[i][b], lay.R+2, lay.R+3), "path")
        down = frame.get("descend")
        if down:
            a, b = points[i][down], points[i+1][down]
            connect((a[0], a[1]+lay.R+2), (b[0], b[1]-lay.radii[i+1]-3), "descend")

    def name_nodes():
        for label, i, point, r, tone, field in node_labels:
            placer.label(label, i, [point], radius=r, kind="node", tone=tone, where=field)

    if names_first:
        name_nodes()
    if questions:
        level = 0 if active is None else s.layer_index[active]
        value = s.query.get("label", s.words["query"])
        placer.label(value, level, [questions[level]], radius=12, kind="query", tone="bad", where="query.label")
    if distances:
        level = s.layer_index[active]
        # Shorter measurements have fewer anchor points out of the way of dots.
        for a, b, nid in sorted(distances, key=lambda item: math.dist(*item[:2])):
            where = "frame.distances (node {})".format(nid)
            ports, allow_near = placer.distance_ports(level, a, b, questions[level], points[level][nid], where=where)
            placer.label("{:.2f}".format(s.dist(nid)), level, ports, kind="distance", tone="bad",
                         where=where, allow_near=allow_near)
    marks = [(nid, value, s.top(nid), "marks") for nid, value in (s.data.get("marks") or {}).items() if nid in s.nodes]
    if active is not None:
        marks += [(nid, value, s.layer_index[active], "frame.marks")
                  for nid, value in (frame.get("marks") or {}).items() if nid in s.nodes]
    for nid, value, i, field in marks:
        placer.label(value, i, [points[i][nid]], radius=lay.radii[i], tone="file" if on[i] else "off",
                     where=field+"."+nid, kind="mark")
    if not names_first:
        name_nodes()
    for i, j, label, a, b in relations:
        placer.label(label, i, segment_anchors(a, b), kind="relation",
                     where="relations.{}[{}][2]".format(s.layers[i], j))
    draw_copy_guides(canvas, placer.guides, placer.labels)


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


class SceneCards:
    """Measure the active scene and the document's two-column list of other scenes."""

    padding = 16
    gap = 8

    def __init__(self, spec, frame_no, theme, width, font):
        self.frame_no, self.width = frame_no, width
        measured = getattr(font, "has_measured_advances", False)
        self.width_scale = 1 if measured else FALLBACK_SCALE
        self.wrap_scale = 1/.98 if measured else FALLBACK_SCALE
        frame = spec.frames[frame_no-1]
        self.where = "frames[{}]".format(frame_no-1)
        self.progress = "{} / {}".format(frame_no, len(spec.frames)) if theme["name"] == "stage" else ""
        inner = width-2*self.padding
        self.title_x = self.padding+number_width(frame_no)+12
        progress = text_width(self.progress, 15, 600)+16 if self.progress else 0
        self.title = fit_lines(spec.frame_title(frame), 17, width-self.title_x-self.padding-progress,
                               600, where=self.where+".title", width_scale=self.wrap_scale)
        self.note = [line for note in spec.frame_notes(frame)
                     for line in fit_lines(note, 15, inner, where=self.where+".note", width_scale=self.wrap_scale)]
        self.note_top = 15+max(24, 22*len(self.title))+8
        self.chips, self.heading = None, ""
        self.open_height = self.note_top + 21*len(self.note)+8
        if frame.get("list"):
            self.heading = spec.words["list"]
            self.heading_width = text_width(self.heading, 14, 600)+12
            items = [{"label": "{} {:.2f}".format(spec.nodes[nid].get("label", nid), spec.dist(nid)), "tone": "info"}
                     for nid in frame["list"]]
            self.chips = measure_blocks([{"type": "chips", "items": items}], theme, inner-self.heading_width,
                                        where=self.where+".list")
            self.open_height += self.chips.height+16

        self.rows = []
        if theme["name"] == "board":
            other = []
            self.closed_width = (width-self.gap)/2
            for number, item in enumerate(spec.frames, 1):
                if number != frame_no:
                    room = self.closed_width-24-number_width(number)-10
                    lines = fit_lines(spec.frame_title(item), 14.5, room, 500,
                                      where="frames[{}].title".format(number-1), width_scale=self.wrap_scale)
                    other.append((number, lines))
            self.rows = [other[j:j+2] for j in range(0, len(other), 2)]
        self.heights = [max(36, 14+19*max(len(lines) for _, lines in row)) for row in self.rows]
        self.height = self.open_height+sum(self.heights)+len(self.rows)*self.gap

    def draw(self, canvas, x, top):
        theme = canvas.theme
        canvas.add('<g data-scene-cards="true">')
        canvas.add("<g"+_attrs(aria_current="step", data_step_number=self.frame_no)+">")
        canvas.card(Rect(x, top, x+self.width, top+self.open_height))
        left, right = x+self.padding, x+self.width-self.padding
        canvas.number(left, top+15, self.frame_no)
        for j, line in enumerate(self.title):
            canvas.text(x+self.title_x, top+27+22*j, line, size=17, weight=600, where=self.where+".title", width_scale=self.wrap_scale)
        if self.progress:
            canvas.text(right, top+27, self.progress, size=15, weight=600, fill=theme["sub"], anchor="end")
        for j, line in enumerate(self.note):
            canvas.text(left, top+self.note_top+10.5+21*j, line, size=15,
                        fill=theme["sub"], where=self.where+".note", width_scale=self.width_scale)
        if self.chips:
            y = top+self.open_height-self.chips.height-12
            canvas.text(left, y+11, self.heading, size=14, weight=600, where="candidate list heading")
            draw_blocks(canvas, Rect(left+self.heading_width, y, right, y+self.chips.height), self.chips)
        canvas.add("</g>")

        y = top+self.open_height+self.gap
        for row, height in zip(self.rows, self.heights):
            cy = y+height/2
            for column, (number, lines) in enumerate(row):
                left = x+column*(self.closed_width+self.gap)
                canvas.add("<g"+_attrs(data_step_number=number)+">")
                canvas.card(Rect(left, y, left+self.closed_width, y+height), soft=True)
                side = canvas.number(left+12, cy-number_width(number)/2, number)
                for j, line in enumerate(lines):
                    canvas.text(left+12+side+10, cy+19*(j-(len(lines)-1)/2), line, size=14.5,
                                weight=500, fill=theme["sub"], where="frames[{}].title".format(number-1),
                                width_scale=self.width_scale)
                canvas.add("</g>")
            y += height+self.gap
        canvas.add("</g>")


def render(s, frame_no=None, theme="board", font=""):
    budget = RouteBudget(limit=PLACEMENT_LIMIT)
    variants = [(0, False, False, False), (0, True, False, False), (0, True, True, False)]
    widen = "width" in (s.data.get("size") or {})
    if widen:
        variants.append((0, True, False, True))
    # Try a deeper projection only after fitting the authored dimensions.
    variants.extend((depth, True, names_first, widen) for depth in (64, 128, 192, 256)
                    for names_first in (False, True))
    for attempt in variants:
        try:
            canvas, adjustments = _render(s, frame_no, theme, font, *attempt, budget=budget)
            canvas.check_layout()
        except (LabelPositionError, TextBoundsError) as exc:
            if isinstance(exc, TextBoundsError) and not str(exc).startswith(("nodes[", "layers[")):
                raise
            if attempt == variants[-1]:
                raise
        else:
            for field, value in adjustments.items():
                s.size_adjustments[field] = max(value, s.size_adjustments.get(field, 0))
            return canvas


def _render(s, frame_no, theme, font, extra_depth, break_guides, names_first, widen, *, budget):
    frame = s.frames[frame_no-1] if frame_no else {}
    active = frame.get("layer")
    data = {key: s.data.get(key) or "" for key in ("title", "caption", "summary", "source")}
    data["lang"] = s.lang
    if data["title"] and theme == "board":
        data["icon"] = "layers" if s.view == "stack" else "search"
    t = dict(THEMES[theme], name_size=17, body_size=15, detail_size=13, chip_size=13,
             annotation_size=LABEL_SIZE, quiet_node_size=12, source_size=12.5)
    t["source"] = t["on_background"]
    margin = t["margin"]
    if not data["title"] and not data["summary"]:
        t["content_top"] = margin+12
    plot_width = Layout(s, active, extra_depth=extra_depth, widen=widen).width
    width = max(CANVAS_WIDTH, math.ceil(plot_width+2*margin))
    t = readable_header(data, t, width)
    top = t["content_top"]
    panel_width = width-2*margin
    lay = Layout(s, active, left=(width-plot_width)/2, top=top-14, extra_depth=extra_depth, widen=widen)
    plot_bottom = lay.planes_bottom+22
    scene_top = plot_bottom+14
    scenes = SceneCards(s, frame_no, t, panel_width, font) if frame_no else None
    bottom = scene_top+scenes.height if scenes else plot_bottom
    rows = wrap_legend(data, t, width, legend_items(s, frame, lay), wrap_labels=True, source_on_last=True)
    has_distances = bool(frame.get("list") or frame.get("distances"))
    legend_y = bottom+28+22*has_distances
    height = legend_y+t["legend_row_gap"]*(len(rows)-1)+footer_bottom(t)
    canvas = Canvas(data, t, width, height, font)
    if frame_no:
        canvas.title = " · ".join(part for part in (data["title"], s.frame_title(frame)) if part)
        canvas.caption = " ".join(part for part in (data["caption"], *s.frame_notes(frame)) if part)
    plot(canvas, s, lay, active, frame, Rect(margin, top, width-margin, plot_bottom),
         budget=budget, break_copy_guides=break_guides, names_first=names_first)
    if scenes:
        scenes.draw(canvas, margin, scene_top)
    if has_distances:
        canvas.text(margin, legend_y-22, s.words["made_up"], size=t["source_size"],
                    fill=t["on_background"], limit=panel_width, where="distance note", layer="labels")
    canvas.footer(legend_y, rows=rows, sample=legend_sample, source_on_last=True)
    return canvas, lay.adjustments


def draw(spec, frame_no=None, theme="board", font=""):
    return render(spec, frame_no, theme, font).svg()


def sheet(spec, numbers, theme="board", font=""):
    views = [render(spec, n, theme, font) for n in numbers]
    return narrative_sheet(views, 1, outer_margin=views[0].theme["margin"]-12, fit_views=True)


def report_findings(spec, path):
    spec.report_sizes()
    for code, level, message in spec.findings:
        print("{} {}: {}".format(code, level, message))
    print("{}: {} nodes, {} layers, {} frames, {} findings".format(
        path, len(spec.nodes), len(spec.layers), len(spec.frames), len(spec.findings)))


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
                render(spec, no, args.theme, font).check_layout()
    except LayoutError as exc:
        print("F1 error: {}".format(exc))
        return 1
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        print("F1 error: the spec does not have the expected shape ({}: {}); see references/concept.md".format(type(exc).__name__, exc))
        return 1
    errors = any(level == "error" for _, level, _ in findings)
    if errors or args.check:
        report_findings(spec, args.spec)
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
    report_findings(spec, args.spec)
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
