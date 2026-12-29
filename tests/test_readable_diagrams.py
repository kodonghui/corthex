"""Check the planning pages and the text sizes at their intended viewing widths."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_concept_figure import figure as concept
from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run


BASE = {"title": "Archive plan", "summary": "Review the records", "caption": "Records are reviewed in order."}
THEMES = ("board", "stage")
TASK_NAMES = {
    "ko": ("이관 전에 보관 문서의 누락 항목과 변경 이력을 검토",
           "복구 점검이 끝난 보관 목록의 승인 기록을 작성"),
    "en": ("Review missing documents and their revision history before migration",
           "Record approval of the archive inventory after the restore check"),
}


def scaled_text(svg, width, height=None, *, weight=None):
    root = ET.fromstring(svg)
    scale = width/float(root.get("width"))
    if height is not None:
        scale = min(scale, height/float(root.get("height")))
    return [(node.text, float(node.get("font-size"))*scale) for node in root.iter(SVG+"text")
            if weight is None or node.get("font-weight") == str(weight)]


def plan_names(data):
    items = "tasks" if data["form"] == "wbs" else "stages"
    return [item["label"] for group in data["groups"] for item in group[items]]


def randomized_wbs(rng, lang):
    groups, ids = [], []
    for i in range(rng.randint(1, 6)):
        tasks = []
        for _ in range(rng.randint(1, 12)):
            task_id = "TASK-{:03}".format(len(ids)+1)
            tasks.append({"id": task_id, "label": rng.choice(TASK_NAMES[lang]),
                          "role": rng.choice(("automatic", "person", "system", "ai")),
                          "size": rng.choice(("S", "M", "L")), "status": rng.choice(("Done", "Waiting", "In progress")),
                          "depends": rng.sample(ids, rng.randint(0, min(8, len(ids))))})
            ids.append(task_id)
        groups.append({"id": "group-{}".format(i), "label": "Archive work {}".format(i+1), "tasks": tasks})
    return dict(BASE, form="wbs", lang=lang, groups=groups)


def randomized_stages(rng, lang):
    count = rng.randint(1, 48)
    cuts = [0, *sorted(rng.sample(range(1, count), rng.randint(0, min(5, count-1)))), count]
    docs = ["docs/archive-processing/document-{}-revision-records/validation/session-controls.yaml".format(i)
            for i in range(5)]
    stages = [{"id": "s{}".format(i), "number": i+1, "label": rng.choice(TASK_NAMES[lang]),
               "stage_key": "record-check", "documents": rng.sample(docs, rng.randint(0, 5)),
               "creates": rng.sample(("NOTE", "LOG", "CHK", "DOC", "APP"), rng.randint(0, 5)),
               "role": rng.choice(("person", "automatic")), "checkpoint": bool(i % 2),
               "status": rng.choice(("done", "current", "remaining"))} for i in range(count)]
    groups = [{"id": "g{}".format(i), "label": "Archive phase {}".format(i+1),
               "cadence": "once" if i == 0 else "repeat", "stages": stages[a:b]}
              for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]
    return dict(BASE, form="stages", lang=lang, groups=groups, checkpoint=True)


def randomized_concept(rng, lang, *, stack):
    count = rng.randint(3, 20)
    coordinates = rng.sample([(x, y) for x in (0, 25, 50, 75, 100) for y in (0, 25, 50, 75, 100)], count)
    labels = ["Entry into the neighboring archive", "검토 요청을 함께 보관한 문서"]
    nodes = [{"id": str(i+1), "x": x, "y": y, **({"layer": "L1"} if stack and i < 3 else {})}
             for i, (x, y) in enumerate(coordinates)]
    for node in rng.sample(nodes, rng.randint(1, 3)):
        node["label"] = labels[lang == "ko"]
    ids = [node["id"] for node in nodes]
    query = {"x": rng.choice((12, 37, 62, 87)), "y": rng.choice((15, 35, 65, 85))}
    layer = "L0"
    spec = dict(BASE, lang=lang, view="stack" if stack else "flat", query=query, nodes=nodes,
                links={layer: [[a, b] for a, b in zip(ids[:5], ids[1:5])]},
                frames=[{"title": rng.choice(TASK_NAMES[lang]), "layer": layer,
                         "note": rng.choice(TASK_NAMES[lang]), "result": ids[0], "distances": [ids[0]],
                         "list": [ids[0]], "marks": {key: "후보 지점" if lang == "ko" else "Candidate point"
                                                   for key in rng.sample(ids, rng.randint(0, min(4, count)))}}])
    if stack:
        spec["layers"] = [{"id": "L1", "label": "Top"}, {"id": layer, "label": "Base"}]
    return spec


class ReadableDiagramsTest(unittest.TestCase):
    def assert_checked(self, svg):
        report, _, _, checked = diagram_check.svg_check(svg)
        self.assertEqual((report, checked), ([], True))

    def assert_readable(self, svg, names):
        values = scaled_text(svg, 720)
        self.assertGreaterEqual(min(size for _, size in values), 9.5)
        for name in names:
            self.assertTrue(any(label == name and size >= 12 for label, size in values), name)

    def test_examples_at_document_width_and_slide_size(self):
        for name in ("wbs-memory", "stages-corthex"):
            data = example(name)
            names = plan_names(data)
            for theme in THEMES:
                with self.subTest(example=name, theme=theme):
                    findings, canvas = figure.evaluate(data, theme)
                    self.assertEqual([finding[:2] for finding in findings],
                                     [("T15", "Warning")] if theme == "stage" else [])
                    self.assert_readable(canvas.svg(), names)
                    self.assert_checked(canvas.svg())
                    findings, pages = figure.evaluate(data, theme, pages=True)
                    self.assertEqual(findings, [])
                    self.assertEqual(len(pages), 2 if data["form"] == "wbs" else 3)
                    seen = Counter()
                    for i, page in enumerate(pages, 1):
                        svg = page.svg()
                        self.assert_checked(svg)
                        text_sizes = scaled_text(svg, 1920, 1080)
                        self.assertIn("{} / {}".format(i, len(pages)), [text for text, _ in text_sizes])
                        for text, size in scaled_text(svg, 1920, 1080, weight=600):
                            if text in names:
                                seen[text] += 1
                                self.assertGreaterEqual(size, 20)
                    self.assertEqual(seen, Counter(names))

        spec = concept.Spec(example("hnsw-search"))
        for theme in THEMES:
            for i, frame in enumerate(spec.frames, 1):
                with self.subTest(figure="concept", theme=theme, frame=i):
                    svg = concept.draw(spec, i, theme)
                    self.assert_readable(svg, [spec.frame_title(frame)])
                    self.assert_checked(svg)
            svg = concept.sheet(spec, [2, 4], theme)
            self.assert_readable(svg, [spec.frame_title(spec.frames[1]), spec.frame_title(spec.frames[3])])
            self.assert_checked(svg)

    def test_long_words_can_widen_the_plan_and_keep_minimum_type_sizes(self):
        wbs = example("wbs-memory")
        stages = example("stages-corthex")
        wbs["groups"][0]["tasks"][0]["label"] = "검"*20
        stages["groups"][0]["stages"][0]["label"] = "검"*28
        for data in (wbs, stages):
            for theme in THEMES:
                with self.subTest(form=data["form"], theme=theme):
                    findings, canvas = figure.evaluate(data, theme)
                    self.assertIsNotNone(canvas, findings)
                    self.assertEqual(canvas.width, 960)
                    self.assert_readable(canvas.svg(), plan_names(data))

    def test_pages_preserve_group_progress_and_cross_page_predecessors(self):
        data = example("wbs-memory")
        findings, pages = figure.evaluate(data, "stage", pages=True)
        self.assertEqual(findings, [])
        first = [label for label, _ in scaled_text(pages[0].svg(), 1920, 1080)]
        second = [label for label, _ in scaled_text(pages[1].svg(), 1920, 1080)]
        self.assertIn("4/6", first)
        self.assertIn("TASK-074", first)
        self.assertTrue(any(label and "선행 작업 " in label and "TASK-074" in label for label in second))

    def test_numbered_stage_files_have_balanced_groups_and_global_numbers(self):
        data = example("stages-corthex")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            source = folder/"plan.json"
            source.write_text(json.dumps(data), encoding="utf-8")
            target = folder/"figure.svg"
            result = run("--theme", "stage", "--pages", "-o", target, source)
            self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
            self.assertEqual(sorted(p.name for p in folder.glob("*.svg")), ["figure-1.svg", "figure-2.svg", "figure-3.svg"])
            for page, numbers in enumerate((range(4), range(4, 10), range(10, 16)), 1):
                xml = (folder/"figure-{}.svg".format(page)).read_text(encoding="utf-8")
                observed = [label for label, _ in scaled_text(xml, 1920, 1080) if label and label.isdecimal()]
                self.assertEqual(observed, [str(number) for number in numbers])
            result = run("--pages", "--check", SKILL / "assets" / "route-request.json")
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"--pages supports wbs and stages", result.stdout)

    def test_stage_role_icon_tone_checkpoint_and_accent_survive_the_rail(self):
        data = example("stages-corthex")
        stage = data["groups"][0]["stages"][1]
        stage.update(role="person", icon="gear", tone="pink", accent=True, status="current", checkpoint=False)
        for theme in THEMES:
            with self.subTest(theme=theme):
                findings, canvas = figure.evaluate(data, theme)
                self.assertIsNotNone(canvas, findings)
                svg = canvas.svg()
                self.assert_checked(svg)
                root = ET.fromstring(svg)
                texts = [node.text for node in root.iter(SVG+"text")]
                for word in ("사람", "지금", "확인 없음"):
                    self.assertIn(word, texts)
                colors = canvas.theme["tone"]["pink"]
                self.assertTrue(any(node.get("fill") == colors[0] for node in root.iter(SVG+"rect")))
                self.assertTrue(any(node.get("stroke") == colors[1] for node in root.iter(SVG+"g")))
                self.assertTrue(any(node.get("fill") == canvas.theme["pill"]["key"][0]
                                    for node in root.findall(".//*[@data-diagram-number]")))

    def test_seeded_plan_figures_in_both_themes(self):
        for maker in (randomized_wbs, randomized_stages):
            for seed in range(100):
                data = maker(Random(seed), "en" if seed % 2 else "ko")
                for theme in THEMES:
                    with self.subTest(form=data["form"], seed=seed, theme=theme):
                        findings, canvas = figure.evaluate(data, theme)
                        self.assertIsNotNone(canvas, findings)
                        self.assert_checked(canvas.svg())
                        findings, pages = figure.evaluate(data, theme, pages=True)
                        self.assertIsNotNone(pages, findings)
                        for page in pages:
                            self.assertLessEqual(page.height*20, 1080*page.theme["name_size"])
                            self.assert_checked(page.svg())

    def test_seeded_concept_figures_in_both_themes(self):
        for seed in range(100):
            data = randomized_concept(Random(seed), "en" if seed % 2 else "ko", stack=bool(seed % 3))
            spec = concept.Spec(data)
            for theme in THEMES:
                with self.subTest(seed=seed, theme=theme):
                    self.assert_checked(concept.draw(spec, 1, theme))
