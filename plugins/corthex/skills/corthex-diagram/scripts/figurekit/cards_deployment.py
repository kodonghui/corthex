"""Deployment cards with variable-name port and volume stickers."""
import re

from .cards_graph import render_graph, validate_graph
from .draw import pill_width
from .spec import OBJECTS, array, error, failed, identifier, record, string, unique


def _variable(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Z_][A-Z0-9_]*", value) is not None


def _names(card):
    return card.get("ports", []), card.get("volumes", [])


def _footer_size(card, theme):
    ports, volumes = _names(card)
    count = max(len(ports), len(volumes))
    width = sum(max((pill_width(theme, name, 11, reserve=True) for name in names), default=0)
                for names in (ports, volumes))
    return (width+24, 28+23*count) if count else (0, 0)


def _paint_bindings(canvas, cards, boxes, _):
    ko = canvas.data.get("lang") == "ko"
    for card in cards:
        groups = _names(card)
        count = max(map(len, groups))
        rect = boxes[card["id"]]
        cy = rect.bottom-14-(count-1)*23
        for names, label, tone, x, anchor in zip(
                groups, ("포트", "볼륨") if ko else ("Ports", "Volumes"), ("info", "file"),
                (rect.left+2, rect.right-2), ("start", "end")):
            if names:
                canvas.text(x+(9 if anchor == "start" else -9), cy-20, label, size=11.5, weight=500,
                            fill=canvas.theme["sub"], anchor=anchor)
            for i, value in enumerate(names):
                canvas.pill(x, cy+23*i, value, tone, size=11, height=19, anchor=anchor)


def deployment(data, findings, theme, font):
    validate_graph(data, findings, kinds=("pass", "read", "write", "grade"),
                   card_required={key: string for key in ("image", "user", "memory", "cpu")},
                   card_optional={"environment": array(_variable), "ports": array(_variable),
                                  "volumes": array(_variable), "health": string,
                                  "depends_on": OBJECTS})
    if failed(findings):
        return None
    names = {card["id"] for card in data["cards"]}
    links = list(data["links"])
    used = {item["id"] for item in links}
    depends = {}
    for i, card in enumerate(data["cards"]):
        where = "cards[{}].depends_on".format(i)
        dependents = []
        for j, item in enumerate(card.get("depends_on", ())):
            pos = "{}[{}]".format(where, j)
            record(item, pos, findings, {"id": identifier}, {"condition": string})
            if not identifier(item.get("id")):
                continue
            parent = item["id"]
            if parent not in names or parent == card["id"]:
                error(findings, "T2", pos+".id", "name a different existing service")
                continue
            dependents.append(parent)
            id = "dependency-{}-{}".format(i, j)
            while id in used:
                id += "-order"
            used.add(id)
            link = {"id": id, "from": parent, "to": card["id"], "kind": "grade"}
            if "condition" in item:
                link["label"] = item["condition"]
            links.append(link)
        depends[card["id"]] = set(dependents)
        unique(dependents, findings, where)
    if len(links) > 20:
        error(findings, "T3", "links", "fit all links and startup dependencies within 20 connectors")
    if failed(findings):
        return None
    ready = set()
    while True:
        available = {name for name, prereqs in depends.items() if prereqs <= ready}
        if available == ready:
            break
        ready = available
    if ready != names:
        error(findings, "T2", "cards.depends_on", "service dependencies must have a startup order")
        return None
    ko = data.get("lang") == "ko"
    captions = ("이미지", "실행 사용자", "메모리 상한", "CPU 상한") if ko else (
        "Image", "Run as", "Memory limit", "CPU limit")
    cards = []
    for card in data["cards"]:
        values = [{"label": label, "value": card[key]}
                  for key, label in zip(("image", "user", "memory", "cpu"), captions)]
        if "health" in card:
            values.append({"label": "건강 검사" if ko else "Health check", "value": card["health"]})
        blocks = [{"type": "values", "items": values}]
        if card.get("environment"):
            blocks.extend(({"type": "heading", "label": "환경 변수" if ko else "Environment"},
                           {"type": "chips", "items": [{"label": name} for name in card["environment"]]}))
        cards.append(dict(card, blocks=blocks+card.get("blocks", [])))
    legend = list(data.get("legend", ()))
    if any(item["kind"] == "grade" for item in links) and not any(item["kind"] == "grade" for item in legend):
        legend.append({"kind": "grade", "label": "시작 순서" if ko else "Startup order"})
    graph = dict(data, cards=cards, links=links, legend=legend)
    return render_graph(graph, theme, font, column_gap=105, row_gap=44,
                        card_footer_size=_footer_size, card_decorations=_paint_bindings)
