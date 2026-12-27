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
        data["nodes"][0]["label"] = "Incoming request"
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

    def test_sitemap_draws_the_registered_example_and_real_destinations(self):
        data = example("sitemap-nexus")
        for mode in ("board", "stage"):
            with self.subTest(theme=mode):
                result = run("--theme", mode, "--check", "--", SKILL/"assets/sitemap-nexus.json")
                self.assertEqual(result.returncode, 0, result.stdout)
                root = self.checked(data, mode)
                labels = [el.text for el in root.iter(SVG+"text")]
                self.assertIn("공용 화면 틀", labels)
                self.assertIn("/p/{project}/{part}/{stage}/changes", labels)
                self.assertEqual(labels.count("로그인한 소유자"), 1)
                self.assertEqual(labels.count("운영 중"), 1)
                card_y = {el.get("data-diagram-id"): float(el.get("y"))
                          for el in root.iter(SVG+"rect") if el.get("data-diagram-id")}
                self.assertEqual(card_y["SCR-142"], card_y["SCR-146"])
                self.assertGreater(card_y["SCR-143"], card_y["SCR-142"])
                card_w = {el.get("data-diagram-id"): float(el.get("width"))
                          for el in root.iter(SVG+"rect") if el.get("data-diagram-id")}
                self.assertGreater(card_w["SCR-143"], 2*card_w["SCR-144"])
                self.assertEqual(sum(1 for el in root.iter() if el.get("data-diagram-arrow-for")), 4)

    def test_sitemap_layout_handles_eight_siblings_and_four_depths(self):
        data = example("sitemap-nexus")
        del data["shells"]
        for screen in data["screens"]:
            del screen["shell"]
        template = data["screens"][1]
        data["screens"].extend(dict(template, id="more-"+str(i), path="/extra/"+str(i),
                                    label="긴 화면 이름이 여러 단어로 늘어날 때")
                               for i in range(6))
        root = self.checked(data, "stage")
        self.assertEqual(sum(1 for el in root.iter() if el.get("data-diagram-arrow-for")), 10)
        data["screens"] = data["screens"][:2]
        data["screens"][0].update(label="Home", access="Signed in", status="Active")
        self.checked(data, "board")

    def test_sitemap_validates_parent_shell_and_text(self):
        for index, key, value, rule in (
                (1, "parent", "unknown", "T2"), (0, "parent", "SCR-146", "T2"),
                (0, "shell", "unknown", "T2"), (0, "label", "A very long screen name " * 75, "T8")):
            with self.subTest(field=key, rule=rule):
                data = example("sitemap-nexus")
                data["screens"][index][key] = value
                findings, drawing = figure.evaluate(data)
                self.assertIsNone(drawing)
                self.assertIn(rule, {code for code, _, _ in findings})

    def test_mindmap_balances_cards_and_shows_item_counts(self):
        data = example("mindmap-forms")
        self.assertEqual(sum(len(branch["items"]) for branch in data["branches"]), 24)
        for mode in ("board", "stage"):
            with self.subTest(theme=mode):
                result = run("--theme", mode, "--check", "--", SKILL/"assets/mindmap-forms.json")
                self.assertEqual(result.returncode, 0, result.stdout)
                root = self.checked(data, mode)
                cards = {el.get("data-diagram-id"): el for el in root.iter(SVG+"rect") if el.get("data-diagram-id")}
                topic = cards[data["topic"]["id"]]
                x = float(topic.get("x"))
                center_y = float(topic.get("y"))+float(topic.get("height"))/2
                for side, edge_x in (("left", x), ("right", x+float(topic.get("width")))):
                    feed = "wire-"+side+"-feed"
                    port = next(el for el in root.iter(SVG+"circle") if el.get("data-diagram-port-for") == feed)
                    self.assertAlmostEqual(float(port.get("cx")), edge_x, places=3)
                    self.assertAlmostEqual(float(port.get("cy")), center_y, places=3)
                    path = next(el for el in root.iter(SVG+"path") if el.get("id") == feed)
                    start, end = path.get("d")[1:].split(" L")
                    self.assertAlmostEqual(float(start.split()[1]), center_y, places=3)
                    self.assertAlmostEqual(float(end.split()[1]), center_y, places=3)
                columns = [[], []]
                for branch in data["branches"]:
                    card = cards[branch["id"]]
                    column = columns[int(float(card.get("x")) > x)]
                    column.append((float(card.get("y")), float(card.get("height"))))
                self.assertTrue(all(columns))
                for column in columns:
                    self.assertEqual(column, sorted(column))
                left, right = (column[-1][0]+column[-1][1]-column[0][0] for column in columns)
                self.assertLess(abs(left-right), 60)
                labels = {el.text: el for el in root.iter(SVG+"text")}
                for branch in data["branches"]:
                    self.assertIn("{}개".format(len(branch["items"])), labels)
                    for item in branch["items"]:
                        self.assertEqual(labels[item].get("text-anchor"), "middle")
                self.assertTrue({"트리", "유저 플로우", "양식 스크립트", "corthex-diagram · references/choose.md"} <= labels.keys())
                self.assertFalse(any(el.get("data-diagram-arrow-for") for el in root.iter()))

    def test_mindmap_uses_one_item_style_with_legacy_branch_settings(self):
        data = example("mindmap-forms")
        data["branches"] = [dict(data["branches"][i], display=style)
                            for i, style in enumerate(("chips", "list"))]
        data.pop("display")
        for display, anchor in ((None, "middle"), ("list", "start")):
            with self.subTest(display=display):
                if display:
                    data["display"] = display
                root = self.checked(data, "board")
                for item in ("ERD", "WBS"):
                    text = next(el for el in root.iter(SVG+"text") if el.text == item)
                    self.assertEqual(text.get("text-anchor"), anchor)

    def test_mindmap_handles_single_or_many_branches_with_mixed_labels(self):
        data = example("mindmap-forms")
        branches = data["branches"]
        data["topic"].update(label="A catalog of figures", sub="Figures for reports and meetings")
        data["lang"] = "en"
        data["branches"] = [{"id": "single", "label": "Time-based charts", "items": ["Sequence diagram"]}]
        self.checked(data, "board")
        data["branches"] = branches + [{**branch, "id": "extra-"+str(i), "label": "길어진 가지 이름을 표기하는 방법",
                                        "items": ["필요한 항목 설명을 읽을 수 있도록 여러 줄로 배치합니다"]}
                                       for i, branch in enumerate(branches)]
        self.checked(data, "stage")

    def test_mindmap_reports_missing_ids_duplicates_and_wide_text(self):
        data = example("mindmap-forms")
        branch = data["branches"][0]
        del branch["id"]
        self.assertIn("T1", {code for code, _, _ in figure.evaluate(data)[0]})
        branch["id"] = data["topic"]["id"]
        self.assertIn("T2", {code for code, _, _ in figure.evaluate(data)[0]})
        branch.update(id="long", label="An unreasonable branch name " * 50)
        self.assertIn("T8", {code for code, _, _ in figure.evaluate(data)[0]})
