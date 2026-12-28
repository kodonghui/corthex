"""Request routes with the original station and branch contract."""
from collections import defaultdict
from dataclasses import replace
from itertools import combinations, product

from .blocks import draw_card, measure_card
from .draw import label_space
from .flow_layout import (MAX_CARD_WIDTH, Edge, accent_cards, align_level_links, channel_ports, draw_flow, flow_header, grid_for,
                          io_blocks, limit_width, make_link, measured_cards, object_record, word)
from .icons import ICONS
from .form_spec import COMMON, EVIDENCE_FIELDS, MARKS, example_items, gap as evidence_gap, semantics
from .route import Grid, Rect, RouteBudget, RouteError
from .spec import LayoutError, array, boolean, choice, error, example_label, failed, form_fields, identifier, record, string
from .theme import WIDTHS


LINE_KINDS = {"main": "key", "branch": "pass", "fallback": "pass"}
ROUTE_NAMES = {"main": ("Main / pass", "주 경로"), "branch": ("Branch", "분기"),
               "fallback": ("Fallback", "대체 경로")}
STATION_TONES = {"term": "gray", "doc": "green", "store": "blue", "proc": "blue",
                 "decide": "violet", "llm": "orange", "grade": "green"}


def _validate(data, findings):
    form_fields(data, findings, {"stations": array(object_record, 1), "lines": array(object_record, 1)})
    if failed(findings):
        return
    for i, station in enumerate(data["stations"]):
        record(station, "stations[{}]".format(i), findings, COMMON, {
            **MARKS, "accent": boolean, "duration": string, "inputs": array(string, 1), "outputs": array(string, 1),
            "icon": choice(*ICONS), "tone": choice("green", "pink", "orange", "blue", "violet", "gray"),
        })
    for i, line in enumerate(data["lines"]):
        endpoints = {"from": identifier, "to": identifier} if line.get("kind") != "main" else {}
        record(line, "lines[{}]".format(i), findings, {
            "id": identifier, "kind": choice(*LINE_KINDS), "stations": array(identifier, 1), **endpoints,
        }, EVIDENCE_FIELDS)
    if failed(findings):
        return
    semantics(data, findings)
    for where, item in example_items(data):
        if "example" in item and type(item["example"]) is not bool:
            error(findings, "T14", where, "use a boolean example flag", "warn")
        elif item.get("example") is True and len(item.get("alternative", "").strip().splitlines()) != 1:
            error(findings, "T14", where, "give the example a one-line alternative", "warn")
        elif "alternative" in item and item.get("example") is not True:
            error(findings, "T14", where, "set example to true to show the alternative", "warn")


def _style(line):
    return line["kind"] + ("-unverified" if evidence_gap(line) else "")


def _styles(data, theme, lines):
    palette = dict(theme)
    for field in ("wire", "wire_ink", "wire_pill", "port_ring"):
        palette[field] = dict(theme.get(field, {}))
    legend = {}
    for line in lines:
        kind, style = line["kind"], _style(line)
        base = LINE_KINDS[kind]
        color, width, _ = theme["wire"][base]
        missing, fallback = evidence_gap(line), kind == "fallback"
        dash = ("4 2 1 2" if missing else "4 4") if fallback else ("2 4" if missing else "")
        palette["wire"][style] = (color, width, dash)
        for field in ("wire_ink", "wire_pill", "port_ring"):
            if base in palette[field]:
                palette[field][style] = palette[field][base]
        if base == "key" and theme["name"] == "board":
            palette["wire_ink"][style] = theme["bar_key"][1]
        title = word(data, *ROUTE_NAMES[kind])
        legend[style] = title + (word(data, " (unverified)", " (확인 필요)") if missing else "")
    return palette, list(legend.items())


def _station(data, item, n):
    badges = []
    if item.get("key"):
        badges.append({"label": word(data, "Key step", "핵심 단계"), "tone": "key"})
    if evidence_gap(item):
        badges.append({"label": word(data, "Missing evidence", "근거 없음"), "tone": "off"})
    if item.get("outside"):
        badges.append({"label": word(data, "Outside service", "외부 서비스"), "tone": "off"})
    blocks = []
    if item.get("duration"):
        blocks.append({"type": "chips", "items": [{"label": item["duration"], "tone": "off"}]})
    blocks += io_blocks(data, item.get("inputs", ()), item.get("outputs", ()))
    title = example_label(item["label"], item.get("example"), data.get("lang"))
    if item.get("example") is True:
        alternative = item.get("alternative", "")
        if len(alternative.strip().splitlines()) == 1:
            text = item["label"] + word(data, " (Alternative): ", " (대안): ") + alternative
            blocks.append({"type": "note", "text": text, "icon": "info"})
    return {**item, "label": title, "gap": item.get("gap", False) or item.get("verified") == "assumed",
            "number": n, "tone": item.get("tone", STATION_TONES[item["kind"]]),
            "role": item.get("actor_role"), "blocks": blocks, "subtitle_badges": badges,
            "key": item.get("accent", False)}


def _compact_positions(order, branches, edges, widths, labels, theme):
    """Fit stations and branch stops into a single serpentine grid."""
    anchors = [range(order.index(line["from"])+1, order.index(line["to"])+1) for line in branches]
    solutions = []
    for offsets in product(*anchors):
        inserts = defaultdict(list)
        for place, branch in zip(offsets, branches):
            inserts[place].extend(branch["stations"])
        walk = [id for index, stop in enumerate(order) for id in (*inserts[index], stop)]
        for cols in range(2, min(5, len(walk))+1):
            positions, sizes = {}, [0]*cols
            for index, id in enumerate(walk):
                row, col = divmod(index, cols)
                col = (cols-1-col) if row % 2 else col
                positions[id] = (col, row)
                sizes[col] = max(sizes[col], widths[id])
            gap = _column_gap(positions, edges, labels, theme)
            if max(sizes)*cols+gap*(cols-1)+2*theme["margin"] > WIDTHS[-1]:
                continue
            bends = 0
            for edge in edges:
                a, b = positions[edge.source], positions[edge.target]
                if a[1] != b[1] and a[0] != b[0]:
                    bends += 1
                elif a[1] == b[1] and abs(a[0]-b[0]) > 1:
                    bends += 2
            score = ((row+1)*cols-len(walk), row, bends)
            solutions.append((score, positions, gap))
    return [(positions, gap) for _, positions, gap in sorted(solutions, key=lambda candidate: candidate[0])]


def _column_gap(positions, edges, labels, theme):
    horizontal = [labels[e.id] for e in edges if e.id in labels and
                  positions[e.source][1] == positions[e.target][1]]
    return max(theme["column_gap"], max(horizontal, default=0)+46)


def _vertical_positions(order, branches):
    """Fit enclosing routes beside the main run when a fold would split them."""
    rows = {id: index*6 for index, id in enumerate(order)}
    positions = {id: (0, row) for id, row in rows.items()}
    used = defaultdict(list)
    for line in branches:
        start, end = rows[line["from"]], rows[line["to"]]
        for col in (1, -1, 2):
            if all(end < a or start > b for a, b in used[col]):
                break
        used[col].append((start, end))
        cards = line["stations"]
        for j, card in enumerate(cards, 1):
            positions[card] = (col, start+round((end-start)*j/(len(cards)+1)))
    left = min(col for col, _ in positions.values())
    return {id: (col-left, row) for id, (col, row) in positions.items()}


def _edges(main, branches):
    order = main["stations"]
    junction = next((card for card in order if any(line["from"] == card for line in branches)), order[0])
    result = []
    for line in (main, *branches):
        cards = order if line is main else [line["from"], *line["stations"], line["to"]]
        for i, (a, b) in enumerate(zip(cards, cards[1:])):
            labeled = (a == junction) if line is main else i == 0
            label = line.get("label", "") if labeled else ""
            result.append(Edge("{}-{}".format(line["id"], i+1), a, b, _style(line), label=label))
    return result


def _render(data, theme, font, cards, positions, edges, legend, gap, budget, *, folded, single_line):
    layouts, cells = measured_cards(data, theme, list(cards.values()), positions, "stations",
                                   minimum=184, equal_width=folded, single_line=single_line)
    keys = {id for id, card in cards.items() if card.get("key")}
    links = []
    for edge in edges:
        sides = channel_ports(edge, positions)
        a, b = positions[edge.source], positions[edge.target]
        if folded and a[1] != b[1]:
            sides = (("bottom",), ("top",)) if a[1] < b[1] else (("top",), ("bottom",))
        label = None
        if edge.label:
            label = replace(label_space(theme, edge.label), card_gap=16)
            if a[0] == b[0] or (not folded and a[1] != b[1]):
                label = replace(label, vertical_side=-1 if b[0] < a[0] else 1)
        links.append(make_link(edge, sides, theme, label=label))
    grid = grid_for(data, theme, cells, links, legend, column_gap=gap, row_gap=80,
                    equal_height=folded, spread=48 if folded else 0)
    if folded:
        # Give short station names the same columns as longer names and remeasure the card contents.
        width = max(box.width for box in grid.boxes.values())
        layouts, cells = measured_cards(data, theme, list(cards.values()), positions, "stations",
                                       minimum=184, width=width, single_line=single_line)
        grid = grid_for(data, theme, cells, links, legend, column_gap=gap, row_gap=80,
                        equal_height=True, spread=0)
    boxes = {id: Rect(box.left, box.top, box.right, box.top+layouts[id].height)
             if cards[id]["blocks"] and box.height-layouts[id].height > 32 else box
             for id, box in grid.boxes.items()}
    grid = Grid(boxes, grid.width, grid.bottom, grid.tracks_x, grid.tracks_y)
    if folded:
        links = _fold_ports(grid, links, positions, keys, theme)
    links = align_level_links(grid, links, positions, keys, theme)

    def paint(canvas, card, box):
        item = cards[card]
        draw_card(canvas, box, item, layouts[card], center_empty=False)
        if item.get("verified") == "document":
            canvas.rect(box, stroke=theme["sub"], radius=theme["card_radius"], dash=theme["gap_dash"])

    return draw_flow(data, theme, font, grid, links, edges, legend, keys, paint,
                     budget=budget, card_clearance=24)


def _fold_ports(grid, links, positions, keys, theme):
    """Keep the direct column of a fold free when another wire turns sideways."""
    bins = defaultdict(list)
    for link in links:
        for end, port, other in (("start", link.start, link.end), ("end", link.end, link.start)):
            if port.sides[0] in ("top", "bottom"):
                bins[port.card, port.sides[0]].append((positions[other.card][0], link.id, end, port))
    changes = defaultdict(dict)
    for (card, _), ports in bins.items():
        col = positions[card][0]
        box = grid.boxes[card].expand(theme["key_radius"] if card in keys else 0)
        straight = sum(other == col for other, _, _, _ in ports)
        for i, (other, id, end, port) in enumerate(sorted(ports), 1):
            if straight == 1:
                offset = box.width/2 if other == col else box.width*(.26 if other < col else .74)
                if sum(item[0] < col for item in ports) > 1 or sum(item[0] > col for item in ports) > 1:
                    offset = box.width*i/(len(ports)+1)
            else:
                offset = box.width*i/(len(ports)+1)
            changes[id][end] = replace(port, offset=offset)
    return [replace(link, **changes[link.id]) for link in links]


def request_route(data, findings, theme, font):
    has_summary = "summary" in data
    data = {"summary": data.get("caption", ""), **data}
    _validate(data, findings)
    if failed(findings):
        return None
    accent_cards(data["stations"], findings, "stations")
    if failed(findings):
        return None
    main = next(line for line in data["lines"] if line["kind"] == "main")
    order = main["stations"]
    other = [line for line in data["lines"] if line is not main]
    intervals = {line["id"]: (order.index(line["from"]), order.index(line["to"])) for line in other}
    branches = sorted(other, key=lambda line: (intervals[line["id"]][1]-intervals[line["id"]][0],
                                               intervals[line["id"]], line["kind"], line["id"]))
    nested = False
    spans = sorted(intervals.values(), key=lambda span: (span[0], -span[1]))
    for a, b in combinations(spans, 2):
        if a[0] < b[0] < a[1] < b[1]:
            raise RouteError("branch routes", "interleaved junctions cross; split into separate figures")
        nested |= b[1] <= a[1]
    by_id = {item["id"]: item for item in data["stations"]}
    if not has_summary:
        data = {**data, "summary": by_id[order[0]]["label"] + " → " + by_id[order[-1]]["label"]}
    data = flow_header(data, "branch")
    cards = {id: _station(data, by_id[id], i+1)
             for i, id in enumerate([*order, *(id for line in branches for id in line["stations"])])}
    theme, legend = _styles(data, theme, (main, *branches))
    edges = _edges(main, branches)
    label_widths = {}
    for edge in edges:
        if edge.label:
            width = label_space(theme, edge.label).width
            limit_width(width, 0, "line label")
            label_widths[edge.id] = width
    def measure_names(single_line):
        return {id: measure_card(card, theme, min_width=184, lang=data.get("lang", "en"),
                                 single_line=single_line).min_width for id, card in cards.items()}

    widths = measure_names(True)
    single_line = max(widths.values()) <= MAX_CARD_WIDTH
    if not single_line:
        widths = measure_names(False)
    choices = _compact_positions(order, branches, edges, widths, label_widths, theme)
    budget = RouteBudget()
    candidates = [(positions, gap, True) for positions, gap in choices[:2]]
    vertical = _vertical_positions(order, branches)
    widening = max(theme["column_gap"], max(label_widths.values(), default=0)+70)
    candidates.insert(0 if nested else len(candidates), (vertical, widening, False))
    for i, (positions, gap, folded) in enumerate(candidates):
        try:
            with budget.share(len(candidates)-i):
                return _render(data, theme, font, cards, positions, edges, legend, gap, budget,
                               folded=folded, single_line=single_line)
        except LayoutError:
            if i == len(candidates)-1 or budget.spent:
                raise
