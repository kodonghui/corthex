"""Check everyday connection shapes and geometry in the public figure entry point."""
from collections import defaultdict
from itertools import combinations, permutations
import json
from random import Random
import unittest
import xml.etree.ElementTree as ET

from test_diagram_review import SKILL, diagram_check, figure, minimums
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


def context_example(sides, steps):
    actors = [dict(id="a{}".format(i), label="Clinic {}".format(i+1), sub="Bookings", role="person",
                   side=side, row=row) for i, (side, row) in enumerate(sides)]
    flows = [dict(id="{}-{}".format(actor["id"], direction), actor=actor["id"], direction=direction,
                  label="Booking check") for actor in actors for direction in ("in", "out")]
    system = {"label": "Hospital system"}
    if steps:
        system["steps"] = [dict(id="s{}".format(i), label="Function {}".format(i+1), role="system")
                           for i in range(steps)]
    return dict(BASE, form="context", system=system, actors=actors, flows=flows)


def sitemap_example(order, members):
    parents = {"list": "home", "item": "list", "me": "home", "rent": "home"}
    screens = [dict(id=id, label=id.title(), path="/"+id, sections=["List"], status="Live", access="Everyone",
                    **({"parent": parents[id]} if id in parents else {}),
                    **({"shell": "member"} if id in members else {}))
               for id in ("home", *order)]
    return dict(BASE, form="sitemap", shells=[{"id": "member", "label": "Member menu"}], screens=screens)


def rejoining_branches(main, outputs):
    """Two decisions in a row; the first side branch rejoins at the second decision."""
    side = "no" if main == "yes" else "yes"
    nodes = [dict(id="start", label="Return", kind="start")]
    nodes += [dict(id=id, label=label, kind="decision",
                   branches=[dict(id="yes", label="Yes"), dict(id="no", label="No")])
              for id, label in (("broken", "Is it broken?"), ("late", "Is it late?"))]
    nodes += [dict(id="end", label="Done", kind="end"), dict(id="repair", label="Repair it", outputs=outputs),
              dict(id="pause", label="Pause lending", outputs=outputs)]
    pairs = (("start", "broken"), ("broken."+main, "late"), ("broken."+side, "repair"), ("repair", "late"),
             ("late."+main, "end"), ("late."+side, "pause"), ("pause", "end"))
    links = [relationship(i, a, b) for i, (a, b) in enumerate(pairs)]
    for i in (0, 1, 4):
        links[i]["path"] = "key"
    return dict(BASE, form="flowchart", nodes=nodes, links=links)


def drawn(svg):
    """Return the coordinates of every card and the paths of every connector."""
    root = ET.fromstring(svg)
    cards = {node.get("data-diagram-id"): tuple(node.get(field) for field in ("x", "y", "width", "height"))
             for node in root.iter(SVG+"rect") if node.get("data-diagram-id")}
    # Layers number their connectors by input position, so compare the paths alone.
    return cards, sorted(node.get("d") for node in root.iter(SVG+"path") if node.get("data-diagram-edge") == "true")


class ConnectorLegendTest(unittest.TestCase):
    def examples(self):
        forms = minimums()
        flowchart = example("flowchart", HORIZONTAL, ((0, 1), (1, 2), (2, 0)))
        state = review_state(("Draft", "Review"), (("Draft", "Review", "Submit"), ("Review", "Draft", "Retry")))
        state["transitions"][1]["kind"] = "back"
        user_flow = example("user-flow", HORIZONTAL[:2], ((0, 1), (1, 0)))
        user_flow["links"][1]["kind"] = "failure"
        swimlane = example("swimlane", HORIZONTAL[:2], ((0, 1), (1, 0)))
        swimlane["links"][1]["kind"] = "back"
        gantt = dict(BASE, form="gantt", axis={"start": "09:00", "end": "17:00"}, rows=[
            {"id": "draft", "label": "Draft", "bars": [
                {"id": "write", "start": "09:30", "end": "10:30", "label": "Write",
                 "planned": {"start": "09:00", "end": "10:00"}},
            ]},
            {"id": "review", "label": "Review", "bars": [
                {"id": "wait", "start": "11:00", "end": "12:00", "kind": "wait", "label": "Wait"},
                {"id": "check", "start": "13:00", "end": "15:00", "label": "Check"},
            ]},
        ], links=[{"id": "handoff", "from": "write", "to": "wait"},
                  {"id": "review", "from": "wait", "to": "check", "kind": "read"}])
        return (
            (swimlane, (("pass", "일 넘기기"), ("back", "되돌아감")), "read"),
            (flowchart, (("pass", "분기"), ("back", "되돌아감")), "read"),
            (state, (("pass", "상태 전이"), ("back", "되돌아감")), "read"),
            (user_flow, (("pass", "이동"), ("failure", "실패")), "key"),
            (forms["sequence"], (("pass", "요청"), ("back", "응답")), "read"),
            (gantt, (("pass", "작업 순서"), ("read", "읽기")), "back"),
            (forms["stages"], (("key", "단계 순서"),), None),
        )

    def checked(self, data, theme):
        findings, canvas = figure.evaluate(data, theme)
        self.assertEqual(findings, [])
        svg = canvas.svg()
        report, _, _, complete = diagram_check.svg_check(svg)
        self.assertEqual((report, complete), ([], True))
        return svg

    def entries(self, svg, theme, rows=1):
        items = [node for node in ET.fromstring(svg).iter(SVG+"text")
                 if float(node.get("font-size")) == THEMES[theme]["legend_size"]]
        bottom = max(float(node.get("y")) for node in items)
        top = bottom-(rows-1)*THEMES[theme]["legend_row_gap"]
        return [node for node in items if float(node.get("y")) >= top-.01]

    def test_authored_korean_labels_order_and_defaults(self):
        for data, defaults, unused in self.examples():
            for theme in THEMES:
                with self.subTest(form=data["form"], theme=theme):
                    data = dict(data, lang="ko")
                    suffix = ["대기", "점선은 계획"] if data["form"] == "gantt" else []
                    baseline = self.checked(data, theme)
                    self.assertEqual([item.text for item in self.entries(baseline, theme)],
                                     [label for _, label in defaults]+suffix)
                    authored = [{"kind": kind, "label": "연결 안내 {}".format(i)}
                                for i, (kind, _) in enumerate(reversed(defaults), 1)]
                    if unused:
                        absent = {"kind": unused, "label": "그림에 없는 연결"}
                        self.assertEqual(self.checked(dict(data, legend=[absent]), theme), baseline)
                        svg = self.checked(dict(data, legend=[absent, authored[0]]), theme)
                        self.assertEqual([item.text for item in self.entries(svg, theme)],
                                         [authored[0]["label"], defaults[0][1]]+suffix)
                    else:
                        self.assertEqual(self.checked(dict(data, legend=[]), theme), baseline)
                    svg = self.checked(dict(data, legend=authored), theme)
                    self.assertEqual([item.text for item in self.entries(svg, theme)],
                                     [item["label"] for item in authored]+suffix)

    def test_long_korean_legend_wraps_in_the_original_width(self):
        long_label = ("접수한 서류와 검토 결과를 다음 담당자에게 전달합니다 " * 4).strip()
        for data, defaults, _ in self.examples():
            for theme in THEMES:
                with self.subTest(form=data["form"], theme=theme):
                    data = dict(data, lang="ko")
                    baseline = ET.fromstring(self.checked(data, theme))
                    legend = [{"kind": defaults[0][0], "label": long_label}]
                    svg = self.checked(dict(data, legend=legend), theme)
                    self.assertEqual(ET.fromstring(svg).get("width"), baseline.get("width"))
                    first, second = self.entries(svg, theme, rows=2)[:2]
                    self.assertEqual(first.text + " " + second.text, long_label)
                    self.assertEqual(first.get("x"), second.get("x"))
                    self.assertAlmostEqual(float(second.get("y"))-float(first.get("y")),
                                           THEMES[theme]["legend_row_gap"])

    def test_legend_kind_must_be_supported(self):
        data = dict(minimums()["sequence"], legend=[{"kind": "unknown", "label": "다른 연결"}])
        findings, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertIn(("T1", "error"), [(code, level) for code, level, _ in findings])

    def test_every_legend_form_names_the_repeated_kind(self):
        forms = minimums()
        for form, kind in (("swimlane", "back"), ("flowchart", "pass"), ("state", "pass"),
                           ("user-flow", "failure"), ("sequence", "back"), ("gantt", "pass"), ("stages", "key"),
                           ("architecture", "pass"), ("erd", "read"), ("class", "depend"),
                           ("deployment", "pass"), ("data-flow", "read")):
            with self.subTest(form=form, kind=kind):
                legend = [{"kind": kind, "label": "다시 처리"}, {"kind": kind, "label": "확인 요청"}]
                findings, canvas = figure.evaluate(dict(forms[form], legend=legend))
                self.assertIsNone(canvas)
                detail = "legend[1].kind: duplicate kind '{}'. List each connector kind once".format(kind)
                self.assertEqual(findings, [("T2", "error", detail)])

    def test_class_uses_the_relationship_kind_in_its_legend(self):
        data = example("class", HORIZONTAL[:2], ((0, 1),))
        data["lang"] = "ko"
        data["legend"] = [{"kind": "key", "label": "쓰이지 않는 선"}, {"kind": "depend", "label": "자료 참조"}]
        for theme in THEMES:
            with self.subTest(theme=theme):
                entries = [item.text for item in self.entries(self.checked(data, theme), theme)]
                self.assertEqual(entries, ["자료 참조", "+ 공개  ·  − 비공개"])
        findings, canvas = figure.evaluate(dict(data, legend=[{"kind": "pass", "label": "실선"}]))
        self.assertIsNone(canvas)
        self.assertTrue(any(code == "T1" and "legend[0].kind" in message for code, _, message in findings))

    def test_gantt_plan_label_has_its_own_fixed_meaning(self):
        data = next(spec for spec, _, _ in self.examples() if spec["form"] == "gantt")
        data["lang"] = "ko"
        legend = [{"kind": "grade", "label": "시험 연결"}]
        for theme in THEMES:
            with self.subTest(theme=theme):
                self.assertEqual(self.checked(dict(data, legend=legend), theme), self.checked(data, theme))
                links = [data["links"][0], dict(data["links"][1], kind="grade")]
                entries = self.entries(self.checked(dict(data, links=links, legend=legend), theme), theme)
                self.assertEqual([item.text for item in entries], ["시험 연결", "작업 순서", "대기", "점선은 계획"])

    def test_stages_omit_the_legend_if_they_draw_no_connector(self):
        data = minimums()["stages"]
        group = data["groups"][0]
        data["groups"] = [dict(group, stages=group["stages"][:1])]
        for theme in THEMES:
            with self.subTest(theme=theme):
                legend = [{"kind": "key", "label": "진행 순서"}]
                self.assertEqual(self.checked(dict(data, legend=legend), theme), self.checked(data, theme))

    def test_swimlane_return_can_name_a_single_connector(self):
        data, _, _ = self.examples()[0]
        data["links"][1]["label"] = "서류 다시 확인"
        for theme in THEMES:
            for lang, name, other in (("ko", "되돌아감", "수정 요청"), ("en", "Return", "Rework")):
                with self.subTest(theme=theme, lang=lang):
                    svg = self.checked(dict(data, lang=lang), theme)
                    entries = [item.text for item in self.entries(svg, theme)]
                    self.assertIn(name, entries)
                    self.assertNotIn(other, entries)
                    self.assertIn("서류 다시 확인", [node.text for node in ET.fromstring(svg).iter(SVG+"text")])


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
        if data["form"] != "layers":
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
        target_in_the_middle = ((0, 1), (1, 1), (0, 0), (0, 2))
        data = dict(example("architecture", target_in_the_middle, TOPOLOGIES["fan-in"][1]),
                    source="Order process notes")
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

    def test_routes_around_a_flow_stay_clear_of_the_footer(self):
        for form in ("flowchart", "user-flow-auto", "state-auto"):
            for theme in THEMES:
                with self.subTest(form=form, theme=theme):
                    self.checked(example(form, *seeded_graph(17)), theme)

    def test_crossing_diagonals_find_a_way_around(self):
        # Every third of the 24 card orders includes each corner as the first card.
        for positions in tuple(permutations(TOPOLOGIES["mesh"][0]))[::3]:
            with self.subTest(positions=positions):
                self.checked(example("architecture", positions, TOPOLOGIES["mesh"][1]), "stage")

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

    def test_main_line_stays_centred_beside_a_line_around_it(self):
        for form in ("flowchart", "state"):
            data = example(form, *TOPOLOGIES["vertical-skip"])
            for theme in THEMES:
                with self.subTest(form=form, theme=theme):
                    self.checked(data, theme)
                    _, canvas = figure.evaluate(data, theme)
                    root = ET.fromstring(canvas.svg())
                    centres = {float(node.get("x"))+float(node.get("width"))/2
                               for node in root.iter(SVG+"rect") if node.get("data-diagram-id")}
                    straight = [legs[0][0][0] for _, legs in spines(root) if len(legs) == 1]
                    self.assertGreaterEqual(len(straight), 2)
                    self.assertEqual(set(straight), centres)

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

    def test_requests_and_replies_fit_every_context_layout(self):
        places = [(side, row) for side in ("in", "out") for row in (1, 2, 3)]
        for sides in (*combinations(places, 1), *combinations(places, 2), tuple(places)):
            for steps in (0, 2, 4):
                for theme in THEMES:
                    data = context_example(sides[:5], steps)
                    with self.subTest(sides=sides, steps=steps, theme=theme):
                        findings, canvas = figure.evaluate(data, theme)
                        self.assertEqual(findings, [])
                        self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])

    def test_one_shell_has_room_in_every_screen_order(self):
        for members in (("list", "item"), ("me", "rent"), ("me",), ("rent",), ("item",)):
            for order in permutations(("list", "item", "me", "rent")):
                with self.subTest(members=members, order=order):
                    findings, canvas = figure.evaluate(sitemap_example(order, members), "board")
                    self.assertEqual(findings, [])
                    self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])

    def test_link_order_changes_no_coordinates(self):
        fields = {"state": "transitions", "route": "lines"}
        for path in sorted((SKILL/"assets").glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            field = fields.get(data.get("form"), "links")
            if "form" not in data or data["form"] == "context" or len(data.get(field, ())) < 2:
                continue
            for seed, theme in enumerate((*THEMES, *THEMES)):
                with self.subTest(asset=path.stem, seed=seed, theme=theme):
                    links = Random(seed).sample(data[field], len(data[field]))
                    before, after = (figure.evaluate(spec, theme) for spec in (data, dict(data, **{field: links})))
                    self.assertEqual((before[0], after[0]), ([], []))
                    self.assertEqual(drawn(before[1].svg()), drawn(after[1].svg()))

    def test_rejoining_branch_goes_straight_down_to_the_next_decision(self):
        for main in ("yes", "no"):
            for outputs in ([], ["Ticket"], ["Ticket", "Date", "Technician"]):
                for theme in THEMES:
                    with self.subTest(main=main, outputs=len(outputs), theme=theme):
                        data = rejoining_branches(main, outputs)
                        if not outputs:
                            data["nodes"] = [{key: value for key, value in node.items() if key != "outputs"}
                                             for node in data["nodes"]]
                        path = self.checked(data, theme)["wire-link-3"]
                        points = [path[0][0], *(end for _, end in path)]
                        self.assertEqual([y for _, y in points], sorted(y for _, y in points))
                        self.assertEqual([x for x, _ in points], sorted((x for x, _ in points), reverse=True))

    def test_a_returning_transition_is_named_in_the_state_legend(self):
        data = review_state(("Draft", "Review"), (("Draft", "Review", "Submit"), ("Review", "Draft", "Return it")))
        data["transitions"][1]["kind"] = "back"
        for lang, name, other in (("en", "Return", "Response"), ("ko", "되돌아감", "응답")):
            with self.subTest(lang=lang):
                _, canvas = figure.evaluate(dict(data, lang=lang), "board")
                text = [node.text for node in ET.fromstring(canvas.svg()).iter(SVG+"text")]
                self.assertIn(name, text)
                self.assertNotIn(other, text)
