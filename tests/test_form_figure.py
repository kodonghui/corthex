"""Tests the form figures and their schema, privacy and geometry checks."""
import ast
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

from _common import PLUGINS, read_text
from test_diagram import diagram_check

SKILL = PLUGINS / "corthex" / "skills" / "corthex-diagram"
SCRIPT = SKILL / "scripts" / "form-figure.py"
GUIDE = SKILL / "references" / "forms.md"
SVG = "{http://www.w3.org/2000/svg}"
EXAMPLES = ("route-request", "layers-runtime", "matrix-files")
ENGLISH = Path(__file__).parent / "fixtures" / "diagram-english"


def load():
    spec = importlib.util.spec_from_file_location("corthex_form_figure", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.object(sys, "path", [str(SCRIPT.parent), *sys.path]):
        spec.loader.exec_module(module)
    return module


figure = load()
from figurekit.draw import Canvas
from figurekit.form_spec import example_items
from figurekit.theme import ROLES, THEMES


def example(name):
    directory = ENGLISH if name in EXAMPLES else SKILL / "assets"
    return json.loads(read_text(directory / (name + ".json")))


def findings(data):
    return figure.evaluate(data)[0]


def codes(data):
    return {code for code, _, _ in findings(data)}


def run(*args, env=None):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, timeout=30, env=env)


class ScriptShapeTest(unittest.TestCase):
    def test_parses_as_python_3_8_and_imports_only_the_standard_library(self):
        standard = {"argparse", "base64", "bisect", "collections", "dataclasses", "datetime", "hashlib",
                    "heapq", "importlib", "ipaddress", "itertools", "json", "math", "os",
                    "pathlib", "re", "stat", "sys", "tempfile", "time", "typing", "unicodedata", "xml"}
        kit = SCRIPT.parent / "figurekit"
        local = {path.stem for path in kit.glob("*.py")}
        for path in [SCRIPT, *sorted(kit.glob("*.py"))]:
            with self.subTest(file=path.name):
                tree = ast.parse(read_text(path), feature_version=(3, 8))
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        self.assertTrue({alias.name.split(".")[0] for alias in node.names} <= standard)
                    elif isinstance(node, ast.ImportFrom):
                        self.assertIn(node.module.split(".")[0],
                                      local if node.level == 1 else standard | {"figurekit"})

    def test_guide_links_form_references_and_documents_options(self):
        guide = read_text(GUIDE)
        skill = read_text(SKILL / "SKILL.md")
        self.assertIn("references/forms.md", skill)
        self.assertIn("[forms.md](forms.md)", read_text(SKILL / "references" / "choose.md"))
        for option in ("--theme", "--font", "--check", "--steps", "--pages"):
            self.assertIn(option, guide)
        for name in ("cards", "table", "sequence", "flow", "tree", "board", "concept", "stepped"):
            self.assertIn("("+name+".md)", guide)
        self.assertIn("python3 '<absolute skill directory>/scripts/form-figure.py' --check -- '<spec.json>'", skill)
        self.assertIn("-o '<out.svg>' -- '<spec.json>'", skill)
        self.assertIn("argument array", skill)
        self.assertIn(r"`'\''`", skill)
        self.assertIn("`''`", skill)


class RenderTest(unittest.TestCase):
    def test_document_form_examples_have_visible_captions(self):
        for name in EXAMPLES:
            with self.subTest(name=name):
                data = example(name)
                _, original = figure.evaluate(data)
                item = min((node for _, node in example_items(data)), key=lambda node: len(node["label"]))
                item.update(example=True, alternative="Run a background job.")
                findings, fig = figure.evaluate(data)
                self.assertEqual(findings, [])
                self.assertGreater(fig.height, original.height)
                root = ET.fromstring(fig.svg())
                texts = [el.text for el in root.iter(SVG+"text")]
                self.assertIn(item["label"]+" (example)", " ".join(texts))
                self.assertIn(item["label"]+" (Alternative): Run a background job.", " ".join(texts))

    def test_short_arrowhead_uses_the_last_distinct_points(self):
        canvas = Canvas({"title": "Flow", "summary": "", "caption": "A short connection."},
                        THEMES["board"], 960, 300)
        canvas.wire("short", [(10, 160), (18, 160), (18, 160)], start=False)
        root = ET.fromstring(canvas.svg())
        self.assertEqual(root.find(".//*[@id='wire-short']").get("d"), "M10 160 L18 160")
        self.assertEqual(root.find(".//*[@data-diagram-arrow-for='wire-short']").get("d").split(" L")[1],
                         "18 160")

    def test_examples_pass_and_render_accessible_svg(self):
        for name in EXAMPLES:
            with self.subTest(name=name):
                data = example(name)
                errors, fig = figure.evaluate(data)
                self.assertEqual(errors, [])
                svg = ET.fromstring(fig.svg())
                self.assertEqual(svg.find(SVG + "title").text, data["title"])
                self.assertEqual(svg.find(SVG + "desc").text, data["caption"])
                self.assertEqual(svg.get("role"), "img")
                self.assertTrue(svg.get("aria-labelledby"))
                sizes = [float(t.get("font-size")) for t in svg.iter(SVG + "text")]
                self.assertGreaterEqual(min(sizes), 11)
                self.assertIn("Key step", fig.svg())
                self.assertIn("Missing evidence", fig.svg())
                found,_,_,complete=diagram_check.svg_check(fig.svg())
                self.assertTrue(complete)
                self.assertEqual(found,[])

    def test_original_english_and_localized_examples_render_in_both_themes(self):
        for name in EXAMPLES:
            for directory in (ENGLISH, SKILL / "assets"):
                data = json.loads(read_text(directory / (name + ".json")))
                for theme in THEMES:
                    with self.subTest(name=name, language=data.get("lang", "en"), theme=theme):
                        findings, fig = figure.evaluate(data, theme)
                        self.assertEqual(findings, [])
                        found, _, _, complete = diagram_check.svg_check(fig.svg())
                        self.assertTrue(complete)
                        self.assertEqual(found, [])
                        labels = [el.text for el in ET.fromstring(fig.svg()).iter(SVG+"text")]
                        if directory == SKILL / "assets":
                            self.assertEqual(data["lang"], "ko")
                            self.assertIn(data["title"], labels)
                            self.assertIn("근거 없음", labels)

    def test_legend_names_only_what_was_used(self):
        data = example("route-request")
        _, fig = figure.evaluate(data)
        svg = ET.fromstring(fig.svg())
        labels = [node.text for node in svg.iter(SVG + "text")]
        self.assertIn("Main / pass", labels)
        self.assertIn("Branch", labels)
        self.assertNotIn("Fallback", labels)
        self.assertNotIn("Document", labels)
        self.assertNotIn("Write", labels)
        self.assertNotIn("Read", labels)
        self.assertNotIn("Outside service", labels)
        self.assertFalse(any("unverified" in label for label in labels))

    def test_fallback_and_document_verified_line_have_distinct_marks(self):
        data = example("route-request")
        data["lines"][1].update(kind="fallback", label="from a document", verified="document")
        errors, fig = figure.evaluate(data)
        self.assertEqual(errors, [])
        self.assertIn("Fallback (unverified)", fig.svg())
        self.assertNotIn("Fallback</text>", fig.svg())
        self.assertNotIn("Branch</text>", fig.svg())
        self.assertIn('stroke-dasharray="4 2 1 2"', fig.svg())

    def test_nested_branches_are_placed_in_separate_rows(self):
        data = example("route-request")
        data["lines"][0]["label"] = "Main path"
        data["stations"].append({"id": "retry", "label": "Retry", "sub": "retry()", "kind": "proc"})
        data["lines"].append({"id": "retry-route", "kind": "fallback", "from": "embed",
                              "to": "top", "stations": ["retry"], "label": "Fallback route"})
        errors, fig = figure.evaluate(data)
        self.assertEqual(errors, [])
        self.assertIn("Fallback", fig.svg())
        svg = ET.fromstring(fig.svg())
        expand = svg.find(".//*[@data-diagram-id='expand']")
        retry = svg.find(".//*[@data-diagram-id='retry']")
        self.assertNotEqual(expand.get("y"), retry.get("y"))
        self.assertEqual(diagram_check.svg_check(fig.svg())[0], [])

    def test_short_main_label_fits_beside_an_outside_boundary(self):
        data = example("route-request")
        data["lines"][0]["label"] = "Main path"
        data["lines"][1].update({"from": "similarity", "to": "top"})
        data["stations"][2].update(outside=True, label="Cosine similarity (outside)")
        self.assertEqual(findings(data), [])

    def test_overlapping_branch_spans_make_room_for_lower_risers(self):
        data = example("route-request")
        data["lines"][0].pop("label")
        data["lines"][1].update({"from": "embed", "to": "hint"})
        data["stations"].append({"id": "retry", "label": "Retry", "sub": "retry()", "kind": "proc"})
        data["lines"].append({"id": "retry-route", "kind": "fallback", "from": "similarity",
                              "to": "merge", "stations": ["retry"], "label": "Retry"})
        errors, fig = figure.evaluate(data)
        self.assertTrue(any(c == "T13" and level == "error" for c,level,_ in errors))
        self.assertIsNone(fig)

    def test_branches_at_the_same_station_use_distinct_risers(self):
        data = example("route-request")
        data["lines"][0].pop("label")
        data["stations"].append({"id": "retry", "label": "Retry", "sub": "retry()", "kind": "proc"})
        data["lines"].append({"id": "retry-route", "kind": "fallback", "from": "hint",
                              "to": "top", "stations": ["retry"], "label": "Retry"})
        errors, fig = figure.evaluate(data)
        self.assertEqual(errors, [])
        svg = ET.fromstring(fig.svg())
        ports = [svg.find(".//*[@data-diagram-port-for='wire-{}']".format(id))
                 for id in ("graph-1", "retry-route-1")]
        self.assertNotEqual(tuple(ports[0].get(axis) for axis in ("cx", "cy")),
                            tuple(ports[1].get(axis) for axis in ("cx", "cy")))
        self.assertEqual(diagram_check.svg_check(fig.svg())[0], [])

    def test_outside_boundary_keeps_kind(self):
        data = example("layers-runtime")
        data["nodes"][0].update(outside=True, label="Question (outside)")
        errors, fig = figure.evaluate(data)
        self.assertEqual(errors, [])
        self.assertIn("Outside service", fig.svg())
        self.assertIn("Start or end", fig.svg())

    def test_layer_links_can_cross_more_than_one_band_or_stay_in_a_band(self):
        from test_diagram import diagram_check
        data = example("layers-runtime")
        data["links"] = [
            {"from": "question", "to": "vectors", "kind": "write", "n": 1, "note": "Write across two bands."},
            {"from": "similarity", "to": "merge", "kind": "main", "label": "Merge"},
            {"from": "vectors", "to": "answer", "kind": "read", "n": 2, "note": "Return candidates."},
        ]
        for links in [[link] for link in data["links"]] + [data["links"]]:
            with self.subTest(links=links):
                errors, fig = figure.evaluate({**data, "links": links})
                self.assertEqual(errors, [])
                findings, _, count, complete = diagram_check.svg_check(fig.svg())
                self.assertTrue(complete)
                self.assertEqual(findings, [])
                self.assertEqual(count, len(links))
        self.assertIn("Write across two bands.", fig.svg())

    def test_layer_decision_ports_do_not_hide_each_other(self):
        from test_diagram import diagram_check
        data = example("layers-runtime")
        node = data["nodes"][2]
        node.update(kind="decide", label="Rank?", sub="rank", role="Choose")
        node.pop("chips")
        data["links"].append({"from": "answer", "to": "similarity", "kind": "main",
                              "n": 5, "note": "Rank again."})
        data["links"] = [data["links"][0], data["links"][-1]]
        errors, fig = figure.evaluate(data)
        self.assertEqual(errors, [])
        self.assertEqual(diagram_check.svg_check(fig.svg())[0], [])
        edges = [el for el in ET.fromstring(fig.svg()).iter(SVG+"path")
                 if el.get("data-diagram-edge") == "true"]
        ends = [diagram_check.path_geometry(el.get("d"), (1, 1, 0, 0))[0][-1][1]
                for el in edges]
        self.assertEqual(len(ends), 2)
        self.assertEqual(ends[0][1], ends[1][1])
        self.assertNotEqual(ends[0][0], ends[1][0])

    def test_aligned_layer_ports_separate_interleaving_links(self):
        from test_diagram import diagram_check
        data = {
            "form": "layers", "title": "Stack", "caption": "Interleaved links.",
            "asof": "2026-12-06",
            "layers": [{"id": key, "label": key, "sub": "runtime"} for key in ("first", "second")],
            "nodes": [{"id": key, "label": key, "sub": key, "kind": "proc", "layer": layer, "role": "Process"}
                      for key, layer in (("a", "first"), ("b", "first"), ("c", "second"), ("d", "second"))],
            "links": [{"from": "a", "to": "d", "kind": "main", "n": 1, "note": "First link."},
                      {"from": "b", "to": "c", "kind": "main", "n": 2, "note": "Second link."}],
        }
        errors, fig = figure.evaluate(data)
        if errors:
            self.assertEqual({code for code, _, _ in errors}, {"T13"})
            self.assertIsNone(fig)
            return
        self.assertEqual(errors, [])
        self.assertNotIn("Crossing, not a junction", fig.svg())
        findings, _, count, complete = diagram_check.svg_check(fig.svg())
        self.assertTrue(complete)
        self.assertEqual(findings, [])
        self.assertEqual(count, 2)

    def test_matrix_counts_match_and_are_drawn_from_rows(self):
        data = example("matrix-files")
        data["counts"][0]["n"] += 1
        self.assertIn("T1", codes(data))
        data["counts"][0]["n"] -= 1
        errors, fig = figure.evaluate(data)
        self.assertEqual(errors, [])
        self.assertIn("Pages and chunks", fig.svg())

    def test_xml_escaping_and_korean(self):
        data = example("matrix-files")
        data["title"] = "파일 & 저장소 <예시>"
        data["caption"] = "검색 결과를 읽는다 & 쓴다."
        data["groups"][0]["rows"][0]["item"]["label"] = "문서 <예시>"
        errors, fig = figure.evaluate(data)
        self.assertEqual(errors, [])
        svg = ET.fromstring(fig.svg())
        self.assertEqual(svg.find(SVG + "title").text, data["title"])
        self.assertIn("문서 <예시>", [text.text for text in svg.iter(SVG + "text")])


class CheckTest(unittest.TestCase):
    def test_each_mistake_is_named(self):
        route = example("route-request")
        route["stations"][0].pop("sub")
        self.assertIn("T1", codes(route))
        route = example("route-request")
        route["lines"][0]["stations"][0] = "missing"
        self.assertIn("T2", codes(route))
        route = example("route-request")
        for i in range(6):
            route["stations"].append({"id": "extra-{}".format(i), "label": "Step", "sub": "step", "kind": "proc"})
            route["lines"][0]["stations"].append("extra-{}".format(i))
        self.assertIn("T3", codes(route))
        route = example("route-request")
        for node in route["stations"][:4]:
            node["key"] = True
        self.assertIn("T4", codes(route))
        matrix = example("matrix-files")
        matrix["groups"][0]["rows"][0]["writers"] = []
        self.assertIn("T5", codes(matrix))
        route = example("route-request")
        route["stations"][0]["verified"] = "document"
        self.assertIn("T6", codes(route))
        route["stations"][0]["sub"] = "10.21.32.43"
        self.assertIn("T7", codes(route))
        matrix = example("matrix-files")
        matrix["groups"][0]["rows"][0]["item"]["label"] = "A long name " * 50
        self.assertIn("T8", codes(matrix))
        matrix = example("matrix-files")
        matrix["title"] = "A long name " * 40
        self.assertIn("T8", codes(matrix))
        matrix = example("matrix-files")
        del matrix["asof"]
        self.assertIn("T12", codes(matrix))
        self.assertIn("warn", [level for code, level, _ in findings(matrix) if code == "T12"])

    def test_privacy_shows_rule_and_location_without_matching_value(self):
        secrets = {
            "ip": "10.21.32.43",
            "url": "https:" + "//" + "example.com",
            "email": "private" + "@" + "example.org",
            "home": "/home/" + "sample/" + "folder",
            "token": "abc012_" * 6,
            "host": "private." + "net",
        }
        for kind, value in secrets.items():
            with self.subTest(kind=kind):
                data = example("route-request")
                data["stations"][0]["sub"] = value
                output = str(findings(data))
                self.assertIn("T7", output)
                self.assertIn("possible " + kind, output)
                self.assertIn("spec.stations[0].sub", output)
                self.assertNotIn(value, output)
        data = example("route-request")
        data["stations"][0]["sub"] = "monday.com"
        data["public_names"] = ["monday.com"]
        self.assertEqual(findings(data), [])
        data["stations"][0]["sub"] = "monday.com is useful"
        self.assertIn("T7", codes(data))
        data["stations"][0]["sub"] = "settings.json"
        self.assertEqual(findings(data), [])
        data["public_names"].append(secrets["token"])
        self.assertIn("T7", codes(data))
        data = example("route-request")
        data["stations"][0]["sub"] = "2001:db8::1"
        self.assertIn("T7", codes(data))
        data["stations"][0]["sub"] = "12:30"
        self.assertEqual(findings(data), [])
        data["stations"][0]["sub"] = "sftp:" + "//" + "private"
        self.assertIn("T7", codes(data))

    def test_privacy_in_unknown_keys_and_malformed_specs(self):
        value = "private." + "net"
        data = example("matrix-files")
        data[value] = value
        lint = str(findings(data))
        self.assertIn("T7", lint)
        self.assertIn("field name", lint)
        self.assertNotIn(value, lint)
        for data in (None, 12, [], {"form": []}, {"form": "unknown"}, {"form": "matrix", "groups": [None]}):
            self.assertIn("T1", codes(data))
        data = example("layers-runtime")
        data["nodes"][0]["role"] = {"unexpected": 1}
        self.assertIn("T1", codes(data))
        data = example("matrix-files")
        data["groups"][0]["rows"][0]["writers"] = [{"gap": True}]
        self.assertIn("T1", codes(data))

    def test_unknown_field_warns_without_masking_other_errors(self):
        data = example("matrix-files")
        data["extra"] = "unused"
        self.assertEqual([(c, level) for c, level, _ in findings(data)], [("T1", "warn")])
        data["groups"][1]["rows"][0]["readers"] = []
        self.assertIn("T5", codes(data))

    def test_findings_name_the_accepted_values_and_the_unknown_field(self):
        cases = (
            ("data-flow-memory", lambda d: d["links"][0].update(kind="back"),
             "links[0].kind: invalid field; use one of: pass, read, write"),
            ("gantt-release", lambda d: d.update(total={"label": "Whole release", "bars": "build"}),
             "total.bars: invalid field; use a list"),
            ("journey-memory", lambda d: d["emotions"][0].update(value=5),
             "emotions[0].value: invalid field; use a whole number from -2 to 2"),
            ("architecture-nexus", lambda d: d["links"][0].update(colour="red"),
             "links[0].colour: unknown field; remove or correct it; known fields: id, from, to, kind"),
        )
        for name, change, expected in cases:
            with self.subTest(name=name):
                data = example(name)
                change(data)
                messages = [message for _, _, message in findings(data)]
                self.assertTrue(any(message.startswith(expected) for message in messages), messages)

    def test_an_unknown_form_lists_the_forms(self):
        message = findings(dict(example("gantt-release"), form="flow-chart"))[0][2]
        self.assertTrue(message.startswith("spec.form: use one of: architecture, "), message)
        self.assertIn("flowchart", message)

    def test_an_unknown_name_that_could_hold_private_text_stays_a_position(self):
        for name in ("a secret-looking key", "x"*40, "10.0.0.7"):
            data = example("gantt-release")
            data[name] = "unused"
            with self.subTest(name=name):
                messages = [message for _, _, message in findings(data)]
                self.assertEqual(len(messages), 1)
                self.assertNotIn(name, messages[0])

    def test_unknown_layer_fields_are_not_drawn_in_other_forms(self):
        for name in ("route-request", "matrix-files"):
            data = example(name)
            node = data["stations"][0] if name == "route-request" else data["groups"][0]["rows"][0]["item"]
            node.update(role=5, chips=7)
            errors, fig = figure.evaluate(data)
            self.assertEqual([(code, level) for code, level, _ in errors], [("T1", "warn"), ("T1", "warn")])
            self.assertIsNotNone(fig)

    def test_line_label_backing_must_not_hide_node_outlines(self):
        data = example("route-request")
        data["stations"] = data["stations"][:-1]
        data["lines"] = data["lines"][:1]
        data["lines"][0]["label"] = "Request without a named page"
        errors, fig = figure.evaluate(data)
        self.assertEqual(errors, [])
        self.assertEqual(diagram_check.svg_check(fig.svg())[0], [])
        data["lines"][0]["label"] *= 45
        self.assertTrue(any(code == "T8" and "line label" in message
                            for code, _, message in findings(data)))

    def test_bad_layer_reference_and_number_are_found(self):
        data = example("layers-runtime")
        data["nodes"][0]["layer"] = "missing"
        self.assertIn("T2", codes(data))
        data = example("layers-runtime")
        data["links"][1]["n"] = data["links"][0]["n"]
        self.assertIn("T2", codes(data))
        data = example("layers-runtime")
        data["links"][0].pop("n")
        self.assertIn("T1", codes(data))

    def test_layer_links_touching_stores_need_read_or_write_kind(self):
        for kind in ("main", "aux"):
            for source, target in (("vectors", "similarity"), ("similarity", "vectors")):
                with self.subTest(kind=kind, source=source, target=target):
                    data = example("layers-runtime")
                    data["links"][1].update({"from": source, "to": target, "kind": kind})
                    errors, fig = figure.evaluate(data)
                    self.assertTrue(any(code == "T1" and level == "error"
                                        and "links[1]" in message
                                        for code, level, message in errors), errors)
                    self.assertIsNone(fig)

    def test_read_and_write_keep_their_store_direction(self):
        for kind, source, target in (("read", "similarity", "vectors"),
                                     ("write", "vectors", "similarity")):
            with self.subTest(kind=kind):
                data = example("layers-runtime")
                data["links"][1].update({"from": source, "to": target, "kind": kind})
                errors, fig = figure.evaluate(data)
                self.assertTrue(any(code == "T1" and level == "error"
                                    and "links[1]" in message
                                    for code, level, message in errors), errors)
                self.assertIsNone(fig)

    def test_evidence_applies_to_links_and_nodes(self):
        data = example("layers-runtime")
        data["links"][0]["verified"] = "assumed"
        self.assertIn("T6", codes(data))
        data["links"][0]["label"] = "추정"
        self.assertNotIn("T6", codes(data))


class ContextTest(unittest.TestCase):
    def test_context_with_more_than_three_example_notes_needs_a_split(self):
        data = example("context-umbrella")
        for flow in data["flows"][:4]:
            flow.update(example=True, alternative="현장에서 직접 진행합니다.")
        findings, fig = figure.evaluate(data)
        self.assertIsNone(fig)
        self.assertTrue(any(code == "T3" and level == "error" and "three example notes" in text
                            for code, level, text in findings))

    def test_example_exchange_explains_an_alternative_in_focus_and_recap(self):
        data = example("context-umbrella")
        flow = data["flows"][0]
        flow.update(example=True, alternative="현장에서 직접 신청할 수 있습니다.")
        findings, recap = figure.evaluate(data)
        self.assertEqual(findings, [])
        for frame in (recap, recap.frame(flow)):
            root = ET.fromstring(frame.svg())
            self.assertEqual((root.get("width"), root.get("height")), (str(recap.width), str(recap.height)))
            texts = [el.text for el in root.iter(SVG+"text")]
            self.assertIn(flow["label"]+" (예시)", texts)
            self.assertIn("{} (다른 방식): {}".format(flow["label"], flow["alternative"]), texts)
            self.assertIn(flow["alternative"], root.find(SVG+"desc").text)
        flow.pop("alternative")
        self.assertIn("T14", codes(data))
        flow.update(example=False, alternative="다른 방식을 씁니다.")
        self.assertTrue(any(code == "T14" and level == "warn" and text.startswith("flows[0]")
                            for code, level, text in figure.evaluate(data)[0]))

    def test_context_geometry_fixed_roles_and_narration_frames(self):
        from test_diagram import diagram_check
        from figurekit.theme import THEMES
        data = example("context-umbrella")
        for mode, theme in THEMES.items():
            with self.subTest(theme=mode):
                errors, full = figure.evaluate(data, mode)
                self.assertEqual(errors, [])
                sources = [full.svg(), *(full.frame(f).svg() for f in data["flows"])]
                roots = [ET.fromstring(src) for src in sources]

                def edges(root):
                    return [e for e in root.iter(SVG+"path") if e.get("data-diagram-edge") == "true"]

                def boxes(root):
                    return {e.get("data-diagram-id"): e.get("data-diagram-box") for e in root.iter(SVG+"rect")
                            if e.get("data-diagram-id")}

                all_edges = edges(roots[0])
                self.assertEqual(len(all_edges), len(data["flows"]))
                self.assertEqual(len(boxes(roots[0])), len(data["actors"])+1)
                for i, root in enumerate(roots[1:]):
                    self.assertEqual(boxes(root), boxes(roots[0]))
                    self.assertEqual([e.get("d") for e in edges(root)], [e.get("d") for e in all_edges])
                    self.assertEqual([j for j, e in enumerate(edges(root)) if
                                      e.get("stroke") == theme["wire"]["key"][0]], [i])
                    if data["flows"][i].get("note"):
                        self.assertIn(data["flows"][i]["note"], root.find(SVG+"desc").text)
                    actor = data["flows"][i]["actor"]
                    box = root.find(".//*[@data-diagram-id='{}']".format(actor))
                    bounds = tuple(box.get(k) for k in ("x", "y", "width", "height"))
                    highlights = [e for e in root.iter(SVG+"rect") if e.get("stroke") == theme["wire"]["key"][0]]
                    self.assertTrue(any(tuple(e.get(k) for k in ("x", "y", "width", "height")) == bounds
                                        for e in highlights))
                    self.assertEqual(len(highlights), 2 if data["flows"][i].get("step") else 1)
                for source in sources:
                    found, _, count, complete = diagram_check.svg_check(source)
                    self.assertEqual((found, count, complete), ([], len(data["flows"]), True))
                labels = [e.text for e in roots[0].iter(SVG+"text")]
                text = set(labels)
                self.assertTrue({"사람", "AI", "자동", "시스템", "외부", "비동기"} <= text)
                for flow in data["flows"]:
                    self.assertEqual(labels.count(flow["label"]), 1)
                badges = sorted((e for e in roots[0].findall(SVG+"rect")
                                 if e.get("width") == e.get("height") == "24"),
                                key=lambda e: float(e.get("y")))
                self.assertEqual(len(badges), len(data["system"]["steps"]))
                for step, badge in zip(data["system"]["steps"], badges):
                    title = next(e for e in roots[0].iter(SVG+"text") if e.text == step["label"])
                    left, _, _, _ = map(float, title.get("data-diagram-box").split())
                    self.assertGreaterEqual(round(left-float(badge.get("x"))-float(badge.get("width")), 4), 12)
                async_edge = roots[0].find(".//*[@id='wire-restock']")
                async_sample = next(e for e in roots[0].findall(SVG+"path")
                                    if e.get("data-diagram-decoration") == "true"
                                    and e.get("stroke-dasharray") == async_edge.get("stroke-dasharray"))
                self.assertEqual(async_sample.get("stroke"), async_edge.get("stroke"))
                heights = []
                for flow, edge in zip(data["flows"], all_edges):
                    self.assertEqual(edge.get("id"), "wire-"+flow["id"])
                    segments, _ = diagram_check.path_geometry(edge.get("d"), (1, 1, 0, 0))
                    self.assertEqual(len(segments), 1)
                    (ax, ay), (bx, by) = segments[0]
                    self.assertEqual(ay, by)
                    arrow = roots[0].find(".//*[@data-diagram-arrow-for='wire-{}']".format(flow["id"]))
                    tip_x, tip_y = map(float, arrow.get("d").split(" L")[1].split())
                    self.assertEqual((tip_x, tip_y), (bx, by))
                    actor = next(a for a in data["actors"] if a["id"] == flow["actor"])
                    self.assertEqual(bx > ax, actor["side"] == flow["direction"])
                    if actor["id"] == "borrower":
                        heights.append(ay)
                self.assertEqual(len(heights), 2)
                self.assertGreaterEqual(heights[1]-heights[0], 24)
        for theme in THEMES.values():
            for _, _, tone in ROLES.values():
                fill, ink, _ = theme["pill"][tone]
                self.assertGreaterEqual(diagram_check.contrast(diagram_check.hex_rgb(fill),
                                                                diagram_check.hex_rgb(ink)), 4.5)

    def test_context_requires_roles_aligned_slots_and_direction(self):
        for mutate,want in (
            (lambda d:d["actors"][0].pop("role"),"T1"),
            (lambda d:d["system"]["steps"][0].update(role="unknown"),"T1"),
            (lambda d:d["actors"][0].update(row=2),"T2"),
            (lambda d:d["actors"][0].update(row=4),"T3"),
            (lambda d:d["actors"][1].update(side="out"),"T2"),
            (lambda d:d["flows"][0].update(actor="missing"),"T2"),
            (lambda d:d["flows"][0].update(step="missing"),"T2"),
            (lambda d:d["flows"].append({**d["flows"][0],"id":"duplicate"}),"T2"),
            (lambda d:d["flows"][0].update(label="long label "*30),"T8"),
            (lambda d:d["flows"][0].update(note="long note "*80),"T8"),
        ):
            data=example("context-umbrella")
            mutate(data)
            self.assertIn(want,codes(data))

    def test_context_cli_series_final_frame_is_complete(self):
        data=example("context-umbrella")
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve()
            spec=base/"context.json"
            spec.write_text(json.dumps(data),encoding="utf-8")
            final,frames=base/"full.svg",base/"frame.svg"
            self.assertEqual(run("--check","--",spec).returncode,0)
            self.assertEqual(run("-o",final,"--",spec).returncode,0)
            self.assertEqual(run("--steps","-o",frames,"--",spec).returncode,0)
            self.assertEqual(len(list(base.glob("frame-*.svg"))),len(data["flows"])+1)
            self.assertEqual((base/"frame-{}.svg".format(len(data["flows"])+1)).read_bytes(),final.read_bytes())
            self.assertEqual(run("--step","2","-o",frames,"--",spec).returncode,0)
            self.assertEqual((base/"frame-2.svg").read_bytes(),frames.read_bytes())
            self.assertEqual(run("--step","99","-o",frames,"--",spec).returncode,2)
            (base/"blocked-2.svg").mkdir()
            result=run("--steps","-o",base/"blocked.svg","--",spec)
            self.assertEqual(result.returncode,2)
            self.assertIn(b"1 of 10 outputs written",result.stdout)


class CliTest(unittest.TestCase):
    def test_check_is_read_only_and_output_only_writes_the_given_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            spec, out = base / "input file.json", base / "output file.svg"
            spec.write_text(json.dumps(example("route-request")), encoding="utf-8")
            original = spec.read_bytes()
            result = run(spec, "--check")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(b"0 findings", result.stdout)
            self.assertEqual(set(base.iterdir()), {spec})
            self.assertEqual(spec.read_bytes(), original)
            result = run(spec, "-o", out)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(set(base.iterdir()), {spec, out})
            self.assertEqual(spec.read_bytes(), original)
            self.assertEqual(ET.parse(out).getroot().tag, SVG + "svg")
            data = example("route-request")
            data["form"] = "unknown"
            spec.write_text(json.dumps(data), encoding="utf-8")
            svg = out.read_bytes()
            result = run(spec, "-o", out)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(out.read_bytes(), svg)
            spec.write_text("{", encoding="utf-8")
            self.assertEqual(run(spec, "--check").returncode, 2)
            self.assertEqual(run(base / "missing.json", "--check").returncode, 2)

    def test_argument_array_preserves_quoted_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            script = base / "skill's script.py"
            script.write_bytes(SCRIPT.read_bytes())
            kit = base / "figurekit"
            shutil.copytree(SCRIPT.parent / "figurekit", kit, ignore=shutil.ignore_patterns("__pycache__"))
            spec, out = base / "reader's notes & data.json", base / "reader's picture & labels.svg"
            spec.write_text(json.dumps(example("layers-runtime")), encoding="utf-8")
            original = spec.read_bytes()
            result = subprocess.run([sys.executable, str(script), "--check", "--", str(spec)],
                                    shell=False, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn(b"0 findings", result.stdout)
            self.assertEqual(set(base.iterdir()), {script, spec, kit})
            self.assertFalse((kit / "__pycache__").exists())
            result = subprocess.run([sys.executable, str(script), "-o", str(out), "--", str(spec)],
                                    shell=False, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(ET.parse(out).getroot().tag, SVG + "svg")
            self.assertEqual(spec.read_bytes(), original)
            self.assertEqual(set(base.iterdir()), {script, spec, out, kit})

    def test_duplicate_json_field_cannot_hide_a_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "input.json"
            private = "private." + "net"
            spec.write_text('{"sub":"%s","sub":"safe"}' % private, encoding="utf-8")
            result = run(spec, "--check")
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"T1 error", result.stdout)
            self.assertNotIn(private.encode("utf-8"), result.stdout + result.stderr)

    def test_cli_privacy_uses_canonical_paths_and_never_echoes_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = example("route-request")
            private_key = "private." + "net"
            private_value = "abc012_" * 6
            data["stations"][0][private_key] = private_value
            data["stations"][0]["sub"] = private_value
            spec = Path(tmp) / "input.json"
            spec.write_text(json.dumps(data), encoding="utf-8")
            result = run(spec, "--check")
            self.assertEqual(result.returncode, 1)
            output = result.stdout + result.stderr
            self.assertIn(b"spec.stations[0].sub", output)
            self.assertIn(b"field name", output)
            self.assertIn(b"possible token", output)
            self.assertNotIn(private_key.encode("utf-8"), output)
            self.assertNotIn(private_value.encode("utf-8"), output)

    def test_utf8_output_does_not_depend_on_console_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = example("route-request")
            data["stations"][0]["label"] = "질문"
            data["stations"][0]["verified"] = "document"
            spec = Path(tmp) / "spec.json"
            spec.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if k != "PYTHONIOENCODING"}
            env.update(PYTHONUTF8="0", PYTHONCOERCECLOCALE="0", LC_ALL="C")
            result = run(spec, "--check", env=env)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("문서 기준", result.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
