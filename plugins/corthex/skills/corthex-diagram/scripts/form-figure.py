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
    "focus": ("#212529", 4.5, ""), "quiet": ("#777c82", 2, ""),
}
# The sticker colours encode who acts; the line styles encode what moves.
# Quiet-state text is not made transparent.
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
EXAMPLE_FIELDS = {"example": lambda v: True,
                  "alternative": lambda v: isinstance(v, str) and
                  all(not line or string(line) for line in v.strip().splitlines())}
MARKS = {"key": boolean, "gap": boolean, "outside": boolean,
         "verified": choice("command", "document", "assumed"),
         "actor_role": choice(*ROLES), **EXAMPLE_FIELDS}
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
                "system", "actors", "side", "row", "flows", "actor", "direction", "async",
                "steps", "step", "lang", "actor_role", "summary",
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
    required = {"form": choice("route", "layers", "matrix", "context"), "title": string, "caption": string}
    optional = {"asof": valid_date, "public_names": array(string), "lang": choice("en", "ko")}
    if not isinstance(data, dict) or not required["form"](data.get("form")):
        record(data, "spec", findings, required, optional)
        return
    form = data["form"]
    required.update({
        "route": {"stations": OBJECTS, "lines": OBJECTS},
        "layers": {"layers": OBJECTS, "nodes": OBJECTS, "links": array(lambda v: isinstance(v, dict))},
        "matrix": {"groups": OBJECTS},
        "context": {"system": lambda v: isinstance(v, dict), "actors": OBJECTS, "flows": OBJECTS},
    }[form])
    if form == "matrix":
        optional["counts"] = array(lambda v: isinstance(v, dict))
    if form == "context":
        optional.update(lang=choice("en", "ko"), summary=string)
    record(data, "spec", findings, required, optional)
    if any(code == "T1" and level == "error" for code, level, _ in findings):
        return
    if form == "context":
        record(data["system"], "system", findings, {"label": string},
               dict(EXAMPLE_FIELDS, sub=string, steps=array(lambda v: isinstance(v, dict))))
        steps = data["system"].get("steps", [])
        if isinstance(steps, list):
            for i, step in enumerate(steps):
                record(step, "system.steps[{}]".format(i), findings,
                       {"id": identifier, "label": string, "role": choice(*ROLES)}, EXAMPLE_FIELDS)
        for i, actor in enumerate(data["actors"]):
            record(actor, "actors[{}]".format(i), findings,
                   {"id": identifier, "label": string, "sub": string, "role": choice(*ROLES),
                    "side": choice("in", "out"), "row": lambda v: integer(v) and v > 0},
                   dict(EXAMPLE_FIELDS, verified=MARKS["verified"], gap=boolean))
        for i, flow in enumerate(data["flows"]):
            record(flow, "flows[{}]".format(i), findings,
                   {"id": identifier, "actor": identifier, "direction": choice("in", "out"), "label": string},
                   {**EXAMPLE_FIELDS, "async": boolean, "step": identifier, "note": string,
                    "verified": MARKS["verified"], "gap": boolean})
    elif form == "route":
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
                            record(name, pos, findings, {"label": string},
                                   {"gap": lambda v: v is True, "actor_role": choice(*ROLES)})
                            if "gap" not in name and "actor_role" not in name:
                                error(findings, "T1", pos, "supply an actor_role or a labelled gap")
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


def example_items(data):
    form = data["form"]
    if form == "context":
        system = data["system"]
        yield "system", system
        for name, items in (("system.steps", system.get("steps", [])), ("actors", data["actors"]),
                            ("flows", data["flows"])):
            for i, item in enumerate(items):
                yield "{}[{}]".format(name, i), item
    elif form in ("route", "layers"):
        name = "stations" if form == "route" else "nodes"
        for i, item in enumerate(data[name]):
            yield "{}[{}]".format(name, i), item
    else:
        for i, group in enumerate(data["groups"]):
            for j, row in enumerate(group["rows"]):
                yield "groups[{}].rows[{}].item".format(i, j), row["item"]


def semantics(data, findings):
    form = data["form"]
    if form == "context":
        return context_semantics(data, findings)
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


def context_semantics(data, findings):
    actors, flows = data["actors"], data["flows"]
    steps = data["system"].get("steps", [])
    budget(len(actors) > 6 or any(a["row"] > 3 for a in actors), findings,
           "actors", "use at most three aligned rows per side")
    budget(len(steps) > 4, findings, "system.steps", "name at most four high-level capabilities")
    budget(len(flows) > 11, findings, "flows", "use at most eleven directed exchanges and a recap")
    unique([a["id"] for a in actors], findings, "actors")
    unique([(a["side"], a["row"]) for a in actors], findings, "actors.side/row")
    unique([s["id"] for s in steps], findings, "system.steps")
    unique([f["id"] for f in flows], findings, "flows")
    unique([(f["actor"], f["direction"]) for f in flows], findings, "flows.actor/direction")
    ids = {a["id"] for a in actors}
    step_ids = {s["id"] for s in steps}
    for i, actor in enumerate(actors):
        where = "actors[{}]".format(i)
        evidence(actor, where, findings)
        if not any(f["actor"] == actor["id"] and f["direction"] == actor["side"] for f in flows):
            error(findings, "T2", where, "place a sender on the left or a receiver on the right; name its primary exchange")
    for i, flow in enumerate(flows):
        where = "flows[{}]".format(i)
        evidence(flow, where, findings)
        if flow["actor"] not in ids or ("step" in flow and flow["step"] not in step_ids):
            error(findings, "T2", where, "unknown actor or capability")


# Drawing records the same geometry used by the lint. The order of the SVG
# elements is independent of the order in which the layout is calculated.
class Figure:
    def __init__(self, data, width, title_size=20, background=WHITE, title_x=28, title_y=None):
        self.data, self.width, self.height = data, width, 0
        self.background = background
        self.behind, self.lines, self.boxes, self.labels = [], [], [], []
        self.texts, self.segments = [], []
        self.node_bounds, self.annotation_bounds = [], []
        self.used_kinds, self.used_marks, self.used_lines = set(), set(), set()
        self.example_notes = []
        self.text(title_x, title_y or 14+title_size, data["title"], title_size, "title", weight=700,
                  limit=width - title_x*2)
        if "asof" in data:
            self.text(width - 28, 56, "As of " + data["asof"], 11, "asof", anchor="end")

    def text(self, x, y, value, size, where, anchor="start", mono=False,
             weight=400, limit=None, backing=False, fill=INK):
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
        family = "monospace" if mono else "IBM Plex Sans KR,Noto Sans KR,Noto Sans CJK KR,Malgun Gothic,sans-serif"
        self.labels.append('<text x="{}" y="{}" font-family="{}" font-size="{}" font-weight="{}" '
                           'fill="{}" text-anchor="{}">{}</text>'.format(
                               x, y, family, size, weight, fill, anchor, escape(value)))

    def example_label(self, item):
        label = item["label"]
        suffix = " (예시)" if self.data.get("lang") == "ko" else " (example)"
        if item.get("example") is True and not label.rstrip().endswith(suffix):
            return label.rstrip() + suffix
        return label

    def add_example_notes(self):
        prefix = "다른 방식" if self.data.get("lang") == "ko" else "Alternative"
        for where, item in example_items(self.data):
            alternative = item.get("alternative", "").strip()
            if item.get("example") is True and len(alternative.splitlines()) == 1:
                note = "{} ({}): {}".format(item["label"], prefix, alternative)
                self.example_notes.append((where, note))
        if self.data["form"] == "context":
            if len(self.example_notes) > 3:
                raise LayoutError("use up to three example notes per context figure; split the figure")
            for i, (where, note) in enumerate(self.example_notes):
                self.text(420, 783+i*23, note, 19, where+".alternative", limit=self.width-448)
        else:
            for where, note in self.example_notes:
                self.text(28, self.height+12, note, 12, where+".alternative", limit=self.width-56)
                self.height += 26

    def rect(self, x, y, w, h, fill, stroke, sw=1.5, dash="", rx=0, background=False, decoration=False):
        target = self.behind if background else self.boxes
        target.append('<rect x="{}" y="{}" width="{}" height="{}" rx="{}" fill="{}" stroke="{}" '
                      'stroke-width="{}" stroke-dasharray="{}"{}/>'.format(
                          x, y, w, h, rx, fill, stroke, sw, dash or "none",
                          ' data-diagram-decoration="true"' if background or decoration else ""))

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
            self.boxes.append('<path d="{}" {} data-diagram-box="{} {} {} {}"/>'.format(path, attrs, x,y,x+w,y+h))
            if kind == "store":
                self.boxes.append('<path d="M {} {} A {} 8 0 0 0 {} {}" fill="none" stroke="{}" stroke-width="{}" data-diagram-decoration="true"/>'.format(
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
        lines = [(self.example_label(node), 14, False, 700), (node["sub"], 11, True, 400)]
        if number is not None:
            lines.insert(0, (str(number), 12, False, 700))
        if self.data["form"] == "layers":
            lines.append((node["role"], 12, False, 400))
        chips = node.get("chips", []) if self.data["form"] == "layers" else []
        if chips:
            lines.append(("", 11, False, 400))
        role = node.get("actor_role")
        if role:
            lines.append(("", 11, False, 700))
        top = y + (h - len(lines)*19)/2
        for j, (value, size, mono, weight) in enumerate(lines):
            baseline = top + 15 + 19*j
            limit = w - 20
            if kind == "decide":
                # The label must fit inside the narrowest part of the diamond.
                distance = max(abs(baseline-size-y-h/2), abs(baseline+size*0.2-y-h/2))
                limit = w * (1 - 2*distance/h) - 12
            if role and j == len(lines)-1:
                word = ROLES[role][int(self.data.get("lang") == "ko")]
                colour, ink = ROLES[role][2:]
                badge_w = text_width(word, 11)+14
                self.rect(x+w/2-badge_w/2, baseline-12, badge_w, 16, colour, "none", rx=3)
                self.text(x+w/2, baseline, word, 11, where+".actor_role", "middle",
                          weight=700, limit=limit-12, fill=ink)
                continue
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

    def line(self, points, kind, where, arrow=False, missing=False, legend=False, asynchronous=False):
        stroke, sw, dash = LINES[kind]
        marker, head = "", ""
        if asynchronous:
            dash = "10 7"
        if missing:
            dash = "4 2 1 2" if dash else "2 3"
        if not legend:
            self.used_lines.add((kind, missing))
            segments = [(a, b, where, sw) for a, b in zip(points, points[1:]) if a != b]
            self.segments.extend(segments)
            if arrow and segments:
                (x0, y0), (x, y), _, _ = segments[-1]
                dx, dy = x-x0, y-y0
                length = math.hypot(dx, dy)
                inset = min(5, length/2)
                # End the shaft midway under the head. Fit short heads to
                # the final leg so they clear the preceding bend.
                points = [segments[0][0]] + [segment[1] for segment in segments[:-1]]
                points.append((x-inset*dx/length, y-inset*dy/length))
                if length >= 10:
                    marker = ' marker-end="url(#arrow-{})"'.format(kind)
                else:
                    head = ('<polygon points="{},{} {},{} {},{}" fill="{}" data-diagram-decoration="true"/>'
                            .format(x, y, x0-dy/2, y0+dx/2, x0+dy/2, y0-dx/2, stroke))
        coords = " ".join("{},{}".format(x, y) for x, y in points)
        self.lines.append('<polyline points="{}" fill="none" stroke="{}" stroke-width="{}" '
                          'stroke-dasharray="{}" stroke-linejoin="miter"{}{} />'.format(
                              coords, stroke, sw, dash or "none", marker,
                              ' data-diagram-decoration="true"' if legend else ' data-diagram-edge="true"')+head)

    def annotation(self, points, value, where):
        """Prefer a label beside a segment, never covering the segment itself."""
        if not value:
            return
        width = text_width(value, 12)
        candidates = []
        segments = [(a, b) for a, b in zip(points, points[1:]) if a != b]
        if not segments:
            raise LayoutError("labelled connector has no visible segment; separate its endpoints")
        horizontal = [(a, b) for a, b in segments if a[1] == b[1]]
        for a, b in sorted(horizontal or segments, key=lambda p: -math.hypot(
                p[1][0]-p[0][0], p[1][1]-p[0][1])):
            x, y = (a[0]+b[0])/2, (a[1]+b[1])/2
            if a[1] == b[1]:
                candidates.append((x, y-8))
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
            ("key", "Key step"), ("gap", "Missing evidence"),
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
                    points = [(x, cy-8), (x+8, cy-8), (x+8, cy), (x+32, cy)]
                self.line(points, key, "legend", missing=missing, legend=True)
            elif kind == "mark" and key == "outside":
                self.rect(x, cy-9, 32, 18, "none", MUTED, dash="6 4")
            else:
                self.shape(x, cy-10, 32, 20, key if kind == "kind" else "proc",
                           kind == "mark" and key == "key", kind == "mark" and key == "gap")
            self.text(x+43, cy+4, label, 12, "legend {}".format(i), limit=139)
        self.height = y+24+math.ceil(len(entries)/columns)*32+16

    def svg(self):
        defs = "".join('<marker id="arrow-{}" viewBox="0 0 10 10" refX="5" refY="5" '
                       'markerWidth="10" markerHeight="10" orient="auto" markerUnits="userSpaceOnUse">'
                       '<path d="M0 0 L10 5 L0 10 Z" fill="{}"/></marker>'.format(k, LINES[k][0])
                       for k in LINES if any(line == k for line, _ in self.used_lines))
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                'role="img" aria-labelledby="title desc"><title id="title">{title}</title>'
                '<desc id="desc">{caption}</desc><defs>{defs}</defs>'
                '<rect width="{w}" height="{h}" fill="{background}" data-diagram-decoration="true"/>{body}</svg>\n').format(
                    w=self.width, h=self.height, title=escape(self.data["title"]),
                    caption=escape(" ".join([self.data["caption"], *(note for _, note in self.example_notes)])),
                    defs=defs,
                    background=self.background,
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
    """Tracks may meet only at a shared end; collinear overlaps also fail."""
    rx, ry = b[0]-a[0], b[1]-a[1]
    sx, sy = d[0]-c[0], d[1]-c[1]
    cross = rx*sy-ry*sx
    if cross == 0:
        if (c[0]-a[0])*ry != (c[1]-a[1])*rx:
            return False
        i = 0 if rx else 1
        return min(max(a[i], b[i]), max(c[i], d[i])) > max(min(a[i], b[i]), min(c[i], d[i]))
    qx, qy = c[0]-a[0], c[1]-a[1]
    t, u = (qx*sy-qy*sx)/cross, (qx*ry-qy*rx)/cross
    return 0 <= t <= 1 and 0 <= u <= 1 and not (t in (0, 1) and u in (0, 1))


def geometry(fig, findings):
    for i, (a, b, name, _) in enumerate(fig.segments):
        if a[0] != b[0] and a[1] != b[1]:
            error(findings, "T13", name, "diagonal connector; use horizontal and vertical segments")
        for c, d, other, _ in fig.segments[:i]:
            if crossing(a, b, c, d):
                error(findings, "T13", name, "connector crosses or overlaps {}; reroute or split the figure".format(other))
        for rect, where in fig.node_bounds:
            # Endpoints enter the padded bounding rectangle of their own
            # shape. A track passing across a third box has neither endpoint
            # there. The rendered SVG check also inspects the actual routes.
            if (not any(rect[0] <= p[0] <= rect[2] and rect[1] <= p[1] <= rect[3] for p in (a,b))
                    and intersects(a, b, rect)):
                error(findings, "T13", name, "connector crosses {}; move the box or reroute".format(where))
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
            # Square turns keep every branch on its own row.
            first = edge(bounds[ids[0]], "left")
            last = edge(bounds[ids[-1]], "right")
            incoming = [start, (start[0], y), first]
            outgoing = [last, (end[0], y), end]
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
    fig.add_example_notes()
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
    fig.add_example_notes()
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
                    word = node.get("actor_role")
                    if word:
                        role, fill, ink = ROLES[word][int(data.get("lang") == "ko")], *ROLES[word][2:]
                        badge_w = max(52, text_width(role, 11)+14)
                        fig.rect(x+224-badge_w, cy-9, badge_w, 18, fill, "none", rx=3)
                        fig.text(x+224-badge_w/2, cy+4, role, 11,
                                 "{}.{}[{}].actor_role".format(where, side, k), "middle", fill=ink, weight=700)
                        fig.text(x+10, cy+5, node["label"], 14, "{}.{}[{}]".format(where, side, k),
                                 limit=204-badge_w)
                    else:
                        fig.text(x+116, cy+5, node["label"], 14, "{}.{}[{}]".format(where, side, k),
                                 "middle", limit=212)
                    target_y = y+h/2+(k-(len(names)-1)/2)*20
                    if side == "writers":
                        turn = item[0]-56
                        points = [(x+232, cy), (turn, cy), (turn, target_y), (item[0], target_y)]
                    else:
                        turn = x-56
                        points = [(item[0]+item[2], target_y), (turn, target_y), (turn, cy), (x, cy)]
                    fig.line(points, kind, "{}.{}[{}]".format(where, side, k), arrow=True, missing=missing)
            y += h+12
        y += 10
    fig.legend(y+20)
    fig.add_example_notes()
    return fig


def context(data, focus=None):
    """One layout for the complete context map and every presentation frame."""
    ko = data.get("lang", "en") == "ko"
    words = ("입력", "출력", "비동기") if ko else ("Inputs", "Outputs", "Asynchronous")
    paper, muted, quiet = "#f5f3ef", "#62676d", "#777c82"
    fig = Figure(data, 1600, title_size=40, background=paper, title_x=80, title_y=85)
    fig.height = 900
    # Keep the default title outside the system boundary, same in all frames.
    system = data["system"]
    actors = {a["id"]: a for a in data["actors"]}
    flows = data["flows"]
    all_on = focus is None
    active_actor = None if all_on else focus["actor"]
    active_step = None if all_on else focus.get("step")
    left, right = 80, 1220
    system_x, system_r = 600, 1000
    rows = (300, 480, 660)

    def sticker(x, y, role, hot, where, w=94):
        en, kr, colour, ink = ROLES[role]
        if not hot:
            colour, ink = QUIET_ROLES[role]
        fig.rect(x, y, w, 32, colour, "none", rx=4)
        fig.text(x+w/2, y+22, kr if ko else en, 17, where, "middle", weight=700, limit=w-10, fill=ink)

    fig.text(left+150, 168, words[0], 23, "column.in", "middle", weight=700)
    fig.text(right+150, 168, words[1], 23, "column.out", "middle", weight=700)
    # A black-box context diagram ends connections at the system boundary.
    # Optional capability bars are not separate external endpoints.
    fig.rect(system_x, 184, 400, 566, WHITE, INK, 4, rx=16)
    fig.node_bounds.append(((system_x,184,system_r,750),"system"))
    sticker(system_r-112, 200, "system", True, "system.role")
    fig.text(800, 272, fig.example_label(system), 34, "system.label", "middle", weight=700, limit=356)
    fig.text(800, 303, system.get("sub", ""), 20, "system.sub", "middle", limit=356, fill=muted)
    steps = system.get("steps", [])
    for i, step in enumerate(steps):
        y = 330+i*100
        hot = all_on or step["id"] == active_step
        fig.rect(625, y, 350, 72, "#faf9f6" if hot else "#f6f6f6", INK if hot else quiet,
                 2.5 if hot else 1, rx=8)
        sticker(852, y+20, step["role"], hot, "system.steps[{}].role".format(i), w=108)
        fig.text(644, y+44, fig.example_label(step), 24, "system.steps[{}].label".format(i),
                 weight=700, limit=198, fill=INK if hot else muted)

    for i, actor in enumerate(data["actors"]):
        where = "actors[{}]".format(i)
        x = left if actor["side"] == "in" else right
        cy = rows[actor["row"]-1]
        y = cy-70
        hot = all_on or actor["id"] == active_actor
        role = actor["role"]
        outline = INK if hot else quiet
        dash = "3 5" if gap(actor) else ""
        fig.rect(x, y, 300, 140, WHITE if hot else "#f9f9f8", outline, 3 if hot else 1.5, dash, rx=10)
        fig.rect(x+4, y+12, 7, 116, ROLES[role][2] if hot else "#c9cace", "none", rx=2, decoration=True)
        fig.node_bounds.append(((x,y,x+300,y+140),where))
        sticker(x+187, y+10, role, hot, where+".role", w=101)
        fig.text(x+22, y+77, fig.example_label(actor), 27, where+".label", weight=700, limit=258,
                 fill=INK if hot else muted)
        fig.text(x+22, y+108, actor["sub"], 19, where+".sub", limit=258, fill=muted)

    counts = Counter(f["actor"] for f in flows)
    for i, flow in enumerate(flows):
        actor = actors[flow["actor"]]
        side, direction = actor["side"], flow["direction"]
        # Upper line is the primary direction. Lower line is the return;
        # both labels go above their own line, never between text and a box.
        cy = rows[actor["row"]-1]
        y = cy if counts[flow["actor"]] == 1 else cy+(-28 if direction == side else 28)
        if side == "in":
            lo, hi = left+303, system_x-4
        else:
            lo, hi = system_r+4, right-3
        a, b = (lo, hi) if side == direction else (hi, lo)
        hot = all_on or flow["id"] == focus["id"]
        where = "flows[{}]".format(i)
        fig.line([(a,y),(b,y)], "focus" if hot else "quiet", where, arrow=True,
                 missing=gap(flow), asynchronous=flow.get("async", False))
        fig.text((lo+hi)/2, y-12, fig.example_label(flow), 22, where+".label", "middle",
                 weight=700 if hot else 500, limit=hi-lo-18, fill=INK if hot else muted)

    if any(f.get("async") for f in flows):
        fig.line([(80, 794), (132, 794)], "focus", "legend.async", legend=True, asynchronous=True)
        fig.text(146, 800, words[2], 20, "legend.async.label", fill=muted)
    if any(gap(a) for a in data["actors"]) or any(gap(f) for f in flows):
        fig.text(80, 832, "점선: 확인 필요" if ko else "Dotted: unverified", 18, "legend.evidence", fill=muted)
    note = data.get("summary", "") if all_on else focus.get("note", "")
    if note:
        fig.text(800, 858, note, 24, "summary", "middle", weight=700, limit=1440)
    fig.add_example_notes()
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
    for where, item in example_items(data):
        if "example" in item and type(item["example"]) is not bool:
            error(findings, "T14", where, "use a boolean example flag", "warn")
        elif item.get("example") is True and len(item.get("alternative", "").strip().splitlines()) != 1:
            error(findings, "T14", where, "give the example a one-line alternative", "warn")
        elif "alternative" in item and item.get("example") is not True:
            error(findings, "T14", where, "set example to true to show the alternative", "warn")
    try:
        fig = {"route": route, "layers": layers, "matrix": matrix, "context": context}[data["form"]](data)
    except LayoutError as exc:
        error(findings, "T3", "layout", str(exc))
        return findings, None
    geometry(fig, findings)
    if data["form"] == "context":
        # Only the note changes size across frames; the routes and all
        # locations are identical. Check every frame, not just the recap.
        for i, focus in enumerate(data["flows"]):
            frame_findings = []
            geometry(context(data, focus), frame_findings)
            for code, level, message in frame_findings:
                if (code,level,message) not in findings:
                    error(findings, code, "frame {}".format(i+1), message, level)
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
    frames = parser.add_mutually_exclusive_group()
    frames.add_argument("--step", type=int, help="context only: one numbered exchange, followed by the recap")
    frames.add_argument("--steps", action="store_true", help="context only: write one SVG per exchange and the recap")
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
    if args.step is not None or args.steps:
        if data["form"] != "context" or not args.output:
            parser.error("--step and --steps require a context spec and -o")
        if args.step is not None and not 1 <= args.step <= len(data["flows"])+1:
            parser.error("--step must be an exchange number or the final recap number")
    if args.output:
        written, total = 0, 1
        try:
            if args.steps:
                path = Path(args.output)
                outputs = [path.with_name("{}-{}{}".format(path.stem, i+1, path.suffix))
                           for i in range(len(data["flows"])+1)]
                total = len(outputs)
                for output in outputs:
                    checked_output(output)
                for output, focus in zip(outputs, data["flows"]+[None]):
                    write_svg(output, context(data, focus).svg())
                    written += 1
            elif args.step is not None and args.step <= len(data["flows"]):
                write_svg(args.output, context(data, data["flows"][args.step-1]).svg())
            else:
                write_svg(args.output, fig.svg())
        except OutputPathError:
            print("Cannot write the requested SVG: symbolic link or reparse point in output path ({} of {} outputs written).".format(written,total))
            return 2
        except (OSError, ValueError):
            print("Cannot write the requested SVG ({} of {} outputs written).".format(written,total))
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
