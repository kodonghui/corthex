"""The themed ERD, reusable drawing primitives and routing fixtures."""
import os
from pathlib import Path
import tempfile
from time import perf_counter
import unittest
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run

from figurekit.draw import Canvas, label_space
from figurekit.route import Cell, LineLabel, Link, Port, Rect, RouteError, align_fixed_ports, layout_grid, route
from figurekit.theme import THEMES, WIDTHS
from figurekit.widths import text_advance, text_width


ERD = SKILL / "assets" / "erd-nexus.json"
TITLE = {"title": "Connection map", "summary": "Connections between components.",
         "caption": "Component relationships in the example."}


class ErdTest(unittest.TestCase):
    def test_example_checks_and_renders_deterministically_in_both_themes(self):
        data = example("erd-nexus")
        with tempfile.TemporaryDirectory() as temporary:
            for mode, theme in THEMES.items():
                with self.subTest(theme=mode):
                    check = run("--theme", mode, "--check", "--", ERD)
                    self.assertEqual(check.returncode, 0, check.stdout+check.stderr)
                    self.assertIn(b"0 findings", check.stdout)
                    dest = Path(temporary).resolve() / (mode+".svg")
                    render = run("--theme", mode, "-o", dest, "--", ERD)
                    self.assertEqual(render.returncode, 0, render.stdout+render.stderr)
                    source = dest.read_text(encoding="utf-8")
                    findings, second = figure.evaluate(data, mode)
                    self.assertEqual(findings, [])
                    self.assertEqual(source, second.svg())
                    self.assertEqual(dest.read_bytes(), source.encode())
                    found, _, count, complete = diagram_check.svg_check(source)
                    self.assertEqual((found, count, complete), ([], 9, True))
                    root = ET.fromstring(source)
                    self.assertIn(int(root.attrib["width"]), WIDTHS)
                    self.assertEqual(root.find(SVG+"desc").text, data["caption"])
                    self.assertEqual(root.find(SVG+"title").text, data["title"])
                    texts = [el.text for el in root.iter(SVG+"text")]
                    self.assertEqual(texts.count("N"), 9)
                    self.assertEqual(texts.count("1"), 9)
                    self.assertIn("commit_sha", texts)
                    self.assertIn("user_flow", texts)
                    if mode == "board":
                        self.assertIn("SQLite", texts)
                    else:
                        self.assertNotIn("SQLite", texts)
                    self.assertEqual(sum("data-diagram-id" in el.attrib for el in root.iter(SVG+"rect")), 8)
                    self.assertEqual(sum("data-diagram-port-for" in el.attrib for el in root.iter()), 9)
                    head = root.find(".//*[@data-diagram-arrow-for='wire-file-snapshot']")
                    self.assertEqual(head.get("fill"), theme["wire"]["pass"][0] if mode == "stage" else "none")
                    self.assertTrue(all(float(el.get("font-size")) >= 11 for el in root.iter(SVG+"text")))

    def test_header_uses_measured_board_gap_and_centered_stage_text(self):
        data = example("erd-nexus")
        for mode, t in THEMES.items():
            root = ET.fromstring(Canvas(data, t, 1200, 400).svg())
            text = {el.text: el for el in root.iter(SVG+"text")}
            title = text[data["title"]]
            self.assertEqual(title.get("text-rendering"), "geometricPrecision")
            header_icons = [el for el in root.findall(SVG+"g") if el.get("aria-hidden") == "true"]
            if mode == "board":
                tag = next(el for el in root.findall(SVG+"rect") if el.get("fill") == t["pill"]["tag"][0])
                self.assertAlmostEqual(float(tag.get("x"))-float(title.get("x")) -
                                       text_width(data["title"], t["title_size"], t["title_weight"]), 14, places=3)
                self.assertEqual(len(header_icons), 1)
            else:
                self.assertEqual(header_icons, [])
                self.assertNotIn(data["badge"], text)
                for key in ("title", "summary", "tag"):
                    self.assertEqual((text[data[key]].get("x"), text[data[key]].get("text-anchor")),
                                     ("600", "middle"))

    def test_rows_and_legend_place_neighbors_by_nominal_width(self):
        t = THEMES["board"]
        canvas = Canvas(TITLE, t, 960, 300)
        canvas.row(Rect(56, 122, 400, 155), "snapshot_id", keys=["PK", "FK"], detail="integer")
        canvas.footer(262, [("pass", "요청 전달"), ("read", "읽기")])
        root = ET.fromstring(canvas.svg())
        texts = {e.text: e for e in root.iter(SVG+"text")}
        key = next(e for e in root.iter(SVG+"rect") if e.get("fill") == t["pill"]["info"][0])
        self.assertAlmostEqual(float(texts["snapshot_id"].get("x"))-float(key.get("x")) -
                               float(key.get("width")), 6, places=3)
        legend = [e for e in root.findall(SVG+"path") if e.get("data-diagram-decoration") == "true"]
        item = texts["요청 전달"]
        advance = text_advance(item.text, t["legend_size"], 500)
        self.assertAlmostEqual(float(legend[1].get("d").split()[0][1:])-float(item.get("x"))-advance,
                               t["legend_spacing"], places=3)
        box = list(map(float, item.get("data-diagram-box").split()))
        self.assertAlmostEqual(box[2]-box[0], text_width(item.text, t["legend_size"], 500), places=3)

    def test_footer_has_fixed_backdrop_margin_and_reuses_connector_style(self):
        data = dict(TITLE, source="출처", lang="ko")
        for mode, t in THEMES.items():
            with self.subTest(theme=mode):
                canvas = Canvas(data, t, 960, 320)
                canvas.wire("external", ((120, 250), (260, 250)), "back")
                canvas.footer(300, [("back", "바깥 시스템")])
                root = ET.fromstring(canvas.svg())
                labels = {node.text: node for node in root.iter(SVG+"text")}
                edge = int(root.get("height")) - (t["board_inset"] if mode == "board" else 0)
                for value in ("바깥 시스템", "출처"):
                    bottom = float(labels[value].get("data-diagram-box").split()[3])
                    self.assertAlmostEqual(edge-bottom, 24, places=3)
                connector = root.find(".//*[@id='wire-external']")
                sample = next(node for node in root.findall(SVG+"path")
                              if node.get("data-diagram-decoration") == "true")
                for key in ("stroke", "stroke-width", "stroke-dasharray"):
                    self.assertEqual(sample.get(key), connector.get(key))

    def test_optional_stage_label_uses_its_own_opaque_backing(self):
        data = example("erd-nexus")
        data["tables"] = data["tables"][:2]
        data["links"] = [dict(data["links"][0], label="FK")]
        _, default = figure.evaluate(data)
        _, board = figure.evaluate(data, "board")
        findings, stage = figure.evaluate(data, "stage")
        self.assertEqual(findings, [])
        self.assertEqual(default.svg(), board.svg())
        self.assertNotEqual(board.svg(), stage.svg())
        self.assertIn('data-diagram-label-for="wire-file-snapshot"', stage.svg())
        self.assertNotIn('data-diagram-label-for=', board.svg())
        for canvas in (board, stage):
            self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])

    def test_bad_ids_grid_long_text_and_unknown_fields(self):
        cases = [
            (lambda d: d["links"][0].update({"to": "snaps.unknown"}), "T2", "links[0].to"),
            (lambda d: d["tables"][0].update(col=1), "T3", "grid cells overlap"),
            (lambda d: d["tables"][0]["columns"][0].update(type="Wide text " * 100), "T8", "columns[0]"),
            (lambda d: d["links"][0].update(label="Wide label " * 100), "T8", "links[0].label"),
            (lambda d: d["tables"][0].update(tone=[]), "T1", "tables[0].tone"),
            (lambda d: d["tables"][0]["columns"][1].update(keys=["PK","PK"]), "T2", "columns[1].keys"),
            (lambda d: d["links"][6].pop("path"), "T4", "one connected path"),
            (lambda d: d["tables"][0].update(path="key"), "T4", "join the card"),
        ]
        for change, code, message in cases:
            data = example("erd-nexus")
            change(data)
            with self.subTest(rule=code, message=message):
                findings, canvas = figure.evaluate(data)
                self.assertIsNone(canvas)
                self.assertTrue(any(c == code and level == "error" and message in detail
                                    for c, level, detail in findings), findings)
        data = example("erd-nexus")
        data["tables"][0]["pixel_x"] = 50
        findings, canvas = figure.evaluate(data)
        self.assertIsNotNone(canvas)
        self.assertEqual([(code, level) for code, level, _ in findings], [("T1", "warn")])

    def test_explicit_font_embeds_only_the_supplied_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            font = base / "chosen.woff2"
            dest = base / "erd.svg"
            font.write_bytes(b"wOF2" + b"\0"*4 + (48).to_bytes(4, "big") + b"\0"*36)
            result = run("--font", font, "-o", dest, "--", ERD)
            self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
            source = dest.read_text(encoding="utf-8")
            self.assertIn("data:font/woff2;base64,", source)
            self.assertNotIn(font.name, source)
            self.assertEqual(diagram_check.svg_check(source)[0], [])
            bad_css = source.replace("</style>", "line { stroke-width:999px }</style>")
            self.assertFalse(diagram_check.svg_check(bad_css)[3])
            font.write_bytes(b"not a font")
            self.assertEqual(run("--font", font, "--check", "--", ERD).returncode, 2)


def grid_case(number, count):
    """A varying mesh of near neighbors, with an occasional extra relationship."""
    columns = 2 + number % 3
    positions = [(i % columns, i // columns) for i in range(count)]
    w, h = 128 + number % 4 * 12, 78 + number % 5 * 8
    dx, dy = w+100+number%3*12, h+65+number%4*9
    boxes = {str(i): Rect(52+c*dx, 230+r*dy, 52+c*dx+w, 230+r*dy+h)
             for i, (c,r) in enumerate(positions)}
    joins = []
    for i, (c,r) in enumerate(positions):
        if (c+1, r) in positions:
            joins.append((i, i+1, "right", "left"))
        if (c, r+1) in positions:
            joins.append((i, i+columns, "bottom", "top"))
    if len(joins) < 5:
        joins.extend([(0, count-1, "bottom", "left"), (1, count-1, "right", "right")][:5-len(joins)])
    joins = joins[:20]
    if number % 2:
        joins.reverse()
    links = [Link("e{}".format(i), Port(str(a), (left,)), Port(str(b), (right,)))
             for i, (a, b, left, right) in enumerate(joins)]
    bound = Rect(24, 198, max(b.right for b in boxes.values())+28, max(b.bottom for b in boxes.values())+28)
    return boxes, links, bound, ()


def architecture_case():
    """Nine components, a container heading and fourteen read/write/pass routes."""
    boxes = {
        "callers": Rect(56, 288, 216, 573), "edge": Rect(328, 264, 488, 592),
        "admission": Rect(603, 264, 794, 592), "read": Rect(900, 264, 1064, 366),
        "write": Rect(900, 410, 1064, 592), "engine": Rect(603, 650, 794, 745),
        "backup": Rect(900, 650, 1064, 745), "store": Rect(1184, 264, 1360, 517),
        "folder": Rect(1184, 650, 1360, 745),
    }
    links = []

    def add(a, s1, o1, b, s2, o2, text=""):
        label = label_space(THEMES["stage"], text) if text else None
        links.append(Link("e{}".format(len(links)), Port(a, (s1,), o1), Port(b, (s2,), o2), label))

    for y in (314, 435, 546):
        add("callers", "right", y-288, "edge", "left", y-264, "Push" if y == 435 else "")
        add("edge", "right", y-264, "admission", "left", y-264)
    add("admission", "right", 42, "read", "left", 42)
    add("admission", "right", 216, "write", "left", 70)
    add("store", "left", 58, "read", "right", 58, "Read")
    add("write", "right", 70, "store", "left", 216, "Write")
    add("write", "bottom", 41, "engine", "top", 153)
    add("write", "bottom", 130, "backup", "top", 130)
    add("store", "bottom", 75, "backup", "right", 25)
    add("backup", "right", 70, "folder", "left", 70, "Copy")
    return boxes, links, Rect(32, 219, 1400, 769), (Rect(598, 220, 756, 241),)


class RoutingTest(unittest.TestCase):
    def test_line_label_moves_away_from_a_neighbour_when_there_is_room(self):
        boxes = {"s1": Rect(180, 80, 245, 120), "t1": Rect(180, 260, 245, 300),
                 "s2": Rect(260, 25, 300, 55), "t2": Rect(260, 270, 300, 300)}
        links = [Link("delivery", Port("s1", ("bottom",), 40), Port("t1", ("top",), 40),
                      LineLabel(44, 24, side_gap=8)),
                 Link("receipt", Port("s2", ("bottom",), 15), Port("t2", ("top",), 15))]
        bounds = Rect(40, 0, 360, 350)
        right = ((275, 55), (275, 270))
        for obstacles in ((), (Rect(160, 120, 212, 260),)):
            with self.subTest(obstacles=obstacles):
                wires = route(boxes, links, bounds=bounds, obstacles=obstacles)
                self.assertEqual(wires["receipt"].points, right)
                self.assertEqual(wires["delivery"].points, ((220, 120), (220, 260)))
                label = wires["delivery"].label
                if obstacles:
                    self.assertEqual(label.left, 228)
                    self.assertEqual(label.right, 272)
                else:
                    self.assertLess(label.right, 220)
                    self.assertGreaterEqual(right[0][0]-label.right-1.5, 4)

    def test_optional_card_clearance_applies_to_parallel_runs_and_labels(self):
        boxes = {"a": Rect(80, 170, 220, 320), "b": Rect(460, 170, 570, 320)}
        link = Link("transfer", Port("a", ("right",), 50), Port("b", ("left",), 92),
                    label_space(THEMES["stage"], "Update"))
        wire = route(boxes, [link], bounds=Rect(30, 130, 620, 360), tracks_x=(238, 442),
                     card_clearance=24, label_clearance=16)["transfer"]
        risers = [x for (x, _), (z, _) in zip(wire.points, wire.points[1:]) if x == z]
        self.assertTrue(risers)
        for x in risers:
            self.assertGreaterEqual(min(x-220, 460-x), 24)
        self.assertIsNotNone(wire.label)
        self.assertGreaterEqual(min(wire.label.left-220, 460-wire.label.right), 16)
        adjacent = {"a": boxes["a"], "b": Rect(255, 170, 365, 320)}
        short = Link("short", Port("a", ("right",), 50), Port("b", ("left",), 50))
        self.assertEqual(route(adjacent, [short], bounds=Rect(30, 130, 620, 360),
                               card_clearance=24)["short"].points, ((220, 220), (255, 220)))

    def test_panel_borders_allow_crossing_but_reserve_parallel_clearance(self):
        boxes = {"a": Rect(80, 175, 160, 235), "b": Rect(340, 260, 410, 320)}
        panel = Rect(50, 150, 250, 360)
        link = Link("panel", Port("a", ("right",), 30), Port("b", ("left",), 30))
        points = route(boxes, [link], bounds=Rect(25, 130, 440, 380), tracks_x=(250,), panels=(panel,))["panel"].points
        self.assertNotEqual(len(points), 2)
        for (x, y), (z, w) in zip(points, points[1:]):
            if x == z and max(y, w) > panel.top and min(y, w) < panel.bottom:
                self.assertGreaterEqual(abs(x-panel.right), 14)
        self.assertLess(points[0][0], panel.right)
        self.assertGreater(points[-1][0], panel.right)

    def test_free_port_matches_fixed_height_or_center_of_overlap(self):
        boxes = {"left": Rect(50, 160, 210, 250), "right": Rect(350, 200, 510, 355)}
        bounds = Rect(24, 130, 540, 390)
        for offset, y in ((13, 213), (None, 225)):
            link = Link("wire", Port("left", ("right",)), Port("right", ("left",), offset))
            self.assertEqual(route(boxes, [link], bounds=bounds)["wire"].points, ((210, y), (350, y)))

    def test_part_ports_try_a_straight_run_at_thirty_two_pixels_of_overlap(self):
        boxes = {"card": Rect(80, 170, 160, 250), "parts": Rect(320, 190, 480, 320)}
        bounds = Rect(24, 130, 520, 380)
        start = Port("card", ("right",))
        overlap = Link("part", start, Port("parts", ("left",), 70, span=(28, 112)))
        self.assertEqual(route(boxes, [overlap], bounds=bounds)["part"].points, ((160, 234), (320, 234)))
        narrow = Link("part", start, Port("parts", ("left",), 70, span=(29, 111)))
        self.assertGreater(len(route(boxes, [narrow], bounds=bounds)["part"].points), 2)

    def test_panel_crossing_label_centers_before_the_outermost_border(self):
        boxes = {"entry": Rect(40, 80, 160, 160), "service": Rect(320, 90, 440, 200)}
        bounds = Rect(24, 40, 520, 240)
        panels = (Rect(270, 52, 490, 225), Rect(291, 69, 467, 211))
        entry, service = Port("entry", ("right",)), Port("service", ("left",))
        label = LineLabel(48, 24, panel_clearance=8)
        for start, end in ((entry, service), (service, entry)):
            line = Link("ingress", start, end, label)
            wire = route(boxes, [line], bounds=bounds, panels=panels, label_clearance=16)["ingress"]
            self.assertEqual(len(wire.points), 2)
            self.assertEqual(wire.label.center, (215, 125))
            self.assertGreaterEqual(min(wire.label.left-160, 270-wire.label.right), 8)

    def test_fixed_ports_align_or_get_two_full_turns(self):
        boxes = {"left": Rect(50, 160, 210, 250), "right": Rect(350, 160, 510, 250)}
        link = Link("wire", Port("left", ("right",), 44), Port("right", ("left",), 50))
        aligned = align_fixed_ports(boxes, [link])
        self.assertEqual((boxes["left"].top, aligned["left"].top), (160, 166))
        bounds = Rect(24, 130, 540, 390)
        self.assertEqual(route(aligned, [link], bounds=bounds)["wire"].points, ((210, 210), (350, 210)))
        blocker = Rect(50, 252, 210, 295)
        widened = align_fixed_ports(boxes, [link], obstacles=(blocker,))
        self.assertEqual((widened["left"].top, widened["right"].top), (160, 174))
        self.assertEqual(route(widened, [link], bounds=bounds, obstacles=(blocker,))["wire"].points,
                         ((210, 204), (280, 204), (280, 224), (350, 224)))

    def test_layout_uses_measured_spans_and_smallest_canvas(self):
        cells = [Cell("a", 1, 0, 380, 120, (2, 1)), Cell("b", 1, 1, 140, 85),
                 Cell("c", 2, 1, 200, 100), Cell("d", 6, 2, 140, 100)]
        link = Link("read", Port("a"), Port("c"))
        layout = layout_grid(cells, [link], top=150, margin=56, widths=WIDTHS)
        self.assertEqual(layout.width, 960)
        self.assertEqual(layout.boxes["a"].left, layout.boxes["b"].left)
        self.assertGreaterEqual(layout.boxes["a"].right, layout.boxes["c"].right)
        self.assertEqual(len(layout.tracks_x), 2)

    def test_search_can_find_a_route_with_four_turns(self):
        boxes = {"start": Rect(35, 375, 175, 455), "end": Rect(765, 375, 905, 455)}
        walls = (Rect(265, 196, 310, 490),)
        link = Link("maze", Port("start", ("right",), 40), Port("end", ("left",), 40))
        result = route(boxes, [link], bounds=Rect(24, 196, 936, 640), obstacles=walls)
        self.assertEqual(len(result["maze"].points)-2, 4)
        canvas = Canvas(TITLE, THEMES["stage"], 960, 680)
        for box in boxes.values():
            canvas.card(box)
        for wall in walls:
            canvas.rect(wall, THEMES["stage"]["inner"], obstacle=True)
        canvas.wire(link.id, result["maze"].points)
        findings, _, number, complete = diagram_check.svg_check(canvas.svg())
        self.assertEqual((findings, number, complete), ([], 1, True))
        self.assertEqual(result, route(boxes, [link], bounds=Rect(24, 196, 936, 640), obstacles=walls))
        with self.assertRaisesRegex(RouteError, "maze.*start.*end.*separate figure"):
            route(boxes, [link], bounds=Rect(24, 196, 936, 640),
                  obstacles=(*walls, Rect(535, 353, 580, 640)))

    def test_routes_clear_crossings_or_report_the_obstructed_link_within_three_seconds(self):
        fixtures = [("grid-{}".format(i), grid_case(i, n))
                    for i, n in enumerate([4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
                                           5, 6, 7, 8, 9, 10, 12, 14])]
        fixtures.append(("architecture", architecture_case()))
        blocked = grid_case(0, 5)
        wall_x = min(box.right for box in blocked[0].values())+35
        wall = Rect(wall_x, blocked[2].top, wall_x+22, blocked[2].bottom)
        fixtures.append(("barrier", (*blocked[:3], (wall,))))
        longest = 0
        counts = {"routed": 0, "blocked": 0}
        for name, (boxes, links, bounds, obstacles) in fixtures:
            with self.subTest(layout=name, cards=len(boxes), links=len(links)):
                self.assertTrue(4 <= len(boxes) <= 15)
                self.assertTrue(5 <= len(links) <= 20)
                routed = None
                start = perf_counter()
                try:
                    routed = route(boxes, links, bounds=bounds, obstacles=obstacles)
                except RouteError as exc:
                    self.assertNotEqual(name, "architecture", str(exc))
                    self.assertIn("separate figure", str(exc))
                    self.assertIn(exc.link_id, {link.id for link in links})
                    counts["blocked"] += 1
                    if os.environ.get("CORTHEX_ROUTE_REPORT"):
                        print("{}: {}".format(name, exc), flush=True)
                else:
                    self.assertNotEqual(name, "barrier")
                    self.assertEqual(set(routed), {link.id for link in links})
                    counts["routed"] += 1
                elapsed = perf_counter()-start
                longest = max(elapsed, longest)
                self.assertLess(elapsed, 3)
                if routed is not None:
                    canvas = Canvas(TITLE, THEMES["stage"], max(960, bounds.right+28), bounds.bottom+44)
                    if name == "architecture":
                        canvas.panel(Rect(578, 204, 1090, 760))
                        canvas.text(600, 230, "Container", size=15, fill=THEMES["stage"]["on_background"],
                                    layer="panels")
                    for id, box in boxes.items():
                        canvas.card(box, id=id, soft=True)
                    for link in links:
                        wire = routed[link.id]
                        canvas.wire(link.id, wire.points)
                        if wire.label:
                            canvas.wire_label(link.id, wire.label, "Read", on_line=wire.on_line)
                    findings, _, number, complete = diagram_check.svg_check(canvas.svg())
                    self.assertEqual((findings, number, complete), ([], len(links), True))
        self.assertGreaterEqual(counts["routed"], 12)
        self.assertGreaterEqual(counts["blocked"], 1)
        if os.environ.get("CORTHEX_ROUTE_REPORT"):
            print("Routing fixtures: {} routed, {} blocked, {:.4f}s maximum.".format(
                counts["routed"], counts["blocked"], longest), flush=True)


if __name__ == "__main__":
    unittest.main()
