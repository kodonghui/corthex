"""State cards with named transition events, guards and return loops."""
from .blocks import draw_card
from .flow_layout import (Edge, align_level_links, channel_ports, draw_flow, draw_flow_label, flow_header,
                          flow_label_space, flow_legend, graph_positions, grid_for, limit_width, make_link,
                          measured_cards, primary_path, role_icon, validate_graph, word)
from .spec import array, boolean, failed, string


FIELDS = {"invariants": array(string, 1), "actions": array(string, 1),
          "initial": boolean, "final": boolean}


def _state_card(data, item, key):
    labels = [word(data, en, ko) for field, en, ko in (("initial", "Start", "시작"), ("final", "End", "끝"))
              if item.get(field)]
    badge = {"label": " · ".join(labels), "tone": "info" if item.get("initial") else "off"} if labels else None
    blocks = []
    for field, en, ko in (("invariants", "In this state", "이 상태에서"), ("actions", "Actions", "할 수 있는 일")):
        if field in item:
            blocks.extend([{"type": "heading", "label": word(data, en, ko)},
                           {"type": "list", "items": item[field]}])
    detail = item["value"] + (" · " + item["sub"] if item.get("sub") else "")
    icon = "flag" if item.get("initial") else "check" if item.get("final") else "layers"
    tone = "blue" if item.get("initial") else "gray" if item.get("final") else "violet"
    return {**item, "sub": detail, "key": key, "icon": role_icon(item, icon), "badge": badge,
            "tone": item.get("tone", tone), "blocks": blocks}


def state(data, findings, theme, font):
    validate_graph(data, findings, "states", "transitions", {"value": string}, FIELDS,
                   {"condition": string, "source": string}, allow_labels=False,
                   edge_required={"event": string})
    if failed(findings):
        return None
    data = flow_header(data, "layers")
    nodes = data["states"]
    edges = [Edge(e["id"], e["from"], e["to"], "key" if e.get("path") == "key" else e.get("kind", "pass"),
                  label=e["event"], detail=e.get("condition", "")) for e in data["transitions"]]
    start = next((n["id"] for n in nodes if n.get("initial")), nodes[0]["id"])
    spine = primary_path(nodes, edges, start)
    positions = graph_positions(nodes, edges, spine, horizontal=len(spine) <= 3)
    keys = {node["id"] for node in nodes if node.get("key")}
    keys.update(card for e in edges if e.kind == "key" for card in (e.source, e.target))
    cards = {node["id"]: _state_card(data, node, node["id"] in keys) for node in nodes}
    layouts, cells = measured_cards(data, theme, list(cards.values()), positions, "states", minimum=224)
    links = []
    for i, edge in enumerate(edges):
        label = flow_label_space(theme, edge)
        limit_width(label.width, 0, "transitions[{}].event or condition".format(i))
        sides = channel_ports(edge, positions)
        if edge.source == edge.target:
            # Offer the open row and outside channels for the loop's event label.
            loop_sides = ("right", "left", "bottom", "top")
            sides = loop_sides, loop_sides
        elif positions[edge.source][0] == positions[edge.target][0]:
            sides = (sides[0], ("right",))
        links.append(make_link(edge, sides, theme, label=label))
    legend = flow_legend(data, edges, {"key": ("Main transition", "주 전이"),
                                     "pass": ("Transition", "상태 전이")})
    gap = max((link.label.width+72 for link in links), default=0)
    grid = grid_for(data, theme, cells, links, legend,
                    column_gap=max(theme["column_gap"], gap), row_gap=68, spread=0)
    links = align_level_links(grid, links, positions, keys, theme)

    def paint(canvas, card, box):
        draw_card(canvas, box, cards[card], layouts[card])

    return draw_flow(data, theme, font, grid, links, edges, legend, keys, paint,
                     paint_label=draw_flow_label)
