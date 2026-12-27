"""Render the tree forms through the form-figure entry point."""
import unittest
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run


class TreeFiguresTest(unittest.TestCase):
    def checked(self, data, mode):
        findings, canvas = figure.evaluate(data, mode)
        self.assertEqual(findings, [])
        svg = canvas.svg()
        self.assertEqual(svg, figure.evaluate(data, mode)[1].svg())
        geometry, _, _, complete = diagram_check.svg_check(svg)
        self.assertTrue(complete)
        self.assertEqual(geometry, [])
        return ET.fromstring(svg)

    def test_layers_from_unchanged_json_in_both_themes(self):
        for mode in ("board", "stage"):
            with self.subTest(theme=mode):
                result = run("--theme", mode, "--check", "--", SKILL/"assets/layers-runtime.json")
                self.assertEqual(result.returncode, 0, result.stdout)
                root = self.checked(example("layers-runtime"), mode)
                labels = [el.text for el in root.iter(SVG+"text")]
                self.assertIn("Boundary crossings", labels)
                self.assertIn("Keep vectors", labels)
                self.assertIn("Page graph", labels)
                self.assertIn("Read", labels)

    def test_layers_measure_different_amounts_of_korean_and_english_text(self):
        data = example("layers-runtime")
        data["lang"] = "ko"
        data["nodes"][0]["label"] = "들어오는 요청에 대한 자세한 확인"
        data["nodes"][0]["role"] = "요청 내용을 읽고 검색을 시작합니다"
        del data["nodes"][1:2]
        del data["links"][-1]
        self.checked(data, "board")
        group = data["layers"][0]["id"]
        data["nodes"].extend({"id": "entry-"+str(i), "label": "Request "+str(i), "sub": "input",
                              "layer": group, "kind": "term", "role": "Prepare the request"}
                             for i in range(4))
        self.checked(data, "stage")

    def test_layers_report_long_text_and_unknown_ids(self):
        data = example("layers-runtime")
        data["nodes"][0]["sub"] = "An unreasonably long function name " * 50
        findings, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertIn("T8", {code for code, _, _ in findings})
        data = example("layers-runtime")
        data["links"][0]["to"] = "absent"
        self.assertIn("T2", {code for code, _, _ in figure.evaluate(data)[0]})
