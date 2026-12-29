"""Checks corthex-diagram's concept figures: the script that draws them, its checks and the worked HNSW example."""

import ast
import copy
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from _common import PLUGINS, read_text

SKILL = PLUGINS / "corthex" / "skills" / "corthex-diagram"
SCRIPT = SKILL / "scripts" / "concept-figure.py"
EXAMPLE = SKILL / "assets" / "hnsw-search.json"
GUIDE = SKILL / "references" / "concept.md"
SVG = "{http://www.w3.org/2000/svg}"
sys.path.insert(0, str(SCRIPT.parent))


def load():
    spec = importlib.util.spec_from_file_location("corthex_concept_figure", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


figure = load()


def example():
    return json.loads(read_text(EXAMPLE))


def codes(data):
    return [(code, level) for code, level, _ in figure.check(figure.Spec(data))]


def small(**frame):
    """Two layers: A and B reach the top, C only the bottom; the question sits near C."""
    data = {
        "layers": [{"id": "L1", "label": "Top"}, {"id": "L0", "label": "Bottom"}],
        "nodes": [{"id": "A", "x": 10, "y": 20, "layer": "L1"}, {"id": "B", "x": 60, "y": 30, "layer": "L1"},
                  {"id": "C", "x": 80, "y": 80}],
        "links": {"L1": [["A", "B"]], "L0": [["A", "B"], ["B", "C"]]},
        "query": {"x": 85, "y": 85},
        "frames": [],
    }
    if frame:
        data["frames"].append(dict({"title": "A step"}, **frame))
    return data


def rect_from_svg(element):
    x, y, w, h = (float(element.get(k)) for k in ("x", "y", "width", "height"))
    return figure.Rect(x, y, x+w, y+h)


def polygon_points(element):
    return [tuple(map(float, p.split(","))) for p in element.get("points").split()]


def box_corners(box):
    return [(x, y) for x in (box.left, box.right) for y in (box.top, box.bottom)]


def hnsw_search(data, layer, entry, ef):
    """The search on one layer from the HNSW paper (Malkov and Yashunin, algorithm 2), on the example's points."""
    nodes = {n["id"]: n for n in data["nodes"]}
    q = data["query"]

    def dist(nid):
        return math.hypot(nodes[nid]["x"] - q["x"], nodes[nid]["y"] - q["y"])

    def neighbours(nid):
        return sorted({b if a == nid else a for a, b in data["links"][layer] if nid in (a, b)})

    visited, candidates, found = {entry}, [entry], [entry]
    while candidates:
        candidates.sort(key=dist)
        c = candidates.pop(0)
        if dist(c) > dist(max(found, key=dist)):
            break
        for e in neighbours(c):
            if e in visited:
                continue
            visited.add(e)
            if len(found) < ef or dist(e) < dist(max(found, key=dist)):
                candidates.append(e)
                found.append(e)
                if len(found) > ef:
                    found.remove(max(found, key=dist))
    return sorted(found, key=dist), visited


class ExampleTest(unittest.TestCase):
    def test_short_arrowhead_stays_within_the_available_span(self):
        for theme in figure.THEMES.values():
            for length in (3, 8):
                with self.subTest(theme=theme["name"], length=length):
                    canvas = figure.Canvas({"title": "", "summary": "", "caption": ""}, theme, 960, 200)
                    figure.plot_line(canvas, (10, 15), (10+length, 15), "path")
                    root = ET.fromstring(canvas.svg())
                    head = next(e for e in root if "points" in e.attrib)
                    xs = [float(point.split(",")[0]) for point in head.get("points").split()]
                    self.assertTrue(all(10 <= x <= 10+length for x in xs))
                    self.assertEqual(max(xs), 10+length)

    def test_example_frame_names_an_alternative_in_its_note(self):
        data = example()
        data["lang"] = "en"
        data["frames"][0].update(title="Start at the top", example=True, alternative="Start on the base layer.")
        spec = figure.Spec(data)
        self.assertEqual(figure.check(spec), [])
        root = ET.fromstring(figure.draw(spec, 1))
        texts = [el.text for el in root.iter(SVG+"text")]
        self.assertIn("Start at the top (example)", texts)
        self.assertIn("Alternative: Start on the base layer.", texts)
        data["frames"][0]["alternative"] = "Bad\0text"
        self.assertIn(("F1", "error"), codes(data))
        data["frames"][0].pop("alternative")
        self.assertIn(("F13", "warn"), codes(data))

    def test_the_worked_example_has_no_findings(self):
        self.assertEqual(codes(example()), [])

    def test_the_example_follows_a_real_hnsw_search(self):
        data = example()
        frames = data["frames"]
        found, _ = hnsw_search(data, "L2", "E", 1)
        self.assertEqual(found, [frames[0]["current"]])
        self.assertEqual(frames[0]["descend"], found[0])
        found, visited = hnsw_search(data, "L1", found[0], 1)
        self.assertEqual(found, [frames[1]["current"]])
        self.assertEqual(set(frames[1]["visited"]) | {frames[1]["current"]}, visited)
        entry = found[0]
        found, _ = hnsw_search(data, "L0", entry, 3)
        self.assertEqual(found, frames[4]["list"])
        self.assertEqual(found[0], frames[4]["result"])
        found, visited = hnsw_search(data, "L0", entry, 1)
        self.assertEqual(found, [frames[5]["result"]])
        self.assertEqual(set(frames[5]["visited"]) | {frames[5]["result"]}, visited)
        self.assertNotEqual(frames[5]["result"], frames[4]["result"])

    def test_a_node_keeps_its_place_on_every_layer(self):
        spec = figure.Spec(example())
        for active in (None, "L2", "L0"):
            lay = figure.Layout(spec, active)
            for nid, node in spec.nodes.items():
                xs = {round(lay.point(li, node["x"], node["y"])[0], 3)
                      for li, lid in enumerate(spec.layers) if spec.on_layer(nid, lid)}
                with self.subTest(active=active, node=nid):
                    self.assertEqual(len(xs), 1)

    def test_every_frame_draws_its_current_scene_below_the_plot(self):
        from test_diagram import diagram_check

        spec = figure.Spec(example())
        placements = sum(1 for nid in spec.nodes for lid in spec.layers if spec.on_layer(nid, lid))
        for theme in figure.THEMES:
            source = figure.draw(spec, theme=theme)
            self.assertEqual(source, figure.draw(spec, theme=theme))
            structure = ET.fromstring(source)
            self.assertEqual(structure.tag, SVG + "svg")
            self.assertEqual(len(structure.findall(".//*[@data-point-state='plain']")), placements)
            self.assertEqual(diagram_check.svg_check(source)[0], [])
            for no, frame in enumerate(spec.frames, 1):
                svg = figure.draw(spec, no, theme=theme)
                root = ET.fromstring(svg)
                cards = root.find(".//*[@data-scene-cards='true']")
                rows = [el.text for el in cards.iter(SVG + "text")]
                with self.subTest(theme=theme, frame=no):
                    findings, _, count, complete = diagram_check.svg_check(svg)
                    self.assertEqual(findings, [])
                    self.assertTrue(complete)
                    self.assertGreater(count, 0)
                    self.assertTrue(all(float(el.get("font-size")) >= 11 for el in root.iter(SVG+"text")))
                    self.assertIn(frame["title"], root.find(SVG + "title").text)
                    self.assertIn(frame["note"], " ".join(rows))
                    current = cards.find(".//*[@aria-current='step']")
                    self.assertEqual(current.get("data-step-number"), str(no))
                    plot_bottom = max(y for plane in root.findall(".//*[@data-layer]")
                                      for _, y in polygon_points(plane))
                    self.assertGreater(float(current.find(SVG+"rect").get("y")), plot_bottom)
                    if theme == "stage":
                        self.assertEqual(len(cards.findall(SVG+"g")), 1)
                        self.assertIn("{} / {}".format(no, len(spec.frames)), rows)
                    else:
                        self.assertEqual(len(cards.findall(SVG+"g")), len(spec.frames))
                        closed_x = set()
                        for index, other in enumerate(spec.frames, 1):
                            if other is not frame:
                                closed = cards.find(".//*[@data-step-number='{}']".format(index))
                                title = [el.text for el in closed.findall(SVG+"text")][1:]
                                self.assertEqual(" ".join(title), other["title"])
                                self.assertNotIn(other["note"], " ".join(rows))
                                closed_x.add(closed.find(SVG+"rect").get("x"))
                        self.assertEqual(len(closed_x), 2)
                    for nid in frame.get("list", []):
                        self.assertIn("{:.2f}".format(spec.dist(nid)), " ".join(rows))
            report, _, segments, checked = diagram_check.svg_check(figure.sheet(spec, [5, 6], theme))
            self.assertEqual(report, [])
            self.assertTrue(checked)
            self.assertGreater(segments, 0)

    def test_english_closed_titles_wrap_at_the_same_size_as_short_titles(self):
        data = small(layer="L0", current="C")
        long_title = "The search checks the nearest candidate and then explores its remaining neighbors"
        data.update(lang="en", title="Nearest neighbor search")
        data["frames"] += [{"title": long_title, "layer": "L0", "current": "B"},
                           {"title": "Result", "layer": "L0", "result": "C"}]
        spec = figure.Spec(data)
        self.assertEqual(figure.check(spec), [])
        root = ET.fromstring(figure.draw(spec, 1, "board"))
        long_lines = root.find(".//*[@data-step-number='2']").findall(SVG+"text")[1:]
        short_line = root.find(".//*[@data-step-number='3']").findall(SVG+"text")[1]
        self.assertEqual(len(long_lines), 2)
        self.assertEqual(" ".join(el.text for el in long_lines), long_title)
        self.assertEqual({el.get("font-size") for el in [*long_lines, short_line]}, {"14.5"})
        self.assertIn("Question", [el.text for el in root.iter(SVG+"text")])

    def test_plotted_segments_keep_diagonal_coordinates_without_exempting_a_wire(self):
        from test_diagram import diagram_check

        source = figure.draw(figure.Spec(small(layer="L1", distances=["B"], path=[["A", "B"]])), 1)
        root = ET.fromstring(source)
        plotted = root.findall(".//*[@data-diagram-geometry='true']")
        self.assertTrue(any(line.get("x1") != line.get("x2") and line.get("y1") != line.get("y2") for line in plotted))
        self.assertTrue(diagram_check.svg_check(source)[3])
        ordinary = source.replace('data-diagram-geometry="true"', 'data-diagram-edge="true"')
        self.assertTrue(any(code == "R2" for _, code, _, _ in diagram_check.svg_check(ordinary)[0]))
        malformed = '<svg xmlns="http://www.w3.org/2000/svg"><path data-diagram-geometry="true" d="M0 0 L50 30"/></svg>'
        self.assertFalse(diagram_check.svg_check(malformed)[3])

    def test_plot_labels_and_points_clear_the_plane_borders(self):
        data = small(layer="L0", result="B", distances=["B"], marks={"B": "Nearest point"})
        data.update(view="flat", layers=data["layers"][1:], links={"L0": [["A", "B"]]},
                    relations={"L0": [["B", "C", "References"]]})
        data["nodes"][0].update(x=0, y=0, label="Entry point")
        data["nodes"][1].update(x=100, y=100)
        for node in data["nodes"]:
            node.pop("layer", None)
        specs = [figure.Spec(data), figure.Spec(example())]
        seen = set()
        for theme in figure.THEMES:
            for spec in specs:
                for no in (None, *range(1, len(spec.frames)+1)):
                    with self.subTest(theme=theme, view=spec.view, frame=no):
                        root = ET.fromstring(figure.draw(spec, no, theme=theme))
                        planes = {plane.get("data-layer"): plane for plane in root.findall(".//*[@data-layer]")}
                        labels = []
                        lines = [((float(line.get("x1")), float(line.get("y1"))),
                                  (float(line.get("x2")), float(line.get("y2"))))
                                 for line in root.findall(".//*[@data-diagram-geometry='true']")]
                        for group in root.findall(".//*[@data-plot-label]"):
                            kind = group.get("data-plot-label")
                            seen.add(kind)
                            rect = group.find(SVG+"rect")
                            box = rect_from_svg(rect)
                            self.assertFalse(any(box.touches(other) for other in labels))
                            self.assertFalse(any(figure.line_hits(a, b, box) for a, b in lines))
                            self.assert_clear(box_corners(box), planes[group.get("data-plot-layer")], 4.5)
                            labels.append(box)
                        for mark in root.findall(".//*[@data-point-layer]"):
                            if mark.tag == SVG+"circle":
                                x, y, r = (float(mark.get(k)) for k in ("cx", "cy", "r"))
                                vertices = box_corners(figure.Rect(x-r, y-r, x+r, y+r))
                            elif mark.tag == SVG+"rect":
                                vertices = box_corners(rect_from_svg(mark))
                            else:
                                vertices = polygon_points(mark)
                            self.assert_clear(vertices, planes[mark.get("data-point-layer")], 1)
        self.assertEqual(seen, {"query", "mark", "node", "relation", "distance"})

    def assert_clear(self, vertices, plane, clearance):
        border = polygon_points(plane)
        stroke = float(plane.get("stroke-width"))/2
        for a, b in zip(border, border[1:]+border[:1]):
            ax, ay = a
            dx, dy = b[0]-ax, b[1]-ay
            for x, y in vertices:
                self.assertGreater((dx*(y-ay)-dy*(x-ax))/math.hypot(dx, dy)-stroke, clearance)

    def test_small_and_larger_korean_plots_fit_both_themes(self):
        from test_diagram import diagram_check

        for count in (3, 6):
            data = {
                "lang": "ko", "title": "질문과 이웃 문서 사이의 거리",
                "nodes": [{"id": str(i), "label": "검색할 때 함께 살펴보는 문서 {}".format(i),
                           "x": 15+i%3*35, "y": 25+i//3*45} for i in range(count)],
                "query": {"x": 50, "y": 46},
                "links": {"L0": [[str(i), str(i+1)] for i in range(count-1)]},
                "frames": [{"title": "질문 가까이 있는 문서를 확인", "note": "질문을 기준으로 거리를 비교합니다.",
                            "layer": "L0", "list": ["1"], "distances": ["1"]}],
            }
            for theme in figure.THEMES:
                spec = figure.Spec(data)
                self.assertEqual(figure.check(spec), [])
                svg = figure.draw(spec, 1, theme)
                self.assertIn(data["nodes"][-1]["label"], svg)
                self.assertEqual(diagram_check.svg_check(svg)[0], [])

    def test_the_legend_shows_only_what_the_picture_uses(self):
        spec = figure.Spec(example())
        texts = [el.text for el in ET.fromstring(figure.draw(spec)).iter(SVG + "text")]
        self.assertIn("탐색용 연결", texts)
        self.assertIn("다른 층의 같은 노드", texts)
        for word in ("결과", "제외", "이동", "질문까지 거리"):
            self.assertNotIn(word, texts)
        texts = [el.text for el in ET.fromstring(figure.draw(spec, 5)).iter(SVG + "text")]
        for word in ("결과", "제외", "목록에 남김", "질문까지 거리"):
            self.assertIn(word, texts)


class CheckTest(unittest.TestCase):
    def test_a_good_frame_has_no_findings(self):
        self.assertEqual(codes(small(layer="L1", current="B", visited=["A"], path=[["A", "B"]], descend="B", greedy=True)), [])

    def test_each_mistake_is_named(self):
        cases = [
            (small(layer="L0", path=[["A", "C"]]), ("F5", "error")),
            (small(layer="L1", current="C"), ("F6", "error")),
            (small(layer="L1", path=[["B", "A"]], greedy=True), ("F7", "error")),
            (small(layer="L0", descend="C"), ("F11", "error")),
            (small(layer="L0", list=["A", "C"]), ("F12", "warn")),
            (small(layer="L0", current="Z"), ("F2", "error")),
            (small(current="A"), ("F6", "error")),
        ]
        for data, expected in cases:
            with self.subTest(expected=expected, frame=data["frames"][0]):
                self.assertIn(expected, codes(data))
        data = small()
        data["links"]["L1"].append(["A", "C"])
        self.assertIn(("F4", "error"), codes(data))
        data = small()
        data["nodes"][0]["x"] = 120
        self.assertIn(("F3", "error"), codes(data))
        data = small()
        data["nodes"].append({"id": "D", "x": 81, "y": 82})
        self.assertIn(("F8", "warn"), codes(data))
        data = small(layer="L0", distances=["C"])
        del data["query"]
        self.assertIn(("F2", "error"), codes(data))
        data = small()
        data["colour"] = "red"
        self.assertIn(("F1", "warn"), codes(data))
        data = small(layer="L0", current="C")
        data["frames"] = data["frames"] * 9
        self.assertIn(("F10", "warn"), codes(data))

    def test_flat_view_and_relations(self):
        data = {"lang": "ko", "nodes": [{"id": "Q1", "x": 20, "y": 30, "label": "알레르기 문서"}, {"id": "Q2", "x": 70, "y": 60}],
                "relations": {"L0": [["Q1", "Q2", "포함"]]}, "query": {"x": 50, "y": 50}}
        spec = figure.Spec(data)
        self.assertEqual(spec.view, "flat")
        self.assertEqual(figure.check(spec), [])
        texts = [el.text for el in ET.fromstring(figure.draw(spec)).iter(SVG + "text")]
        for word in ("포함", "알레르기 문서", "관계", "질문"):
            self.assertIn(word, texts)


def run(*args, stdin=None, cwd=None, environment=None):
    return subprocess.run([sys.executable, str(SCRIPT)] + [str(a) for a in args], input=stdin,
                          capture_output=True, cwd=cwd, env=environment, timeout=60)


class CommandTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()

    def tearDown(self):
        self.temp.cleanup()

    def test_writes_one_file_per_frame_and_nothing_else(self):
        out = self.base / "out"
        out.mkdir()
        result = run("-o", out / "hnsw.svg", "--", EXAMPLE, cwd=self.base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["hnsw-{}.svg".format(n) for n in range(1, 7)])
        self.assertEqual(sorted(p.name for p in self.base.iterdir()), ["out"])
        for path in out.iterdir():
            ET.parse(str(path))
        result = run("--sheet", "5,6", "-o", out / "compare.svg", "--", EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        sheet = ET.parse(str(out / "compare.svg")).getroot()
        self.assertEqual(len(sheet.findall(SVG + "svg")), 2)

    def test_check_writes_nothing_and_errors_fail(self):
        result = run("--check", "-o", self.base / "x.svg", "--", EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"0 findings", result.stdout)
        self.assertEqual(list(self.base.iterdir()), [])
        bad = self.base / "bad.json"
        bad.write_text(json.dumps(small(layer="L0", path=[["A", "C"]])), encoding="utf-8")
        result = run("-o", self.base / "x.svg", "--", bad)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"F5 error", result.stdout)
        self.assertEqual(sorted(p.name for p in self.base.iterdir()), ["bad.json"])

    def test_unreadable_and_misshapen_specs(self):
        broken = self.base / "broken.json"
        broken.write_text("{", encoding="utf-8")
        result = run(broken)
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot read", result.stderr.decode("utf-8"))
        shape = self.base / "shape.json"
        shape.write_text(json.dumps({"nodes": [{"x": 1}]}), encoding="utf-8")
        result = run(shape)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"F1 error", result.stdout)
        result = run(self.base / "missing.json")
        self.assertEqual(result.returncode, 2)

    def test_selector_exit_codes_preserve_the_series_command(self):
        out = self.base / "hnsw.svg"
        for selector in (("--frame", "0"), ("--frame", "7"), ("--sheet", "six")):
            result = run(*selector, "-o", out, "--", EXAMPLE)
            self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(list(self.base.iterdir()), [])
        result = run("-o", out, "--", EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.base.iterdir()), ["hnsw-{}.svg".format(n) for n in range(1, 7)])

    def test_korean_on_standard_output_without_a_console_encoding(self):
        data = copy.deepcopy(small(layer="L1", current="B"))
        data["lang"] = "ko"
        environment = {key: value for key, value in os.environ.items() if key != "PYTHONIOENCODING"}
        result = run("--frame", "1", "-", stdin="﻿".encode("utf-8") + json.dumps(data).encode("utf-8"), environment=environment)
        self.assertEqual(result.returncode, 0, result.stderr)
        svg = result.stdout.decode("utf-8")
        self.assertIn("지금 보는 노드", svg)
        ET.fromstring(svg[svg.index("<svg"):])

    def test_theme_font_and_overlong_text(self):
        from test_diagram import diagram_check

        font, out = self.base/"chosen.woff2", self.base/"figure.svg"
        font.write_bytes(b"wOF2" + b"\0"*4 + (48).to_bytes(4, "big") + b"\0"*36)
        result = run("--theme", "stage", "--font", font, "--sheet", "6,5", "-o", out, "--", EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
        svg = read_text(out)
        self.assertEqual(svg.count("data:font/woff2;base64,"), 1)
        self.assertEqual(diagram_check.svg_check(svg)[0], [])
        self.assertEqual(run("--font", self.base/"missing.woff2", "--check", EXAMPLE).returncode, 2)
        data = small(layer="L0", current="C")
        data["frames"][0]["title"] = "검"*200
        result = run("--check", "-", stdin=json.dumps(data).encode())
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"frames[0].title needs a shorter word", result.stdout)


class SourceTest(unittest.TestCase):
    def test_standard_library_only_and_no_network(self):
        tree = ast.parse(read_text(SCRIPT), feature_version=(3, 8))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {alias.name.split(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom):
                imported.add(node.module.split(".")[0])
        self.assertLessEqual(imported, {"argparse", "figurekit", "math", "re", "sys", "time"})

    def test_the_guide_is_linked_and_names_every_check(self):
        guide = read_text(GUIDE)
        self.assertLess(len(guide.splitlines()), 500)
        for code in ("F{}".format(n) for n in range(1, 14)):
            self.assertIn("| {} |".format(code), guide)
        source = read_text(SCRIPT)
        for code in ("F{}".format(n) for n in range(1, 14)):
            self.assertIn('"{}"'.format(code), source)
        self.assertIn("references/concept.md", read_text(SKILL / "SKILL.md"))
        self.assertIn("concept.md", read_text(SKILL / "references" / "choose.md"))
        self.assertIn("../assets/hnsw-search.json", guide)


if __name__ == "__main__":
    unittest.main()
