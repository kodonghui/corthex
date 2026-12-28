"""Tests for stepped figures: state changes, routing, geometry, SVG and the CLI."""
import ast
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from _common import PLUGINS, read_text

SKILL = PLUGINS / "corthex" / "skills" / "corthex-diagram"
SCRIPT = SKILL / "scripts" / "stepped-figure.py"
EXAMPLE = SKILL / "assets" / "request-path.json"
GUIDE = SKILL / "references" / "stepped.md"
SVG = "{http://www.w3.org/2000/svg}"
sys.path.insert(0, str(SCRIPT.parent))


def load():
    spec = importlib.util.spec_from_file_location("corthex_stepped_figure", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


figure = load()


def example():
    return json.loads(read_text(EXAMPLE))


def small():
    return {
        "title": "An invented service", "caption": "Numbers, if any, are invented.",
        "nodes": [
            {"id": "a", "label": "A", "kind": "term", "x": 0, "y": 30},
            {"id": "b", "label": "B", "kind": "proc", "x": 60, "y": 30},
            {"id": "c", "label": "C", "kind": "store", "x": 100, "y": 100},
        ],
        "links": [{"id": "ab", "from": "a", "to": "b"},
                  {"id": "bc", "from": "b", "to": "c"}],
        "steps": [
            {"title": "Begin", "kind": "setup", "note": "Start with two nodes.",
             "show": ["a", "b"], "flows": [{"via": ["a", "b"]}]},
            {"title": "Read a store", "kind": "recap", "note": "Add the store.",
             "add": ["c"], "flows": [{"via": ["c", "b"], "line": "read"}], "changes": ["+ C and link"]},
        ],
    }


def codes(data):
    return {(code, level) for code, level, _ in figure.check(data)}


def parse(model, index):
    return ET.fromstring(figure.frame(model, index).svg())


def node_positions(root):
    return {g.get("data-node-index"): g.get("data-box") for g in root.iter(SVG+"g")
            if g.get("data-state") == "visible"}


def text_box(element):
    return figure.Rect(*map(float, element.get("data-diagram-box").split()))


def run(*args, env=None):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, timeout=30, env=env)


class SpecTest(unittest.TestCase):
    def test_the_worked_example_has_no_findings(self):
        self.assertEqual(figure.check(example()), [])

    def test_missing_refs_kinds_and_invalid_coordinates(self):
        for mutate, rule in (
            (lambda d: d["links"][0].update({"to": "absent"}), "S2"),
            (lambda d: d["nodes"][0].update(kind="unknown"), "S2"),
            (lambda d: d["steps"][0]["flows"][0].update(line="unknown"), "S2"),
            (lambda d: d["steps"][0].update(show=["absent"]), "S2"),
            (lambda d: d.update(zones=[{"label": "Zone", "nodes": ["absent"]}]), "S2"),
            (lambda d: d["links"][0].update(steps=[2, 1]), "S2"),
            (lambda d: d["nodes"][0].update(x=101), "S3"),
            (lambda d: d["nodes"][0].update(y="not a number"), "S3"),
            (lambda d: d["nodes"][0].update(x=True), "S3"),
            (lambda d: d["nodes"][0].update(x=float("nan")), "S3"),
        ):
            data = small()
            mutate(data)
            self.assertIn((rule, "error"), codes(data))

    def test_flow_requires_existing_visible_link(self):
        data = small()
        data["steps"][0]["flows"] = [{"via": ["a", "c"]}]
        self.assertIn(("S5", "error"), codes(data))
        data = small()
        data["steps"][0]["flows"] = [{"via": ["b", "c"]}]
        self.assertIn(("S5", "error"), codes(data))
        data = small()
        data["links"][0]["steps"] = [2, 2]
        self.assertIn(("S5", "error"), codes(data))
        data = small()
        data["steps"][0]["flows"] = [{"via": ["a"]}]
        self.assertIn(("S5", "error"), codes(data))

    def test_active_moves_touching_stores_require_the_correct_line_kind(self):
        bad = [
            {"via": ["b", "c"]}, {"via": ["c", "b"]},
            {"via": ["b", "c"], "line": "pass"}, {"via": ["c", "b"], "line": "pass"},
            {"via": ["b", "c"], "line": "read"}, {"via": ["c", "b"], "line": "write"},
            {"via": ["a", "b"], "line": "read"}, {"via": ["a", "b"], "line": "write"},
            {"via": ["a", "b", "c"], "line": "pass"},
        ]
        for flow in bad:
            with self.subTest(flow=flow):
                data = small()
                data["steps"][1]["flows"] = [flow]
                findings, model = figure.evaluate(data)
                self.assertTrue(any(code == "S5" and level == "error"
                                    and "step 2.flows[0]" in msg for code, level, msg in findings), findings)
                self.assertIsNone(model)

    def test_store_reads_and_writes_and_inactive_connections_are_valid(self):
        for flow in ({"via": ["c", "b"], "line": "read"},
                     {"via": ["b", "c"], "line": "write"},
                     {"via": ["a", "b"]}):
            with self.subTest(flow=flow):
                data = small()
                data["steps"][1]["flows"] = [flow]
                findings, model = figure.evaluate(data)
                self.assertFalse(any(level == "error" for _, level, _ in findings), findings)
                self.assertIsNotNone(model)

    def test_ambiguous_link_and_duplicate_ids_are_rejected(self):
        data = small()
        data["links"].append({"id": "second", "from": "a", "to": "b"})
        self.assertIn(("S5", "error"), codes(data))
        data["links"][-1]["id"] = "ab"
        self.assertIn(("S2", "error"), codes(data))

    def test_marks_and_tags_need_visible_nodes(self):
        for field in ("key", "down", "dim", "changed", "tags"):
            data = small()
            data["steps"][0][field] = {"c": "tag"} if field == "tags" else ["c"]
            self.assertIn(("S6", "error"), codes(data), field)

    def test_visibility_operations(self):
        for update in ({"add": ["a"]}, {"remove": ["c"]}, {"add": ["c"], "remove": ["c"]},
                       {"show": ["a"], "add": ["c"]}):
            data = small()
            data["steps"][1].pop("add")
            data["steps"][1].update(update)
            self.assertIn(("S15", "error"), codes(data))
        data = small()
        data["steps"][0]["remove"] = ["b"]
        self.assertIn(("S15", "error"), codes(data))

    def test_change_prefix_and_add_remove_disagreements(self):
        data = small()
        data["steps"][1]["changes"] = ["wrong"]
        self.assertIn(("S10", "error"), codes(data))
        data = small()
        data["steps"][1]["changes"] = []
        self.assertIn(("S10", "warn"), codes(data))
        data = small()
        data["steps"][1].pop("add")
        data["steps"][1]["flows"] = []
        self.assertIn(("S10", "warn"), codes(data))  # plus without addition
        data = small()
        data["steps"][1].update(remove=["a"], changes=["+ C"])
        self.assertIn(("S10", "warn"), codes(data))  # missing minus
        data = small()
        data["steps"][1]["changes"].append("- Nothing removed")
        self.assertIn(("S10", "warn"), codes(data))  # extra minus

    def test_link_only_change_needs_a_minus_and_plus(self):
        data = example()
        data["steps"][4]["changes"] = ["+ Load balancer"]
        self.assertIn(("S10", "warn"), codes(data))
        data = small()
        data["links"][0]["steps"] = [1, 1]
        data["steps"][1]["changes"] = ["+ C"]
        self.assertIn(("S10", "warn"), codes(data))
        data["steps"][1]["changes"].append("- Previous connection")
        self.assertNotIn(("S10", "warn"), codes(data))

    def test_undefined_metric_is_rejected_and_values_persist(self):
        data = small()
        data["steps"][0]["metrics"] = {"missing": "4"}
        self.assertIn(("S16", "error"), codes(data))
        data = example()
        findings, model = figure.evaluate(data)
        self.assertEqual(findings, [])
        self.assertEqual(model.states[4]["metrics"]["read-time"], "1 ms")
        self.assertEqual(model.states[5]["metrics"], model.states[4]["metrics"])
        chips = [next(rect for rect in parse(model, i).iter(SVG+"rect") if rect.get("data-metric-index") == "0")
                 for i in range(len(model.steps))]
        positions = [tuple(rect.get(k) for k in ("x", "y", "width", "height")) for rect in chips]
        self.assertEqual(len(set(positions)), 1)

    def test_unknown_fields_are_warnings_and_not_echoed(self):
        data = small()
        data["ignored-"+"field"] = {"unrecognised": "not rendered"}
        data["nodes"][0]["role"] = "ignored"
        data["steps"][0]["unexpected"] = "ignored"
        data["labels"] = {"not-a-label": "ignored"}
        findings, model = figure.evaluate(data)
        self.assertEqual(sum(code == "S1" and level == "warn" for code, level, _ in findings), 4)
        self.assertNotIn("ignored-field", str(findings))
        self.assertNotIn("not rendered", figure.frame(model, 0).svg())

    def test_all_advisory_rules_are_named(self):
        data = small()
        data["nodes"][1].update(x=0, y=30)
        self.assertIn(("S4", "warn"), codes(data))
        data = small()
        data["steps"][0].update(title="", note="")
        self.assertTrue({("S7", "warn"), ("S9", "warn")} <= codes(data))
        data = small()
        data["steps"][0]["note"] = "x"*221
        self.assertIn(("S7", "warn"), codes(data))
        data["steps"][0]["title"] = "One\nTwo"
        self.assertIn(("S9", "warn"), codes(data))
        data = small()
        extra = ["n{}".format(i) for i in range(13)]
        data["nodes"] += [{"id": n, "label": n, "kind": "proc", "x": i*7, "y": 0}
                          for i, n in enumerate(extra)]
        data["steps"][1]["add"] += extra
        self.assertTrue({("S8", "warn"), ("S13", "warn")} <= codes(data))
        data["steps"][0]["show"] += extra
        data["steps"][1]["add"] = ["c"]
        self.assertIn(("S12", "warn"), codes(data))
        data = small()
        data["steps"] = data["steps"][:1]
        self.assertTrue({("S11", "warn"), ("S12", "warn"), ("S19", "warn")} <= codes(data))
        data = small()
        data["steps"][1]["kind"] = "wrong"
        self.assertIn(("S14", "warn"), codes(data))
        data = small()
        data["steps"][1] = {"title": "Same picture", "note": "No visible change.",
                            "kind": "recap", "flows": [{"via": ["a", "b"]}]}
        self.assertIn(("S18", "warn"), codes(data))

    def test_impossible_route_gives_a_field_error_instead_of_drawing_a_fallback(self):
        data = small()
        data["nodes"][0].update(x=0, y=50)
        data["nodes"][1].update(x=100, y=50)
        data["nodes"][2].update(x=50, y=50)
        data["steps"][0]["show"] = ["a", "b", "c"]
        data["steps"][1] = {"title": "Continue", "kind": "recap", "note": "Same connection.",
                            "flows": [{"via": ["a", "b"], "label": "A very long label "*40},
                                      {"via": ["b", "a"], "label": "Another long label "*40}]}
        messages, model = figure.evaluate(data)
        self.assertIsNone(model)
        self.assertTrue(any(code == "S17" and level == "error" and "steps[1].flows" in msg
                            and "frame 2 cannot route link ab" in msg and "Shorten its label" in msg
                            for code, level, msg in messages), messages)

    def test_short_stage_names_the_stage_height_instead_of_painting_a_fallback(self):
        data = small()
        data["size"] = {"stage_height": 100}
        data["metrics"] = [{"id": "time", "label": "Time"}]
        data["steps"][0]["metrics"] = {"time": "20 ms"}
        for theme in figure.THEMES:
            with self.subTest(theme=theme):
                findings, model = figure.evaluate(data, theme)
                self.assertTrue(any(code == "S4" and level == "warn" for code, level, _ in findings))
                self.assertIsNone(model)
                self.assertTrue(any(code == "S17" and level == "error" and "size.stage_height" in msg
                                    for code, level, msg in findings), findings)
                findings, model = figure.evaluate(dict(data, size={"stage_height": 400}), theme)
                self.assertEqual(findings, [])
                self.assertIsNotNone(model)

    def test_annotation_bounds_warn_for_wide_metric_tag_and_nonmember_zone(self):
        data = small()
        data["nodes"][0].update(x=0, y=50)
        data["nodes"][1].update(x=100, y=50)
        data["nodes"][2].update(x=50, y=50)
        data["steps"][0]["show"] += ["c"]
        data["steps"][1].pop("add")
        data["steps"][1]["changes"] = []
        data["zones"] = [{"label": "Only outer nodes", "nodes": ["a", "b"]}]
        data["metrics"] = [{"id": "count", "label": "Long metric label "*20}]
        data["steps"][0]["metrics"] = {"count": "Long value "*40}
        data["steps"][0]["tags"] = {"b": "Long tag "*50}
        messages = figure.check(data)
        for phrase in ("chip leaves", "encloses a nonmember", "leaves the stage or overlaps another drawing element"):
            self.assertTrue(any(code == "S17" and phrase in msg for code, _, msg in messages), messages)

    def test_zone_includes_member_tags_and_warns_for_wide_group_label(self):
        data = small()
        data["zones"] = [{"label": "Long group title "*20, "nodes": ["a"]}]
        data["steps"][0]["tags"] = {"a": "Note"}
        findings, model = figure.evaluate(data)
        box = model.zone_box(data["zones"][0], 0)
        self.assertGreater(box[3], model.tag_boxes(0)["a"][3])
        self.assertTrue(any(code == "S17" and "group label does not fit" in msg
                            for code, _, msg in findings))

    def test_zone_warns_for_nonmember_tag_even_when_box_is_outside(self):
        data = small()
        data["nodes"][0].update(x=50, y=70)
        data["nodes"][1].update(x=50, y=35)
        data["zones"] = [{"label": "Zone", "nodes": ["a"]}]
        data["steps"][0]["tags"] = {"b": "B note"}
        findings, model = figure.evaluate(data)
        box = model.zone_box(data["zones"][0], 0)
        self.assertFalse(figure.overlap(box, model.box["b"]))
        self.assertTrue(figure.overlap(box, model.tag_boxes(0)["b"]))
        self.assertTrue(any(code == "S17" and "step 1.zones[0]" in msg
                            and "encloses a nonmember" in msg for code, _, msg in findings))

    def test_status_chips_stay_inside_the_card_below_the_zone_heading(self):
        data = small()
        data["zones"] = [{"label": "Store", "nodes": ["c"]}]
        findings, model = figure.evaluate(data)
        self.assertEqual(findings, [])
        label = model.zone_label_box(data["zones"][0], 1)
        self.assertLess(label[3], model.box["c"][1])
        card = parse(model, 1).find(".//*[@data-node-index='2']")
        self.assertIn("+ New", [el.text for el in card.iter(SVG+"text")])

    def test_tag_near_added_box_reports_node_position(self):
        data = small()
        data["nodes"][0].update(x=50, y=20)
        data["nodes"][1].update(x=100, y=0)
        data["nodes"][2].update(x=50, y=52, kind="proc")
        data["steps"][1]["flows"][0]["line"] = "pass"
        data["steps"][1]["tags"] = {"a": "A tag extends across the box"}
        findings, model = figure.evaluate(data)
        tag = model.tag_boxes(1)["a"]
        self.assertTrue(figure.overlap(tag, model.box["c"], 2))
        self.assertTrue(any(code == "S17" and "step 2.tags: tag for nodes[0]" in msg for code, _, msg in findings))

    def test_first_specific_label_takes_precedence_with_a_warning(self):
        data = small()
        data["steps"][0]["flows"][0].update(label="general", labels=["specific"])
        findings, model = figure.evaluate(data)
        self.assertIn(("S1", "warn"), {(code, level) for code, level, _ in findings})
        self.assertEqual(model.states[0]["moves"][0][-1], "specific")
        data["steps"][0]["flows"][0]["labels"] = [""]
        self.assertEqual(figure.evaluate(data)[1].states[0]["moves"][0][-1], "general")

    def test_worked_example_all_svg_frames_pass_route_lint(self):
        from test_diagram import diagram_check

        for theme in figure.THEMES:
            findings, model = figure.evaluate(example(), theme)
            self.assertEqual(findings, [])
            for i in range(len(model.steps)):
                with self.subTest(theme=theme, step=i+1):
                    canvas = figure.frame(model, i)
                    source = canvas.svg()
                    self.assertEqual(source, figure.frame(model, i).svg())
                    found, _, count, complete = diagram_check.svg_check(source)
                    self.assertTrue(complete)
                    self.assertGreater(count, 0)
                    self.assertEqual(found, [])
                    root = ET.fromstring(source)
                    self.assertTrue(all(float(el.get("font-size")) >= 11 for el in root.iter(SVG+"text")))
                    routes, labels, _ = model.frame_geometry(i)
                    card_ids = model.states[i]["vis"] | model.states[i]["removed"]
                    cards = [model.card_bounds(i, nid) for nid in card_ids]
                    for j, (source, target, points, _, _, number) in enumerate(routes):
                        if source in ("client", "balancer") and target in ("balancer", "app") and i >= 4:
                            self.assertEqual(len(points), 2)
                        self.assertTrue(all(math.dist(a, b) >= figure.MIN_STEP-.001
                                            for a, b in zip(points[1:-2], points[2:-1])))
                        for a, b in zip(points, points[1:]):
                            vertical = a[0] == b[0]
                            low, high = sorted((a[int(vertical)], b[int(vertical)]))
                            for card in cards:
                                lo, hi = (card.top, card.bottom) if vertical else (card.left, card.right)
                                edges = (card.left, card.right) if vertical else (card.top, card.bottom)
                                if max(low, lo) < min(high, hi):
                                    self.assertGreaterEqual(min(abs(a[int(not vertical)]-edge) for edge in edges), 23.999)
                        if not number:
                            continue
                        x, y = points[-1]
                        b = model.card_bounds(i, target)
                        self.assertTrue(b.left <= x <= b.right and b.top <= y <= b.bottom)
                        self.assertTrue(x in (b.left, b.right) or y in (b.top, b.bottom))
                        self.assertIsNotNone(root.find(".//*[@data-diagram-arrow-for='wire-{}']".format(j)))
                        self.assertIsNotNone(root.find(".//*[@data-diagram-port-for='wire-{}']".format(j)))
                    for _, label, _ in labels:
                        for card in cards:
                            dx = max(0, card.left-label.right, label.left-card.right)
                            dy = max(0, card.top-label.bottom, label.top-card.bottom)
                            self.assertGreaterEqual(math.hypot(dx, dy), 15.999)
                    covered = {"wire-{}".format(j) for j, _, on_line in labels if on_line}
                    self.assertEqual({el.get("data-diagram-label-for")
                                      for el in root.findall(".//*[@data-diagram-label-for]")}, covered)
            source = figure.sheet(model, [0, 2, 0], 2)
            found, _, count, complete = diagram_check.svg_check(source)
            self.assertEqual(found, [])
            self.assertTrue(complete)
            self.assertGreater(count, 0)

    def test_small_row_offsets_use_straight_connectors_in_recap(self):
        from test_diagram import diagram_check
        data = small()
        data["nodes"][1].update(x=50, y=34, sub="Process")
        data["nodes"][2].update(y=30)
        data["steps"][1]["flows"].append({"via": ["a", "b"]})
        findings, model = figure.evaluate(data)
        self.assertEqual(findings, [])
        routes, _, _ = model.frame_geometry(1)
        self.assertEqual(len(routes), 2)
        for _, _, points, _, _, _ in routes:
            self.assertEqual(len(points), 2)
            self.assertEqual(points[0][1], points[1][1])
        svg = figure.frame(model, 1).svg()
        found, _, edges, complete = diagram_check.svg_check(svg)
        self.assertEqual(found, [])
        self.assertEqual(edges, 2)
        self.assertTrue(complete)

    def test_worked_example_routes_use_the_card_row_and_column(self):
        for theme in figure.THEMES:
            with self.subTest(theme=theme):
                findings, model = figure.evaluate(example(), theme)
                self.assertEqual(findings, [])
                cache, app, database = (figure.Rect(*model.box[n]) for n in ("cache", "app", "database"))
                self.assertEqual(cache.center[0], app.center[0])
                self.assertEqual(database.center[0], app.center[0])
                self.assertGreaterEqual(min(app.top-cache.bottom, database.top-app.bottom), 64)

                for i in range(len(model.steps)):
                    routes, labels, _ = model.frame_geometry(i)
                    for j, (_, _, points, kind, text, _) in enumerate(routes):
                        if kind not in ("read", "write"):
                            continue
                        self.assertEqual(len(points), 2)
                        (x, y), (u, v) = points
                        self.assertEqual(x, u)
                        self.assertEqual(x, app.center[0])
                        self.assertGreaterEqual(abs(y-v), 64)
                        _, label, on_line = next(item for item in labels if item[0] == j)
                        self.assertFalse(on_line, text)
                        self.assertAlmostEqual(max(label.left-x, x-label.right), 16, places=3)
                        self.assertAlmostEqual(label.center[1], (y+v)/2, places=3)

                idle = next(points for a, b, points, kind, _, _ in model.frame_geometry(2)[0]
                            if (a, b, kind) == ("client", "app", "inactive"))
                self.assertEqual(idle, ((model.box["client"][2], app.center[1]), (app.left, app.center[1])))
                for i in (4, 5):
                    row = [points for _, _, points, kind, _, _ in model.frame_geometry(i)[0] if kind == "pass"]
                    self.assertEqual([len(points) for points in row], [2, 2])
                    self.assertEqual({y for points in row for _, y in points}, {app.center[1]})

    def test_neighbours_stay_straight_with_the_label_beside_the_line(self):
        data = small()
        data["nodes"][1].update(x=34)
        data["nodes"][2].update(x=34, y=78)
        data["links"][0]["label"] = "Sends the whole request"
        data["links"][1]["label"] = "Looks up the saved answer"
        data["steps"][1]["flows"] = [{"via": ["a", "b"]}, {"via": ["b", "c"], "line": "write"}]
        for theme in figure.THEMES:
            with self.subTest(theme=theme):
                findings, model = figure.evaluate(data, theme)
                self.assertEqual(findings, [])
                routes, labels, _ = model.frame_geometry(1)
                self.assertEqual([len(points) for _, _, points, _, _, _ in routes], [2, 2])
                beside = {j: label for j, label, _ in labels}
                (_, y), _ = routes[0][2]
                (x, _), _ = routes[1][2]
                self.assertLess(beside[0].bottom, y)
                self.assertGreater(beside[1].left, x)

    def test_a_clear_inactive_path_gets_room_before_a_bend(self):
        boxes = {
            "left": figure.Rect(150, 200, 220, 248),
            "right": figure.Rect(360, 200, 430, 248),
            "upper": figure.Rect(250, 60, 310, 110),
            "lower": figure.Rect(278, 345, 338, 395),
        }
        links = [
            figure.Link("flow", figure.Port("upper", ("bottom",), 30), figure.Port("lower", ("top",), 30)),
            figure.Link("idle", figure.Port("left", ("right",), 24), figure.Port("right", ("left",), 24)),
        ]
        paths = figure.route(boxes, links, bounds=figure.Rect(0, 0, 600, 460), straight_first=True)
        self.assertEqual(paths["idle"].points, ((220, 224), (360, 224)))
        self.assertGreater(len(paths["flow"].points), 2)

    def test_stage_fits_legacy_positions_and_connector_labels(self):
        from test_diagram import diagram_check

        data = example()
        data["size"].update(stage_width=1000, stage_height=480, column_width=340)
        for node, x in zip(data["nodes"], (0, 26, 54, 100, 100)):
            node["x"] = x
            node.pop("detail")
            node.pop("icon", None)
            node.pop("tone", None)
        data["steps"][0]["flows"][1]["label"] = "20 ms"
        data["steps"][4]["flows"][0]["labels"] = ["request", "route"]
        for i in (1, 5):
            data["steps"][i]["key"] = data["steps"][i].pop("accent")

        findings, model = figure.evaluate(data, "stage")
        self.assertEqual(findings, [])
        self.assertGreaterEqual(model.sw, data["size"]["stage_width"])
        self.assertLessEqual(model.sw, model.panel_width)
        found, _, count, complete = diagram_check.svg_check(figure.sheet(model, list(range(6)), 2))
        self.assertEqual(found, [])
        self.assertTrue(complete)
        self.assertEqual(count, 18)

    def test_routes_around_a_box_added_to_the_same_row(self):
        from test_diagram import diagram_check

        data = small()
        data["size"] = {"stage_width": 1000}
        data["nodes"][1].update(x=100, y=34, sub="Process")
        data["nodes"][2].update(x=25, y=44, kind="proc")
        data["links"].pop()
        data["steps"][1] = {"title": "Continue", "kind": "recap", "note": "Add a nearby node.",
                            "flows": [{"via": ["a", "b"]}], "add": ["c"], "changes": ["+ C"]}
        findings, model = figure.evaluate(data)
        self.assertEqual(findings, [])
        first, last = (model.frame_geometry(i)[0][0][2] for i in range(2))
        self.assertEqual(len(first), 2)
        self.assertGreater(len(last), 2)
        self.assertIn("Q", parse(model, 1).find(".//*[@id='wire-0']").get("d"))
        self.assertEqual(diagram_check.svg_check(figure.frame(model, 1).svg())[0], [])
        positions = [node_positions(parse(model, i)) for i in (0, 1)]
        self.assertEqual(positions[0], {key: positions[1][key] for key in positions[0]})

    def test_invalid_icon_tone_and_excessively_wide_name_are_errors(self):
        for field in ("icon", "tone"):
            data = small()
            data["nodes"][0][field] = "unsupported"
            self.assertIn(("S2", "error"), codes(data))
        data = small()
        data["nodes"][0]["label"] = "긴 이름 " * 200
        self.assertIn(("S17", "error"), codes(data))


class SvgTest(unittest.TestCase):
    def test_english_closed_steps_use_two_lines_at_the_same_size(self):
        data = small()
        data.update(lang="en", title="Data flow")
        long_title = "Read the stored value for the next request before sending the response"
        data["steps"][1]["title"] = long_title
        data["steps"].append({"title": "Review", "kind": "recap", "note": "Review the direct connection.",
                              "flows": [{"via": ["a", "b"]}]})
        for theme in figure.THEMES:
            with self.subTest(theme=theme):
                findings, model = figure.evaluate(data, theme)
                self.assertEqual(findings, [])
                root = parse(model, 0)
                long_lines = root.find(".//*[@data-step-number='2']").findall(SVG+"text")[1:]
                short_line = root.find(".//*[@data-step-number='3']").findall(SVG+"text")[1]
                self.assertEqual(len(long_lines), 2)
                self.assertEqual(" ".join(el.text for el in long_lines), long_title)
                self.assertEqual({el.get("font-size") for el in [*long_lines, short_line]}, {"13"})
                self.assertIn("Data flow", [el.text for el in root.iter(SVG+"text")])

    def test_shared_badges_and_accent_budget(self):
        data = small()
        data.update(lang="ko", labels={"inactive": "바깥"})
        for node in data["nodes"]:
            node.update(actor_role="system", chips=[{"label": "공개 범위", "tone": "info"}])
        data["nodes"][0]["detail"] = "요청 시작"
        data["steps"][0]["flows"][0]["label"] = "요청 시작"
        data["nodes"][2]["detail"] = "저장소 읽기"
        data["steps"][1]["flows"][0]["label"] = "저장소 읽기"
        data["steps"][1]["accent"] = ["b", "c"]
        findings, model = figure.evaluate(data)
        self.assertTrue(any(code == "S17" and "highlighted border" in msg for code, _, msg in findings))
        first, recap = parse(model, 0), parse(model, 1)
        labels = [el.text for el in first.iter(SVG+"text")]
        for item in ("시스템", "공개 범위", "요청 시작"):
            self.assertEqual(labels.count(item), 1)
        recap_labels = [el.text for el in recap.iter(SVG+"text")]
        self.assertIn("바깥", recap_labels)
        self.assertIn("1 · 저장소 읽기", recap_labels)
        self.assertEqual([el.get("data-node-index") for el in recap.findall(".//*[@data-accent='true']")], ["1"])

    def test_worked_example_card_content_stays_aligned_through_state_changes(self):
        for theme in figure.THEMES:
            findings, model = figure.evaluate(example(), theme)
            self.assertEqual(findings, [])
            self.assertEqual(model.width, 1440)
            roots = [parse(model, i) for i in range(len(model.steps))]
            for i, root in enumerate(roots):
                metric = root.find(".//*[@data-metric-index='0']")
                first_card = min(box[0] for box in model.box.values())
                self.assertAlmostEqual(float(metric.get("x")), model.offset+first_card, places=3)
                legend = root.find(".//*[@data-legend='series']")
                labels = {el.text for el in legend.iter(SVG+"text")}
                keys = ("pass", "write", "read", "inactive", "new", "changed", "key", "down", "dim")
                self.assertEqual(labels, {model.words[k] for k in keys} | {"+", "~", "×"})
                self.assertTrue({"미사용", "추가"} <= labels)
                source = next(el for el in root.iter(SVG+"text") if el.text == model.header["source"])
                inset = model.theme["board_inset"] if theme == "board" else 0
                self.assertAlmostEqual(model.height-inset-text_box(source).bottom, 24, places=3)
                self.assertTrue(all(model.left+figure.PANEL_INSET <= model.offset+x <=
                                    model.left+model.panel_width-figure.PANEL_INSET and
                                    figure.PANEL_INSET <= y <= model.sh-figure.PANEL_INSET
                                    for _, _, route, _, _, _ in model.frame_geometry(i)[0] for x, y in route))

            marked, normal = (roots[i].find(".//*[@data-node-index='3']") for i in (2, 3))
            self.assertEqual(marked.get("data-box"), normal.get("data-box"))
            marked_labels = {el.text: text_box(el) for el in marked.iter(SVG+"text")}
            normal_labels = {el.text: text_box(el) for el in normal.iter(SVG+"text")}
            self.assertEqual(marked_labels["캐시"], normal_labels["캐시"])
            self.assertAlmostEqual(marked_labels["시스템"].center[1], marked_labels["캐시"].center[1])
            self.assertAlmostEqual(marked_labels["+ 추가"].center[1], normal_labels["읽은 값의 사본을 보관"].center[1])
            self.assertEqual(marked.findall(SVG+"line"), [])
            pill = next(rect for rect in marked.findall(SVG+"rect") if rect.get("height") == "22")
            y = float(pill.get("y"))
            card = model.offset_rect(model.box["cache"])
            self.assertGreaterEqual(y-card.top, 14)
            self.assertGreaterEqual(card.bottom-(y+22), 14)

            names_y, detail_y = set(), set()
            for nid in ("client", "balancer", "app"):
                node = model.nodes[nid]
                group = roots[-1].find(".//*[@data-node-index='{}']".format(model.index[nid]))
                icon_size = str(model.theme["badge_size"])
                icon = next(rect for rect in group.findall(SVG+"rect") if rect.get("width") == icon_size)
                card = model.offset_rect(model.box[nid])
                self.assertAlmostEqual(float(icon.get("y"))-card.top, model.theme["card_padding"])
                texts = {el.text: text_box(el) for el in group.iter(SVG+"text")}
                names_y.add(texts[node["label"]].center[1])
                detail_y.add(texts[node["detail"]].center[1])
            self.assertEqual(len(names_y), 1)
            self.assertEqual(len(detail_y), 1)

            step = roots[-1].find(".//*[@aria-current='step']")
            step_labels = {el.text: text_box(el) for el in step.iter(SVG+"text")}
            self.assertAlmostEqual(step_labels["최종 요청 경로"].center[1], step_labels["정리"].center[1])
            self.assertTrue(any(rect.get("width") == rect.get("height") == "24"
                                for rect in step.findall(SVG+"rect")))
            rule = min(float(line.get("y1")) for line in step.findall(SVG+"line"))
            note_end = max(box.bottom for text, box in step_labels.items()
                           if text in model.steps[-1]["note"])
            self.assertGreaterEqual(rule-note_end, 12)

    def test_optional_node_values_and_chips_render_in_both_states(self):
        data = small()
        data["nodes"][0]["detail"] = "Starts the lookup"
        data["nodes"][1].update(actor_role="ai", detail="Finds the best match",
                                values=[{"label": "Match scope", "value": "Page titles"}],
                                chips=[{"label": "Metadata only", "tone": "info"}])
        data["steps"][1]["changed"] = ["b"]
        data["steps"][1]["changes"].append("~ Matcher updated")
        for theme in figure.THEMES:
            findings, model = figure.evaluate(data, theme)
            self.assertEqual(findings, [])
            self.assertEqual(model.box["a"][1], model.box["b"][1])
            self.assertGreater(model.box["b"][3], model.box["a"][3])
            cards = [parse(model, i).find(".//*[@data-node-index='1']") for i in (0, 1)]
            self.assertEqual(cards[0].get("data-box"), cards[1].get("data-box"))
            for card, detail in zip(cards, ("Finds the best match", "~ Changed")):
                labels = {el.text for el in card.iter(SVG+"text")}
                self.assertTrue({"Match scope", "Page titles", "Metadata only", "AI", detail} <= labels)
                badge = card.find(SVG+"g")
                expected = ET.fromstring('<g xmlns="http://www.w3.org/2000/svg">'+figure.ICONS["bot"]+"</g>")
                self.assertEqual([ET.tostring(el) for el in badge], [ET.tostring(el) for el in expected])

        for field, invalid in (("detail", "First line\nAnd second"), ("values", [{"label": "Missing value"}]),
                               ("chips", [{"label": "Unsupported", "tone": "unknown"}])):
            bad = small()
            bad["nodes"][0][field] = invalid
            errors = figure.check(bad)
            self.assertEqual([(code, level) for code, level, _ in errors], [("S1", "error")])
            self.assertIn("nodes[0]."+field, errors[0][2])

    def test_korean_card_content_fits_three_and_six_nodes_in_both_themes(self):
        from test_diagram import diagram_check

        for count in (3, 6):
            nodes = [{"id": "n{}".format(i), "label": "사용자 요청을 처리하는 서버 {}".format(i+1),
                      "sub": "service_{}".format(i+1), "kind": "proc", "actor_role": "system",
                      "x": i%3*50, "y": i//3*80} for i in range(count)]
            nodes[0].update(icon="shield", tone="violet")
            top = [node["id"] for node in nodes[:3]]
            bottom = [node["id"] for node in nodes[3:]]
            links = [{"id": "a"+a, "from": a, "to": b}
                     for row in (top, bottom) for a, b in zip(row, row[1:])]
            steps = [
                {"title": "첫 줄의 서버로 요청 전달", "note": "세 서버가 차례로 요청을 받습니다.", "kind": "setup",
                 "show": top, "flows": [{"via": top, "label": "사용자 요청"}]},
                {"title": "요청을 나누어 처리", "note": "두 번째 서버가 처리 상태를 바꿉니다.", "kind": "recap",
                 "changed": ["n1"], "flows": [{"via": top}], "changes": ["~ 두 번째 서버 상태"]},
            ]
            if bottom:
                steps[1]["add"] = bottom
                steps[1]["flows"].append({"via": bottom})
                steps[1]["changes"].append("+ 다른 요청을 받는 서버")
            data = {"title": "서버 사이의 요청 경로", "lang": "ko", "nodes": nodes, "links": links, "steps": steps,
                    "size": {"stage_width": 1040, "stage_height": 420}}
            for theme in figure.THEMES:
                with self.subTest(count=count, theme=theme):
                    findings, model = figure.evaluate(data, theme)
                    self.assertEqual(findings, [])
                    svg = figure.frame(model, 1).svg()
                    self.assertEqual(diagram_check.svg_check(svg)[0], [])
                    root = ET.fromstring(svg)
                    self.assertIn(nodes[-1]["label"], [el.text for el in root.iter(SVG+"text")])
                    card = root.find(".//*[@data-node-index='0']")
                    badge = card.find(SVG+"g")
                    self.assertEqual(badge.get("stroke"), model.theme["tone"]["violet"][1])

    def test_example_step_and_node_name_their_alternatives_in_the_step_column(self):
        data = small()
        data["lang"] = "ko"
        data["nodes"][0].update(label="도구 호출", example=True, alternative="답변 뒤 작업을 시작합니다.")
        step = data["steps"][0]
        step.update(title="바로 저장", example=True, alternative="백그라운드에서 저장합니다.")
        findings, model = figure.evaluate(data)
        self.assertEqual(findings, [])
        root = parse(model, 0)
        labels = [el.text for el in root.iter(SVG+"text")]
        self.assertIn("도구 호출 (예시)", labels)
        self.assertIn("바로 저장 (예시)", labels)
        self.assertIn("다른 방식: 백그라운드에서 저장합니다.", labels)
        self.assertIn("도구 호출 (다른 방식): 답변 뒤 작업을 시작합니다.", " ".join(labels))
        self.assertIn(step["alternative"], root.find(SVG+"desc").text)
        step.pop("alternative")
        step.pop("title")
        self.assertTrue({("S20", "warn"), ("S9", "warn")} <= codes(data))

    def test_fixed_positions_hidden_nodes_and_same_legend(self):
        data = example()
        findings, model = figure.evaluate(data)
        self.assertEqual(findings, [])
        known = {}
        legend = None
        for i, step in enumerate(data["steps"]):
            root = parse(model, i)
            self.assertEqual(root.tag, SVG+"svg")
            self.assertIn(step["title"], root.find(SVG+"title").text)
            self.assertIn(step["note"], root.find(SVG+"desc").text)
            current = node_positions(root)
            self.assertEqual(set(current), {str(model.index[n]) for n in model.states[i]["vis"]})
            for nid, box in current.items():
                self.assertEqual(known.setdefault(nid, box), box)
            group = next(g for g in root.iter(SVG+"g") if g.get("data-legend") == "series")
            current_legend = ET.tostring(group)
            self.assertEqual(current_legend, legend or current_legend)
            legend = current_legend
            self.assertNotIn("Decision", [e.text for e in group.iter(SVG+"text")])
            column = next(g for g in root.iter(SVG+"g") if g.get("data-step-column") == "true")
            words = " ".join(e.text or "" for e in column.iter(SVG+"text"))
            self.assertIn(model.words[step["kind"]], words)
            self.assertIn(step["title"], words)
            self.assertEqual(model.words["changes"] in words, bool(step.get("changes")))
        root = parse(model, 0)
        self.assertNotIn(str(model.index["cache"]), node_positions(root))

    def test_removed_node_ghost_only_one_step_and_reappearance(self):
        data = small()
        data["steps"] += [
            {"title": "Remove", "kind": "technique", "note": "Remove the store.",
             "remove": ["c"], "changes": ["- Store and connection"]},
            {"title": "Continue", "kind": "technique", "note": "Keep the starting path.",
             "flows": [{"via": ["a", "b"]}]},
            {"title": "Restore", "kind": "recap", "note": "Bring the store back.",
             "add": ["c"], "changes": ["+ Store and connection"]},
        ]
        data["steps"][1]["kind"] = "solution"
        findings, model = figure.evaluate(data)
        self.assertFalse(any(level == "error" for _, level, _ in findings))
        roots = [parse(model, i) for i in range(5)]
        cid = str(model.index["c"])
        ghosts = [[g for g in r.iter(SVG+"g") if g.get("data-node-index") == cid] for r in roots]
        self.assertEqual(len(ghosts[0]), 0)
        self.assertEqual(ghosts[2][0].get("data-state"), "removed")
        self.assertEqual(len(ghosts[3]), 0)
        self.assertEqual(ghosts[1][0].get("data-box"), ghosts[4][0].get("data-box"))
        self.assertEqual(ghosts[4][0].get("data-state"), "visible")

    def test_svg_escapes_labels_and_can_use_korean_words(self):
        data = small()
        data["lang"] = "ko"
        data["title"] = "단계 & <그림>"
        data["nodes"][0]["label"] = "요청 <예시>"
        data["steps"][0]["changes"] = ["~ 요청 이름"]
        data["labels"] = {"changes": "변경 목록"}
        errors, model = figure.evaluate(data)
        self.assertFalse(any(level == "error" for _, level, _ in errors))
        root = parse(model, 0)
        labels = [e.text for e in root.iter(SVG+"text")]
        self.assertIn("요청 <예시>", labels)
        self.assertIn("준비", labels)
        self.assertIn("변경 목록", labels)
        self.assertIn("단계 & <그림>", root.find(SVG+"title").text)

    def test_zone_uses_only_drawn_members_and_legend_dashed_link_and_kinds(self):
        data = small()
        data["nodes"][1]["kind"] = "decide"
        data["nodes"].append({"id": "d", "label": "Model", "kind": "llm", "x": 0, "y": 100})
        data["steps"][1]["add"].append("d")
        data["zones"] = [{"label": "Data group", "nodes": ["b", "c"]}]
        data["links"][0].update(dash=True, label="Idle")
        findings, model = figure.evaluate(data)
        self.assertFalse(any(level == "error" for _, level, _ in findings))
        roots = [parse(model, i) for i in range(2)]
        zone = [next(r for r in root.iter(SVG+"rect") if r.get("data-zone-index") == "0") for root in roots]
        self.assertGreater(float(zone[1].get("height")), float(zone[0].get("height")))
        self.assertLess(float(zone[0].get("y"))+float(zone[0].get("height")), model.top+model.box["c"][1])
        legend = next(g for g in roots[0].iter(SVG+"g") if g.get("data-legend") == "series")
        labels = [t.text for t in legend.iter(SVG+"text")]
        self.assertTrue({"Dashed connection", "Group", "Decision", "LLM"} <= set(labels))
        self.assertIn("Idle", [t.text for t in roots[1].iter(SVG+"text")])
        self.assertTrue(any(line.get("stroke-dasharray") == "5 4" for line in roots[1].iter(SVG+"path")))

    def test_zone_lasts_through_removed_outline_then_disappears(self):
        data = small()
        data["zones"] = [{"label": "Store group", "nodes": ["c"]}]
        data["steps"] += [
            {"title": "Remove", "kind": "technique", "note": "Remove store.", "remove": ["c"], "changes": ["- Store"]},
            {"title": "Recap", "kind": "recap", "note": "Store is absent."},
        ]
        data["steps"][1]["kind"] = "solution"
        findings, model = figure.evaluate(data)
        self.assertFalse(any(level == "error" for _, level, _ in findings))
        has_zone = [any(r.get("data-zone-index") == "0" for r in parse(model, i).iter(SVG+"rect"))
                    for i in range(4)]
        self.assertEqual(has_zone, [False, True, True, False])

    def test_all_free_text_fields_remain_xml_text(self):
        data = small()
        value = '<&"]]>'
        data.update(title=value, caption=value, zones=[{"label": value, "nodes": ["a"]}],
                    metrics=[{"id": "count", "label": value}])
        data["nodes"][0].update(label=value, sub=value)
        data["steps"][0].update(title=value, note=value, tags={"a": value}, metrics={"count": value},
                                changes=["~ "+value])
        data["steps"][0]["flows"][0]["label"] = value
        findings, model = figure.evaluate(data)
        self.assertFalse(any(level == "error" for _, level, _ in findings))
        root = parse(model, 0)
        self.assertIn(value, root.find(SVG+"title").text)
        self.assertIn(value, root.find(SVG+"desc").text)
        texts = [t.text for t in root.iter(SVG+"text")]
        self.assertGreaterEqual(texts.count(value), 8)
        self.assertIn("1 · "+value, texts)

    def test_unknown_step_kind_does_not_reuse_legend_word(self):
        data = small()
        data["steps"][0]["kind"] = "store"
        _, model = figure.evaluate(data)
        column = next(g for g in parse(model, 0).iter(SVG+"g") if g.get("data-step-column") == "true")
        labels = [t.text for t in column.iter(SVG+"text")]
        self.assertIn("store", labels)
        self.assertNotIn("Store", labels)

    def test_sheet_keeps_requested_order_and_valid_xml(self):
        from test_diagram import diagram_check
        _, model = figure.evaluate(example())
        source = figure.sheet(model, [0, 2, 4], 2)
        findings, _, edges, complete = diagram_check.svg_check(source)
        self.assertEqual(findings, [])
        self.assertGreater(edges, 0)
        self.assertTrue(complete)
        root = ET.fromstring(source)
        nested = root.findall(SVG+"svg")
        self.assertEqual(len(nested), 3)
        self.assertIn("단계 1:", nested[0].find(SVG+"title").text)
        self.assertIn("단계 3:", nested[1].find(SVG+"title").text)
        self.assertIn("단계 5:", nested[2].find(SVG+"title").text)
        self.assertEqual(nested[0].get("x"), nested[2].get("x"))
        self.assertNotEqual(nested[0].get("y"), nested[2].get("y"))


class CliTest(unittest.TestCase):
    def test_stage_font_embeds_once_and_keeps_output_deterministic(self):
        from test_diagram import diagram_check

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            font, dest = base/"local.woff2", base/"sheet.svg"
            font.write_bytes(b"wOF2" + b"\0"*4 + (48).to_bytes(4, "big") + b"\0"*36)
            self.assertEqual(run("--check", "--theme", "stage", "--font", font, "--", EXAMPLE).returncode, 0)
            args = ("--sheet", "6,5,6", "--cols", 2, "--theme", "stage", "--font", font, "-o", dest, "--", EXAMPLE)
            result = run(*args)
            self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
            source = dest.read_bytes()
            self.assertEqual(source.count(b"data:font/woff2;base64,"), 1)
            self.assertEqual(diagram_check.svg_check(source.decode("utf-8"))[0], [])
            self.assertEqual(run(*args).returncode, 0)
            self.assertEqual(dest.read_bytes(), source)
            font.write_bytes(b"wrong format")
            self.assertEqual(run("--check", "--font", font, "--", EXAMPLE).returncode, 2)

    def test_output_paths_and_read_only_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            spec, out = base/"input file.json", base/"output file.svg"
            spec.write_text(json.dumps(example()), encoding="utf-8")
            before = spec.read_bytes()
            result = run("--check", "--", spec)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(b"5 nodes, 6 steps, 0 findings", result.stdout)
            self.assertEqual(set(base.iterdir()), {spec})
            result = run("-o", out, "--", spec)
            self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
            expected = {base/"output file-{}.svg".format(i) for i in range(1, 7)}
            self.assertEqual(set(base.iterdir()), expected | {spec})
            self.assertEqual(spec.read_bytes(), before)
            for path in expected:
                self.assertEqual(ET.parse(path).getroot().tag, SVG+"svg")
            self.assertEqual(run("--step", 3, "-o", out, "--", spec).returncode, 0)
            self.assertIn("단계 3:", ET.parse(out).getroot().find(SVG+"title").text)
            self.assertEqual(run("--sheet", "1,3,5", "--cols", 2, "-o", out, "--", spec).returncode, 0)
            self.assertEqual(len(ET.parse(out).getroot().findall(SVG+"svg")), 3)
            self.assertEqual(run("-o", out, "--sheet", "--", spec).returncode, 0)
            self.assertEqual(len(ET.parse(out).getroot().findall(SVG+"svg")), 6)

    def test_argument_array_preserves_quoted_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            script = base / "skill's script.py"
            script.write_bytes(SCRIPT.read_bytes())
            kit = base / "figurekit"
            shutil.copytree(SCRIPT.parent/"figurekit", kit, ignore=shutil.ignore_patterns("__pycache__"))
            spec, out = base / "reader's notes & data.json", base / "reader's picture & labels.svg"
            spec.write_text(json.dumps(example()), encoding="utf-8")
            original = spec.read_bytes()
            result = subprocess.run([sys.executable, str(script), "--check", "--", str(spec)],
                                    shell=False, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn(b"0 findings", result.stdout)
            self.assertEqual(set(base.iterdir()), {script, kit, spec})
            result = subprocess.run([sys.executable, str(script), "--step", "2", "-o", str(out), "--", str(spec)],
                                    shell=False, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(ET.parse(out).getroot().tag, SVG + "svg")
            self.assertEqual(spec.read_bytes(), original)
            self.assertEqual(set(base.iterdir()), {script, kit, spec, out})

    def test_errors_do_not_write_and_unreadable_or_malformed_is_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            spec, out = base/"input.json", base/"out.svg"
            data = small()
            data["steps"][0]["key"] = ["c"]
            spec.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(run("--check", "--", spec).returncode, 1)
            self.assertEqual(run("-o", out, "--", spec).returncode, 1)
            self.assertEqual(set(base.iterdir()), {spec})
            data = small()
            data["steps"][1]["flows"][0]["line"] = "pass"
            spec.write_text(json.dumps(data), encoding="utf-8")
            result = run("--check", "--", spec)
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"S5 error", result.stdout)
            self.assertEqual(run("-o", out, "--", spec).returncode, 1)
            self.assertEqual(set(base.iterdir()), {spec})
            data = small()
            data["steps"][0]["flows"][0]["labels"] = ["one", "two"]
            spec.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(run("--check", "--", spec).returncode, 2)
            for raw in ("{", "[]", '{"nodes":[],"steps":[]}', '{"nodes":1,"steps":[]}',
                        '{"nodes":[],"nodes":[],"steps":[]}'):
                spec.write_text(raw, encoding="utf-8")
                result = run("--check", "--", spec)
                self.assertEqual(result.returncode, 2, raw)
                self.assertIn(b"S1 error", result.stdout+result.stderr)
            self.assertEqual(run("--check", "--", base/"missing.json").returncode, 2)
            spec.write_text(json.dumps(example()), encoding="utf-8")
            for opts in (("--step", "0"), ("--sheet", "1,no"), ("--sheet", "100"),
                         ("--sheet", "1", "--cols", "0"), ("--cols", "2")):
                self.assertEqual(run(*opts, "-o", out, "--", spec).returncode, 2)
            self.assertEqual(set(base.iterdir()), {spec})

    def test_failed_series_write_reports_partial_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            spec, output = base/"spec.json", base/"out.svg"
            spec.write_text(json.dumps(example()), encoding="utf-8")
            (base/"out-2.svg").mkdir()
            result = run("-o", output, "--", spec)
            self.assertEqual(result.returncode, 2)
            self.assertIn(b"1 of 6 outputs written", result.stdout)
            self.assertEqual(set(base.iterdir()), {spec, base/"out-1.svg", base/"out-2.svg"})

    def test_utf8_console_and_no_html_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp)/"한글 명세.json"
            spec.write_text(json.dumps(example()), encoding="utf-8")
            env = dict(os.environ, PYTHONIOENCODING="ascii", PYTHONUTF8="1")
            result = run("--check", "--", spec, env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("한글 명세.json", result.stdout.decode("utf-8"))
            self.assertEqual(run("--html", str(spec.with_suffix(".html")), "--", spec).returncode, 2)


class SourceTest(unittest.TestCase):
    def test_python_38_standard_library_only_and_guide(self):
        tree = ast.parse(read_text(SCRIPT), feature_version=(3, 8))
        allowed = {"argparse", "collections", "figurekit", "math", "sys", "time"}
        for item in ast.walk(tree):
            if isinstance(item, ast.Import):
                self.assertTrue(all(a.name.split(".")[0] in allowed for a in item.names))
            elif isinstance(item, ast.ImportFrom):
                self.assertIn(item.module.split(".")[0], allowed)
        guide, skill = read_text(GUIDE), read_text(SKILL/"SKILL.md")
        for i in range(1, 21):
            self.assertIn("| S{} |".format(i), guide)
        self.assertIn("references/stepped.md", skill)
        self.assertIn("python3 '<absolute skill directory>/scripts/stepped-figure.py' --check -- '<spec.json>'", guide)
        self.assertIn("../assets/request-path.json", guide)
        for text in (guide, skill):
            self.assertIn("argument array", text)
            self.assertIn(r"`'\''`", text)
            self.assertIn("`''`", text)


if __name__ == "__main__":
    unittest.main()
