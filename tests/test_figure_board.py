"""Render the board forms through the form-figure entry point."""
import unittest
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run


class BoardFiguresTest(unittest.TestCase):
    def checked(self, data, mode, count=None):
        findings, canvas = figure.evaluate(data, mode)
        self.assertEqual(findings, [])
        svg = canvas.svg()
        self.assertEqual(svg, figure.evaluate(data, mode)[1].svg())
        geometry, _, edges, complete = diagram_check.svg_check(svg)
        self.assertTrue(complete)
        self.assertEqual(geometry, [])
        if count is not None:
            self.assertEqual(edges, count)
        return ET.fromstring(svg)

    def test_matrix_from_unchanged_json_in_both_themes(self):
        for mode in ("board", "stage"):
            with self.subTest(theme=mode):
                result = run("--theme", mode, "--check", "--", SKILL/"assets/matrix-files.json")
                self.assertEqual(result.returncode, 0, result.stdout)
                root = self.checked(example("matrix-files"), mode, count=9)
                labels = [el.text for el in root.iter(SVG+"text")]
                for text in ("Writers", "Files and stores", "Readers", "Write", "Read",
                             "pages.json", "2 readers", "0 known writers"):
                    self.assertIn(text, labels)
                self.assertEqual(root.get("width"), "1200")
                self.assertEqual(labels.count("2 files"), 2)
                unknown = next(el for el in root.iter(SVG+"rect")
                               if el.get("data-diagram-id") == "writers:pages.0")
                self.assertTrue(unknown.get("stroke-dasharray"))
                actor = next(el for el in root.iter(SVG+"rect")
                             if el.get("data-diagram-id") == "readers:pages.0")
                label = next(el for el in root.iter(SVG+"text") if el.text == "Split pages")
                _, a, _, b = map(float, label.get("data-diagram-box").split())
                self.assertAlmostEqual((a+b)/2, float(actor.get("y"))+float(actor.get("height"))/2,
                                       delta=1)

    def test_matrix_three_actors_on_each_side_and_content_resize(self):
        data = example("matrix-files")
        data.update(lang="ko")
        data["groups"].pop()
        data.pop("counts")
        row = data["groups"][0]["rows"][0]
        row["writers"] = [{"label": "오래된 페이지를 새 형식으로 옮기는 작업",
                           "actor_role": "automatic"}, "Archive", "Refresh"]
        row["readers"].append({"label": "읽는 쪽 확인 필요", "gap": True})
        for mode in ("board", "stage"):
            with self.subTest(theme=mode):
                self.checked(data, mode, count=8)
        data["groups"].extend({"title": "그룹 "+str(i),
                               "rows": [{**item, "item": dict(item["item"], id=item["item"]["id"]+str(i))}
                                        for item in data["groups"][0]["rows"]]}
                              for i in range(1, 4))
        self.checked(data, "stage", count=32)

    def test_matrix_rejects_duplicate_file_id_and_unfittable_text(self):
        data = example("matrix-files")
        rows = data["groups"][0]["rows"]
        rows[1]["item"]["id"] = rows[0]["item"]["id"]
        self.assertIn("T2", {code for code, _, _ in figure.evaluate(data)[0]})
        data = example("matrix-files")
        data["groups"][0]["rows"][0]["writers"] = ["An unreasonably long producer name " * 50]
        self.assertIn("T8", {code for code, _, _ in figure.evaluate(data)[0]})

    def test_comparison_aligns_rows_and_marks_changes_in_both_themes(self):
        data = example("before-after-release")
        for mode in ("board", "stage"):
            with self.subTest(theme=mode):
                result = run("--theme", mode, "--check", "--", SKILL/"assets/before-after-release.json")
                self.assertEqual(result.returncode, 0, result.stdout)
                root = self.checked(data, mode, count=3)
                rects = {el.get("data-diagram-id"): el for el in root.iter(SVG+"rect")}
                for row in data["rows"]:
                    before, after = (rects[side+"-"+row["id"]] for side in ("before", "after"))
                    for field in ("y", "height"):
                        self.assertEqual(before.get(field), after.get(field))
                texts = list(root.iter(SVG+"text"))
                self.assertIn("더함", [el.text for el in texts])
                self.assertTrue(all(float(el.get("font-size")) >= 24
                                    for el in texts if el.text in ("0.43.0", "0.44.0")))

    def test_comparison_sizes_short_long_and_static_inputs(self):
        data = example("before-after-release")
        data["lang"] = "en"
        data["rows"] = [
            {"id": "retention", "label": "Retention", "before": {"value": 7}, "after": {"value": 30}},
            {"id": "removed", "label": "Temporary cache", "before": {"value": "Expired"}},
            {"id": "added", "label": "Queue", "after": {"value": 2}},
            {"id": "same", "label": "No change", "before": {"value": 1}, "after": {"value": 1}}
        ]
        root = self.checked(data, "board", count=0)
        labels = [el.text for el in root.iter(SVG+"text")]
        self.assertTrue({"Added", "Removed", "Changed"} <= set(labels))
        self.assertEqual(labels.count("Changed"), 1)
        data["rows"].extend({"id": "row-"+str(i), "label": "한국어 비교 항목의 긴 이름",
                             "after": {"value": i}} for i in range(12))
        self.checked(data, "stage", count=0)

    def test_comparison_needs_unique_ids_and_reports_wide_text(self):
        data = example("before-after-release")
        data["rows"][0]["label"] = "A very long comparison title " * 80
        self.assertIn("T8", {code for code, _, _ in figure.evaluate(data)[0]})
        data = example("before-after-release")
        del data["rows"][0]["id"]
        self.assertIn("T1", {code for code, _, _ in figure.evaluate(data)[0]})
