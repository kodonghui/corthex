"""Input validation for the original route, layer, matrix and context specs."""
from .draw import display_text
from .spec import array, boolean, choice, error, identifier, integer, record, string, unique, valid_date
from .theme import ROLES


KINDS = ("term", "doc", "store", "proc", "decide", "llm", "grade")
EVIDENCE = {"document": ("from a document", "문서 기준"),
            "assumed": ("assumed", "추정")}


def gap(node):
    return node.get("gap", False) or node.get("verified", "command") != "command"


COMMON = {"id": identifier, "label": string, "sub": string, "kind": choice(*KINDS)}
EXAMPLE_FIELDS = {"example": lambda v: True,
                  "alternative": lambda v: isinstance(v, str) and
                  all(not line or string(line) for line in v.strip().splitlines())}
MARKS = {"key": boolean, "gap": boolean, "outside": boolean,
         "verified": choice("command", "document", "assumed"),
         "actor_role": choice(*ROLES), **EXAMPLE_FIELDS}
EVIDENCE_FIELDS = {"label": string, "verified": MARKS["verified"], "gap": boolean}
OBJECTS = array(lambda v: isinstance(v, dict), 1)


def schema(data, findings):
    required = {"form": choice("layers", "matrix"), "title": string, "caption": string}
    optional = {"asof": valid_date, "public_names": array(string), "lang": choice("en", "ko")}
    if not isinstance(data, dict) or not required["form"](data.get("form")):
        record(data, "spec", findings, required, optional)
        return
    form = data["form"]
    if form == "layers":
        required.update(layers=OBJECTS, nodes=OBJECTS, links=array(lambda v: isinstance(v, dict)))
    else:
        required["groups"] = OBJECTS
        optional["counts"] = array(lambda v: isinstance(v, dict))
    record(data, "spec", findings, required, optional)
    if any(code == "T1" and level == "error" for code, level, _ in findings):
        return
    if form == "layers":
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


def evidence(node, where, findings):
    level = node.get("verified", "command")
    if level in EVIDENCE and not any(word in node.get("label", "").lower() for word in EVIDENCE[level]):
        error(findings, "T6", where + ".label", "name the evidence level in the label (문서 기준 / 추정)")


def budget(condition, findings, where, message):
    if condition:
        error(findings, "T3", where, message + "; split an overview and a detail figure")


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
    nodes = [node for _, node in example_items(data)]
    ids = {node["id"]: node for node in nodes}
    unique([node["id"] for node in nodes], findings, "nodes")
    if sum(node.get("key", False) for node in nodes) > 3:
        error(findings, "T4", "nodes", "mark at most three key nodes")
    for i, node in enumerate(nodes):
        evidence(node, "nodes[{}]".format(i), findings)
        if node.get("outside") and not any(word in display_text(node["label"]).lower() for word in ("outside", "외부")):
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
