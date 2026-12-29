#!/usr/bin/env python3
"""Check Mermaid flowchart source and SVG connector geometry.

Reads `.mmd` and `.mermaid` files whole, the ```mermaid blocks of other files
such as Markdown, and standard input for `-`. Prints one summary line per
flowchart and one line per finding:

    <file>:<line>: <rule> <error|warn>: <message>

Reads rendered .svg files as well: connector segments, node bounds and
estimated text bounds. It is a geometry lint, not an SVG renderer.
Exit status: 0 when no error was found, 1 when an error was found, 2 when a
file could not be read. Other diagram types are named and skipped. A flowchart
with `%% grammar: structure` draws a structure, not a flow: only its syntax,
Korean line breaks, colours and routing settings are checked.

It only reads: it changes no file and sends nothing.
"""

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET

GRAMMAR_VERSION = "6"
ORTHOGONAL_CURVES = {"linear", "step", "stepBefore", "stepAfter"}

KINDS = {  # box kind -> Mermaid shapes that draw it
    "term": {"stadium", "terminal", "pill"},
    "doc": {"doc", "document"},
    "store": {"cyl", "cylinder", "db", "database", "das", "lin-cyl", "h-cyl", "horizontal-cylinder"},
    "proc": {"rect", "proc", "process", "rectangle"},
    "decide": {"diam", "diamond", "decision", "question"},
    "llm": {"fr-rect", "framed-rectangle", "subproc", "subprocess", "subroutine"},
    "grade": {"rect", "proc", "process", "rectangle"},
}
HINTS = {
    "term": "`@{ shape: stadium }` or `id([text])`",
    "doc": "`@{ shape: doc }`",
    "store": "`@{ shape: cyl }` or `id[(text)]`",
    "proc": "`@{ shape: rect }` or `id[text]`",
    "decide": "`@{ shape: diam }` or `id{text}`",
    "llm": "`@{ shape: fr-rect }` or `id[[text]]`",
    "grade": "`@{ shape: rect }` or `id[text]`",
}
MODIFIERS = {"key", "gap", "ghost"}
LINES = {"write", "read", "pass", "gradeLine"}
LINE_ARROW = {"write": "thick", "read": "thick", "pass": "normal", "gradeLine": "dotted"}
ARROW_FORM = {"thick": "==>", "normal": "-->", "dotted": "-.->"}
LEGEND_TITLES = {"legend", "범례"}
GAP_NOTES = ("not in the source", "원문에 없음", "원문에 따로 없음")
WRAP_DEFAULT = 120
MAX_TAGS = 3
NAMED_COLOURS = {
    "black": "000000", "white": "ffffff", "gray": "808080", "grey": "808080", "silver": "c0c0c0",
    "lightgray": "d3d3d3", "lightgrey": "d3d3d3", "darkgray": "a9a9a9", "darkgrey": "a9a9a9",
    "dimgray": "696969", "dimgrey": "696969", "red": "ff0000", "maroon": "800000", "orange": "ffa500",
    "yellow": "ffff00", "olive": "808000", "lime": "00ff00", "green": "008000", "aqua": "00ffff",
    "cyan": "00ffff", "teal": "008080", "blue": "0000ff", "navy": "000080", "fuchsia": "ff00ff",
    "magenta": "ff00ff", "purple": "800080",
}
NO_FILL = {"none", "transparent"}
CJK_RE = re.compile("[\u1100-\u11ff\u3040-\u30ff\u3130-\u318f\u3400-\u9fff\uac00-\ud7a3]")

# Classic node syntax, longest openers first.
BRACKETS = [
    ("(((", ")))", "dbl-circ"), ("([", "])", "stadium"), ("[(", ")]", "cyl"),
    ("[[", "]]", "fr-rect"), ("((", "))", "circle"), ("{{", "}}", "hex"),
    ("[/", "/]", "lean-r"), ("[\\", "\\]", "lean-l"), ("[/", "\\]", "trap-b"),
    ("[\\", "/]", "trap-t"), ("{", "}", "diam"), ("(", ")", "rounded"),
    ("[", "]", "rect"), (">", "]", "odd"),
]
ID = r"\w[\w-]*"
ARROW = r"<?(?:-{2,}|={2,}|-\.+-|-\.|~{3,})[>ox]?"
EDGE_RE = re.compile(r"(?:(" + ID + r")@)?(" + ARROW + r")(?:\s*\|([^|]*)\|)?")
OPEN_LABEL = {"--": r"-{2,}[>ox]?", "==": r"={2,}[>ox]?", "-.": r"\.-+[>ox]?"}
FLOWCHART_RE = re.compile(r"^\s*(?:flowchart|graph)\b", re.M)
DIAGRAM_RE = re.compile(r"^\s*([A-Za-z][\w-]*)", re.M)


def read_blocks(path, text):
    """Return (first line number, source) for each Mermaid block in a file."""
    if path == "-" or path.lower().endswith((".mmd", ".mermaid")):
        return [(1, text)]
    blocks = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r"\s*(`{3,}|~{3,})\s*mermaid\s*$", lines[i])
        if not m:
            i += 1
            continue
        fence, start, body = m.group(1), i + 2, []
        i += 1
        while i < len(lines) and not re.match(r"\s*" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*$", lines[i]):
            body.append(lines[i])
            i += 1
        blocks.append((start, "\n".join(body)))
        i += 1
    return blocks


def label_width(text):
    """Rough width in px at Mermaid's default font, calibrated on Mermaid 12.1 renders."""
    width = 0.0
    for ch in re.sub(r"<[^>]+>", "", text):
        if CJK_RE.match(ch):
            width += 16
        elif ch == " ":
            width += 4
        else:
            width += 8.5
    return width


def split_top(text, seps):
    """Split text at characters in seps that are outside quotes and brackets."""
    parts, buf, depth, quote = [], [], 0, False
    for ch in text:
        if quote:
            buf.append(ch)
            quote = ch != '"'
            continue
        if ch == '"':
            quote = True
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif depth == 0 and ch in seps:
            parts.append("".join(buf))
            buf = []
            continue
        buf.append(ch)
    parts.append("".join(buf))
    return parts


def arrow_family(arrow):
    if "~" in arrow:
        return "invisible"
    if "=" in arrow:
        return "thick"
    if "." in arrow:
        return "dotted"
    return "normal"


def split_chain(text):
    """Split one statement into node texts and edges: [node, edge, node, ...]."""
    parts, buf, i, depth, quote = [], [], 0, 0, False
    while i < len(text):
        ch = text[i]
        if quote:
            buf.append(ch)
            quote = ch != '"'
            i += 1
            continue
        if ch == '"':
            quote = True
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif depth == 0:
            m = EDGE_RE.match(text, i)
            if m and (m.group(1) is None or i == 0 or text[i - 1] in " \t)]}"):
                eid, arrow, label = m.group(1), m.group(2), m.group(3)
                end = m.end()
                if arrow in OPEN_LABEL and m.group(3) is None:
                    close = re.compile(r"\s+(" + OPEN_LABEL[arrow] + r")(?=\s|$|\w)")
                    c = close.search(text, end)
                    if c:
                        label, arrow, end = text[end:c.start()].strip(), arrow + c.group(1), c.end()
                if len(arrow) >= 3:
                    parts.append("".join(buf))
                    parts.append({"id": eid, "arrow": arrow, "label": (label or "").strip()})
                    buf = []
                    i = end
                    continue
        buf.append(ch)
        i += 1
    parts.append("".join(buf))
    return parts


def parse_node(token):
    """Return (id, shape or None, label or None, inline class or None) for one node text."""
    token = token.strip()
    m = re.match(r"(" + ID + r")\s*@\{(.*)\}\s*(:::\s*([\w-]+))?\s*$", token, re.S)
    if m:
        body = m.group(2)
        shape = re.search(r"\bshape:\s*\"?([\w-]+)", body)
        label = re.search(r"\blabel:\s*\"((?:[^\"\\]|\\.)*)\"", body) or re.search(r"\blabel:\s*([^,}]+)", body)
        return (m.group(1), shape.group(1) if shape else "rect", label.group(1).strip() if label else None,
                m.group(4), bool(m.group(3)))
    m = re.match(r"(" + ID + r")(.*?)(?::::\s*([\w-]+))?\s*$", token, re.S)
    if not m:
        return None
    nid, rest, cls = m.group(1), m.group(2).strip(), m.group(3)
    if not rest:
        return (nid, None, None, cls, False)
    for opener, closer, shape in BRACKETS:
        if rest.startswith(opener) and rest.endswith(closer) and len(rest) >= len(opener) + len(closer):
            inner = rest[len(opener):len(rest) - len(closer)].strip()
            if len(inner) >= 2 and inner[0] == '"' and inner[-1] == '"':
                inner = inner[1:-1]
            return (nid, shape, inner, cls, False)
    return (nid, None, None, cls, False)


def statements(src):
    """Yield (line number, statement) pairs with comments removed."""
    for no, raw in enumerate(src.splitlines(), 1):
        line = raw.strip()
        if line.startswith("%%"):
            continue
        line = re.sub(r"\s%%.*$", "", line)
        for part in split_top(line, ";"):
            part = part.strip()
            if part:
                yield no, part


def parse(src):
    diagram = {"nodes": {}, "edges": [], "classes": {}, "classdefs": {}, "styles": {},
               "subgraphs": [], "legend": set(), "wrap": WRAP_DEFAULT, "legend_below": False,
               "errors": [], "unread": [], "structure": False, "first": 1}
    front = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", src, re.S)
    offset = 0
    if front:
        offset = src[:front.end()].count("\n")
        src = src[front.end():]
    width = re.search(r"wrappingWidth\"?\s*:\s*(\d+)", (front.group(1) if front else "") + src[:2000])
    if width:
        diagram["wrap"] = min(WRAP_DEFAULT, int(width.group(1)))
    diagram["legend_below"] = bool(re.search(r"%%\s*legend\s*:\s*below", src, re.I))
    diagram["structure"] = bool(re.search(r"%%\s*grammar\s*:\s*structure", src, re.I))
    nodes, classes = diagram["nodes"], diagram["classes"]
    stack = []
    seen_header = False
    in_description = False
    for no, line in statements(src):
        no += offset
        if not seen_header:
            seen_header = True
            diagram["first"] = no
            if FLOWCHART_RE.match(line):
                continue
        if in_description:  # the lines of a multi-line `accDescr { ... }`
            in_description = "}" not in line
            continue
        if re.match(r"accDescr\s*\{", line):
            in_description = "}" not in line.split("{", 1)[1]
            continue
        word = line.split()[0]
        if word in ("direction", "linkStyle", "click", "accTitle", "accDescr") or line.startswith(("accTitle:", "accDescr")):
            continue
        if word == "subgraph":
            m = re.match(r"subgraph\s+(" + ID + r")?\s*(?:\[\s*\"?(.*?)\"?\s*\])?\s*$", line)
            sid = m.group(1) if m and m.group(1) else line[len("subgraph"):].strip().strip('"')
            title = (m.group(2) if m and m.group(2) else sid).strip().strip('"')
            diagram["subgraphs"].append({"id": sid, "title": title, "line": no})
            stack.append(sid.lower() in LEGEND_TITLES or title.strip().lower() in LEGEND_TITLES)
            continue
        if line == "end":
            if stack:
                stack.pop()
            continue
        if word == "classDef":
            parts = line.split(None, 2)
            props = {}
            if len(parts) > 2:
                for prop in parts[2].split(","):
                    if ":" in prop:
                        key, value = prop.split(":", 1)
                        props[key.strip()] = value.strip()
            for name in parts[1].split(","):
                diagram["classdefs"][name.strip()] = {"props": props, "line": no}
            continue
        if word == "class":
            parts = line.split(None, 2)
            if len(parts) == 3:
                for ident in parts[1].split(","):
                    for cls in parts[2].split(","):
                        classes.setdefault(ident.strip(), set()).add(cls.strip())
            continue
        if word == "style":
            parts = line.split(None, 2)
            if len(parts) == 3:
                props = dict(p.split(":", 1) for p in parts[2].split(",") if ":" in p)
                diagram["styles"][parts[1]] = {"props": {k.strip(): v.strip() for k, v in props.items()}, "line": no}
            continue
        if re.match(ID + r"\s*@\{", line) and not re.search(r"\b(shape|label)\s*:", line) and not re.search(ARROW, line.split("}", 1)[-1]):
            continue  # line properties such as e1@{ animate: true }
        if re.search(r"@\{[^}]*\}\s*:::", line):
            diagram["errors"].append((no, "`@{ ... }:::class` does not parse in Mermaid 12; put the class on a `class` line"))
        in_legend = any(stack)
        parts = split_chain(line)
        previous = None
        unread = False
        for index, part in enumerate(parts):
            if isinstance(part, dict):
                continue
            current = []
            for token in split_top(part, "&"):
                if not token.strip():
                    continue
                node = parse_node(token)
                if node is None:
                    continue
                nid, shape, label, cls, _ = node
                entry = nodes.setdefault(nid, {"shape": None, "label": None, "line": no})
                if shape is not None:
                    entry["shape"], entry["label"], entry["line"] = shape, label, no
                if cls:
                    classes.setdefault(nid, set()).add(cls)
                if in_legend:
                    diagram["legend"].add(nid)
                current.append(nid)
            if previous is not None and index >= 2 and isinstance(parts[index - 1], dict):
                edge = parts[index - 1]
                for src_id in previous:
                    for dst_id in current:
                        diagram["edges"].append({"id": edge["id"], "src": src_id, "dst": dst_id, "arrow": edge["arrow"],
                                                 "family": arrow_family(edge["arrow"]), "label": edge["label"], "line": no,
                                                 "legend": in_legend})
            if current:
                previous = current
            elif part.strip():
                unread = True
        if unread:
            diagram["unread"].append((no, "the lint could not read this statement, so its boxes and lines are not "
                                          "checked; check that it renders"))
    subgraph_ids = {s["id"] for s in diagram["subgraphs"]}
    for sid in subgraph_ids:
        if sid in nodes and nodes[sid]["shape"] is None:
            del nodes[sid]
    for entry in nodes.values():
        if entry["shape"] is None:
            entry["shape"], entry["label"] = "rect", entry["label"]
    return diagram


def hex_rgb(value):
    """An RGB triple for a hex or basic named CSS colour, or None for anything else."""
    value = (value or "").replace("!important", "").strip().lower()
    value = NAMED_COLOURS.get(value, value).lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", value):
        return None
    return [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def contrast(a, b):
    def luminance(rgb):
        rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def tags_of(label):
    return re.findall(r"^\s*\[([^\]]+)\]", label or "")


def routing_findings(src, edges):
    """Source setting only: even linear/step can yield a bad target render."""
    if not any(e["family"] != "invisible" for e in edges):
        return []
    out, global_curves = [], []
    front = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", src, re.S)

    def values(body):
        return re.findall(r"""\bcurve["']?\s*:\s*["']?([\w-]+)""", body)

    if front:
        # The documented YAML block (or inline map) for flowchart config.
        lines = [re.sub(r"\s*#.*$", "", line) for line in front.group(1).splitlines()]
        config_indent = None
        for i, line in enumerate(lines):
            config = re.match(r"(\s*)config\s*:\s*(.*)$", line)
            if config:
                config_indent = len(config[1])
                for body in re.findall(r"""\bflowchart["']?\s*:\s*\{([^{}]*)\}""", config[2]):
                    global_curves.extend(values(body))
                continue
            if not line.strip():
                continue
            if config_indent is not None and len(line)-len(line.lstrip()) <= config_indent:
                config_indent = None
            match = re.match(r"(\s*)flowchart\s*:\s*(.*)$", line)
            if match and config_indent is not None:
                indent = len(match[1])
                global_curves.extend(values(match[2]))
                for item in lines[i+1:]:
                    if item.strip() and len(item)-len(item.lstrip()) <= indent:
                        break
                    global_curves.extend(values(item))
    for directive in re.finditer(r"%%\{\s*init\s*:(.*?)\}%%", src, re.S):
        for body in re.findall(r"""\bflowchart["']?\s*:\s*\{([^{}]*)\}""", directive[1]):
            global_curves.extend(values(body))
    if not global_curves:
        out.append((1, "G13", "error", "set flowchart.curve to step, stepBefore, stepAfter or linear; check the rendered SVG"))
    elif any(curve not in ORTHOGONAL_CURVES for curve in global_curves):
        out.append((1, "G13", "error", "curved flowchart routing; use a straight or step curve setting"))
    for no, statement in statements(src[front.end():] if front else src):
        overrides = []
        if statement.startswith("linkStyle "):
            overrides += re.findall(r"\binterpolate\s*:?[ \t]*([\w-]+)", statement)
        match = re.match(ID + r"\s*@\{(.*)\}\s*$", statement)
        if match and not re.search(r"\b(?:shape|label)\s*:", match[1]):
            overrides += values(match[1])
        if any(curve not in ORTHOGONAL_CURVES for curve in overrides):
            out.append((no+(src[:front.end()].count("\n") if front else 0), "G13", "error",
                        "edge overrides the straight/step setting with a curve"))
    return out


def check(src, wrap=None):
    """Return (findings, boxes, lines); each finding is (line, rule, severity, message)."""
    d = parse(src)
    if wrap is not None:
        d["wrap"] = wrap
    out = [(no, "G0", "error", msg) for no, msg in d["errors"]]
    out += [(no, "G0", "warn", msg) for no, msg in d["unread"]]
    nodes, classes, edges = d["nodes"], d["classes"], d["edges"]
    out += routing_findings(src, edges)
    ghosts = {nid for nid in nodes if "ghost" in classes.get(nid, set()) or nid in d["legend"]}
    kind_of = {}
    for nid, node in nodes.items():
        if nid in ghosts:
            continue
        cls = classes.get(nid, set())
        label = node["label"] or ""
        for part in re.split(r"<br\s*/?>", label):
            width = label_width(part)
            if CJK_RE.search(part) and width > d["wrap"] - 5:
                out.append((node["line"], "G6", "warn", "label line '{}' of {} is about {:.0f}px; Mermaid breaks Korean "
                            "lines near {}px, even inside a word; break it with <br/> between words or shorten it".format(
                                part.strip(), nid, width, d["wrap"])))
        if d["structure"]:
            continue
        if "gap" in cls and not any(note in label.lower() for note in GAP_NOTES):
            out.append((node["line"], "G11", "warn", "box {} is marked not in the source; say so in its label, "
                        "such as '(not in the source)'".format(nid)))
        kinds = sorted(c for c in cls if c in KINDS)
        if len(kinds) != 1:
            have = ", ".join(sorted(cls)) or "none"
            out.append((node["line"], "G1", "error", "box {} needs exactly one kind class of {}; it has {}. A diagram of "
                        "a structure rather than a flow says `%% grammar: structure`".format(
                            nid, ", ".join(sorted(KINDS)), have)))
            continue
        kind = kinds[0]
        kind_of[nid] = kind
        if node["shape"] not in KINDS[kind]:
            out.append((node["line"], "G2", "error", "box {} is {} but drawn as '{}'; draw it with {}".format(
                nid, kind, node["shape"], HINTS[kind])))
    if d["structure"]:
        out += colour_findings(d)
        out.sort(key=lambda f: (f[0], f[1]))
        return out, len([n for n in nodes if n not in ghosts]), len([e for e in edges if e["family"] != "invisible"])
    flow = [e for e in edges if not e["legend"] and e["src"] not in ghosts and e["dst"] not in ghosts
            and e["family"] != "invisible"]
    for e in flow:
        e["kind"] = next((c for c in sorted(classes.get(e["id"] or "", ())) if c in LINES), None)
    unclassed = []
    for e in flow:
        s, t = kind_of.get(e["src"]), kind_of.get(e["dst"])
        if s is None or t is None:
            continue
        name = "{}->{}".format(e["src"], e["dst"])
        want = "write" if t == "store" else "read" if s == "store" else None
        if want and e["kind"] != want:
            out.append((e["line"], "G3", "error", "line {} touches a store, so it is a '{}' line; it is '{}'".format(
                name, want, e["kind"] or "unmarked")))
        elif not want and e["kind"] in ("write", "read"):
            out.append((e["line"], "G3", "error", "line {} is '{}' but touches no store".format(name, e["kind"])))
        elif t == "grade" and e["kind"] != "gradeLine":
            out.append((e["line"], "G3", "warn", "line {} leads to a grading box, so it is a 'gradeLine'".format(name)))
        elif e["kind"] is None and not want:
            unclassed.append(name)
        if e["kind"] and LINE_ARROW[e["kind"]] != e["family"]:
            out.append((e["line"], "G10", "warn", "line {} is '{}', drawn '{}' in this grammar, but uses '{}'".format(
                name, e["kind"], ARROW_FORM[LINE_ARROW[e["kind"]]], e["arrow"])))
    if unclassed:
        shown = ", ".join(unclassed[:6]) + (" and {} more".format(len(unclassed) - 6) if len(unclassed) > 6 else "")
        out.append((d["first"], "G3", "warn", "{} line(s) have no line kind (write, read, pass, gradeLine): {}; give each "
                    "an ID such as `A e1@--> B` and a `class` line".format(len(unclassed), shown)))
    for nid, kind in kind_of.items():
        outgoing = [e for e in flow if e["src"] == nid]
        incoming = [e for e in flow if e["dst"] == nid]
        line = nodes[nid]["line"]
        if kind == "decide" and (len(outgoing) < 2 or any(not e["label"] for e in outgoing)):
            out.append((line, "G4", "error", "decision {} needs two or more branches, each labelled".format(nid)))
        if kind == "store" and incoming and not outgoing:
            out.append((line, "G9", "warn", "store {} is written but never read: is a read line missing?".format(nid)))
        if kind == "store" and outgoing and not incoming:
            out.append((line, "G9", "warn", "store {} is read but never written: is the step that fills it missing?".format(nid)))
        if kind in ("proc", "llm", "decide") and not outgoing:
            out.append((line, "G8", "warn", "{} {} has no outgoing line: where does its result go?".format(kind, nid)))
    used_kinds = set(kind_of.values())
    used_lines = {e["kind"] for e in flow if e["kind"]}
    used_tags = sorted({t for nid in kind_of for t in tags_of(nodes[nid]["label"])})
    used_marks = {c for nid in kind_of for c in classes.get(nid, set()) if c in ("key", "gap")}
    legend_nodes = [nid for nid in nodes if nid in d["legend"]]
    needs_legend = len(used_kinds) >= 3 or bool(used_lines - {"pass"}) or bool(used_tags) or bool(used_marks)
    if needs_legend and not d["legend_below"]:
        if not legend_nodes:
            out.append((d["first"], "G5", "warn", "no legend: add a subgraph titled Legend (or 범례) showing the kinds, lines "
                        "and tags used, or a legend table under the diagram with `%% legend: below` in the source"))
        else:
            legend_kinds = {c for nid in legend_nodes for c in classes.get(nid, set()) if c in KINDS}
            legend_lines = {c for e in edges if e["legend"] for c in classes.get(e["id"] or "", set()) if c in LINES}
            legend_text = " ".join(nodes[nid]["label"] or "" for nid in legend_nodes)
            missing = sorted(used_kinds - legend_kinds) + sorted(used_lines - legend_lines)
            missing += ["[{}]".format(t) for t in used_tags if "[{}]".format(t) not in legend_text]
            missing += [mark for mark in sorted(used_marks)
                        if not any(mark in classes.get(nid, set()) for nid in legend_nodes)]
            if missing:
                out.append((d["first"], "G5", "warn", "the legend does not show: {}".format(", ".join(missing))))
    if len(used_tags) > MAX_TAGS:
        out.append((d["first"], "G12", "warn", "{} tag kinds ({}); keep to {} or fewer".format(
            len(used_tags), ", ".join(used_tags), MAX_TAGS)))
    out += colour_findings(d)
    out.sort(key=lambda f: (f[0], f[1]))
    return out, len([n for n in nodes if n not in ghosts]), len(flow)


def colour_findings(d):
    """G7: every fill has a text colour, and the two have a contrast of at least 4.5:1."""
    out = []
    for where, table in (("classDef", d["classdefs"]), ("style", d["styles"])):
        for name, entry in sorted(table.items()):
            props = entry["props"]
            fill_value, color_value = props.get("fill"), props.get("color")
            if not fill_value or fill_value.strip().lower() in NO_FILL:
                continue
            if not color_value:
                out.append((entry["line"], "G7", "warn", "{} {} sets a fill but no text colour; a dark theme can make "
                            "the text light on this fill".format(where, name)))
                continue
            fill, color = hex_rgb(fill_value), hex_rgb(color_value)
            if fill is None or color is None:
                out.append((entry["line"], "G7", "warn", "{} {}: contrast not checked, because '{}' is not a hex or "
                            "basic named colour".format(where, name, fill_value if fill is None else color_value)))
            elif contrast(fill, color) < 4.5:
                out.append((entry["line"], "G7", "error", "{} {}: text contrast {:.1f}:1 is under 4.5:1".format(
                    where, name, contrast(fill, color))))
    return out


# SVG checks operate on the actual line coordinates, not Mermaid's source
# graph or its pre-routing points. Arrowhead triangles, box silhouettes,
# chart axes and legend decorations are not graph connectors.
EPS = 0.01
NUM = r"[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?"


def numbers(value):
    result = [float(n) for n in re.findall(NUM, value)]
    if not all(math.isfinite(n) for n in result) or re.sub(NUM + r"|[\s,]", "", value):
        raise ValueError
    return result


def transform(value):
    """Translate/scale (including diagonal SVG matrices); no silent rotation."""
    result = (1., 1., 0., 0.)
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", value):
        v = numbers(args)
        if name == "translate" and len(v) in (1, 2):
            local = (1, 1, v[0], v[1] if len(v) == 2 else 0)
        elif name == "scale" and len(v) in (1, 2):
            local = (v[0], v[-1], 0, 0)
        elif name == "matrix" and len(v) == 6 and not v[1] and not v[2]:
            local = (v[0], v[3], v[4], v[5])
        else:
            raise ValueError
        result = compose(result, local)
    if re.sub(r"\w+\s*\([^)]*\)|[\s,]", "", value):
        raise ValueError
    return result


def compose(a, b):
    return (a[0]*b[0], a[1]*b[1], a[2]+a[0]*b[2], a[3]+a[1]*b[3])


def point(p, tr):
    return (p[0]*tr[0]+tr[2], p[1]*tr[1]+tr[3])


def path_geometry(value, tr):
    """Return the square routing spine and the actual straight portions."""
    tokens = re.findall(NUM + r"|[A-Za-z]", value)
    if re.sub(NUM + r"|[A-Za-z\s,]", "", value):
        raise ValueError
    if any(len(t) == 1 and t in "CcSsTt" for t in tokens):
        raise CurvedPath
    i, command, here, start, parts = 0, "", (0., 0.), None, []
    while i < len(tokens):
        if tokens[i].isalpha():
            command = tokens[i]
            i += 1
        op = command.upper()
        if op == "Z":
            if start is None:
                raise ValueError
            parts.append((here, start, "L", ()))
            here, command = start, ""
            continue
        n = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "A": 7}.get(op)
        if not n or i+n > len(tokens) or (start is None and op != "M"):
            raise ValueError
        v = [float(t) for t in tokens[i:i+n]]
        if not all(math.isfinite(x) for x in v):
            raise ValueError
        if op == "A" and any(flag not in ("0", "1") for flag in tokens[i+3:i+5]):
            raise CurvedPath
        i += n
        rel = command.islower()
        x, y = here
        if op in ("M", "L", "Q", "A"):
            target = (v[-2]+(x if rel else 0), v[-1]+(y if rel else 0))
        elif op == "H":
            target = (v[0]+(x if rel else 0), y)
        else:
            target = (x, v[0]+(y if rel else 0))
        if not all(math.isfinite(q) for q in target):
            raise ValueError
        if op == "M":
            start, command = target, "l" if rel else "L"
        elif op in ("Q", "A") or here != target:
            if op == "Q":
                v = (v[0]+(x if rel else 0), v[1]+(y if rel else 0))
            parts.append((here, target, op, v))
        here = target

    visible = [(point(a,tr), point(b,tr)) for a,b,op,_ in parts if op not in ("A", "Q")]
    spine = [(a,b) for a,b,_,_ in parts]
    for i, (a,b,op,v) in enumerate(parts):
        if op not in ("A", "Q"):
            continue
        if i == 0 or i+1 == len(parts):
            raise CurvedPath
        before, after = parts[i-1], parts[i+1]
        corner = round_corner(a, b, op, v, before, after, tr)
        spine[i-1] = (spine[i-1][0], corner)
        spine[i], spine[i+1] = (corner, corner), (corner, spine[i+1][1])
    return [(point(a,tr), point(b,tr)) for a,b in spine], visible


def round_corner(a, b, op, values, before, after, tr):
    """Prove a Q or A is a single small tangent fillet of a right angle."""
    p, end, prev, _ = before
    start, q, following, _ = after
    if end != a or start != b or prev in ("A", "Q") or following in ("A", "Q"):
        raise CurvedPath
    i, j = axis(point(p,tr), point(a,tr)), axis(point(b,tr), point(q,tr))
    if i is None or j is None or i == j:
        raise CurvedPath
    corner = (b[0], a[1]) if i == 0 else (a[0], b[1])
    di, dj = corner[i]-a[i], b[j]-corner[j]
    radius_i, radius_j = abs(di*tr[i]), abs(dj*tr[j])
    if (max(radius_i,radius_j) > 14+.0001 or abs(radius_i-radius_j) > .0002 or
            min(radius_i,radius_j) <= EPS or (a[i]-p[i])*di <= 0 or (q[j]-b[j])*dj <= 0 or
            abs((a[j]-p[j])*tr[j]) > 1e-5 or abs((q[i]-b[i])*tr[i]) > 1e-5):
        raise CurvedPath
    if op == "Q":
        if any(abs((values[k]-corner[k])*tr[k]) > 1e-5 for k in (0,1)):
            raise CurvedPath
    else:
        rx, ry, _, large, sweep = values[:5]
        if (large or sweep != ((di*dj > 0) == (i == 0)) or rx <= 0 or ry <= 0 or
                abs(rx-abs(b[0]-a[0])) > 1e-5 or abs(ry-abs(b[1]-a[1])) > 1e-5 or abs(rx-ry) > 1e-5):
            raise CurvedPath
    return corner


class CurvedPath(ValueError):
    pass


def axis(a, b):
    if abs(a[1]-b[1]) <= EPS:
        return 0
    if abs(a[0]-b[0]) <= EPS:
        return 1
    return None


def interval(a, b, i):
    return sorted((a[i], b[i]))


def segments_cross(a, b, c, d):
    """Axis-aligned intersections, including collinear overlap and T joins."""
    i, j = axis(a, b), axis(c, d)
    if i is None or j is None:
        return False  # the diagonal was already rejected
    lo, hi = interval(a, b, i)
    low, high = interval(c, d, j)
    if i == j:
        return abs(a[1-i]-c[1-i]) <= EPS and min(hi, high)-max(lo, low) > EPS
    v, w = c[i], a[j]
    if lo-EPS <= v <= hi+EPS and low-EPS <= w <= high+EPS:
        return (lo+EPS < v < hi-EPS or low+EPS < w < high-EPS)
    return False


def through(a, b, rect, pad=0):
    i = axis(a, b)
    if i is None:
        return False
    lo, hi = interval(a,b,i)
    # Boundary contact at a port is allowed, traversing a box interior isn't.
    k = 1-i
    return (rect[k]-EPS-pad <= a[k] <= rect[k+2]+EPS+pad
            and min(hi, rect[i+2]+pad)-max(lo, rect[i]-pad) > EPS)


def contains_rect(outer, inner):
    return all(outer[i]-EPS <= inner[i] and inner[i+2] <= outer[i+2]+EPS for i in (0,1))


def touches_rect(a, b, padding=0):
    return all(max(a[i],b[i]) <= min(a[i+2],b[i+2])+padding+EPS for i in (0,1))


def line_touches(a, b, rect, padding=0):
    line = (min(a[0],b[0]), min(a[1],b[1]), max(a[0],b[0]), max(a[1],b[1]))
    return axis(a, b) is not None and touches_rect(line, rect, padding)


def opaque_color(value):
    value = value.strip().lower()
    if value in NAMED_COLOURS or re.fullmatch(r"#(?:[0-9a-f]{3}|[0-9a-f]{6})", value):
        return True
    if re.fullmatch(r"#(?:[0-9a-f]{3}f|[0-9a-f]{6}ff)", value):
        return True
    return re.fullmatch(r"rgb\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*\)", value) is not None


def full_opacity(value):
    try:
        return float(value.rstrip("%")) >= (100 if value.endswith("%") else 1)
    except ValueError:
        return False


def nonpositive(value):
    try:
        return float(value.strip().rstrip("%")) <= 0
    except ValueError:
        return False


def clear_paint(color, opacity):
    color = color.strip().lower()
    return (nonpositive(opacity) or color in NO_FILL or
            re.fullmatch(r"#(?:[0-9a-f]{3}0|[0-9a-f]{6}00)", color) is not None)


EMBEDDED_FONT = re.compile(
    r'@font-face\{font-family:Pretendard;src:url\(data:font/woff2;base64,[A-Za-z0-9+/]+={0,2}'
    r'\) format\("woff2"\);font-weight:100 900\}'
)


def isolated_font_styles(root):
    """Allow the generator's inert local font rule, with no CSS selectors or external URLs."""
    return {el for defs in root if defs.tag.split("}")[-1] == "defs"
            for el in defs if el.tag.split("}")[-1] == "style" and not list(el)
            and el.attrib == {"type": "text/css"} and EMBEDDED_FONT.fullmatch(el.text or "")}


def straight_runs(segments):
    """Join adjacent collinear segments, keeping curves and reversals as boundaries."""
    runs = []
    for a, b in segments:
        i = axis(a,b)
        if runs and i is not None:
            start, end = runs[-1]
            if end == a and axis(start,end) == i and (end[i]-start[i])*(b[i]-a[i]) > 0:
                runs[-1] = start,b
                continue
        runs.append((a,b))
    return runs


def label_span(rect, visible, spine, protected, pad):
    """The backing must cover one straight run with 10 px clear on each end."""
    for a,b in straight_runs(visible):
        i = axis(a,b)
        if i is None:
            continue
        k = 1-i
        if abs(a[k]-(rect[k]+rect[k+2])/2) > EPS:
            continue
        low, high = interval(a,b,i)
        for box, endpoint_pad in protected:
            if box[k]-endpoint_pad-EPS <= a[k] <= box[k+2]+endpoint_pad+EPS:
                if box[i]-endpoint_pad-EPS <= low <= box[i+2]+endpoint_pad+EPS:
                    low = max(low, box[i+2]+endpoint_pad)
                if box[i]-endpoint_pad-EPS <= high <= box[i+2]+endpoint_pad+EPS:
                    high = min(high, box[i]-endpoint_pad)
        if (rect[i]-low >= 10+pad-EPS and high-rect[i+2] >= 10+pad-EPS and
                all((axis(p,q) == i and abs(p[k]-a[k]) <= EPS) or
                    not line_touches(p,q,rect,pad) for p,q in spine)):
            return True
    return False


def static_viewport(root):
    """Return the viewport in the same coordinates as the measured bounds."""
    if root.get("viewBox") is not None:
        parts = numbers(root.get("viewBox"))
    else:
        # Fixed SVG may use pixel lengths without an explicit viewBox.
        parts = [0, 0]
        for key in ("width", "height"):
            value = root.get(key, "").strip()
            parsed = numbers(value[:-2] if value.endswith("px") else value)
            if len(parsed) != 1:
                raise ValueError
            parts.append(parsed[0])
    if len(parts) != 4 or min(parts[2:]) <= 0:
        raise ValueError
    x, y, width, height = parts
    return x, y, x+width, y+height


def static_connector_tag(el):
    """Explicit connector markup contradicts a static declaration."""
    return (el.get("data-diagram-edge") == "true" or el.get("data-edge") == "true" or
            "flowchart-link" in el.get("class", "").split() or
            "data-diagram-arrow-for" in el.attrib or "data-diagram-port-for" in el.attrib or
            any(el.get(key, "").strip() not in ("", "none")
                for key in ("marker", "marker-start", "marker-mid", "marker-end")))


def beside_connector(rect, box, origin, font, vertical, edges):
    """Recognize an unmarked label beside a connector on the far side of a box edge."""
    along = int(vertical)
    across = 1-along
    middle = (rect[along]+rect[along+2])/2
    if (box[along] <= middle <= box[along+2] or rect[along+2]-rect[along] > box[along+2]-box[along] or
            min(abs(origin[along]-box[side]) for side in (along, along+2)) > font*.8):
        return False
    for _, _, spine, _, _, _ in edges:
        for a, b in spine:
            gap = max(rect[across]-a[across], a[across]-rect[across+2])
            if (a[across] == b[across] and 0 <= gap <= 8 and
                    min(a[along], b[along]) <= middle <= max(a[along], b[along])):
                return True
    return False


def box_area(box):
    return (box[2]-box[0])*(box[3]-box[1])


def fill_overlaps_ink(box, radii, ink):
    """Allow a one-pixel fringe and account for the fill near rounded corners."""
    fringe = 1
    if any(min(box[i+2], ink[i+2])-max(box[i], ink[i]) <= fringe for i in (0, 1)):
        return False
    rx, ry = radii
    if min(rx, ry) <= EPS:
        return True
    dx = max(0, box[0]+rx-ink[2]+fringe, ink[0]-box[2]+rx+fringe)/rx
    dy = max(0, box[1]+ry-ink[3]+fringe, ink[1]-box[3]+ry+fringe)/ry
    return dx*dx+dy*dy < 1


def layout_overlaps(bounds, viewport, finding, *, check_boxes, cards, card_text, measured_ink, opaque_shapes, edges):
    """Check clipping, including text that straddles a box edge."""
    named_cards, text_owners = {}, {}
    if not check_boxes:
        boxes = [(rect, no) for rect, kind, no, _, _ in bounds if kind == "box" and no in cards]
        for text_no, (origin, extent, font, vertical, centered, in_node) in card_text.items():
            x, y = origin
            containing = [(box, no) for box, no in boxes if box[0] <= x <= box[2] and box[1] <= y <= box[3]
                          and all(min(box[i+2], extent[i+2])-max(box[i], extent[i]) > EPS for i in (0, 1))]
            if not containing:
                continue
            box, box_no = min(containing, key=lambda entry: box_area(entry[0]))
            width = box[2]-box[0]
            if (centered and not vertical and width < 2*font and width < box[3]-box[1] and
                    abs(x-(box[0]+box[2])/2) <= .5):
                continue  # A centered message can be wider than the activation bar behind it.
            if not contains_rect(box, extent):
                if not in_node and beside_connector(extent, box, origin, font, vertical, edges):
                    continue
                finding("R3", "error", "text {} extends outside box {}".format(text_no, box_no))
            named_cards[box_no] = box_area(box)
            text_owners[text_no] = box_no
    possible_overlaps, obscured = [], set()
    active = []
    for rect, kind, no, _, _ in sorted(bounds, key=lambda item: item[0][1]):
        if viewport is not None and not contains_rect(viewport, rect):
            finding("R3", "error", "{} {} extends outside the canvas".format(kind, no))
        active = [(b, k, n) for b, k, n in active if b[3] - rect[1] > EPS]
        for other, other_kind, other_no in active:
            if min(rect[2], other[2]) - max(rect[0], other[0]) <= EPS:
                continue
            if kind == other_kind:
                if kind == "text":
                    finding("R4", "error", "{} {} overlaps {} {}".format(kind, no, other_kind, other_no))
                elif not (contains_rect(rect, other) or contains_rect(other, rect)):
                    if check_boxes:
                        finding("R4", "error", "box {} overlaps box {}".format(no, other_no))
                    elif no in named_cards and other_no in named_cards:
                        smaller, larger = sorted((named_cards[no], named_cards[other_no]))
                        if 4*smaller >= larger:
                            possible_overlaps.append((no, other_no))
            else:
                text, text_no, box, box_no = (rect, no, other, other_no) if kind == "text" else (other, other_no, rect, no)
                if check_boxes and not contains_rect(box, text):
                    finding("R3", "error", "text {} extends outside box {}".format(text_no, box_no))
                elif text_no < box_no and box_no in opaque_shapes and text_no in card_text:
                    ink = measured_ink.get(text_no, card_text[text_no][1])
                    if fill_overlaps_ink(box, opaque_shapes[box_no], ink):
                        obscured.add(frozenset((box_no, text_owners.get(text_no))))
                        finding("R4", "error", "box {} obscures text {}".format(box_no, text_no))
        active.append((rect, kind, no))
    # A substantial overlap with both labels visible can be an intentional stack.
    for no, other_no in possible_overlaps:
        if frozenset((no, other_no)) not in obscured:
            finding("R4", "warn", "box {} overlaps box {}".format(no, other_no))


def text_extent(x, y, font, advance, anchor, vertical, baseline, *, cautious=False):
    """Estimate the ink in inline and cross-axis coordinates."""
    alignment = {"middle": .5, "end": 1}.get(anchor, 0)
    if vertical:
        side = font*(.5 if cautious else .61)
        top = y-advance*alignment
        return x-side, top, x+side, top+advance
    left = x-advance*alignment
    if baseline == "hanging":
        above, below = .2, 1.02
    elif baseline in ("middle", "central"):
        above, below = (.5, .5) if cautious else (.57, .57)
    else:
        above, below = (.75, .12) if cautious else (1, .22)
    return left, y-font*above, left+advance, y+font*below


# Chrome pixel bounds at 16 and 100 px in regular and bold faces, rounded out
# with room for rasterization. Hangul syllables fit a tighter band than Latin
# accents and descenders, and their full range was checked in the Korean fonts.
MEASURED_INK_BANDS = {
    "auto": (1.16, .35), "alphabetic": (1.16, .35),
    "middle": (.86, .66), "central": (.82, .79), "hanging": (.48, 1.29),
}
HANGUL_INK_BANDS = {
    "auto": (.92, .25), "alphabetic": (.92, .25),
    "middle": (.68, .55), "central": (.57, .61), "hanging": (.23, 1.11),
}
LATIN_INK_FONTS = {"dejavu sans", "dejavu serif", "noto sans cjk kr", "pretendard", "pretendard variable"}
HANGUL_INK_FONTS = {
    "noto sans cjk kr", "pretendard", "pretendard variable", "nanumbarungothic", "nanumgothic",
    "nanumgothiccoding", "nanummyeongjo", "nanumsquare", "nanumsquareround",
}
ASCII_INK_FONTS = LATIN_INK_FONTS | HANGUL_INK_FONTS | {"dejavu sans mono"}
ASCII_INK_TEXT = re.compile(r"[ -~]+")
LATIN_INK_TEXT = re.compile(r"[ -~\u00a0-\u00ff\u1ea4]+")
HANGUL_INK_TEXT = re.compile(r"[ \uac00-\ud7a3]+")
INK_PROPERTIES = {
    "alignment-baseline", "baseline-shift", "dominant-baseline", "writing-mode",
    "font-family", "font-size", "font-style", "font-weight", "letter-spacing", "word-spacing",
    "text-anchor", "text-rendering", "color", "display", "visibility", "opacity",
    "fill", "fill-opacity", "fill-rule", "stroke", "stroke-width", "stroke-opacity",
    "stroke-linecap", "stroke-linejoin",
}
INK_MARKUP = {"id", "class", "role", "style", "transform", "lang",
              "{http://www.w3.org/XML/1998/namespace}space", "{http://www.w3.org/XML/1998/namespace}lang"}
INK_GEOMETRY = {
    "svg": {"x", "y", "width", "height", "viewBox", "preserveAspectRatio", "version"},
    "g": set(),
    "a": {"href", "{http://www.w3.org/1999/xlink}href"},
    "text": {"x", "y", "dx", "dy"},
}


def ordinary_ink_position(el, tag, css, prop, writing, baseline):
    """Recognize the SVG markup and CSS this single-line calculation can use."""
    if tag not in INK_GEOMETRY or not css.keys() <= INK_PROPERTIES:
        return False
    allowed = INK_PROPERTIES | INK_MARKUP | INK_GEOMETRY[tag]
    if any(key not in allowed and not key.startswith(("data-", "aria-")) for key in el.attrib):
        return False
    alignment = prop("alignment-baseline", "auto")
    shift = prop("baseline-shift", "baseline")
    return (writing in ("horizontal-tb", "lr", "lr-tb", "rl", "rl-tb") and baseline in MEASURED_INK_BANDS and
            alignment in ("auto", baseline) and shift in ("baseline", "0", "0px", "0%"))


def measured_text_ink(box, tr, font, baseline, el, face):
    """Trim a single horizontal line in a calibrated font and character range."""
    if len(el) or "y" not in el.attrib or font*abs(tr[1]) < 16:
        return box
    family, weight, style = face
    family = family.strip().casefold()
    if family[:1] in ("'", '"') and family.endswith(family[0]):
        family = family[1:-1]
    if weight not in ("normal", "bold", "400", "700") or style != "normal":
        return box
    text = el.text or ""
    if family in HANGUL_INK_FONTS and HANGUL_INK_TEXT.fullmatch(text):
        above, below = HANGUL_INK_BANDS[baseline]
    elif ((family in ASCII_INK_FONTS and ASCII_INK_TEXT.fullmatch(text)) or
          (family in LATIN_INK_FONTS and LATIN_INK_TEXT.fullmatch(text))):
        above, below = MEASURED_INK_BANDS[baseline]
    else:
        return box  # Keep full bounds for fallback glyphs, combining marks, and other unmeasured runs.
    positions = [re.fullmatch("("+NUM+r")(?:px)?", el.get(key, "0").strip()) for key in ("x", "y", "dx", "dy")]
    if not all(positions):
        return box
    x, y, dx, dy = (float(value[1]) for value in positions)
    if not all(math.isfinite(value) for value in (x, y, dx, dy)):
        return box
    origin = (y+dy)*tr[1]+tr[3]
    if not box[1] <= origin <= box[3]:
        return box
    top, bottom = sorted((origin-font*above*tr[1], origin+font*below*tr[1]))
    top, bottom = max(box[1], top), min(box[3], bottom)
    return (box[0], top, box[2], bottom) if top < bottom else box


def text_offset(value, font):
    """Estimate the first glyph's displacement for unmeasured single-line text."""
    if not value:
        return 0
    first = re.split(r"[\s,]+", value.strip(), maxsplit=1)[0]
    scale = font if first.endswith("em") else 1
    try:
        offset = numbers(first[:-2] if first.endswith(("em", "px")) else first)
    except ValueError:
        return 0  # Keep estimating the text when the unit needs browser geometry.
    return offset[0]*scale if offset else 0


def arrow_attached(vertices, spine):
    if not spine:
        return False
    for nearby, terminal in ((spine[0][1], spine[0][0]), spine[-1]):
        direction = axis(nearby, terminal)
        if direction is None:
            continue
        sign = 1 if terminal[direction] > nearby[direction] else -1
        extension = max(sign*p[direction] for p in vertices)
        if (abs(sign*terminal[direction]-extension) <= EPS
                and any(math.dist(p, terminal) <= EPS for p in vertices)):
            return True
    return False


def arrow_shape(tag, el, tr):
    """Recognize small, axis-aligned tips that a hand-drawn SVG may leave unmarked."""
    if tag == "path":
        d = el.get("d", "")
        if not re.fullmatch(r"[MmLlHhVvZz0-9eE+.,\s-]+", d):
            return False
        legs, _ = path_geometry(d, tr)
        if not legs or any(b != c for (_, b), (c, _) in zip(legs, legs[1:])):
            return False
        vertices = set(p for segment in legs for p in segment)
    else:
        coords = numbers(el.get("points", ""))
        vertices = {point(pair, tr) for pair in zip(coords[::2], coords[1::2])}
    if len(vertices) != 3:
        return False
    for tip in vertices:
        a, b = vertices - {tip}
        for direction in (0, 1):
            other = 1-direction
            base = abs(a[other]-b[other])
            length = abs(tip[direction]-a[direction])
            if (3 <= base <= 28 and 3 <= length <= 28 and
                    abs(a[direction]-b[direction]) <= EPS and
                    abs(tip[other]-(a[other]+b[other])/2) <= max(.5, base*.1)):
                return True
    return False


def segment_enters_box(a, b, box, inset):
    """Clip a segment against the interior left after the allowed intrusion."""
    first, last = 0.0, 1.0
    for i in (0, 1):
        low, high = box[i]+inset, box[i+2]-inset
        if low >= high:
            return False
        delta = b[i]-a[i]
        if abs(delta) <= EPS:
            if not low < a[i] < high:
                return False
            continue
        entry, exit = sorted(((low-a[i])/delta, (high-a[i])/delta))
        first, last = max(first, entry), min(last, exit)
        if last <= first:
            return False
    return True


def svg_check(source):
    """Return findings, obstacle count, connector count, fully checked.

    Check the rendered routing spine and estimated or supplied text bounds.
    A label group and any explicit endpoint decorations name their own edge
    by its SVG id. The exemption applies only to a verified opaque label.
    """
    out, edges, bounds = [], [], []
    cards, card_text, measured_ink, opaque_shapes = set(), {}, {}, {}
    plotted = 0
    labels, endpoints, arrows, used_markers = {}, [], [], set()
    unmarked_arrows = []
    try:
        root = ET.fromstring(source)
    except (ET.ParseError, ValueError):
        return [(1, "R1", "error", "unreadable SVG XML")], 0, 0, False
    if root.tag.split("}")[-1] != "svg":
        return [(1, "R1", "error", "not an SVG root")], 0, 0, False
    static = root.get("data-diagram-static") == "true"
    complete = True
    count = 0

    def finding(code, level, msg):
        out.append((1, code, level, msg))

    # Geometry-dependent CSS needs a measured snapshot. The one offline
    # @font-face rule above can only supply glyphs to an explicit font family.
    font_styles = isolated_font_styles(root)
    stylesheet_dependent = (re.search(r"<\?xml-stylesheet\b", source, re.I) or
                            any((el.tag.split("}")[-1] == "style" and el not in font_styles) or
                                (el.tag.split("}")[-1] == "link" and "stylesheet" in el.get("rel", "").lower().split())
                                for el in root.iter()))
    check_fill_order = not (static or stylesheet_dependent)
    if stylesheet_dependent:
        complete = False
        finding("R1", "warn", "stylesheet-dependent geometry not checked; use a browser-measured "
                "geometry snapshot without stylesheets or a fixed SVG")

    def box_bounds(rect, tr):
        a, b = point(rect[:2], tr), point(rect[2:], tr)
        x, r = sorted((a[0], b[0]))
        y, bottom = sorted((a[1], b[1]))
        if r-x > EPS and bottom-y > EPS:
            return (x,y,r,bottom)
        return None

    def add_box(rect, tr, tag, no, label, stroke=0):
        box = box_bounds(rect, tr)
        if box is not None:
            bounds.append((box, tag, no, label, stroke))
        return box

    def walk(el, tr, font, anchor, in_node=False, in_cluster=False, top=False, label=None,
             paint=("black", "1", True, True), text_stroke=("none", "1", "1"), hidden=False,
             text_flow=("horizontal-tb", "auto"), in_edge_label=False, font_size_known=False,
             ink_position_known=True, ink_face=("", "normal", "normal")):
        nonlocal complete, count, plotted
        tag = el.tag.split("}")[-1]
        decorated = el.get("data-diagram-decoration") == "true"
        head_shape = tag in ("path", "polygon", "polyline")
        if (tag in ("defs", "marker", "clipPath", "mask", "symbol", "title", "desc", "style",
                    "metadata", "linearGradient", "radialGradient", "pattern", "filter")
                or (decorated and not head_shape)
                or el.get("data-zone-index") is not None):
            return
        count += 1
        no = count
        css = dict((k.strip(), v.strip()) for k, v in
                   (s.split(":", 1) for s in el.get("style", "").split(";") if ":" in s))

        def prop(name, default=None):
            return css.get(name, el.get(name, default))

        if prop("display") == "none" or prop("visibility") == "hidden":
            return
        fill, fill_opacity, opaque, normal_blend = paint
        fill, fill_opacity = prop("fill", fill), prop("fill-opacity", fill_opacity)
        opacity = prop("opacity", "1")
        hidden = hidden or nonpositive(opacity)
        stroke, stroke_opacity, stroke_width = text_stroke
        stroke = prop("stroke", stroke)
        stroke_opacity, stroke_width = prop("stroke-opacity", stroke_opacity), prop("stroke-width", stroke_width)
        if tag == "text":
            width = stroke_width.strip()
            no_stroke = clear_paint(stroke, stroke_opacity) or nonpositive(width[:-2] if width.endswith("px") else width)
            if hidden or (no_stroke and clear_paint(fill, fill_opacity) and not list(el)):
                return
        opaque = (opaque and full_opacity(opacity) and
                  all(prop(key, "none") == "none" for key in ("mask", "clip-path", "filter")))
        normal_blend = normal_blend and prop("mix-blend-mode", "normal") == "normal"
        owner = el.get("data-diagram-label-for")
        parent_label = label
        if owner is not None:
            labels[no] = {"owner": owner, "invalid": tag not in ("g", "rect") or label is not None,
                          "back": None}
            label = no
        if label is not None:
            if tag not in ("g", "rect", "text") or (parent_label is not None and tag == "g"):
                labels[label]["invalid"] = True
            if parent_label is not None and owner is not None:
                labels[parent_label]["invalid"] = True
        marked_endpoint = [el.get(key) for key in ("data-diagram-port-for", "data-diagram-arrow-for")]
        marker_attrs = []
        for attr in ("marker", "marker-start", "marker-mid", "marker-end"):
            value = prop(attr, "").strip()
            match = re.fullmatch(r"""url\(\s*(['"]?)#([^'")\s]+)\1\s*\)""", value)
            if match:
                used_markers.add(match.group(2))
            if value and value != "none":
                marker_attrs.append(value)
        try:
            if "transform" in css:
                raise ValueError
            tr = compose(tr, transform(el.get("transform", "")))

            def n(key, default="0"):
                value = prop(key, default)
                parsed = numbers(value[:-2] if value.endswith("px") else value)
                if len(parsed) != 1:
                    raise ValueError
                return parsed[0]

            if tag == "svg" and not top:
                vb = numbers(el.get("viewBox", ""))
                x, y = n("x"), n("y")
                if vb:
                    if len(vb) != 4 or vb[2] <= 0 or vb[3] <= 0:
                        raise ValueError
                    sx, sy = n("width")/vb[2], n("height")/vb[3]
                    if abs(sx-sy) > EPS:
                        raise ValueError  # preserveAspectRatio would affect geometry
                    tr = compose(tr, (sx, sy, x-sx*vb[0], y-sy*vb[1]))
                else:
                    tr = compose(tr, (1, 1, x,y))
            classes = set(el.get("class", "").split())
            in_node = in_node or "node" in classes
            in_cluster = in_cluster or bool(classes & {"cluster", "subgraph"})
            in_edge_label = in_edge_label or "edgeLabel" in classes
            card_label = label is None and not in_edge_label
            if "font-size" in css or el.get("font-size"):
                font = n("font-size")
                font_size_known = font > 0
            ink_face = tuple(prop(key, inherited) for key, inherited in
                             zip(("font-family", "font-weight", "font-style"), ink_face))
            anchor = prop("text-anchor", anchor)
            writing, baseline = prop("writing-mode", text_flow[0]), prop("dominant-baseline", text_flow[1])
            ink_position_known = (check_fill_order and ink_position_known and
                                  ordinary_ink_position(el, tag, css, prop, writing, baseline))
            vertical = writing.startswith(("vertical-", "sideways-", "tb"))
            marked = el.get("data-diagram-box")
            measured = None
            if any(v is not None for v in marked_endpoint):
                head = None
                if marked_endpoint[0] is not None and tag == "circle" and marked_endpoint[1] is None:
                    x,y,r = n("cx"),n("cy"),n("r")
                    endpoint_box = box_bounds((x-r,y-r,x+r,y+r), tr)
                    endpoint_owner = marked_endpoint[0]
                elif marked_endpoint[0] is None and marked_endpoint[1] is not None and head_shape:
                    endpoint_owner = marked_endpoint[1]
                    if tag == "path":
                        head, visible = path_geometry(el.get("d", ""), tr)
                        if not head or head != visible or any(b != c for (_, b), (c, _) in zip(head, head[1:])):
                            raise ValueError
                    else:
                        coords = numbers(el.get("points", ""))
                        if len(coords) < 6 or len(coords)%2:
                            raise ValueError
                        vertices = [point(p, tr) for p in zip(coords[::2], coords[1::2])]
                        head = list(zip(vertices, vertices[1:]+(vertices[:1] if tag == "polygon" else [])))
                    vertices = [p for pair in head for p in pair]
                    xs, ys = zip(*vertices)
                    endpoint_box = (min(xs), min(ys), max(xs), max(ys))
                else:
                    raise ValueError
                if endpoint_box is None or not endpoint_owner:
                    raise ValueError
                pad = n("stroke-width", "1") * max(abs(tr[0]),abs(tr[1]))/2 if prop("stroke","none") != "none" else 0
                endpoints.append((endpoint_box, no, endpoint_owner, pad))
                if head:
                    arrows.append((head, vertices, no, endpoint_owner, pad))
                return
            if head_shape and not in_node and not static_connector_tag(el):
                if arrow_shape(tag, el, tr):
                    unmarked_arrows.append(no)
            if decorated:
                return
            if tag == "rect" and label is not None:
                x,y,w,h = n("x"),n("y"),n("width"),n("height")
                pad = n("stroke-width", "1") * max(abs(tr[0]),abs(tr[1]))/2 if prop("stroke","none") != "none" else 0
                box = add_box((x,y,x+w,y+h), tr, "box", no, label, pad)
                valid = (box is not None and w > 0 and h > 0 and opaque and
                         full_opacity(fill_opacity) and opaque_color(fill) and
                         labels[label]["back"] is None and not marked)
                labels[label]["invalid"] |= not valid
                labels[label]["back"] = (box, no, pad)
                return
            if marked:
                box = numbers(marked)
                if len(box) != 4:
                    raise ValueError
                measured = add_box(box, tr, "text" if tag == "text" else "box", no, label)
                if tag == "text" and card_label and measured:
                    left, top_edge, right, bottom = measured
                    low, high = (top_edge, bottom) if vertical else (left, right)
                    inline = {"middle": (low+high)/2, "end": high}.get(anchor, low)
                    coordinate = "y" if vertical else "x"
                    if prop(coordinate) is not None:
                        try:
                            shifted = n(coordinate)+text_offset(prop("d"+coordinate), font)
                            inline = point((0, shifted), tr)[1] if vertical else point((shifted, 0), tr)[0]
                        except ValueError:
                            pass  # Percentages and per-glyph positions already have measured bounds.
                    origin = ((left+right)/2, inline) if vertical else (inline, (top_edge+bottom)/2)
                    card_text[no] = origin, measured, font*abs(tr[0]), vertical, anchor == "middle", in_node
                    if no_stroke and font_size_known and ink_position_known and not font_styles:
                        measured_ink[no] = measured_text_ink(measured, tr, font, baseline, el, ink_face)
            explicit_edge = (el.get("data-diagram-edge") == "true" or el.get("data-edge") == "true" or
                             "flowchart-link" in classes or bool(el.get("marker-end")))
            if el.get("data-diagram-geometry") == "true" and not explicit_edge:
                # A plotted segment preserves the coordinates of its points.
                # Its projection and intersections carry data, not routing.
                if tag != "line" or marker_attrs or not all(prop(k) is not None for k in ("x1", "y1", "x2", "y2")):
                    raise ValueError
                a = point((n("x1"), n("y1")), tr)
                b = point((n("x2"), n("y2")), tr)
                if not all(math.isfinite(v) for v in (*a, *b)):
                    raise ValueError
                if a != b:
                    plotted += 1
                return
            open_path = (tag == "path" and not in_node and not marked and
                         not re.search(r"[Zz]", el.get("d", "")))
            connector = explicit_edge or (not in_node and not marked and (tag in ("line", "polyline") or open_path))
            if connector:
                if tag == "line":
                    segments = [(point((n("x1"),n("y1")),tr), point((n("x2"),n("y2")),tr))]
                    visible = segments
                elif tag == "polyline":
                    v = numbers(el.get("points",""))
                    if len(v) < 4 or len(v)%2:
                        raise ValueError
                    pts = [point(p,tr) for p in zip(v[::2], v[1::2])]
                    segments = list(zip(pts, pts[1:]))
                    visible = segments
                elif tag == "path":
                    segments, visible = path_geometry(el.get("d", ""), tr)
                else:
                    raise ValueError
                if not segments:
                    raise ValueError
                if any(b != c for (_,b),(c,_) in zip(segments,segments[1:])):
                    finding("R2","error","connector {} has disconnected subpaths; do not hide crossings with gaps".format(no))
                sw = n("stroke-width", "1") * max(abs(tr[0]),abs(tr[1]))
                edges.append((no, el.get("id"), [(a,b) for a,b in segments if a != b],
                              [(a,b) for a,b in visible if a != b], sw, bool(marker_attrs)))
            elif not marked and tag in ("rect", "foreignObject"):
                x,y,w,h = n("x"),n("y"),n("width"),n("height")
                # Ignore an unmarked rectangle covering the entire drawing,
                # but not a system box inside it.
                canvas = numbers(root.get("viewBox",""))
                if not (tag == "rect" and len(canvas) == 4 and
                        (x,y,w,h) == tuple(canvas) and tr == (1,1,0,0)):
                    measured = add_box((x,y,x+w,y+h),tr, "text" if tag == "foreignObject" else "box",no,label)
                if tag == "foreignObject":
                    if in_node and card_label and measured and "".join(el.itertext()).strip():
                        origin = point((x+w/2, y+h/2), tr)
                        card_text[no] = origin, measured, font*abs(tr[0]), vertical, False, in_node
                    return  # the label rectangle is the rendered HTML extent
            elif not marked and tag in ("circle", "ellipse"):
                x,y = n("cx"),n("cy")
                rx,ry = (n("r"),n("r")) if tag == "circle" else (n("rx"),n("ry"))
                measured = add_box((x-rx,y-ry,x+rx,y+ry),tr,"box",no,label)
            elif not marked and tag == "polygon":
                v = numbers(el.get("points",""))
                if len(v)<6 or len(v)%2:
                    raise ValueError
                add_box((min(v[::2]),min(v[1::2]),max(v[::2]),max(v[1::2])),tr,"box",no,label)
            elif tag == "text":
                if marked:
                    return
                if list(el):  # multi-span layout needs a renderer's text bounds
                    raise ValueError
                value = el.text or ""
                x, y = n("x")+text_offset(prop("dx"), font), n("y")+text_offset(prop("dy"), font)
                specified = n("textLength") if prop("textLength") is not None else None
                if specified is not None and specified < 0:
                    raise ValueError
                advance = (specified if specified is not None else
                           sum(font*(1 if CJK_RE.match(ch) else .28 if ch == " " else .56) for ch in value))
                extent = text_extent(x, y, font, advance, anchor, vertical, baseline)
                if card_label:
                    # Require clear overflow for text without browser-measured bounds.
                    units = sum(.8 if CJK_RE.match(ch) else .18 if ch in " ijltfIr1|!.,:;'-"
                                else .4 if "!" <= ch <= "~" else 0 for ch in value)
                    advance = units*font if specified is None else advance
                    ink = box_bounds(text_extent(x, y, font, advance, anchor, vertical, baseline, cautious=True), tr)
                    origin = point((x, y if vertical else (extent[1]+extent[3])/2), tr)
                    if ink:
                        card_text[no] = origin, ink, font*abs(tr[0]), vertical, anchor == "middle", in_node
                add_box(extent,tr,"text",no,label)
            elif not marked and tag in ("path", "use", "image"):
                # A solid SVG path could be a node outline; do not claim its
                # bounds were checked without known geometry.
                raise ValueError
            elif tag not in ("svg", "g", "a", "rect", "text", "path", "polygon", "circle", "ellipse"):
                raise ValueError
            section_band = root.get("aria-roledescription") == "gantt" and "section" in classes
            if tag == "rect" and not section_band and (in_node or not in_cluster):
                cards.add(no)
            if (check_fill_order and (no in cards or tag in ("circle", "ellipse")) and measured and
                    opaque and normal_blend and full_opacity(fill_opacity) and opaque_color(fill)):
                left, top_edge, right, bottom = measured
                max_rx, max_ry = (right-left)/2, (bottom-top_edge)/2
                radii = max_rx, max_ry  # An ellipse fits inside any rounded rectangle with these bounds.
                if tag == "rect":
                    try:
                        rx = n("rx") if prop("rx", "auto") != "auto" else None
                        ry = n("ry") if prop("ry", "auto") != "auto" else None
                    except ValueError:
                        pass
                    else:
                        rx = rx if rx is not None else ry or 0
                        ry = ry if ry is not None else rx
                        if min(rx, ry) >= 0:
                            radii = min(rx*abs(tr[0]), max_rx), min(ry*abs(tr[1]), max_ry)
                opaque_shapes[no] = radii
            for child in el:
                walk(child,tr,font,anchor,in_node,in_cluster,label=label,paint=(fill,fill_opacity,opaque,normal_blend),
                     text_stroke=(stroke, stroke_opacity, stroke_width), hidden=hidden,
                     text_flow=(writing, baseline),in_edge_label=in_edge_label, font_size_known=font_size_known,
                     ink_position_known=ink_position_known, ink_face=ink_face)
        except CurvedPath:
            finding("R2","error","connector {} uses a curve or arc other than a tangent right-angle turn up to 14 px".format(no))
        except (ValueError, OverflowError):
            if not decorated or any(v is not None for v in marked_endpoint):
                complete = False
                finding("R1","warn","geometry of {} {} not checked; use supported fixed SVG or measure the rendered bounds".format(tag,no))

    walk(root,(1,1,0,0),16,"start",top=True)
    edge_ids = {}
    svg_ids = {}
    for el in root.iter():
        id = el.get("id")
        if id:
            svg_ids[id] = svg_ids.get(id, 0)+1
    for edge in edges:
        edge_ids[edge[1]] = edge
    if edges:
        for no in unmarked_arrows:
            finding("R7", "warn", 'shape {} looks like an arrowhead; add data-diagram-arrow-for with its connector id'
                    .format(no))
    for _, no, owner, _ in endpoints:
        if owner not in edge_ids or svg_ids.get(owner) != 1:
            finding("R6", "error", "endpoint {} must reference one connector id".format(no))
    for segments, vertices, no, owner, pad in arrows:
        if owner in edge_ids and not arrow_attached(vertices, edge_ids[owner][2]):
            finding("R7", "error", "arrowhead {} must put its tip on a connector terminal".format(no))
        if any(segment_enters_box(a, b, rect, 1+EPS-pad)
               for rect, kind, _, group, _ in bounds if kind == "box" and group is None
               for a, b in segments):
            finding("R7", "error", "arrowhead {} enters a box by more than 1 px".format(no))
    exemptions = {}
    for no, entry in labels.items():
        owner = entry["owner"]
        edge = edge_ids.get(owner)
        back = entry["back"]
        if (entry["invalid"] or not back or back[0] is None or edge is None or svg_ids.get(owner) != 1):
            finding("R6", "error", "label {} needs an opaque rectangle and one connector id".format(no))
            continue
        rect, back_no, pad = back
        edge_no, _, spine, visible, _, has_marker = edge
        if back_no <= edge_no or has_marker:
            finding("R6", "error", "label {} needs its connector below it and explicit geometry for any port or arrowhead".format(no))
            continue
        protected = [(box, sw) for box, _, id, sw in endpoints if id == owner]
        if (not label_span(rect, visible, spine, protected, pad) or
                any(touches_rect(rect, box, sw+pad) for box, sw in protected)):
            finding("R6", "error", "label {} must leave 10 px of straight connector visible on each side and clear its endpoints".format(no))
            continue
        if any((group == no and not contains_rect(rect, box)) or
               (group != no and touches_rect(rect, box, sw+pad))
               for box, _, _, group, sw in bounds):
            finding("R6", "error", "label {} touches another box or label, or its text exceeds the backing".format(no))
            continue
        exemptions[no] = edge_no

    checked_segments = []
    for no, id, segments, _, sw, _ in edges:
        terminals = {segments[0][0], segments[-1][1]} if segments else set()
        for index,(a,b) in enumerate(segments):
            if axis(a,b) is None:
                finding("R2","error","connector {} contains a diagonal segment".format(no))
                continue
            for rect, tag, element_no, label, pad in bounds:
                if label in exemptions:
                    if exemptions[label] != no and line_touches(a,b,rect,sw/2+pad):
                        finding("R6","error","connector {} touches another connector's label {}".format(no,element_no))
                elif through(a,b,rect,max(1,sw/2) if tag == "text" else 0):
                    finding("R3","error","connector {} crosses {} {}".format(no,tag,element_no))
            for rect, element_no, owner, pad in endpoints:
                if owner != id and line_touches(a,b,rect,sw/2+pad):
                    finding("R3","error","connector {} touches another connector's endpoint {}".format(no,element_no))
            for c,d,other,other_index,other_terminals in checked_segments:
                # Two bends touching are not a junction. Adjacent segments
                # of one edge may of course share the point at the turn.
                shared = {a,b} & {c,d}
                touch = bool(shared - (terminals & other_terminals)) and not (
                    no == other and abs(index-other_index) == 1)
                if segments_cross(a,b,c,d) or touch:
                    finding("R4","error","connector {} crosses or overlaps connector {}".format(no,other))
            checked_segments.append((a,b,no,index,terminals))
    markers = (el for el in root.iter() if el.tag.split("}")[-1] == "marker")
    for number, marker in enumerate(markers, 1):
        if marker.get("id") in used_markers and marker.get("markerUnits", "strokeWidth") == "strokeWidth":
            finding("R5", "warn", 'marker {} scales with stroke width; use markerUnits="userSpaceOnUse" '
                    'for fixed-size arrowheads'.format(number))
    if static:
        if edges or endpoints or used_markers or plotted or any(static_connector_tag(el) for el in root.iter()):
            complete = False
            finding("R1", "error", "static SVG contains connector geometry; remove its static declaration")
        elif not bounds:
            complete = False
            finding("R1", "warn", "no bounds were checked in the static SVG")
    elif not (edges or plotted) and not any(rule == "R2" for _, rule, _, _ in out):
        complete = False
        finding("R1","warn","no connectors were checked")
    viewport = None
    if static or root.get("viewBox") is not None or all(root.get(key) is not None for key in ("width", "height")):
        try:
            viewport = static_viewport(root)
        except ValueError:
            complete = False
            finding("R1", "warn", "SVG needs a measurable canvas or viewBox")
    layout_overlaps(bounds, viewport, finding, check_boxes=static, cards=cards, card_text=card_text,
                    measured_ink=measured_ink, opaque_shapes=opaque_shapes, edges=edges)
    return out,len(bounds),len(edges)+plotted,complete


def kind_name(src):
    body = re.sub(r"\A\s*---\s*\n.*?\n---\s*\n", "", src, flags=re.S)
    for line in body.splitlines():
        line = line.strip()
        if line and not line.startswith("%%"):
            m = DIAGRAM_RE.match(line)
            return m.group(1) if m else line[:20]
    return "empty"


def read(name):
    """A file's text, or standard input's for -, read as UTF-8 whatever the console's encoding."""
    if name == "-":
        stream = getattr(sys.stdin, "buffer", None)
        return stream.read().decode("utf-8-sig") if stream else sys.stdin.read()
    with open(name, encoding="utf-8-sig") as handle:
        return handle.read()


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="Check Mermaid flowcharts and rendered SVG against the corthex-diagram visual grammar.")
    parser.add_argument("files", nargs="+", help=".svg, .mmd or .mermaid files, files with ```mermaid blocks, or - for standard input")
    parser.add_argument("--wrap", type=int, help="width in px at which the target breaks Korean label lines (default {})".format(WRAP_DEFAULT))
    parser.add_argument("--require-check", action="store_true",
                        help="fail if any file has no checked diagram or contains unchecked geometry")
    parser.add_argument("--version", action="version", version="diagram-check, grammar version " + GRAMMAR_VERSION)
    args = parser.parse_args(argv)
    status = checked = 0
    for path in args.files:
        try:
            text = read(path)
        except (OSError, UnicodeDecodeError) as exc:
            print("{}: cannot read: {}".format(path, exc), file=sys.stderr)
            status = 2
            continue
        if path.lower().endswith(".svg"):
            findings, boxes, lines, complete = svg_check(text)
            kind = "connectors or plotted segments" if 'data-diagram-geometry="true"' in text else "connectors"
            print("{}: {} obstacle bounds, {} {}, {} findings (SVG geometry; unmeasured text bounds are estimates)".format(
                path, boxes, lines, kind, len(findings)))
            for no, rule, severity, message in findings:
                print("{}:{}: {} {}: {}".format(path, no, rule, severity, message))
                if severity == "error" and status == 0:
                    status = 1
            checked += int(complete)
            continue
        blocks = read_blocks(path, text)
        if not blocks:
            print("{}: not checked: no Mermaid block".format(path))
        fully_checked = bool(blocks)
        for start, src in blocks:
            kind = kind_name(src)
            if kind not in ("flowchart", "graph"):
                print("{}:{}: {} block, not checked: the grammar checks flowcharts".format(path, start, kind))
                fully_checked = False
                continue
            findings, boxes, lines = check(src, args.wrap)
            print("{}:{}: {} boxes, {} lines, {} findings".format(path, start, boxes, lines, len(findings)))
            for no, rule, severity, message in findings:
                print("{}:{}: {} {}: {}".format(path, start + no - 1, rule, severity, message))
                if severity == "error" and status == 0:
                    status = 1
        checked += int(fully_checked)
    skipped = len(args.files) - checked
    print("{} files: {} checked, {} not checked".format(len(args.files), checked, skipped))
    if skipped and args.require_check and status == 0:
        status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
