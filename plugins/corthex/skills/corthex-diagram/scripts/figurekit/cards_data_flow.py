"""Data-flow cards with moved-data pills and trust boundaries."""
from collections import Counter

from .cards_graph import render_graph, validate_graph
from .spec import array, choice, error, failed, integer, string, unique


def data_flow(data, findings, theme, font):
    validate_graph(data, findings, kinds=("pass", "read", "write"),
                   card_required={"kind": choice("actor", "process", "store")},
                   card_optional={"number": lambda value: integer(value) and 1 <= value <= 99,
                                  "work": string, "change": string, "contents": array(string, 1),
                                  "retention": string})
    if failed(findings):
        return None
    ko = data.get("lang") == "ko"
    cards, order = [], []
    by_id = {card["id"]: card["kind"] for card in data["cards"]}
    for i, card in enumerate(data["cards"]):
        where = "cards[{}]".format(i)
        kind = card["kind"]
        blocks = []
        if kind == "process":
            if not all(key in card for key in ("number", "work", "change")):
                error(findings, "T1", where, "give the process a number, work and change")
                continue
            order.append(card["number"])
            blocks.append({"type": "values", "items": [
                {"label": "작업" if ko else "Action", "value": card["work"]},
                {"label": "변경" if ko else "Change", "value": card["change"]},
            ]})
        if kind == "store":
            if "contents" not in card or "retention" not in card:
                error(findings, "T1", where, "give the store contents and retention")
                continue
            blocks.extend(({"type": "list", "items": card["contents"]},
                           {"type": "values", "items": [{"label": "보관" if ko else "Retention",
                                                        "value": card["retention"]}]}))
        cards.append(dict(card, blocks=blocks+card.get("blocks", [])))
    unique(order, findings, "cards.number")
    for i, item in enumerate(data["links"]):
        where = "links[{}]".format(i)
        if "label" not in item:
            error(findings, "T1", where+".label", "name the data carried by the link")
        a, b = (by_id[item[end].split(".")[0]] for end in ("from", "to"))
        if (item["kind"] == "read" and a != "store") or (item["kind"] == "write" and b != "store"):
            error(findings, "T1", where, "read from a store and write into a store")
    if failed(findings):
        return None
    positions = {card["id"]: (card["col"], card["row"]) for card in cards}
    pairs = Counter((item["from"], item["to"]) for item in data["links"])
    links = []
    for item in data["links"]:
        a, b = item["from"], item["to"]
        if a in positions and b in positions and pairs[a, b] == pairs[b, a] == 1:
            (a_col, a_row), (b_col, b_row) = positions[a], positions[b]
            if a_row == b_row and a_col != b_col:
                sides = ("right", "left") if a_col < b_col else ("left", "right")
                if (item.get("from_side"), item.get("to_side")) == sides:
                    # Reserve two straight lines for a request and its response.
                    item = dict(item, _lane=.32 if sides[0] == "left" else .68)
        links.append(item)
    t = theme
    if t["name"] == "board":
        # Data names stay on the line in both themes. Use solid board pills.
        t = dict(theme, label_on_line=True, wire_pill={
            "pass": theme["pill"]["off"], "read": theme["pill"]["info"],
            "write": theme["pill"]["key"], "key": theme["pill"]["key"],
        })
    return render_graph(dict(data, cards=cards, links=links), t, font, column_gap=120, row_gap=36)
