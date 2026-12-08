#!/usr/bin/env python3
"""Draw and check fixed-position form figures. No network; only -o writes."""
import argparse
from collections import Counter, defaultdict
from datetime import date
import ipaddress
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
from xml.sax.saxutils import escape


RAMP = (11, 12, 14, 20)
INK, MUTED, WHITE = "#212529", "#495057", "#ffffff"
KINDS = {
    "term": ("#e7f5ff", "#1c7ed6"), "doc": ("#fff9db", "#e67700"),
    "store": ("#e6fcf5", "#0c8599"), "proc": ("#f8f9fa", "#495057"),
    "decide": ("#f3f0ff", "#7048e8"), "llm": ("#fff0f6", "#c2255c"),
    "grade": ("#ffffff", "#868e96"),
}
GAP, KEY = ("#f1f3f5", "#adb5bd"), "#e03131"
LINES = {
    "main": ("#868e96", 1.5, ""), "branch": ("#868e96", 1.5, ""),
    "fallback": ("#868e96", 1.5, "4 4"), "aux": ("#868e96", 1.5, "4 4"),
    "write": ("#e8590c", 3, ""), "read": ("#1971c2", 3, ""),
}
CJK = re.compile("[ᄀ-ᇿ぀-ヿ㄰-㆏㐀-鿿가-힣①-⑳]")
SECRET_RULES = {
    "ip": re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"),
    "url": re.compile(r"\b[A-Za-z][A-Za-z0-9+.-]*://[^\s\"')]+"),
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "home": re.compile(r"(?:/home/|/Users/|[A-Z]:[\\/]Users[\\/])[^\s\"']+", re.I),
    "token": re.compile(r"\b[A-Za-z0-9_-]{32,}\b"),
    "host": re.compile(r"\b[\w-]+(?:\.[\w-]+)*\.(?:net|com|io|dev|app)\b", re.I),
}
EVIDENCE = {"document": ("from a document", "문서 기준"),
            "assumed": ("assumed", "추정")}


class LayoutError(ValueError):
    """A valid spec that the layout cannot fit within its limits."""


class DuplicateFieldError(ValueError):
    """A duplicate JSON key can hide text from the spec checks."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateFieldError
        result[key] = value
    return result


def text_width(text, size):
    """Same estimate as the concept figure; not a font measurement."""
    return sum(size * (1.0 if CJK.match(ch) else 0.28 if ch == " "
                       else 0.3 if ch in "il.,:;'|!()[]" else 0.56) for ch in text)


def gap(node):
    return node.get("gap", False) or node.get("verified", "command") != "command"


def error(findings, code, where, message, level="error"):
    findings.append((code, level, "{}: {}".format(where, message)))


# Schema checks do not echo user-supplied strings: even a field name or an
# invalid identifier could contain private material.
def string(value):
    return (isinstance(value, str) and bool(value.strip()) and
            all(32 <= ord(ch) <= 0xD7FF or 0xE000 <= ord(ch) <= 0xFFFD or
                0x10000 <= ord(ch) <= 0x10FFFF for ch in value))


def identifier(value):
    return string(value) and re.fullmatch(r"[A-Za-z0-9_-]+", value) is not None


def choice(*values):
    return lambda v: isinstance(v, str) and v in values


def integer(value):
    return type(value) is int and value >= 0


def boolean(value):
    return type(value) is bool


def array(test, minimum=0):
    return lambda v: isinstance(v, list) and len(v) >= minimum and all(test(i) for i in v)


def record(value, where, findings, required, optional=None):
    optional = optional or {}
    if not isinstance(value, dict):
        error(findings, "T1", where, "use an object")
        return
    for key, test in required.items():
        if key not in value or not test(value[key]):
            error(findings, "T1", where + "." + key, "missing or invalid field")
    for key, test in optional.items():
        if key in value and not test(value[key]):
            error(findings, "T1", where + "." + key, "invalid field")
    for i, key in enumerate(value):
        if key not in required and key not in optional:
            error(findings, "T1", "{}.field[{}]".format(where, i), "unknown field; remove or correct it", "warn")


COMMON = {"id": identifier, "label": string, "sub": string, "kind": choice(*KINDS)}
MARKS = {"key": boolean, "gap": boolean, "outside": boolean,
         "verified": choice("command", "document", "assumed")}
EVIDENCE_FIELDS = {"label": string, "verified": MARKS["verified"], "gap": boolean}
OBJECTS = array(lambda v: isinstance(v, dict), 1)


def privacy(data, findings):
    """Report only structurally safe positions, including unknown JSON keys."""
    public = data.get("public_names", []) if isinstance(data, dict) else []
    public = {v for v in public if isinstance(v, str)} if isinstance(public, list) else set()

    def scan(value, where):
        if isinstance(value, str):
            # Diagnostic categories are fixed public labels. The matching
            # table and match objects only decide whether to report one.
            for name in ("ip", "url", "email", "home", "token", "host"):
                pattern = SECRET_RULES[name]
                if name == "host" and value in public and pattern.fullmatch(value):
                    continue
                if pattern.search(value):
                    error(findings, "T7", where, "possible {}; replace private text before sharing".format(name))
            # A colon alone (a time or a title) is not an IPv6 address.
            for word in re.findall(r"(?<![\w:])[0-9A-Fa-f:]+:[0-9A-Fa-f:.]+(?![\w:])", value):
                try:
                    address = ipaddress.ip_address(word)
                except ValueError:
                    continue
                if address.version == 6:
                    error(findings, "T7", where, "possible ip; replace private text before sharing")
                    break
        elif isinstance(value, dict):
            # Known field names make diagnostics useful. Unknown fields are
            # identified by their index, never by their possibly private key.
            fields = set(COMMON) | set(MARKS) | {
                "form", "title", "caption", "asof", "public_names", "stations", "lines",
                "from", "to", "layers", "nodes", "layer", "role", "chips", "links",
                "n", "gate", "note", "counts", "groups", "rows", "writers", "item", "readers",
            }
            for i, (key, item) in enumerate(value.items()):
                # Take a recognised name from our schema vocabulary, not
                # from the input key, even when the strings compare equal.
                field = next((known for known in fields if known == key), None)
                pos = where + ("." + field if field is not None else ".field[{}]".format(i))
                scan(key, pos + " (field name)")
                scan(item, pos)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                scan(item, "{}[{}]".format(where, i))

    scan(data, "spec")


def valid_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def schema(data, findings):
    required = {"form": choice("route", "layers", "matrix"), "title": string, "caption": string}
    optional = {"asof": valid_date, "public_names": array(string)}
    if not isinstance(data, dict) or not required["form"](data.get("form")):
        record(data, "spec", findings, required, optional)
        return
    form = data["form"]
    required.update({
        "route": {"stations": OBJECTS, "lines": OBJECTS},
        "layers": {"layers": OBJECTS, "nodes": OBJECTS, "links": array(lambda v: isinstance(v, dict))},
        "matrix": {"groups": OBJECTS},
    }[form])
    if form == "matrix":
        optional["counts"] = array(lambda v: isinstance(v, dict))
    record(data, "spec", findings, required, optional)
    if any(code == "T1" and level == "error" for code, level, _ in findings):
        return
    if form == "route":
        for i, node in enumerate(data["stations"]):
            record(node, "stations[{}]".format(i), findings, COMMON, MARKS)
        for i, line in enumerate(data["lines"]):
            fields = {"id": identifier, "kind": choice("main", "branch", "fallback"),
                      "stations": array(identifier, 1)}
            extra = dict(EVIDENCE_FIELDS)
            if line.get("kind") != "main":
                fields.update({"from": identifier, "to": identifier})
            record(line, "lines[{}]".format(i), findings, fields, extra)
    elif form == "layers":
        for i, layer in enumerate(data["layers"]):
            record(layer, "layers[{}]".format(i), findings,
                   {"id": identifier, "label": string, "sub": string})
        for i, node in enumerate(data["nodes"]):
            record(node, "nodes[{}]".format(i), findings,
                   dict(COMMON, layer=identifier, role=string), dict(MARKS, chips=array(string)))
        for i, link in enumerate(data["links"]):
            record(link, "links[{}]".format(i), findings,
                   {"from": identifier, "to": identifier, "kind": choice("main", "aux", "write", "read")},
                   dict(EVIDENCE_FIELDS, n=lambda v: integer(v) and v > 0, gate=string, note=string))
    else:
        for i, group in enumerate(data["groups"]):
            where = "groups[{}]".format(i)
            record(group, where, findings, {"title": string, "rows": OBJECTS})
            if not OBJECTS(group.get("rows")):
                continue
            for j, row in enumerate(group["rows"]):
                loc = where + ".rows[{}]".format(j)
                record(row, loc, findings, {"item": lambda v: isinstance(v, dict),
                                            "writers": array(lambda v: isinstance(v, (str, dict))),
                                            "readers": array(lambda v: isinstance(v, (str, dict)))})
                if isinstance(row.get("item"), dict):
                    record(row["item"], loc + ".item", findings,
                           dict(COMMON, kind=choice("doc", "store")), MARKS)
                for side in ("writers", "readers"):
                    if not isinstance(row.get(side), list):
                        continue
                    for k, name in enumerate(row[side]):
                        pos = "{}.{}[{}]".format(loc, side, k)
                        if isinstance(name, dict):
                            record(name, pos, findings, {"label": string, "gap": lambda v: v is True})
                        elif not string(name):
                            error(findings, "T1", pos, "use a name or a labelled gap")
        for i, count in enumerate(data.get("counts", [])):
            record(count, "counts[{}]".format(i), findings, {"label": string, "n": integer})


def unique(values, findings, where):
    if len(set(values)) != len(values):
        error(findings, "T2", where, "duplicate IDs or names; make each unique")


def evidence(node, where, findings):
    level = node.get("verified", "command")
    if level in EVIDENCE and not any(word in node.get("label", "").lower() for word in EVIDENCE[level]):
        error(findings, "T6", where + ".label", "name the evidence level in the label (문서 기준 / 추정)")


def budget(condition, findings, where, message):
    if condition:
        error(findings, "T3", where, message + "; split an overview and a detail figure")


def nodes_of(data):
    if data["form"] == "route":
        return data["stations"]
    if data["form"] == "layers":
        return data["nodes"]
    return [row["item"] for group in data["groups"] for row in group["rows"]]


def semantics(data, findings):
    form = data["form"]
    nodes = nodes_of(data)
    ids = {node["id"]: node for node in nodes}
    unique([node["id"] for node in nodes], findings, "nodes")
    if sum(node.get("key", False) for node in nodes) > 3:
        error(findings, "T4", "nodes", "mark at most three key nodes")
    for i, node in enumerate(nodes):
        evidence(node, "nodes[{}]".format(i), findings)
        if node.get("outside") and not any(word in node["label"].lower() for word in ("outside", "바깥")):
            error(findings, "T1", "nodes[{}].label".format(i), "name the outside boundary in the label")
    if form == "route":
        lines = data["lines"]
        unique([line["id"] for line in lines], findings, "lines")
        main = [line for line in lines if line["kind"] == "main"]
        if len(main) != 1:
            error(findings, "T1", "lines", "provide exactly one main route")
            return
        order = main[0]["stations"]
        if len(order) < 2:
            error(findings, "T1", "main", "provide at least two main stations")
        budget(len(order) > 12, findings, "main", "use at most 12 main stations")
        budget(len(lines) > 4, findings, "lines", "use at most three branch or fallback routes")
        listed = []
        for i, line in enumerate(lines):
            loc = "lines[{}]".format(i)
            listed.extend(line["stations"])
            evidence(line, loc, findings)
            if any(station not in ids for station in line["stations"]):
                error(findings, "T2", loc, "station reference is missing")
            if line["kind"] != "main":
                budget(len(line["stations"]) > 5, findings, loc, "use at most five intermediate stations")
                if (line["from"] not in order or line["to"] not in order or
                        order.index(line["from"]) >= order.index(line["to"])):
                    error(findings, "T2", loc, "attach to two main stations in left-to-right order")
        unique(listed, findings, "lines.stations")
        if set(listed) != set(ids):
            error(findings, "T2", "stations", "each station must occur in one route")
    elif form == "layers":
        layers = [layer["id"] for layer in data["layers"]]
        unique(layers, findings, "layers")
        budget(len(layers) > 5, findings, "layers", "use at most five layers")
        for i, layer in enumerate(layers):
            budget(sum(n["layer"] == layer for n in nodes) > 5, findings,
                   "layers[{}]".format(i), "use at most five nodes in a layer")
        for i, node in enumerate(nodes):
            if node["layer"] not in layers:
                error(findings, "T2", "nodes[{}].layer".format(i), "layer reference is missing")
        numbers = []
        for i, link in enumerate(data["links"]):
            loc = "links[{}]".format(i)
            evidence(link, loc, findings)
            if link["from"] not in ids or link["to"] not in ids:
                error(findings, "T2", loc, "node reference is missing")
                continue
            if link["from"] == link["to"]:
                error(findings, "T2", loc, "link must join two distinct nodes")
            a, b = ids[link["from"]], ids[link["to"]]
            crossing = a["layer"] != b["layer"]
            if crossing:
                if "n" not in link or "note" not in link:
                    error(findings, "T1", loc, "number and explain the boundary crossing")
                else:
                    numbers.append(link["n"])
            elif "n" in link or "note" in link:
                error(findings, "T1", loc, "number only boundary crossings")
            if link["kind"] in ("main", "aux") and (a["kind"] == "store" or b["kind"] == "store"):
                error(findings, "T1", loc, "use read or write for a link touching a store")
            elif ((link["kind"] == "write" and b["kind"] != "store") or
                    (link["kind"] == "read" and a["kind"] != "store")):
                error(findings, "T1", loc, "write into a store; read out of a store")
        unique(numbers, findings, "links.n")
        budget(len(numbers) > 7, findings, "links", "use at most seven numbered connections")
    else:
        groups = {group["title"]: len(group["rows"]) for group in data["groups"]}
        unique([group["title"] for group in data["groups"]], findings, "groups")
        budget(len(nodes) > 12, findings, "groups", "use at most 12 rows")
        for i, group in enumerate(data["groups"]):
            for j, row in enumerate(group["rows"]):
                for side in ("writers", "readers"):
                    loc = "groups[{}].rows[{}].{}".format(i, j, side)
                    if not row[side]:
                        error(findings, "T5", loc, "show a labelled gap when no name is known")
                    budget(len(row[side]) > 3, findings, loc, "use at most three names in a cell")
        unique([c["label"] for c in data.get("counts", [])], findings, "counts")
        for i, count in enumerate(data.get("counts", [])):
            if groups.get(count["label"]) != count["n"]:
                error(findings, "T1", "counts[{}]".format(i), "match a group's title and row count")
    if form != "route" and "asof" not in data:
        error(findings, "T12", "asof", "date the state of the system (YYYY-MM-DD)", "warn")


# Drawing records the same geometry used by the lint. The order of the SVG
# elements is independent of the order in which the layout is calculated.
class Figure:
    def __init__(self, data, width):
        self.data, self.width, self.height = data, width, 0
        self.behind, self.lines, self.boxes, self.labels = [], [], [], []
        self.texts, self.segments = [], []
        self.node_bounds, self.annotation_bounds = [], []
        self.used_kinds, self.used_marks, self.used_lines = set(), set(), set()
        self.text(28, 34, data["title"], 20, "title", weight=700, limit=width - 56)
        if "asof" in data:
            self.text(width - 28, 56, "As of " + data["asof"], 11, "asof", anchor="end")

    def text(self, x, y, value, size, where, anchor="start", mono=False,
             weight=400, limit=None, backing=False):
        if not value:
            return
        width = text_width(value, size)
        if mono:
            width = max(width, len(value) * size * 0.6)
        left = x - width / 2 if anchor == "middle" else x - width if anchor == "end" else x
        rect = (left, y - size, left + width, y + size * 0.2)
        self.texts.append((rect, limit, where))
        if backing:
            self.labels.append('<rect x="{}" y="{}" width="{}" height="{}" fill="{}"/>'.format(
                left - 3, y - size - 2, width + 6, size * 1.2 + 4, WHITE))
        family = "monospace" if mono else "IBM Plex Sans KR,Noto Sans KR,Malgun Gothic,sans-serif"
        self.labels.append('<text x="{}" y="{}" font-family="{}" font-size="{}" font-weight="{}" '
                           'fill="{}" text-anchor="{}">{}</text>'.format(
                               x, y, family, size, weight, INK, anchor, escape(value)))

    def rect(self, x, y, w, h, fill, stroke, sw=1.5, dash="", rx=0, background=False):
        target = self.behind if background else self.boxes
        target.append('<rect x="{}" y="{}" width="{}" height="{}" rx="{}" fill="{}" stroke="{}" '
                      'stroke-width="{}" stroke-dasharray="{}"/>'.format(x, y, w, h, rx, fill, stroke, sw, dash or "none"))

    def shape(self, x, y, w, h, kind, key=False, missing=False):
        fill, stroke = GAP if missing else KINDS[kind]
        if key:
            stroke = KEY
        sw, dash = (4 if key else 2 if kind == "llm" else 1.5), ("2 3" if missing else "6 4" if kind == "grade" else "none")
        attrs = 'fill="{}" stroke="{}" stroke-width="{}" stroke-dasharray="{}"'.format(fill, stroke, sw, dash)
        if kind == "doc":
            path = "M {0} {1} H {2} V {3} Q {4} {5} {0} {3} Z".format(x, y, x+w, y+h-7, x+w/2, y+h+7)
        elif kind == "store":
            path = "M {0} {1} A {2} 8 0 0 1 {3} {1} V {4} A {2} 8 0 0 1 {0} {4} Z".format(
                x, y+8, w/2, x+w, y+h-8)
        elif kind == "decide":
            path = "M {} {} L {} {} L {} {} L {} {} Z".format(
                x+w/2, y, x+w, y+h/2, x+w/2, y+h, x, y+h/2)
        else:
            path = None
        if path:
            self.boxes.append('<path d="{}" {}/>'.format(path, attrs))
            if kind == "store":
                self.boxes.append('<path d="M {} {} A {} 8 0 0 0 {} {}" fill="none" stroke="{}" stroke-width="{}"/>'.format(
                    x, y+8, w/2, x+w, y+8, stroke, sw))
        else:
            self.rect(x, y, w, h, fill, stroke, sw, dash, h/2 if kind == "term" else 0)
            if kind == "llm":
                self.rect(x+5, y+5, w-10, h-10, "none", stroke, 1.5, dash)

    def node(self, bounds, node, where, number=None):
        x, y, w, h = bounds
        kind, missing = node["kind"], gap(node)
        self.used_kinds.add(kind)
        for mark, used in (("key", node.get("key")), ("gap", missing), ("outside", node.get("outside"))):
            if used:
                self.used_marks.add(mark)
        if node.get("outside"):
            self.rect(x-5, y-5, w+10, h+10, "none", MUTED, 1.5, "6 4", rx=3)
        pad = 7 if node.get("outside") else 2
        self.node_bounds.append(((x-pad, y-pad, x+w+pad, y+h+pad), where))
        self.shape(x, y, w, h, kind, node.get("key", False), missing)
        lines = [(node["label"], 14, False, 700), (node["sub"], 11, True, 400)]
        if number is not None:
            lines.insert(0, (str(number), 12, False, 700))
        if self.data["form"] == "layers":
            lines.append((node["role"], 12, False, 400))
        chips = node.get("chips", []) if self.data["form"] == "layers" else []
        if chips:
            lines.append(("", 11, False, 400))
        top = y + (h - len(lines)*19)/2
        for j, (value, size, mono, weight) in enumerate(lines):
            baseline = top + 15 + 19*j
            limit = w - 20
            if kind == "decide":
                # The label must fit inside the narrowest part of the diamond.
                distance = max(abs(baseline-size-y-h/2), abs(baseline+size*0.2-y-h/2))
                limit = w * (1 - 2*distance/h) - 12
            if not value and chips:
                # Equal-width chips keep their baselines aligned. The text
                # checks reject a chip that needs more room than its share.
                chip_width = max(1, (limit-4*(len(chips)-1))/len(chips))
                left = x+w/2-(chip_width*len(chips)+4*(len(chips)-1))/2
                for k, chip in enumerate(chips):
                    chip_x = left+k*(chip_width+4)
                    self.rect(chip_x, baseline-12, chip_width, 16, WHITE, GAP[1], sw=1, rx=3)
                    self.text(chip_x+chip_width/2, baseline, chip, 11,
                              where+".chips[{}]".format(k), "middle", limit=chip_width-6)
                continue
            self.text(x+w/2, baseline, value, size, where+".text[{}]".format(j),
                      "middle", mono, weight, limit)

    def line(self, points, kind, where, arrow=False, missing=False, legend=False):
        stroke, sw, dash = LINES[kind]
        if missing:
            dash = "4 2 1 2" if dash else "2 3"
        if not legend:
            self.used_lines.add((kind, missing))
            segments = [(a, b, where, sw) for a, b in zip(points, points[1:]) if a != b]
            # Break the earlier track at a crossing so it cannot be
            # mistaken for a station or a junction.
            for a, b, _, _ in segments:
                for c, d, other, other_sw in self.segments:
                    t = crossing(a, b, c, d) if where != other else None
                    if t is not None:
                        self.bridge(a, b, t, max(sw, other_sw))
                        self.used_marks.add("crossing")
            self.segments.extend(segments)
        coords = " ".join("{},{}".format(x, y) for x, y in points)
        self.lines.append('<polyline points="{}" fill="none" stroke="{}" stroke-width="{}" '
                          'stroke-dasharray="{}" stroke-linejoin="round"{} />'.format(
                              coords, stroke, sw, dash or "none",
                              ' marker-end="url(#arrow-{})"'.format(kind) if arrow else ""))

    def bridge(self, a, b, t, sw):
        dx, dy = b[0]-a[0], b[1]-a[1]
        half = 9/math.hypot(dx, dy)
        lo, hi = max(0, t-half), min(1, t+half)
        self.lines.append('<line x1="{}" y1="{}" x2="{}" y2="{}" stroke="{}" stroke-width="{}" '
                          'stroke-linecap="round"/>'.format(
                              a[0]+lo*dx, a[1]+lo*dy, a[0]+hi*dx, a[1]+hi*dy, WHITE, sw+8))

    def annotation(self, points, value, where):
        """Prefer a label beside a segment, never covering the segment itself."""
        if not value:
            return
        width = text_width(value, 12)
        candidates = []
        for a, b in sorted(zip(points, points[1:]), key=lambda p: -math.hypot(
                p[1][0]-p[0][0], p[1][1]-p[0][1])):
            x, y = (a[0]+b[0])/2, (a[1]+b[1])/2
            if a[1] == b[1]:
                candidates.extend([(x, y-8), (x, y+20)])
            else:
                candidates.extend([(x+width/2+9, y+4), (x-width/2-9, y+4)])
        for x, y in candidates:
            rect = (x-width/2, y-12, x+width/2, y+2.4)
            backing = (rect[0]-3, rect[1]-2, rect[2]+3, rect[3]+2)
            if (rect[0] > 24 and rect[2] < self.width-24 and rect[1] > 66 and
                    not any(rects_intersect(backing, node) for node, _ in self.node_bounds) and
                    not any(rects_intersect(backing, other) for other, _, _ in self.texts) and
                    not any(intersects(a, b, rect, sw/2+3) for a, b, _, sw in self.segments)):
                break
        else:
            x, y = candidates[0]
        self.annotation_bounds.append(((x-width/2-3, y-14, x+width/2+3, y+4.4), where))
        self.text(x, y, value, 12, where, "middle", weight=700, backing=True)

    def legend(self, y):
        entries = []
        words = {"term": "Start or end", "doc": "Document", "store": "Store", "proc": "Process",
                 "decide": "Decision", "llm": "LLM", "grade": "Grading"}
        entries.extend(("kind", k, words[k]) for k in KINDS if k in self.used_kinds)
        entries.extend(("mark", k, label) for k, label in (
            ("key", "Key step"), ("gap", "Missing evidence"), ("crossing", "Crossing, not a junction"),
            ("outside", "Outside service")) if k in self.used_marks)
        entries.extend(("line", (k, missing), label + (" (unverified)" if missing else "")) for k, label in (
            ("main", "Main / pass"), ("branch", "Branch"), ("fallback", "Fallback"),
            ("aux", "Auxiliary"), ("write", "Write"), ("read", "Read"))
            for missing in (False, True) if (k, missing) in self.used_lines)
        self.text(28, y, "Legend", 14, "legend heading", weight=700)
        columns = max(1, min(5, int((self.width-56)//186)))
        for i, (kind, key, label) in enumerate(entries):
            x, cy = 28 + (i % columns)*186, y+24+(i//columns)*32
            if kind == "line":
                key, missing = key
                points = [(x, cy), (x+32, cy)]
                if key == "branch":
                    points = [(x, cy-8), (x+8, cy), (x+32, cy)]
                self.line(points, key, "legend", missing=missing, legend=True)
            elif kind == "mark" and key == "crossing":
                self.line([(x+16, cy-10), (x+16, cy+10)], "main", "legend", legend=True)
                a, b = (x, cy), (x+32, cy)
                self.bridge(a, b, 0.5, 1.5)
                self.line([a, b], "main", "legend", legend=True)
            elif kind == "mark" and key == "outside":
                self.rect(x, cy-9, 32, 18, "none", MUTED, dash="6 4")
            else:
                self.shape(x, cy-10, 32, 20, key if kind == "kind" else "proc",
                           kind == "mark" and key == "key", kind == "mark" and key == "gap")
            self.text(x+43, cy+4, label, 12, "legend {}".format(i), limit=139)
        self.height = y+24+math.ceil(len(entries)/columns)*32+16

    def svg(self):
        defs = "".join('<marker id="arrow-{}" viewBox="0 0 10 10" refX="9" refY="5" '
                       'markerWidth="5" markerHeight="5" orient="auto" markerUnits="strokeWidth">'
                       '<path d="M0 0 L10 5 L0 10 Z" fill="{}"/></marker>'.format(k, LINES[k][0])
                       for k in LINES if any(line == k for line, _ in self.used_lines))
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                'role="img" aria-labelledby="title desc"><title id="title">{title}</title>'
                '<desc id="desc">{caption}</desc><defs>{defs}</defs>'
                '<rect width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>\n').format(
                    w=self.width, h=self.height, title=escape(self.data["title"]),
                    caption=escape(self.data["caption"]), defs=defs,
                    body="".join(self.behind+self.lines+self.boxes+self.labels))


def overlaps(a, b):
    # Allow 5% width/height measurement uncertainty.
    dx = min(a[2], b[2]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[1], b[1])
    return dx > min(a[2]-a[0], b[2]-b[0])*0.05 and dy > min(a[3]-a[1], b[3]-b[1])*0.05


def rects_intersect(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def intersects(a, b, rect, pad=0):
    """Clip a segment to a rectangle (including diagonal segments)."""
    low, high = 0.0, 1.0
    for origin, end, lo, hi in zip(a, b, rect[:2], rect[2:]):
        delta = end-origin
        lo, hi = lo-pad, hi+pad
        if delta == 0:
            if not lo <= origin <= hi:
                return False
            continue
        t1, t2 = sorted(((lo-origin)/delta, (hi-origin)/delta))
        low, high = max(low, t1), min(high, t2)
        if low > high:
            return False
    return True


def crossing(a, b, c, d):
    """Return where two different tracks intersect, excluding shared ends."""
    rx, ry = b[0]-a[0], b[1]-a[1]
    sx, sy = d[0]-c[0], d[1]-c[1]
    cross = rx*sy-ry*sx
    if cross == 0:
        return None
    qx, qy = c[0]-a[0], c[1]-a[1]
    t, u = (qx*sy-qy*sx)/cross, (qx*ry-qy*rx)/cross
    if 0 <= t <= 1 and 0 <= u <= 1 and not (t in (0, 1) and u in (0, 1)):
        return t
    return None


def geometry(fig, findings):
    annotations = {where for _, where in fig.annotation_bounds}
    for backing, where in fig.annotation_bounds:
        for rect, name in fig.node_bounds:
            if rects_intersect(backing, rect):
                error(findings, "T8", where, "line label covers {}; shorten it or split the figure".format(name))
        for other, _, name in fig.texts:
            if name != where and rects_intersect(backing, other):
                error(findings, "T10", where, "line label backing covers {}; shorten or move the label".format(name))
        for a, b, name, sw in fig.segments:
            if intersects(a, b, backing, sw/2):
                error(findings, "T11", name, "line crosses the backing of {}; move the label or reroute the line".format(where))
    for i, (rect, limit, where) in enumerate(fig.texts):
        if limit is not None and rect[2]-rect[0] > limit*1.05:
            error(findings, "T8", where, "text exceeds its box; shorten or split the label")
        if rect[0] < 0 or rect[1] < 0 or rect[2] > fig.width or rect[3] > fig.height:
            error(findings, "T9", where, "text leaves the figure; shorten or split it")
        for other, _, name in fig.texts[i+1:]:
            if overlaps(rect, other):
                error(findings, "T10", where, "text overlaps {}; shorten or move the label".format(name))
        for a, b, name, sw in (fig.segments if where not in annotations else ()):
            # Trim the estimated glyph box by 5% on its sides.
            dx, dy = (rect[2]-rect[0])*0.025, (rect[3]-rect[1])*0.025
            if intersects(a, b, (rect[0]+dx, rect[1]+dy, rect[2]-dx, rect[3]-dy), sw/2):
                error(findings, "T11", name, "line crosses {}; move the label or reroute the line".format(where))


def edge(bounds, side, offset=0, kind=None):
    x, y, w, h = bounds
    # A diamond has sloping top/bottom edges. Multiple links can attach to
    # different points on those edges, rather than hiding each other.
    slope = abs(offset)*h/w if kind == "decide" else 0
    return {"left": (x, y+h/2), "right": (x+w, y+h/2),
            "top": (x+w/2+offset, y+slope), "bottom": (x+w/2+offset, y+h-slope)}[side]


def station_centers(start, end, count, blockers):
    """Place branch stations clear of the vertical risers of lower routes.

    Use the symmetric placement if possible; then fit into the available
    intervals, preserving the order and minimum spacing. The caller adds
    main-route space if the intervals cannot hold all the stations.
    """
    left, right, clear, spacing = start+182, end-182, 140, 286
    if left > right:
        return None
    intervals = [(left, right)]
    for x in sorted(blockers):
        pieces = []
        for lo, hi in intervals:
            if lo <= min(hi, x-clear):
                pieces.append((lo, min(hi, x-clear)))
            if max(lo, x+clear) <= hi:
                pieces.append((max(lo, x+clear), hi))
        intervals = pieces
    ideal = [start+(end-start)*j/(count+1) for j in range(1, count+1)]

    def fit_after(x, remaining):
        for _ in range(remaining):
            choices = [max(lo, x+spacing) for lo, hi in intervals if max(lo, x+spacing) <= hi]
            if not choices:
                return False
            x = min(choices)
        return True

    placed = []
    for j, target in enumerate(ideal):
        minimum = placed[-1]+spacing if placed else left
        choices = []
        for lo, hi in intervals:
            lo = max(lo, minimum)
            if lo > hi:
                continue
            # Try the equally spaced position first, then the earliest
            # possible position to retain space for later stations.
            choices.extend((min(hi, max(lo, target)), lo))
        for candidate in sorted(set(choices), key=lambda x: (abs(x-target), x)):
            if fit_after(candidate, count-j-1):
                placed.append(candidate)
                break
        else:
            return None
    return placed


def route(data):
    stations = {n["id"]: n for n in data["stations"]}
    main = next(line for line in data["lines"] if line["kind"] == "main")
    order = main["stations"]
    # Put a nested branch above the route that encloses it. Its risers
    # then end before reaching the longer route's station row.
    branches = sorted((line for line in data["lines"] if line["kind"] != "main"),
                      key=lambda line: order.index(line["to"])-order.index(line["from"]))
    # Reserve enough main-route distance for each branch's stations and turns.
    centers = [160 + i*286 for i in range(len(order))]
    main_label_at = next((s for s in order[:-1] if any(b["from"] == s for b in branches)), order[0])
    label_width = text_width(main.get("label", ""), 12)
    if 0 < label_width <= 120:
        # A short label belongs at the junction it describes, not at an
        # unrelated, wider gap. Give that gap enough space for the backing.
        j = order.index(main_label_at)
        boundary = 10*sum(stations[s].get("outside", False) for s in order[j:j+2])
        extra = max(0, 248+label_width+16+boundary-(centers[j+1]-centers[j]))
        for i in range(j+1, len(centers)):
            centers[i] += extra
    for line in branches:
        a, b = order.index(line["from"]), order.index(line["to"])
        need = (len(line["stations"])+1)*286
        extra = max(0, need-(centers[b]-centers[a]))
        for i in range(a+1, len(centers)):
            centers[i] += extra*min(i-a, b-a)/(b-a)
    transfers = Counter(end for line in branches for end in (line["from"], line["to"]))
    incidents = {s: int(i > 0)+int(i < len(order)-1)+transfers[s] for i, s in enumerate(order)}
    offsets = {}
    attachments = defaultdict(list)
    for i, line in enumerate(branches):
        for side in ("from", "to"):
            attachments[line[side]].append((side, i, line["id"]))
    for station, ends in attachments.items():
        # Arrivals from the left use left ports; departures to the right
        # use right ports. At each side the longest path goes outside the
        # shorter one, so a shared station's turns do not cross.
        ends.sort(key=lambda end: (0, end[1]) if end[0] == "to" else (1, -end[1]))
        for j, (side, _, line_id) in enumerate(ends):
            offsets[line_id, side] = (j-(transfers[station]-1)/2)*28

    def riser(line, side):
        return centers[order.index(line[side])]+offsets[line["id"], side]

    # There are at most three branches. If their risers obstruct the
    # symmetric placement, widen the main map until all lower-route risers
    # have clear space between the station boxes above.
    for _ in range(8):
        placements = []
        for i, line in enumerate(branches):
            blockers = [riser(other, side) for other in branches[i+1:] for side in ("from", "to")]
            placed = station_centers(riser(line, "from"), riser(line, "to"), len(line["stations"]), blockers)
            if placed is None:
                break
            placements.append(placed)
        if len(placements) == len(branches):
            break
        centers = [160+(x-160)*1.35 for x in centers]
    else:
        raise LayoutError("branches need more space; split the main route and its detail routes")

    fig = Figure(data, max(680, math.ceil(centers[-1]+160)))
    bounds, numbers = {}, {}

    def place(station, x, y):
        # A diamond has a wider silhouette to keep its labels inside.
        wide = stations[station]["kind"] == "decide" or incidents.get(station, 0) >= 3
        w, h = (248, 126) if wide else (208, 98)
        bounds[station] = (x-w/2, y-h/2, w, h)
        numbers[station] = len(numbers)+1

    for station, x in zip(order, centers):
        place(station, x, 148)
    paths = []
    for i, line in enumerate([main]+branches):
        loc = "lines[{}]".format(data["lines"].index(line))
        ids = line["stations"]
        if line is not main:
            y = 148+(i*214)
            for station, x in zip(ids, placements[i-1]):
                place(station, x, y)
            start = edge(bounds[line["from"]], "bottom", offsets[line["id"], "from"], stations[line["from"]]["kind"])
            end = edge(bounds[line["to"]], "bottom", offsets[line["id"], "to"], stations[line["to"]]["kind"])
            # The turns have equal horizontal and vertical displacement (45°).
            first = edge(bounds[ids[0]], "left")
            last = edge(bounds[ids[-1]], "right")
            incoming = [start, (start[0], y-42), (start[0]+42, y), first]
            outgoing = [last, (end[0]-42, y), (end[0], y-42), end]
            fig.line(incoming, line["kind"], loc, missing=gap(line))
            fig.line(outgoing, line["kind"], loc, missing=gap(line))
            paths.append((incoming, line, loc))
        # Put the main route label at the first branch junction when there
        # is one; otherwise put it on the first segment.
        for a, b in zip(ids, ids[1:]):
            points = [edge(bounds[a], "right"), edge(bounds[b], "left")]
            fig.line(points, line["kind"], loc, missing=gap(line))
            if line is main and a == main_label_at:
                paths.append((points, line, loc))
    for i, (station, box) in enumerate(bounds.items()):
        fig.node(box, stations[station], "stations[{}]".format(list(stations).index(station)), numbers[station])
    for points, line, where in paths:
        fig.annotation(points, line.get("label", ""), where+".label")
    fig.legend(148+len(branches)*214+110)
    return fig


def layers(data):
    layers = data["layers"]
    level = {item["id"]: i for i, item in enumerate(layers)}
    nodes = data["nodes"]
    per_level = [[n for n in nodes if n["layer"] == item["id"]] for item in layers]
    links = data["links"]
    coords, sides = {}, []
    loc = {node["id"]: level[node["layer"]] for node in nodes}
    tracks = defaultdict(list)
    for i, link in enumerate(links):
        a, b = loc[link["from"]], loc[link["to"]]
        # Gap index is the layer immediately above a gap.
        ga, gb = (a, b-1) if a < b else (a-1, b) if a > b else (a, a)
        sides.append((ga, gb, "bottom" if a <= b else "top", "top" if a < b else "bottom"))
        for g in {ga, gb}:
            tracks[g].append(i)
    # All corridors lie outside the layer bands. Long links take their own
    # outer vertical track, so no link travels through a node in another band.
    band_width = max(760, 216+max(map(len, per_level))*264)
    width = band_width+56+len(links)*28
    fig = Figure(data, width)
    y = 80
    gap_y = {}
    for index, (layer, members) in enumerate(zip(layers, per_level)):
        fig.rect(28, y, band_width, 166, KINDS["proc"][0], GAP[1], background=True, rx=4)
        fig.text(44, y+33, layer["label"], 14, "layers[{}].label".format(index), weight=700, limit=154)
        fig.text(44, y+54, layer["sub"], 11, "layers[{}].sub".format(index), mono=True, limit=154)
        for j, node in enumerate(members):
            # All nodes in a band have the same usable silhouette.
            w = 228 if node["kind"] != "decide" else 248
            coords[node["id"]] = (216+j*264+(248-w)/2, y+18, w, 130)
        gap_y[index] = y+166
        y += 166+max(70, 40+len(tracks[index])*46)
    # At one column in a gap, both neighbouring layers share the riser
    # positions. Separate distinct links, even when their nodes differ.
    requests = defaultdict(list)
    for i, link in enumerate(links):
        for node, g in ((link["from"], sides[i][0]), (link["to"], sides[i][1])):
            box = coords[node]
            group = requests[g, box[0]+box[2]/2]
            if i not in group:
                group.append(i)

    def port(node, side, g, link_index):
        box = coords[node]
        group = requests[g, box[0]+box[2]/2]
        n = len(group)
        offset = (group.index(link_index)-(n-1)/2)*min(22, 188/n)
        node_kind = next(n["kind"] for n in nodes if n["id"] == node)
        return edge(box, side, offset, node_kind)

    paths = []
    for i, link in enumerate(links):
        ga, gb, sa, sb = sides[i]
        a, b = port(link["from"], sa, ga, i), port(link["to"], sb, gb, i)
        ya = gap_y[ga]+30+46*tracks[ga].index(i)
        yb = gap_y[gb]+30+46*tracks[gb].index(i)
        points = [a, (a[0], ya)]
        if ga != gb:
            corridor = band_width+48+i*28
            points += [(corridor, ya), (corridor, yb)]
        points += [(b[0], yb), b]
        fig.line(points, link["kind"], "links[{}]".format(i), arrow=True, missing=gap(link))
        paths.append(points)
    for i, node in enumerate(nodes):
        fig.node(coords[node["id"]], node, "nodes[{}]".format(i))
    for i, link in enumerate(links):
        label = " · ".join(str(link[k]) for k in ("n", "gate", "label") if k in link)
        fig.annotation(paths[i], label, "links[{}].label".format(i))
    numbered = sorted((link for link in links if "n" in link), key=lambda link: link["n"])
    if numbered:
        fig.text(28, y+10, "Boundary crossings", 14, "notes heading", weight=700)
        y += 34
        for i, link in enumerate(numbered):
            fig.text(28, y, "{}  {}".format(link["n"], link["note"]), 12, "notes[{}]".format(i), limit=width-56)
            y += 23
    fig.legend(y+22)
    return fig


def matrix(data):
    width = 1060
    fig = Figure(data, width)
    y = 80
    if data.get("counts"):
        groups = {group["title"]: len(group["rows"]) for group in data["groups"]}
        total = sum(groups.values())
        for i, count in enumerate(data["counts"]):
            n = groups[count["label"]]
            fig.text(28, y+14, count["label"], 12, "counts[{}].label".format(i), limit=230)
            fig.rect(278, y, 550*n/total, 18, KINDS["proc"][0], KINDS["proc"][1], sw=1)
            fig.text(290+550*n/total, y+14, str(n), 12, "counts[{}].n".format(i))
            y += 28
        y += 14
    for x, label in ((174, "Writers"), (530, "Files and stores"), (886, "Readers")):
        fig.text(x, y+15, label, 14, "column "+label, "middle", weight=700)
    y += 40
    row_number = 0
    for i, group in enumerate(data["groups"]):
        fig.text(28, y+17, group["title"], 14, "groups[{}].title".format(i), weight=700, limit=width-56)
        y += 32
        for j, row in enumerate(group["rows"]):
            row_number += 1
            where = "groups[{}].rows[{}]".format(i, j)
            h = max(108, max(len(row["writers"]), len(row["readers"]))*43+18)
            fig.rect(28, y, width-56, h, "none", GAP[1], sw=1, background=True)
            item = (406, y+(h-96)/2, 248, 96)
            fig.node(item, row["item"], where+".item", row_number)
            for side, x, kind in (("writers", 58, "write"), ("readers", 770, "read")):
                names = row[side]
                for k, name in enumerate(names):
                    cy = y+h/2+(k-(len(names)-1)/2)*43
                    node = {"kind": "proc", "label": name} if isinstance(name, str) else {"kind": "proc", **name}
                    missing = gap(node)
                    fig.used_kinds.add("proc")
                    if missing:
                        fig.used_marks.add("gap")
                    fig.shape(x, cy-16, 232, 32, "proc", missing=missing)
                    fig.text(x+116, cy+5, node["label"], 14, "{}.{}[{}]".format(where, side, k),
                             "middle", limit=212)
                    target_y = y+h/2+(k-(len(names)-1)/2)*20
                    if side == "writers":
                        points = [(x+232, cy), (item[0]-56, cy), (item[0], target_y)]
                    else:
                        points = [(item[0]+item[2], target_y), (x-56, cy), (x, cy)]
                    fig.line(points, kind, "{}.{}[{}]".format(where, side, k), arrow=True, missing=missing)
            y += h+12
        y += 10
    fig.legend(y+20)
    return fig


def evaluate(data):
    findings = []
    privacy(data, findings)
    schema(data, findings)
    if any(level == "error" for _, level, _ in findings):
        return findings, None
    semantics(data, findings)
    if any(level == "error" for _, level, _ in findings):
        return findings, None
    try:
        fig = {"route": route, "layers": layers, "matrix": matrix}[data["form"]](data)
    except LayoutError as exc:
        error(findings, "T3", "layout", str(exc))
        return findings, None
    geometry(fig, findings)
    return findings, fig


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
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", help="JSON spec")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", action="store_true", help="check without writing")
    modes.add_argument("-o", "--output", help="write the checked SVG to this path")
    args = parser.parse_args(argv)
    try:
        with open(args.spec, encoding="utf-8-sig") as handle:
            data = json.load(handle, object_pairs_hook=unique_object)
    except DuplicateFieldError:
        print("T1 error: duplicate JSON field; keep one value per field")
        return 1
    except (OSError, ValueError, RecursionError):
        print("Cannot read the JSON spec; check the path and JSON syntax.")
        return 2
    try:
        findings, fig = evaluate(data)
    except RecursionError:
        print("T1 error: spec is too deeply nested; use the documented fields")
        return 1
    for code, level, message in findings:
        print("{} {}: {}".format(code, level, message))
    print("{} findings".format(len(findings)))
    if any(level == "error" for _, level, _ in findings):
        return 1
    if args.output:
        try:
            write_svg(args.output, fig.svg())
        except OutputPathError:
            print("Cannot write the requested SVG: symbolic link or reparse point in output path.")
            return 2
        except (OSError, ValueError):
            print("Cannot write the requested SVG.")
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
