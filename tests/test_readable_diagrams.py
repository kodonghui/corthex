"""Check the planning pages and the text sizes at their intended viewing widths."""
from collections import Counter
import json
import math
from pathlib import Path
from random import Random
import tempfile
import unicodedata
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

from test_concept_figure import figure as concept, polygon_points, rect_from_svg, run as run_concept
from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run
from figurekit import table
from figurekit.widths import fit_lines, text_width


BASE = {"title": "Archive plan", "summary": "Review the records", "caption": "Records are reviewed in order."}
THEMES = ("board", "stage")
TASK_NAMES = {
    "ko": ("이관 전에 보관 문서의 누락 항목과 변경 이력을 검토",
           "복구 점검이 끝난 보관 목록의 승인 기록을 작성"),
    "en": ("Review missing documents and their revision history before migration",
           "Record approval of the archive inventory after the restore check"),
}
STAGE_NAMES = {"en": ("Archive review", "Check records"), "ko": ("보관 문서 검토", "기록 점검")}
LONG_LAYER_NAMES = ("Embeddings", "Infrastructure", "Presentation", "Orchestration", "검색최적화계층")


def review_header(lang, form, theme):
    """Use the review's 0.46.2 reference lengths in both languages."""
    if lang == "ko":
        words = "보관 문서 확인 및 이관 계획 수립 결과 자료 검토 후 승인 "
        lengths = (67 if form == "concept" else 44, 143 if theme == "board" else 118, 174)
    else:
        words = "File list and status of the last review and the plan to file it "
        lengths = (98 if form == "concept" else 64, 215 if theme == "board" else 176, 262)
    return {field: (words*length)[:length-1]+"." for field, length in zip(("title", "summary", "source"), lengths)}


def tagged_review_header(lang):
    if lang == "ko":
        title = "보관문서이관 내역검토 결과승인 파일분류 대기목록 검토절차 기록보존 검증보고 열람신청 신청목록 기록관리"
        return dict(lang=lang, title=title[:54], tag="이관 작업 검토 상태 대기중",
                    badge="보관문서이관내역검토결과 승인대기목록기록보존검증")
    title = "Review migration records and confirm the archived approval document"
    return dict(lang=lang, title=title, tag="Waiting for the archive review.",
                badge="Archive approval requires review")


def nearby_question(x, y):
    return dict(BASE, view="flat", query={"x": 55, "y": 55},
                frames=[{"title": "Closest record", "layer": "L0", "result": "N", "distances": ["N"]}],
                nodes=[{"id": nid, "x": px, "y": py} for nid, px, py in
                       (("N", x, y), ("A", 22, 44), ("B", 60, 25), ("C", 43, 66), ("D", 25, 25), ("E", 75, 75))])


def review_contract():
    entries = [("A", "Refund policy", 15, 55), ("B", "Order history", 70, 55), ("C", "Shipping guide", 15, 85),
               ("D", "Contract", 5, 70), ("E", "Release notes", 80, 40), ("F", "Incident log", 10, 20),
               ("G", "Budget", 50, 70), ("H", "Security checklist", 50, 30)]
    return {"title": "Vector search", "summary": "Nearby documents",
            "layers": [{"id": "L1", "label": "Top"}, {"id": "L0", "label": "Base"}],
            "frames": [{"title": "Start", "layer": "L0", "current": "A"}],
            "nodes": [dict(id=nid, label=name, x=x, y=y, **({"layer": "L1"} if nid in ("A", "B") else {}))
                      for nid, name, x, y in entries],
            "links": {"L0": [list(pair) for pair in ("AC", "AD", "AF", "AG", "BE", "BG", "BH", "CD", "EH", "FH")]}}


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


def text_center(node):
    return sum(map(float, node.get("data-diagram-box").split()[1::2]))/2


def polygon_points_from(value):
    return [tuple(map(float, point.split(","))) for point in value.split()]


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
    docs = ["record-{}.md".format(i) for i in range(5)]
    stages = [{"id": "s{}".format(i), "number": i+1, "label": rng.choice(STAGE_NAMES[lang]),
               "stage_key": "record-check", "documents": rng.sample(docs, rng.randint(0, 5)),
               "creates": rng.sample(("NOTE", "LOG", "CHK", "DOC", "APP"), rng.randint(0, 5)),
               "role": rng.choice(("person", "automatic")), "checkpoint": bool(i % 2),
               "status": rng.choice(("done", "current", "remaining"))} for i in range(count)]
    for stage in stages:
        for field in ("documents", "creates"):
            if not stage[field]:
                del stage[field]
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

    def assert_label_ownership(self, root):
        points = [(el.get("data-point-layer"), polygon_points_from(el.get("data-point-center"))[0])
                  for el in root.findall(".//*[@data-point-center]")]
        leaders = {el.get("data-plot-leader") for el in root.findall(".//*[@data-plot-leader]")}
        for label in root.findall(".//*[@data-plot-anchor]"):
            if label.get("data-plot-label-id") in leaders:
                continue
            box = rect_from_svg(label.find(SVG+"rect"))
            origin = polygon_points_from(label.get("data-plot-anchor"))
            own_gap = min(concept.point_gap(point, box) for point in origin)
            own_center = min(math.dist(point, box.center) for point in origin)
            for layer, point in points:
                if layer == label.get("data-plot-layer") and point in origin:
                    continue
                self.assertGreaterEqual(concept.point_gap(point, box)+.001, own_gap)
                self.assertGreaterEqual(math.dist(point, box.center)+.001, own_center)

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
                    self.assertEqual(len(pages), 2 if theme == "board" and data["form"] == "wbs" else 3)
                    minimum = 20 if theme == "board" else 21 if data["form"] == "wbs" else 23
                    seen = Counter()
                    for i, page in enumerate(pages, 1):
                        svg = page.svg()
                        self.assertEqual(page.width, 840 if theme == "board" else 1200)
                        if theme == "stage":
                            self.assertEqual(page.height, 675)
                        self.assert_checked(svg)
                        text_sizes = scaled_text(svg, 1920, 1080)
                        self.assertIn("{} / {}".format(i, len(pages)), [text for text, _ in text_sizes])
                        for text, size in scaled_text(svg, 1920, 1080, weight=600):
                            if text in names:
                                seen[text] += 1
                                self.assertGreaterEqual(size, minimum)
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

    def test_long_words_can_widen_stages_and_keep_minimum_type_sizes(self):
        stages = example("stages-corthex")
        stages["groups"][0]["stages"][0]["label"] = "검"*28
        for theme in THEMES:
            with self.subTest(theme=theme):
                findings, canvas = figure.evaluate(stages, theme)
                self.assertIsNotNone(canvas, findings)
                self.assertEqual(canvas.width, 960)
                self.assert_readable(canvas.svg(), plan_names(stages))

    def test_header_and_source_wrap_at_the_reviewed_length(self):
        for name, kind in (("wbs-memory", "wbs"), ("stages-corthex", "stages"), ("hnsw-search", "concept")):
            for lang in ("en", "ko"):
                for theme in THEMES:
                    with self.subTest(form=kind, lang=lang, theme=theme):
                        header = review_header(lang, kind, theme)
                        data = dict(example(name), lang=lang, **header)
                        if kind == "concept":
                            canvases = [concept.render(concept.Spec(data), 1, theme)]
                        else:
                            findings, single = figure.evaluate(data, theme)
                            self.assertIsNotNone(single, findings)
                            findings, pages = figure.evaluate(data, theme, pages=True)
                            self.assertIsNotNone(pages, findings)
                            canvases = [single, *pages]
                        for canvas in canvases:
                            self.assert_checked(canvas.svg())
                            for field, maximum in (("title", 2), ("summary", 3), ("source", 2)):
                                lines = canvas.theme[field+"_lines"]
                                self.assertLessEqual(len(lines), maximum)
                                self.assertEqual("".join("".join(lines).split()), "".join(header[field].split()))
                            if theme == "stage":
                                self.assertGreaterEqual(canvas.theme["title_size"], 28)

    def test_overflow_identifies_the_header_field(self):
        for field in ("title", "summary", "source"):
            data = example("wbs-memory")
            data[field] = "보관 자료와 검토 기록 "*75
            findings, canvas = figure.evaluate(data, "stage", pages=True)
            self.assertIsNone(canvas)
            self.assertTrue(any(code == "T8" and "layout: "+field in problem
                                for code, _, problem in findings), findings)

    def test_board_moves_tag_and_badge_below_long_title(self):
        for lang, title_length, tag_length in (("ko", 54, 15), ("en", 67, 31)):
            header = tagged_review_header(lang)
            self.assertEqual((len(header["title"]), len(header["tag"])), (title_length, tag_length))
            for name in ("wbs-memory", "stages-corthex"):
                data = dict(example(name), **header)
                if data["form"] == "stages":
                    data["checkpoint"] = False
                for paged in (False, True):
                    with self.subTest(lang=lang, form=name, paged=paged):
                        findings, rendered = figure.evaluate(data, "board", pages=paged)
                        self.assertEqual(findings, [])
                        for canvas in rendered if paged else [rendered]:
                            svg = canvas.svg()
                            texts = {node.text: node for node in ET.fromstring(svg).iter(SVG+"text")}
                            lines = canvas.theme["title_lines"]
                            self.assertEqual(len(lines), 2)
                            self.assertEqual("".join(" ".join(lines).split()), "".join(header["title"].split()))
                            tag, badge = (text_center(texts[header[key]]) for key in ("tag", "badge"))
                            self.assertAlmostEqual(tag, badge)
                            self.assertGreater(tag, text_center(texts[lines[-1]]))
                            self.assertLess(tag, text_center(texts[canvas.theme["summary_lines"][0]]))
                            if paged:
                                self.assertAlmostEqual(text_center(texts[canvas.theme["page"]]), text_center(texts[lines[0]]))
                            self.assert_checked(svg)

    def test_long_word_wrapping_keeps_joined_characters_together(self):
        for group in ("각", "é", "x\u0332", ".\u20dd", "✈️", "👍🏾", "👩🏽\u200d💻"):
            with self.subTest(group=group):
                word = unicodedata.normalize("NFD", group*5)
                lines = fit_lines(word, 13, text_width(group, 13), where="label", split_words=True)
                self.assertEqual(lines, [group]*5)

    def test_wbs_breaks_paths_and_long_statuses(self):
        data = example("wbs-memory")
        task = data["groups"][0]["tasks"][0]
        task.update(label="corthex-diagram/scripts/figurekit/flow_stages.py 수정"+"검"*34, status="보류"*38)
        for theme in THEMES:
            findings, canvas = figure.evaluate(data, theme)
            self.assertIsNotNone(canvas, findings)
            svg = canvas.svg()
            row = ET.fromstring(svg).find(".//*[@data-wbs-task='{}']".format(task["id"]))
            texts = [node.text for node in row.iter(SVG+"text")]
            parts = [text for text in texts if set(text) <= {"보", "류"}]
            self.assertGreater(len(parts), 3)
            self.assertEqual("".join(parts), task["status"])
            self.assertIn("corthex-diagram/scripts/", "".join(texts))
            self.assertTrue(any(text.endswith("/") for text in texts))
            self.assert_checked(svg)

    def test_wbs_pages_fill_both_columns_and_mark_continuations(self):
        for counts, maximum in (([1]*6, 2), ([2, 60], 6)):
            data = dict(BASE, form="wbs", groups=[])
            ids = []
            for i, count in enumerate(counts):
                tasks = []
                for j in range(count):
                    nid = "task-{}-{}".format(i, j)
                    tasks.append(dict(id=nid, label="File the record", role="person", size="M", status="Waiting"))
                    ids.append(nid)
                data["groups"].append(dict(id="g{}".format(i), label="Work package {}".format(i+1), tasks=tasks))
            for theme in THEMES:
                findings, pages = figure.evaluate(data, theme, pages=True)
                self.assertIsNotNone(pages, findings)
                self.assertLessEqual(len(pages), maximum)
                seen, continued = [], []
                for canvas in pages:
                    root = ET.fromstring(canvas.svg())
                    seen.extend(task.get("data-wbs-task") for task in root.findall(".//*[@data-wbs-task]"))
                    continued.append(sum("(continued)" in (node.text or "") for node in root.iter(SVG+"text")))
                    self.assert_checked(canvas.svg())
                self.assertEqual(seen, ids)
                if maximum == 6:
                    self.assertGreaterEqual(len(pages), 4)
                    self.assertGreater(sum(continued), len(pages)-1)

    def test_paged_wbs_keeps_each_card_at_its_content_height(self):
        groups = []
        for i, count in enumerate((2, 9, 1, 14)):
            tasks = [dict(id="task-{}-{}".format(i, j), label="File the record", size="S",
                          role="person", status="Waiting") for j in range(count)]
            groups.append(dict(id="group-{}".format(i), label="Work package {}".format(i+1), tasks=tasks))
        data = dict(BASE, form="wbs", groups=groups)
        for theme in THEMES:
            with self.subTest(theme=theme):
                with mock.patch.object(table, "_wbs_panel", wraps=table._wbs_panel) as paint_panel:
                    findings, pages = figure.evaluate(data, theme, pages=True)
                self.assertEqual(findings, [])
                self.assertGreater(len(pages), 1)
                self.assertGreater(paint_panel.call_count, len(groups))
                for call in paint_panel.call_args_list:
                    _, layout, box = call.args
                    self.assertAlmostEqual(box.height, layout.height)

    def test_concept_grows_layer_columns_and_small_requested_sizes(self):
        for label in LONG_LAYER_NAMES:
            for theme in THEMES:
                data = example("hnsw-search")
                data["layers"][1]["label"] = label
                for frame in (None, 2):
                    svg = concept.draw(concept.Spec(data), frame, theme)
                    self.assert_readable(svg, [label])
                    self.assert_checked(svg)
        for size in ({"focus_depth": 150}, {"width": 300}, {"context_depth": 60}, {"depth": 20}, {"width": 20}):
            data = dict(example("hnsw-search"), size=size)
            for theme in THEMES:
                with self.subTest(size=size, theme=theme):
                    result = run_concept("--theme", theme, "--check", "-", stdin=json.dumps(data).encode())
                    self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
                    warnings = [line for line in result.stdout.decode().splitlines() if line.startswith("F14 warn:")]
                    self.assertLessEqual(len(warnings), 1)
                    if size in ({"context_depth": 60}, {"depth": 20}, {"width": 20}):
                        self.assertEqual(len(warnings), 1)
                    for warning in warnings:
                        field, value = next(iter(size.items()))
                        self.assertIn("size.{} from {} to ".format(field, value), warning)

    def test_concept_can_wrap_a_layer_name_to_four_lines(self):
        data = example("hnsw-search")
        words = "승인기록 목록검토 분류절차 보관자료".split()
        data["layers"][0]["label"] = " ".join(words)
        for theme in THEMES:
            svg = concept.draw(concept.Spec(data), 2, theme)
            texts = [node.text for node in ET.fromstring(svg).iter(SVG+"text")]
            self.assertEqual([text for text in texts if text in words], words)
            self.assert_checked(svg)

    def test_contract_label_and_overlapping_question(self):
        for theme in THEMES:
            root = ET.fromstring(concept.draw(concept.Spec(review_contract()), 1, theme))
            contract = next(label for label in root.findall(".//*[@data-plot-anchor]")
                            if label.find(SVG+"text").text == "Contract")
            self.assertEqual(contract.get("data-plot-anchor"),
                             root.find(".//*[@data-point-node='D']").get("data-point-center"))
            self.assert_label_ownership(root)
            for x, y in ((55, 55), (57, 55), (58, 55), (59, 55), (55, 60)):
                with self.subTest(theme=theme, x=x, y=y):
                    spec = concept.Spec(nearby_question(x, y))
                    svg = concept.draw(spec, 1, theme)
                    root = ET.fromstring(svg)
                    distance = root.find(".//*[@data-plot-label='distance']")
                    self.assertEqual(distance.find(SVG+"text").text, "{:.2f}".format(spec.dist("N")))
                    self.assert_label_ownership(root)
                    self.assert_checked(svg)

    def test_concept_repeats_the_same_svg_in_both_themes(self):
        data = example("hnsw-search")
        for theme in THEMES:
            with self.subTest(theme=theme):
                self.assertEqual(concept.draw(concept.Spec(data), 6, theme),
                                 concept.draw(concept.Spec(data), 6, theme))

    def test_distance_search_limit_names_the_node_and_relevant_plane_size(self):
        data = nearby_question(55, 55)
        data["query"]["label"] = ""
        with mock.patch.object(concept, "PLACEMENT_LIMIT", 1):
            with self.assertRaisesRegex(concept.LabelBudgetError, r"node N.*search limit.*size\.depth"):
                concept.draw(concept.Spec(data), 1)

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
                            if theme == "stage":
                                self.assertEqual((page.width, page.height), (1200, 675))
                            minimum = 20 if theme == "board" else 21 if data["form"] == "wbs" else 23
                            self.assertGreaterEqual(page.theme["name_size"]*min(1920/page.width, 1080/page.height),
                                                    minimum)
                            self.assert_checked(page.svg())

    def test_seeded_concept_figures_in_both_themes(self):
        for seed in range(100):
            data = randomized_concept(Random(seed), "en" if seed % 2 else "ko", stack=bool(seed % 3))
            spec = concept.Spec(data)
            for theme in THEMES:
                with self.subTest(seed=seed, theme=theme):
                    svg = concept.draw(spec, 1, theme)
                    self.assert_checked(svg)
                    self.assert_label_ownership(ET.fromstring(svg))

    def test_wbs_task_padding_is_balanced_across_separators(self):
        data = example("wbs-memory")
        for theme in THEMES:
            findings, canvas = figure.evaluate(data, theme)
            self.assertIsNotNone(canvas, findings)
            root = ET.fromstring(canvas.svg())
            for group in data["groups"]:
                card = root.find(".//*[@data-diagram-id='wbs-{}']".format(group["id"]))
                x = float(card.get("x"))+14
                top = float(card.get("y"))
                bottom = top+float(card.get("height"))
                progress = next(r for r in root.iter(SVG+"rect") if r.get("x") == str(int(x))
                                and r.get("height") == "5" and top < float(r.get("y")) < bottom)
                cuts = [float(progress.get("y"))+5]
                cuts += [float(line.get("y1")) for line in root.iter(SVG+"line") if float(line.get("x1")) == x
                         and cuts[0] < float(line.get("y1")) < bottom]
                cuts.append(bottom)
                self.assertEqual(len(cuts), len(group["tasks"])+1)
                padding = []
                for task, start, end in zip(group["tasks"], cuts, cuts[1:]):
                    row = root.find(".//*[@data-wbs-task='{}']".format(task["id"]))
                    text = [(el, list(map(float, el.get("data-diagram-box").split()))) for el in row.iter(SVG+"text")]
                    rects = [(float(el.get("y")), float(el.get("height"))) for el in row.iter(SVG+"rect")]
                    ink_top = min([bounds[1] for _, bounds in text]+[y for y, h in rects])
                    ink_bottom = max([bounds[3] for _, bounds in text]+[y+h for y, h in rects])
                    padding.append((ink_top-start, end-ink_bottom))
                    name_bottom = next(bounds[3] for node, bounds in text if node.text == task["label"])
                    role_top, role_height = rects[1]
                    self.assertGreaterEqual(role_top-name_bottom, 4)
                    after = next(bounds for node, bounds in text if node.text.startswith("선행 작업 "))
                    if (after[1]+after[3])/2 > role_top+role_height/2+.01:
                        self.assertGreaterEqual(after[1]-(role_top+role_height), 3.62)
                self.assertAlmostEqual(padding[0][0], 9, places=3)
                self.assertAlmostEqual(padding[-1][1], x-float(card.get("x")), places=3)
                for (_, above), (below, _) in zip(padding, padding[1:]):
                    self.assertGreaterEqual(above, 8.999)
                    self.assertAlmostEqual(above, below, places=3)

    def test_stage_wbs_pages_keep_the_header_and_fit_every_task_on_two_lines(self):
        data = example("wbs-memory")
        _, single = figure.evaluate(data, "stage")
        findings, pages = figure.evaluate(data, "stage", pages=True)
        self.assertEqual(findings, [])
        header = [data[key] for key in ("tag", "title", "summary")]
        anchors = lambda svg: {t.text: text_center(t) for t in ET.fromstring(svg).iter(SVG+"text") if t.text in header}
        expected = anchors(single.svg())
        for page in pages:
            svg = page.svg()
            self.assertEqual(anchors(svg), expected)
            for task in ET.fromstring(svg).findall(".//*[@data-wbs-task]"):
                rows = {round(text_center(t), 3) for t in task.iter(SVG+"text")}
                self.assertEqual(len(rows), 2, task.get("data-wbs-task"))

    def test_wrapped_board_summaries_stay_above_dots_and_align_with_titles(self):
        summary = ("Review the archived records for missing changes before approval "
                   "and update the filing checklist.")
        examples = [example("wbs-memory"), example("stages-corthex"), example("hnsw-search")]
        for data in examples:
            data["summary"] = summary
            if "form" in data:
                findings, canvas = figure.evaluate(data)
                self.assertIsNotNone(canvas, findings)
            else:
                canvas = concept.render(concept.Spec(data), 1)
            root = ET.fromstring(canvas.svg())
            title = next(t for t in root.iter(SVG+"text") if t.text == data["title"])
            note = next(t for t in root.iter(SVG+"text") if t.text == summary)
            dots = next(r for r in root.iter(SVG+"rect") if r.get("fill") == "url(#dots)")
            self.assertEqual(note.get("x"), title.get("x"))
            self.assertGreater(float(note.get("y")), float(title.get("y")))
            self.assertLess(float(note.get("data-diagram-box").split()[3]), float(dots.get("y")))

    def test_page_count_shares_the_title_or_badge_row(self):
        for name in ("wbs-memory", "stages-corthex"):
            data = example(name)
            for theme in THEMES:
                findings, pages = figure.evaluate(data, theme, pages=True)
                self.assertEqual(findings, [])
                for i, canvas in enumerate(pages, 1):
                    root = ET.fromstring(canvas.svg())
                    texts = list(root.iter(SVG+"text"))
                    page = next(t for t in texts if t.text == "{} / {}".format(i, len(pages)))
                    anchor_text = canvas.data["title" if theme == "board" else "tag"]
                    anchor = next(t for t in texts if t.text == anchor_text)
                    self.assertAlmostEqual(text_center(page), text_center(anchor), places=3)
                    self.assertEqual(float(page.get("x")), canvas.width-canvas.theme["margin"])
                    self.assertEqual(page.get("text-anchor"), "end")

    def test_leaders_follow_one_axis_and_touch_the_straight_edge(self):
        spec = concept.Spec(example("hnsw-search"))
        for theme in THEMES:
            for i in range(1, 7):
                root = ET.fromstring(concept.draw(spec, i, theme))
                labels = {g.get("data-plot-label-id"): g for g in root.findall(".//*[@data-plot-label-id]")}
                planes = {p.get("data-layer"): polygon_points(p) for p in root.findall(".//*[@data-layer]")}
                leaders = root.findall(".//*[@data-plot-leader]")
                self.assertTrue(leaders)
                self.assertEqual(len(leaders), len({line.get("data-plot-leader") for line in leaders}))
                for line in leaders:
                    self.assertEqual(line.tag, SVG+"line")
                    x1, y1, x2, y2 = (float(line.get(k)) for k in ("x1", "y1", "x2", "y2"))
                    group = labels[line.get("data-plot-leader")]
                    box = group.find(SVG+"rect")
                    self.assertEqual(line.get("stroke"), box.get("stroke"))
                    self.assertLess(float(line.get("stroke-width")), 1)
                    self.assertIsNone(line.get("stroke-dasharray"))
                    x, y, w, h = (float(box.get(k)) for k in ("x", "y", "width", "height"))
                    leader = ((x1, y1), (x2, y2))
                    plane = planes[group.get("data-plot-layer")]
                    for a, b in zip(plane, plane[1:]+plane[:1]):
                        for px, py in leader:
                            self.assertGreater((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]), 0)
                    self.assertFalse(any(concept.line_hits(*leader, rect_from_svg(other.find(SVG+"rect")))
                                         for other in labels.values() if other is not group))
                    if x1 == x2:
                        self.assertAlmostEqual(min(abs(y2-y), abs(y2-y-h)), 0, places=3)
                        self.assertGreater(min(x2-x, x+w-x2), 6)
                    else:
                        self.assertEqual(y1, y2)
                        self.assertAlmostEqual(min(abs(x2-x), abs(x2-x-w)), 0, places=3)
                        self.assertGreater(min(y2-y, y+h-y2), 6)

    def test_distance_leader_in_fourth_frame_does_not_point_through_a_node(self):
        spec = concept.Spec(example("hnsw-search"))
        for theme in THEMES:
            root = ET.fromstring(concept.draw(spec, 4, theme))
            group = next(g for g in root.findall(".//*[@data-plot-label='distance']")
                         if g.find(SVG+"text").text == "0.15")
            leader = root.find(".//*[@data-plot-leader='{}']".format(group.get("data-plot-label-id")))
            self.assertIsNotNone(leader)
            a = float(leader.get("x1")), float(leader.get("y1"))
            b = float(leader.get("x2")), float(leader.get("y2"))
            for marker in root.findall(".//*[@data-point-layer='{}']".format(group.get("data-plot-layer"))):
                if marker.tag == SVG+"circle":
                    x, y, r = (float(marker.get(key)) for key in ("cx", "cy", "r"))
                    box = concept.Rect(x-r, y-r, x+r, y+r)
                elif marker.tag == SVG+"rect":
                    box = rect_from_svg(marker)
                else:
                    xs, ys = zip(*polygon_points(marker))
                    box = concept.Rect(min(xs), min(ys), max(xs), max(ys))
                self.assertFalse(concept.line_hits(a, b, box))

    def test_stage_context_leaders_contrast_with_the_plane(self):
        data = example("hnsw-search")
        stage = concept.THEMES["stage"]
        background_colors = [color for _, color, _ in stage["navy_stops"]]+list(stage["wash"])
        darkest = [min(channel) for channel in zip(*(diagram_check.hex_rgb(color) for color in background_colors))]
        panel_alpha = float(stage["panel"].rsplit(",", 1)[-1].rstrip(")"))
        behind_plane = [channel*(1-panel_alpha)+panel_alpha for channel in darkest]
        for theme in THEMES:
            root = ET.fromstring(concept.draw(concept.Spec(data), 2, theme))
            leaders = root.findall(".//*[@data-plot-leader]")
            plane_opacities = set()
            for leader in leaders:
                label = root.find(".//*[@data-plot-label-id='{}']".format(leader.get("data-plot-leader")))
                plane = root.find(".//*[@data-layer='{}']".format(label.get("data-plot-layer")))
                alpha = float(plane.get("opacity"))
                plane_opacities.add(alpha)
                stroke = leader.get("stroke")
                self.assertEqual(stroke, label.find(SVG+"rect").get("stroke"))
                if theme == "stage" and alpha < 1:
                    base = diagram_check.hex_rgb(plane.get("fill"))
                    fill = [ink*alpha+background*(1-alpha) for ink, background in zip(base, behind_plane)]
                    self.assertGreaterEqual(diagram_check.contrast(diagram_check.hex_rgb(stroke), fill), 2.5)
                else:
                    self.assertEqual(stroke, "#a4adbc")
            self.assertEqual(plane_opacities, {1, .62})

    def test_clear_elbow_has_two_long_legs_and_avoids_a_crossing(self):
        spec = concept.Spec(example("hnsw-search"))
        placer = concept.Placer(None, concept.Layout(spec, "L0"), concept.RouteBudget())
        box = concept.Rect(450, 103, 520, 125)
        port = (420, 70)
        self.assertIsNone(placer._connection(0, box, [(port, None)], 0, False, where="label"))
        # A line across the left-hand approach makes the top edge clearer.
        placer.lines.append(((440, 103), (440, 125), 1))
        (crossings, _), path = placer._connection(0, box, [(port, None)], 0, True, where="label")
        self.assertEqual(crossings, 0)
        self.assertEqual(len(path), 3)
        self.assertEqual(path[-1][1], box.top)
        self.assertGreater(min(path[-1][0]-box.left, box.right-path[-1][0]), 6)
        for a, b in zip(path, path[1:]):
            self.assertTrue(a[0] == b[0] or a[1] == b[1])
            self.assertGreaterEqual(abs(a[0]-b[0])+abs(a[1]-b[1]), 8)

    def test_concept_reserves_source_space_only_on_last_legend_row(self):
        spec = concept.Spec(example("hnsw-search"))
        for theme in THEMES:
            root = ET.fromstring(concept.draw(spec, 1, theme))
            texts = list(root.iter(SVG+"text"))
            frame = spec.frames[0]
            words = {label for _, label in concept.legend_items(spec, frame, concept.Layout(spec, frame["layer"]))}
            ys = sorted({float(t.get("y")) for t in texts if t.text in words and float(t.get("y")) > 850})
            self.assertEqual(len(ys), 2)
            source = next(t for t in texts if t.text == spec.data["source"])
            self.assertAlmostEqual(ys[-1], float(source.get("y")), delta=1)

    def test_measured_scene_text_uses_the_card_and_separates_candidate_chips(self):
        from figurekit.spec import EmbeddedFont
        from figurekit.theme import THEMES as STYLES

        font = EmbeddedFont("")
        font.has_measured_advances = True
        spec = concept.Spec(example("hnsw-search"))
        theme = dict(STYLES["stage"], chip_size=13)
        width = 900-2*theme["margin"]
        title = concept.SceneCards(spec, 6, theme, width, font)
        note = concept.SceneCards(spec, 3, theme, width, font)
        self.assertEqual(title.title, [spec.frame_title(spec.frames[5])])
        self.assertEqual(note.note, spec.frame_notes(spec.frames[2]))
        conservative = concept.SceneCards(spec, 3, theme, width, "")
        self.assertGreater(len(conservative.note), len(note.note))
        last_note_bottom = note.note_top+(len(note.note)-.5)*21+15*.55
        chips_top = note.open_height-note.chips.height-12
        self.assertGreaterEqual(chips_top-last_note_bottom, 14)
