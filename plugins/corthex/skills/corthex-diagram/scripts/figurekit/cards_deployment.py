"""Deployment cards with network ingress, startup order and storage bindings."""
from dataclasses import replace
import re

from .cards_graph import render_graph, validate_graph
from .draw import label_space
from .spec import OBJECTS, array, boolean, choice, error, failed, identifier, record, string, unique


def _variable(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Z_][A-Z0-9_]*", value) is not None


def _volume_ports(card):
    if card["kind"] != "service":
        return []
    return [mount["id"] for mount in card.get("mounts", ()) if identifier(mount.get("id"))]


def _boundary_label(theme, value):
    return replace(label_space(theme, value), panel_clearance=8)


def deployment(data, findings, theme, font):
    validate_graph(data, findings, kinds=("pass", "read", "write", "grade"),
                   card_required={"kind": choice("service", "folder", "external")},
                   card_optional={**dict.fromkeys(("image", "user", "memory", "cpu", "health"), string),
                                  "environment": array(_variable), "mounts": OBJECTS, "depends_on": OBJECTS},
                   content_ports=_volume_ports)
    if failed(findings):
        return None

    ko = data.get("lang") == "ko"
    names = {card["id"]: card["kind"] for card in data["cards"]}
    positions = {card["id"]: (card["col"], card["row"]) for card in data["cards"]}
    captions = ("이미지", "실행 사용자", "메모리", "CPU") if ko else ("Image", "Run as", "Memory", "CPU")
    cards, links, depends = [], list(data["links"]), {}
    used = {item["id"] for item in links}

    def add_link(id, **fields):
        while id in used:
            id += "-binding"
        used.add(id)
        links.append(dict(fields, id=id))

    for i, card in enumerate(data["cards"]):
        where = "cards[{}]".format(i)
        units = ("image", "user", "memory", "cpu")
        if card["kind"] != "service":
            cards.append(card)
            continue
        record({key: card[key] for key in units if key in card}, where, findings, dict.fromkeys(units, string))
        values = [{"label": label, "value": card[key]} for key, label in zip(units, captions) if key in card]
        if "health" in card:
            values.append({"label": "건강 검사" if ko else "Health check", "value": card["health"]})
        blocks = [{"type": "values", "items": values, "value_lines": 1}]
        if card.get("environment"):
            blocks.extend(({"type": "heading", "label": "환경 변수" if ko else "Environment"},
                           {"type": "chips", "columns": 2,
                            "items": [{"label": name} for name in card["environment"]]}))
        mounts = []
        for j, mount in enumerate(card.get("mounts", ())):
            pos = "{}.mounts[{}]".format(where, j)
            record(mount, pos, findings, {"id": identifier, "label": string, "folder": identifier},
                   {"read_only": boolean, "from_side": choice("right", "bottom")})
            if not all(identifier(mount.get(k)) for k in ("id", "folder")) or not string(mount.get("label")):
                continue
            if names.get(mount["folder"]) != "folder":
                error(findings, "T2", pos+".folder", "name an existing folder card")
            locked = mount.get("read_only", False)
            access = ("읽기 전용" if locked else "쓰기") if ko else ("Read only" if locked else "Write")
            mounts.append({"id": mount["id"], "label": mount["label"],
                           "values": [{"label": access, "tone": "info" if locked else "key"}]})
            down = mount.get("from_side") == "bottom"
            point = card["id"] if down else card["id"]+"."+mount["id"]
            add_link("mount-{}-{}".format(i, j), **{
                "from": point, "to": mount["folder"], "kind": "read" if locked else "write",
                "from_side": "bottom" if down else "right", "to_side": "top" if down else "left",
            })
        if mounts:
            unique([m["id"] for m in mounts], findings, where+".mounts")
            blocks.extend(({"type": "heading", "label": "볼륨 연결" if ko else "Volume bindings"},
                           {"type": "rows", "items": mounts}))
        prerequisites = []
        for j, item in enumerate(card.get("depends_on", ())):
            pos = "{}.depends_on[{}]".format(where, j)
            record(item, pos, findings, {"id": identifier}, {"condition": string})
            parent = item.get("id")
            if not identifier(parent):
                continue
            if names.get(parent) != "service" or parent == card["id"]:
                error(findings, "T2", pos+".id", "name a different existing service")
                continue
            prerequisites.append(parent)
            edge = {"from": parent, "to": card["id"], "kind": "grade"}
            col, row = positions[parent]
            if row == card["row"] and col != card["col"]:
                forward, back = ("right", "left") if col < card["col"] else ("left", "right")
                edge.update(from_side=forward, to_side=back, _lane=.68)
                for i_link, other in enumerate(links):
                    if (other["kind"] == "pass" and {other["from"], other["to"]} == {parent, card["id"]} and
                            other.get("from_side") in ("left", "right") and other.get("to_side") in ("left", "right")):
                        links[i_link] = dict(other, _lane=.35)
            if item.get("condition"):
                edge["label"] = item["condition"]
            add_link("dependency-{}-{}".format(i, j), **edge)
        depends[card["id"]] = set(prerequisites)
        unique(prerequisites, findings, where+".depends_on")
        cards.append(dict(card, blocks=blocks+card.get("blocks", [])))
    if len(links) > 20:
        error(findings, "T3", "links", "fit links, mounts and startup dependencies within 20 connectors")
    if failed(findings):
        return None
    ready = set()
    while len(ready) < len(depends):
        available = [id for id, prereqs in depends.items() if id not in ready and prereqs <= ready]
        if not available:
            error(findings, "T2", "cards.depends_on", "service dependencies must have a startup order")
            return None
        ready.update(available)
    labels = {"pass": "요청 전달", "read": "읽기 전용", "write": "쓰기", "grade": "시작 순서"} if ko else {
        "pass": "Request", "read": "Read only", "write": "Write", "grade": "Startup order"}
    names = {item["kind"]: item["label"] for item in data.get("legend", ())}
    used_kinds = {item["kind"] for item in links}
    legend = [(kind, names.get(kind, label)) for kind, label in labels.items() if kind in used_kinds]
    columns = {i for card in cards for i in range(card["col"], card["col"]+card.get("span", (1, 1))[0])}
    gap = (130, 144, 54) if len(columns) == 4 else 96
    t = dict(theme, card_padding=9)
    if t["label_on_line"]:
        t["line_label_size"] = 12
    return render_graph(dict(data, cards=cards, links=links), t, font, column_gap=gap, row_gap=38,
                        target_width=1440, legend=legend, minimum_card_width=188, label_measure=_boundary_label)
