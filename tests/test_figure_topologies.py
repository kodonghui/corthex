"""Check everyday connection shapes and geometry in the public figure entry point."""
from collections import defaultdict
from itertools import combinations, permutations
from random import Random
import unittest
import xml.etree.ElementTree as ET

from test_diagram_review import diagram_check, figure
from test_form_figure import SVG
from figurekit.route import LineLabel, Link, Port, Rect, route
from figurekit.theme import THEMES


NAMES = ("Order intake", "Stock check", "Payment", "Dispatch", "Notification", "Refund")
EVENTS = ("Approve", "Reject", "Complete", "Cancel", "Retry")
SQUARE = ((0, 0), (1, 0), (0, 1), (1, 1))
HORIZONTAL = ((0, 0), (1, 0), (2, 0))
VERTICAL = ((0, 0), (0, 1), (0, 2))
TOPOLOGIES = {
    "chain": (HORIZONTAL, ((0, 1), (1, 2))),
    "opposite": (HORIZONTAL[:2], ((0, 1), (1, 0))),
    "skip": (HORIZONTAL, ((0, 1), (1, 2), (0, 2))),
    "return": (HORIZONTAL, ((0, 1), (1, 2), (2, 0))),
    "cycle": (SQUARE, ((0, 1), (1, 3), (3, 2), (2, 0))),
    "diagonal": (((0, 0), (1, 1), (2, 0)), ((0, 1), (1, 2))),
    "hub": (((1, 1), (0, 0), (0, 2), (2, 0), (2, 2)), ((1, 0), (2, 0), (0, 3), (0, 4))),
    "fan-in": (((0, 0), (0, 1), (0, 2), (1, 1)), ((0, 3), (1, 3), (2, 3))),
    "fan-out": (((0, 1), (1, 0), (1, 1), (1, 2)), ((0, 1), (0, 2), (0, 3))),
    "vertical-skip": (VERTICAL, ((0, 1), (1, 2), (0, 2))),
    "mesh": (SQUARE, ((0, 1), (0, 2), (1, 3), (2, 3), (0, 3))),
    "self": (HORIZONTAL[:2], ((0, 1), (1, 1))),
}
CARD_FORMS = ("architecture", "class", "data-flow", "deployment")
FORMS = (*CARD_FORMS, "erd", "flowchart", "layers", "swimlane", "state", "state-auto", "user-flow", "user-flow-auto")
NO_SELF = {*CARD_FORMS, "layers"}
BASE = {"title": "Order processing", "summary": "Follow the order", "caption": "Orders move from intake to delivery."}


def node_id(index):
    return "n{}".format(index)


def relationship(index, first, second):
    return {"id": "link-{}".format(index), "from": first, "to": second}


def card_graph(form, positions, pairs):
    fields = {
        "architecture": {"role": "system", "sub": "orders.py"},
        "class": {"kind": "class", "sub": "orders.py", "attributes": [],
                  "methods": [{"label": "run", "visibility": "public", "type": "None"}]},
        "data-flow": {"kind": "process", "work": "Read the order", "change": "Update its status"},
        "deployment": {"kind": "service", "image": "orders:1", "user": "app", "memory": "512 MiB", "cpu": "1 vCPU"},
    }
    cards = [dict(fields[form], id=node_id(i), label=NAMES[i], col=col, row=row)
             for i, (col, row) in enumerate(positions)]
    links = [dict(relationship(i, node_id(a), node_id(b)), kind="depend" if form == "class" else "pass")
             for i, (a, b) in enumerate(pairs)]
    if form != "class":
        for link, label in zip(links, ("Order ID", "Stock count", "Payment state", "Delivery date", "Result")):
            link["label"] = label
    if form == "data-flow":
        for i, card in enumerate(cards, 1):
            card["number"] = i
    return {"cards": cards, "links": links}


def erd(positions, pairs):
    tables = []
    for i, (col, row) in enumerate(positions):
        fields = [{"id": "id", "type": "INTEGER", "keys": ["PK"]}]
        fields.extend({"id": node_id(b)+"_id", "type": "INTEGER", "keys": ["FK"]} for a, b in pairs if a == i)
        tables.append({"id": node_id(i), "label": NAMES[i], "sub": "table_{}".format(i),
                       "col": col, "row": row, "columns": fields})
    links = [dict(relationship(i, node_id(a)+"."+node_id(b)+"_id", node_id(b)+".id"), kind="pass")
             for i, (a, b) in enumerate(pairs)]
    return {"tables": tables, "links": links}


def flowchart(positions, pairs):
    nodes = [{"id": "start", "kind": "start", "label": "Order"}]
    links = [relationship("start", "start", node_id(0))]
    out = defaultdict(list)
    for a, b in pairs:
        out[a].append(b)
    for i in range(len(positions)):
        node = {"id": node_id(i), "label": NAMES[i]}
        if len(out[i]) > 1:
            node.update(kind="decision", branches=[{"id": node_id(b), "label": EVENTS[j]}
                                                    for j, b in enumerate(out[i])])
        nodes.append(node)
    for i, (a, b) in enumerate(pairs):
        source = node_id(a) + ("."+node_id(b) if len(out[a]) > 1 else "")
        link = relationship(i, source, node_id(b))
        if b <= a:
            link["kind"] = "back"
        links.append(link)
    return {"nodes": nodes, "links": links}


def flow(form, positions, pairs, automatic):
    cards = [{"id": node_id(i), "label": NAMES[i]} for i in range(len(positions))]
    if not automatic:
        for card, (col, row) in zip(cards, positions):
            card.update(col=col, row=row)
    if form == "state":
        for i, card in enumerate(cards):
            card["value"] = "state_{}".format(i)
        cards[0]["initial"] = True
        links = [dict(relationship(i, node_id(a), node_id(b)), event=EVENTS[i]) for i, (a, b) in enumerate(pairs)]
        return {"states": cards, "transitions": links}
    for card in cards:
        card["sees"] = ["Order details"]
    links = []
    for i, (a, b) in enumerate(pairs):
        button = "button-{}".format(i)
        cards[a].setdefault("buttons", []).append({"id": button, "label": NAMES[b]})
        links.append(relationship(i, node_id(a)+"."+button, node_id(b)))
    return {"screens": cards, "links": links}


def bands(form, positions, pairs):
    rows = sorted({row for _, row in positions})
    if len(rows) == 1:
        rows.append(rows[0]+1)
    columns = sorted({col for col, _ in positions})
    groups = [{"id": "lane-{}".format(row), "label": NAMES[i], "sub": "Orders"} for i, row in enumerate(rows)]
    if form == "swimlane":
        for group in groups:
            group["role"] = "person"
        stages = [{"id": "stage-{}".format(col), "label": NAMES[i]} for i, col in enumerate(columns)]
        cards = [{"id": node_id(i), "label": NAMES[i], "lane": "lane-{}".format(row), "stage": "stage-{}".format(col)}
                 for i, (col, row) in enumerate(positions)]
        return {"lanes": groups, "stages": stages, "steps": cards,
                "links": [relationship(i, node_id(a), node_id(b)) for i, (a, b) in enumerate(pairs)]}
    nodes = [{"id": node_id(i), "label": NAMES[i], "sub": "orders.py", "kind": "proc",
              "layer": "lane-{}".format(row), "role": "Order processing", "actor_role": "system"}
             for i, (_, row) in enumerate(positions)]
    links, number = [], 0
    for a, b in pairs:
        link = {"from": node_id(a), "to": node_id(b), "kind": "main"}
        if positions[a][1] != positions[b][1]:
            number += 1
            link.update(n=number, note="Order sent")
        links.append(link)
    if len({row for _, row in positions}) == 1:
        nodes.append({"id": "log", "label": "Order log", "sub": "orders.json", "kind": "store",
                      "layer": groups[-1]["id"], "role": "Keep records"})
    return {"asof": "2026-12-06", "layers": groups, "nodes": nodes, "links": links}


def example(form, positions, pairs):
    actual = form.split("-auto")[0]
    if actual in CARD_FORMS:
        fields = card_graph(actual, positions, pairs)
    elif actual == "erd":
        fields = erd(positions, pairs)
    elif actual == "flowchart":
        fields = flowchart(positions, pairs)
    elif actual in ("layers", "swimlane"):
        fields = bands(actual, positions, pairs)
    else:
        fields = flow(actual, positions, pairs, form != actual)
    return {**BASE, "form": actual, **fields}


def seeded_graph(seed):
    random = Random(seed)
    n = random.randint(4, 6)
    positions = random.sample([(col, row) for col in range(3) for row in range(3)], n)
    pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
    pairs.sort(key=lambda pair: (sum(abs(a-b) for a, b in zip(positions[pair[0]], positions[pair[1]])), random.random()))
    seen, links = {0}, []
    while len(seen) < n:
        edge = next((a, b) for a, b in pairs if a in seen and b not in seen)
        links.append(edge)
        seen.add(edge[1])
    if len(links) < min(5, n):
        links.append(next((a, b) for a, b in pairs if (a, b) not in links and (b, a) not in links))
    return positions, links


def spines(root):
    for edge in root.iter(SVG+"path"):
        if edge.get("data-diagram-edge") == "true":
            spine, _ = diagram_check.path_geometry(edge.get("d"), (1, 1, 0, 0))
            yield edge.get("id"), [(a, b) for a, b in spine if a != b]


def review_state(names, transitions):
    return dict(BASE, form="state", states=[dict(id=name, label=name, value=name) for name in names],
                transitions=[dict(relationship(i, a, b), id="t{}".format(i), event=event)
                             for i, (a, b, event) in enumerate(transitions)])


def review_architecture(cells, pairs):
    return dict(BASE, form="architecture",
                cards=[dict(id=id, label=id, role="system", sub=id+".py", col=col, row=row)
                       for id, col, row in cells],
                links=[dict(relationship(i, a, b), id="l{}".format(i), kind="pass",
                            **({"label": label} if label else {}))
                       for i, (a, b, label) in enumerate(pairs)])


def review_layers(pairs):
    layers = [dict(id="y{}".format(i), label="Layer {}".format(i), sub="Part") for i in range(2)]
    nodes = [dict(id=side+str(col), label="Node", sub="node", kind="proc", role="Work", actor_role="system",
                  layer=layer["id"]) for side, layer in zip("ud", layers) for col in range(3)]
    links = [{"from": a, "to": b, "kind": "main", **({"n": i, "note": note} if note else {})}
             for i, (a, b, note) in enumerate(pairs, 1)]
    return dict(BASE, form="layers", asof="2026-12-27", layers=layers, nodes=nodes, links=links)


class FigureTopologiesTest(unittest.TestCase):
    def assert_frame_clearance(self, root, routes):
        plate = root.find('.//{}rect[@fill="url(#plate)"]'.format(SVG))
        if plate is None:
            frame = Rect(*diagram_check.static_viewport(root))
        else:
            x, y, width, height = (float(plate.get(field)) for field in ("x", "y", "width", "height"))
            frame = Rect(x, y, x+width, y+height)
        text = [Rect(*map(float, node.get("data-diagram-box").split())) for node in root.iter(SVG+"text")]
        footer_bottom = max(box.bottom for box in text)
        footer = [box for box in text if abs(box.bottom-footer_bottom) < .01]
        distance_to_frame, distance_to_footer = float("inf"), float("inf")
        for edge in root.findall('.//*[@data-diagram-edge="true"]'):
            stroke = float(edge.get("stroke-width"))/2
            for a, b in routes[edge.get("id")]:
                for x, y in (a, b):
                    distance_to_frame = min(distance_to_frame, x-frame.left-stroke, frame.right-x-stroke,
                                            y-frame.top-stroke, frame.bottom-y-stroke)
                for box in footer:
                    # Include the area to the left of the label occupied by a legend sample.
                    if min(a[0], b[0]) < box.right and max(a[0], b[0]) > box.left-34:
                        distance_to_footer = min(distance_to_footer, box.top-max(a[1], b[1])-stroke)
        for box in text:
            # This includes connector labels and cardinality notes.
            distance_to_frame = min(distance_to_frame, box.left-frame.left, frame.right-box.right,
                                    box.top-frame.top, frame.bottom-box.bottom)
        with self.subTest(clearance="plate edge"):
            self.assertGreaterEqual(distance_to_frame+.001, 16)
        with self.subTest(clearance="legend and source"):
            self.assertGreaterEqual(distance_to_footer+.001, 16)

    def checked(self, data, theme):
        findings, canvas = figure.evaluate(data, theme)
        self.assertEqual(findings, [])
        svg = canvas.svg()
        findings, _, _, complete = diagram_check.svg_check(svg)
        self.assertEqual((findings, complete), ([], True))
        root = ET.fromstring(svg)
        routes = dict(spines(root))
        self.assertTrue(routes)
        if data["form"] in (*CARD_FORMS, "erd", "swimlane"):
            self.assert_frame_clearance(root, routes)
        for id, legs in routes.items():
            self.assertLessEqual(len(legs)-1, 4, id)
        for (left, first), (right, second) in combinations(routes.items(), 2):
            for a, b in first:
                axis = diagram_check.axis(a, b)
                low, high = diagram_check.interval(a, b, axis)
                for c, d in second:
                    if diagram_check.axis(c, d) != axis:
                        continue
                    other_low, other_high = diagram_check.interval(c, d, axis)
                    if max(low, other_low)+.01 < min(high, other_high):
                        self.assertGreaterEqual(abs(a[1-axis]-c[1-axis])+.001, 16, (left, right, a, b, c, d))
        return routes

    def test_common_shapes_in_both_themes(self):
        for form in FORMS:
            for name, (positions, pairs) in TOPOLOGIES.items():
                data = example(form, positions, pairs)
                for theme in THEMES:
                    with self.subTest(form=form, shape=name, theme=theme):
                        if name == "self" and form in NO_SELF:
                            findings, canvas = figure.evaluate(data, theme)
                            self.assertIsNone(canvas)
                            self.assertTrue(any("inside its card" in m for _, _, m in findings), findings)
                        else:
                            self.checked(data, theme)

    def test_seeded_shapes(self):
        for form in FORMS:
            for seed in (0, 1, 3, 7, 10, 13, 21, 29):
                theme = "stage" if seed % 2 else "board"
                with self.subTest(form=form, seed=seed, theme=theme):
                    self.checked(example(form, *seeded_graph(seed)), theme)

    def test_routes_outside_the_cards_widen_only_the_frame(self):
        column_first = ((0, 0), (0, 1), (1, 0), (1, 1))
        data = dict(example("architecture", column_first, TOPOLOGIES["mesh"][1]), source="Order process notes")
        for theme in THEMES:
            with self.subTest(theme=theme):
                self.checked(data, theme)
        _, canvas = figure.evaluate(data, "board")
        root = ET.fromstring(canvas.svg())
        self.assertGreater(canvas.extra_left, 0)
        self.assertEqual(canvas.extra_right, 0)
        self.assertEqual(root.get("viewBox"), "{} 0 {} {}".format(
            -canvas.extra_left, canvas.extra_left+canvas.width, canvas.height))
        text = {node.text: Rect(*map(float, node.get("data-diagram-box").split())) for node in root.iter(SVG+"text")}
        cards = [Rect(*map(float, node.get("data-diagram-box").split()))
                 for node in root.iter(SVG+"rect") if node.get("data-diagram-id")]
        right = max(card.right for card in cards)
        self.assertEqual(min(card.left for card in cards), canvas.theme["margin"])
        self.assertAlmostEqual(text[data["summary"]].right, right)
        self.assertAlmostEqual(text[data["source"]].right, right)

    def test_routes_between_cards_leave_the_frame_unchanged(self):
        for form in (*CARD_FORMS, "erd", "swimlane"):
            for theme in THEMES:
                with self.subTest(form=form, theme=theme):
                    _, canvas = figure.evaluate(example(form, *TOPOLOGIES["chain"]), theme)
                    self.assertEqual((canvas.extra_left, canvas.extra_right), (0, 0))
                    self.assertIn('viewBox="0 0 {} {}"'.format(canvas.width, canvas.height), canvas.svg())

    def test_review_topologies_in_both_themes(self):
        cases = (
            (21, review_state(("A", "B", "C"), (("A", "B", "Reserve"), ("A", "C", "Hide"), ("C", "A", "Restore")))),
            (22, review_state(("Open", "Closed"), (("Open", "Closed", "Close"), ("Closed", "Open", "Reopen")))),
            (23, review_architecture((("a", 0, 0), ("b", 0, 1)), (("a", "b", "Save result"),))),
            (24, review_layers((("u0", "u1", ""), ("u0", "d0", "Call")))),
            (25, review_layers((("d0", "u1", "Read"), ("d1", "u2", "Write")))),
        )
        for issue, data in cases:
            for theme in THEMES:
                with self.subTest(issue=issue, theme=theme):
                    paths = self.checked(data, theme)
                    if issue in (23, 24):
                        (segment,) = next(iter(paths.values()))
                        self.assertEqual(diagram_check.axis(*segment), 1 if issue == 23 else 0)

    def test_square_and_diagonal_in_every_link_order(self):
        data = review_architecture((("web", 0, 0), ("api", 1, 0), ("db", 1, 1), ("job", 0, 1)),
                                   (("web", "api", ""), ("api", "db", ""), ("job", "db", ""),
                                    ("web", "job", ""), ("web", "db", "")))
        for order in permutations(data["links"]):
            for theme in THEMES:
                with self.subTest(order=[link["id"] for link in order], theme=theme):
                    self.checked(dict(data, links=list(order)), theme)

    def test_an_isolated_facing_connection_is_straight(self):
        for form in FORMS:
            for positions in (HORIZONTAL[:2], VERTICAL[:2]):
                for theme in THEMES:
                    with self.subTest(form=form, positions=positions, theme=theme):
                        paths = self.checked(example(form, positions, ((0, 1),)), theme)
                        if form == "flowchart":
                            del paths["wire-link-start"]
                        self.assertEqual(len(paths), 1)
                        expected = 2 if form == "erd" else 0
                        self.assertLessEqual(len(next(iter(paths.values())))-1, expected)

    def test_later_branch_starts_at_its_decision(self):
        data = {**BASE, "form": "flowchart", "nodes": [
            {"id": "start", "kind": "start", "label": "Start"},
            {"id": "order", "label": "Review order"},
            {"id": "stock", "label": "Check stock"},
            {"id": "decision", "kind": "decision", "label": "Is stock available?", "branches": [
                {"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"},
            ]},
            {"id": "ship", "label": "Dispatch"},
            {"id": "wait", "label": "Wait for stock"},
            {"id": "record", "label": "Record outcome"},
            {"id": "done", "kind": "end", "label": "Done"},
            {"id": "later", "kind": "end", "label": "Try again later"},
        ], "links": [
            relationship("open", "start", "order"),
            relationship("count", "order", "stock"),
            relationship("ask", "stock", "decision"),
            relationship("ship", "decision.yes", "ship"),
            relationship("wait", "decision.no", "wait"),
            relationship("record", "ship", "record"),
            relationship("close", "record", "done"),
        ]}
        for target in ("record", "order", "later"):
            for theme in THEMES:
                with self.subTest(target=target, theme=theme):
                    edge = relationship("branch", "wait", target)
                    if target == "order":
                        edge["kind"] = "back"
                    spec = dict(data, links=[*data["links"], edge])
                    paths = self.checked(spec, theme)
                    departure = paths["wire-link-wait"][-1][1]
                    branch = paths["wire-link-branch"]
                    self.assertGreater(departure[1], paths["wire-link-count"][0][0][1]+150)
                    if target == "record":
                        self.assertEqual(diagram_check.axis(*branch[0]), 1)
                        self.assertEqual(diagram_check.axis(*branch[-1]), 0)
                    if target == "later":
                        self.assertGreater(branch[-1][1][1], departure[1])

    def test_vertical_label_uses_the_left_when_the_right_is_occupied(self):
        boxes = {"a": Rect(120, 120, 300, 190), "b": Rect(120, 300, 300, 370)}
        link = Link("transfer", Port("a", ("bottom",)), Port("b", ("top",)),
                    LineLabel(54, 24, side_gap=8))
        bounds = Rect(32, 100, 384, 400)
        wire = route(boxes, [link], bounds=bounds)["transfer"]
        self.assertEqual(wire.label.left-wire.points[0][0], 8)
        wire = route(boxes, [link], bounds=bounds, obstacles=(Rect(221, 210, 285, 282),))["transfer"]
        self.assertEqual(wire.points, ((210, 190), (210, 300)))
        self.assertEqual(wire.points[0][0]-wire.label.right, 8)
