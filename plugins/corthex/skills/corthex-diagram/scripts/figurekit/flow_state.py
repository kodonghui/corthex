"""State cards with named transition events, guards and return loops."""
from dataclasses import replace

from .blocks import draw_card, measure_card
from .flow_layout import (Edge, accent_cards, align_level_links, channel_ports, draw_flow, draw_flow_label, flow_header,
                          flow_label_space, flow_legend, graph_positions, grid_for, layer_columns, layered_positions,
                          limit_width, make_link,
                          measured_cards, primary_path, role_icon, validate_graph, word)
from .route import RouteBudget, link_order
from .spec import LayoutError, array, boolean, failed, string


FIELDS = {"invariants": array(string, 1), "actions": array(string, 1),
          "initial": boolean, "final": boolean, "accent": boolean}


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
    keys = accent_cards(nodes, findings, "states")
    if failed(findings):
        return None
    edges = [Edge(e["id"], e["from"], e["to"], "key" if e.get("path") == "key" else e.get("kind", "pass"),
                  label=e["event"], detail=e.get("condition", "")) for e in link_order(data["transitions"], nodes)]
    start = next((n["id"] for n in nodes if n.get("initial")), nodes[0]["id"])
    cards = {node["id"]: _state_card(data, node, node["id"] in keys) for node in nodes}
    label_gap = max((flow_label_space(theme, edge).width+72 for edge in edges), default=0)
    gap = max(theme["column_gap"], label_gap)
    if any("col" in node or "row" in node for node in nodes):
        spine = primary_path(nodes, edges, start)
        candidates = [graph_positions(nodes, edges, spine, horizontal=len(spine) <= 3)]
    else:
        width = max(measure_card(card, theme, lang=data.get("lang"), min_width=224,
                                 single_line=True).min_width for card in cards.values())
        columns = layer_columns(theme, width, gap)
        candidates = [layered_positions(nodes, edges, start, columns, vertical=direction)
                      for direction in (False, True)]
    budget = RouteBudget()
    for i, positions in enumerate(candidates):
        try:
            with budget.share(len(candidates)-i):
                return _draw_state(data, theme, font, cards, keys, edges, positions, gap, budget)
        except LayoutError:
            if i+1 == len(candidates) or budget.spent:
                raise


def _draw_state(data, theme, font, cards, keys, edges, positions, gap, budget):
    layouts, cells = measured_cards(data, theme, list(cards.values()), positions, "states", minimum=224)
    links = []
    rows = {row: i for i, row in enumerate(sorted({row for _, row in positions.values()}))}
    row_gaps = [68]*(len(rows)-1)
    index = {item["id"]: i for i, item in enumerate(data["transitions"])}
    for edge in edges:
        first, last = positions[edge.source], positions[edge.target]
        vertical = first[0] == last[0] and first[1] != last[1]
        label = flow_label_space(theme, edge)
        limit_width(label.width, 0, "transitions[{}].event or condition".format(index[edge.id]))
        sides = channel_ports(edge, positions)
        if edge.source == edge.target:
            # Offer the open row and outside channels for the loop's event label.
            loop_sides = ("right", "left", "bottom", "top")
            sides = loop_sides, loop_sides
        elif vertical:
            upper, lower = sorted((rows[first[1]], rows[last[1]]))
            if lower == upper+1:
                tip = max(theme["wire_radius"], theme["arrow_length"], theme["port_radius"])
                halos = theme["key_radius"]*sum(card in keys for card in (edge.source, edge.target))
                required = label.vertical[2]+2*max(label.card_gap, tip+label.visible)+halos
                row_gaps[upper] = max(row_gaps[upper], required)
        links.append(make_link(edge, sides, theme, label=label))
    legend = flow_legend(data, edges, {"key": ("Main transition", "주 전이"),
                                     "pass": ("Transition", "상태 전이"),
                                     "back": ("Return", "되돌아감")})
    grid = grid_for(data, theme, cells, links, legend,
                    column_gap=gap, row_gap=tuple(row_gaps), spread=0)
    if any(edge.source == edge.target for edge in edges):
        grid = replace(grid, bottom=grid.bottom+52)
    links = align_level_links(grid, links, positions, keys, theme)

    def paint(canvas, card, box):
        draw_card(canvas, box, cards[card], layouts[card])

    return draw_flow(data, theme, font, grid, links, edges, legend, keys, paint,
                     paint_label=draw_flow_label, card_clearance=24, budget=budget,
                     positions=positions, names={id: card["label"] for id, card in cards.items()})
