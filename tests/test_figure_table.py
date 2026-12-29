"""Layout and public input checks for the four planning forms."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from random import Random
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run
from figurekit import table
from figurekit.widths import text_advance


BASE = {"title": "Schedule", "summary": "Work in order.", "caption": "Stages and their evidence."}
SAMPLES = ("gantt-release", "swimlane-merge", "wbs-memory", "journey-memory")
THEMES = ("board", "stage")


def shape(canvas):
    return ET.fromstring(canvas.svg())


def box(root, id):
    return root.find(".//*[@data-diagram-id='{}']".format(id))


def labels(root):
    return {node.text for node in root.iter(SVG+"text")}


def spine(root, wire):
    node = root.find(".//*[@id='wire-{}']".format(wire))
    segments, _ = diagram_check.path_geometry(node.get("d"), (1, 1, 0, 0))
    return [(a, b) for a, b in segments if a != b]


def task(id, label, depends=()):
    return {"id": id, "label": label, "role": "ai", "size": "S", "status": "done (#12)", "depends": list(depends)}


def swim_link(start, end, id, **options):
    return {"id": id, "from": "s{}".format(start), "to": "s{}".format(end), **options}


def seeded_swimlane(seed, *, dense=False):
    random = Random(seed)
    names = ("대표", "팀장", "담당자", "시스템", "고객")
    lanes = random.sample(range(len(names)), random.randint(2, 5 if dense else 4))
    count = random.randint(6, 12 if dense else 9)
    stages = random.randint(3, 6)
    order = sorted(random.randrange(stages) for _ in range(count))
    work = ("신청서 쓰기", "접수", "내용 확인", "한도 확인", "예외 승인", "전표 작성", "결제 승인",
            "송금", "입금 확인", "안내 발송", "기록 보관", "재고 확인", "일정 잡기", "방문 점검")
    steps = []
    lane = None
    for i, phase in enumerate(order):
        lane = random.choice([other for other in lanes if other != lane]) if random.random() < .75 else random.choice(lanes)
        steps.append(dict(id="s{}".format(i), label=work[(seed+i*3) % len(work)],
                          lane="r{}".format(lane), stage="g{}".format(phase)))
    links = [swim_link(i, i+1, "l{}".format(i)) for i in range(count-1)]
    seen = {(i, i+1) for i in range(count-1)}
    for i in range(random.randint(1, 4) if dense else random.randint(0, 1)):
        a, b = random.sample(range(count), 2)
        if (a, b) not in seen:
            links.append(swim_link(a, b, "x{}".format(i), kind="back" if a > b else "pass"))
            seen.add((a, b))
    return dict(BASE, form="swimlane", lang="ko", steps=steps, links=links,
                lanes=[dict(id="r{}".format(i), label=names[i], role="person")
                       for i in lanes if any(step["lane"] == "r{}".format(i) for step in steps)],
                stages=[dict(id="g{}".format(i), label=("신청", "확인", "승인", "결제", "송금", "완료")[j])
                        for j, i in enumerate(sorted(set(order)))])


class TableFormsTest(unittest.TestCase):
    def render(self, data, theme="board"):
        findings, canvas = figure.evaluate(data, theme)
        self.assertEqual([item for item in findings if item[0] != "T15"], [])
        if findings:
            self.assertEqual((data["form"], theme), ("wbs", "stage"))
        self.assertIsNotNone(canvas)
        return canvas

    def assert_checked(self, canvas, count=None):
        findings, _, connectors, complete = diagram_check.svg_check(canvas.svg())
        self.assertEqual(findings, [])
        self.assertTrue(complete)
        if count is not None:
            self.assertEqual(connectors, count)

    def test_examples_check_render_and_repeat_in_both_themes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in SAMPLES:
                data = example(name)
                for theme in THEMES:
                    with self.subTest(example=name, theme=theme):
                        arguments = ("--theme", theme)
                        spec = SKILL / "assets" / (name+".json")
                        assert_check = run(*arguments, "--check", "--", spec)
                        self.assertEqual(assert_check.returncode, 0, assert_check.stdout+assert_check.stderr)
                        self.assertIn(b"T15 Warning" if name == "wbs-memory" and theme == "stage" else b"0 findings",
                                      assert_check.stdout)
                        output = Path(tmp).resolve() / (name+"-"+theme+".svg")
                        result = run(*arguments, "-o", output, "--", spec)
                        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
                        repeated = self.render(data, theme)
                        self.assertEqual(output.read_bytes(), repeated.svg().encode())
                        self.assert_checked(repeated)
                        texts = list(shape(repeated).iter(SVG+"text"))
                        self.assertTrue(all(float(t.get("font-size")) >= 11 for t in texts))
                        source = next(t for t in texts if t.text == data["source"])
                        bounds = diagram_check.numbers(source.get("data-diagram-box"))
                        inset = repeated.theme["board_inset"] if theme == "board" else 0
                        self.assertAlmostEqual(repeated.height-inset-bounds[3], 24, places=3)

    def test_gantt_uses_actual_ratios_and_labels_short_tasks(self):
        for theme in THEMES:
            with self.subTest(theme=theme):
                data = {**BASE, "form": "gantt",
                        "axis": {"start": "2026-12-01", "end": "2026-12-21", "today": "2026-12-12"},
                        "rows": [{"id": "phase", "label": "작업 일정 확인", "group": True},
                                 {"id": "work", "label": "계획과 실제 기록", "bars": [
                                     {"id": "long", "label": "Start work", "start": "2026-12-03", "end": "2026-12-13",
                                      "planned": {"start": "2026-12-02", "end": "2026-12-11"}},
                                     {"id": "short", "label": "A waiting interval", "kind": "wait",
                                      "start": "2026-12-14", "end": "2026-12-15"},
                                     {"id": "point", "label": "Publish", "at": "2026-12-20"},
                                 ]}], "columns": {"duration": False}}
                canvas = self.render(data, theme)
                root = shape(canvas)
                def value(id, key):
                    return float(box(root, id).get(key))
                self.assertAlmostEqual(value("long", "width"), 10*value("short", "width"), places=2)
                marker = next(node for node in root.iter(SVG+"rect")
                              if node.get("width") == "4" and node.get("y") == box(root, "point").get("y"))
                self.assertAlmostEqual(float(marker.get("x"))+2-value("long", "x"),
                                       17*value("short", "width"), places=2)
                self.assertAlmostEqual(value("point", "x")+value("point", "width"),
                                       float(marker.get("x"))+4, places=2)
                trail = list(root.iter())
                text = next(node for node in trail if node.text == "A waiting interval")
                mask = trail[trail.index(text)-1]
                self.assertIn(text.get("text-anchor"), ("start", "end"))
                self.assertEqual((mask.tag, mask.get("fill")), (SVG+"rect", canvas.theme["card"]))
                self.assertEqual(box(root, "short").get("fill"), "url(#hatch)")
                self.assertEqual(sum(node.get("fill") == "url(#hatch)" for node in root.iter(SVG+"rect")), 2)
                self.assertIn("Today", labels(root))
                self.assert_checked(canvas, 0)

    def test_gantt_clock_time_and_time_zone(self):
        for start, end, a, b, waiting in (
            ("09:00", "10:00", "09:15", "09:30", "09:14"),
            ("2026-12-27T09:00:00+09:00", "2026-12-27T01:00:00Z", "2026-12-27T00:15:00Z",
             "2026-12-27T09:30:00+09:00", "2026-12-27T00:14:00Z"),
        ):
            data = {**BASE, "form": "gantt", "axis": {"start": start, "end": end},
                    "rows": [{"id": "job", "label": "Build", "bars": [
                        {"id": "wait", "start": waiting, "end": a, "kind": "wait"},
                        {"id": "span", "start": a, "end": b},
                    ]}]}
            canvas = self.render(data)
            root = shape(canvas)
            self.assertIn("16m", labels(root))
            self.assertAlmostEqual(float(box(root, "wait").get("width")) * 15,
                                   float(box(root, "span").get("width")), places=2)
            self.assert_checked(canvas, 0)

    def test_gantt_two_sizes_and_invalid_references(self):
        data = example("gantt-release")
        for theme in THEMES:
            canvas = self.render(data, theme)
            self.assert_checked(canvas, 3)
            root = shape(canvas)
            a, b = spine(root, "gantt-0")[0]
            self.assertEqual(a[0], b[0])
            self.assertGreater(b[1], a[1])
            self.assertEqual(len(spine(root, "gantt-1")), 1)
            self.assertEqual(len(spine(root, "gantt-2")), 1)
            self.assertEqual(root.find(".//*[@id='wire-gantt-1']").get("stroke"), canvas.theme["wire"]["key"][0])
            self.assertEqual(root.find(".//*[@id='wire-gantt-2']").get("stroke"), canvas.theme["wire"]["key"][0])
            for id in ("initial", "head", "gate"):
                mark = box(root, id)
                self.assertEqual(mark.get("fill"), canvas.theme["card"])
                self.assertEqual(mark.get("stroke"), canvas.theme["inner_border"])
            merged = box(root, "merged")
            self.assertEqual(merged.get("fill"), canvas.theme["card"])
            self.assertEqual(merged.get("stroke"), canvas.theme["bar_key"][2])
            self.assertNotEqual(box(root, "macos").get("fill"), canvas.theme["card"])
        data["rows"] = [data["rows"][i] for i in (0, 2)]
        data["links"] = data["links"][:1]
        del data["total"]
        for row in data["rows"]:
            for bar in row["bars"]:
                bar.pop("path", None)
        for theme in THEMES:
            self.assert_checked(self.render(data, theme), 1)
        row = data["rows"][1]
        data["rows"] += [dict(row, id="row-{}".format(i), bars=[
            dict(bar, id="bar-{}-{}".format(i, j)) for j, bar in enumerate(row["bars"])
        ]) for i in range(6)]
        for theme in THEMES:
            self.assert_checked(self.render(data, theme), 1)
        data["links"][0]["to"] = "missing"
        self.assert_invalid(data, "T2", "links[0].to")

    def test_swimlane_branch_port_and_compact_columns(self):
        data = example("swimlane-merge")
        data["steps"][1]["col"] = 12
        data["steps"][2]["col"] = 12
        for theme in THEMES:
            canvas = self.render(data, theme)
            self.assert_checked(canvas, len(data["links"]))
            root = shape(canvas)
            ports = [root.find(".//*[@data-diagram-port-for='wire-swim-{}']".format(i)) for i in (2, 3)]
            self.assertGreater(float(ports[1].get("cy")), float(ports[0].get("cy")))
            self.assertTrue({"6", "병합 커밋", "merge commit", "@codex review", "실패",
                             "수정 후 다시 검사", "준비", "마지막 리뷰"}.issubset(labels(root)))
            self.assertTrue({"PR 작업자", "GitHub Actions", "Claude 리뷰", "Codex 리뷰"}.issubset(labels(root)))
            self.assertTrue({"AI", "자동", "운영체제별 검사"}.issubset(labels(root)))
            card = box(root, "pr")
            card_bottom = float(card.get("y"))+float(card.get("height"))
            near, far = (spine(root, "swim-"+str(i)) for i in (0, 1))
            self.assertLess(far[0][0][0], near[0][0][0])
            self.assertLess(near[0][1][1], far[0][1][1])
            for branch in (near, far):
                self.assertEqual(len(branch), 2)
                start, pivot = branch[0]
                self.assertAlmostEqual(start[1], card_bottom, places=3)
                self.assertEqual(start[0], pivot[0])
                self.assertGreater(branch[1][1][0], pivot[0])
            lanes = [n for n in root.iter(SVG+"rect") if n.get("fill") == canvas.theme["panel"]]
            for a, b in zip(lanes, lanes[1:]):
                self.assertAlmostEqual(float(b.get("y"))-float(a.get("y"))-float(a.get("height")), 16, places=3)
            self.assertEqual(box(root, "pr").get("y"), box(root, "address").get("y"))
            self.assertEqual(box(root, "pr").get("height"), box(root, "address").get("height"))
            strip_bottom = max(float(n.get("y"))+float(n.get("height")) for n in root.iter(SVG+"rect")
                               if n.get("fill") == canvas.theme["strip"])
            first_lane_top = min(float(n.get("y")) for n in root.iter(SVG+"rect")
                                 if n.get("fill") == canvas.theme["panel"])
            for a, b in spine(root, "swim-2"):
                if a[1] == b[1] and a[1] < first_lane_top:
                    self.assertGreaterEqual(a[1]-strip_bottom, 16)
                    self.assertGreaterEqual(first_lane_top-a[1], 16)
        data["links"][2]["from"] = "ci.missing"
        self.assert_invalid(data, "T2", "links[2].from")

    def test_swimlane_preserves_authored_korean_and_uses_the_standard_external_label(self):
        data = example("swimlane-merge")
        data["steps"][0].update(sub="바깥", outside=True)
        data["steps"][1].update(outside=True)
        canvas = self.render(data)
        self.assert_checked(canvas, len(data["links"]))
        text = labels(shape(canvas))
        self.assertIn("Linux · Windows · macOS · 외부", text)
        self.assertIn("바깥", text)

    def test_swimlane_sizes_cards_for_short_and_long_lane_lists(self):
        stages = [{"id": phase, "label": phase.title()} for phase in ("open", "check", "merge")]
        for count in (1, 4):
            data = {**BASE, "form": "swimlane", "stages": stages, "lanes": [], "steps": [], "links": []}
            for i in range(count):
                lane = "lane-{}".format(i)
                data["lanes"].append({"id": lane, "label": "프로젝트 변경을 살피는 작업자", "role": "person"})
                ids = ["{}-{}".format(lane, stage["id"]) for stage in stages]
                data["steps"].extend({"id": id, "label": "Read " + stage["label"], "sub": "Project record",
                                      "stage": stage["id"], "lane": lane} for id, stage in zip(ids, stages))
                data["links"].extend({"id": "link-"+first, "from": first, "to": second}
                                     for first, second in zip(ids, ids[1:]))
            for theme in THEMES:
                self.assert_checked(self.render(data, theme), 2*count)

    def test_swimlane_draws_seeded_chains_and_branches(self):
        for dense, seeds in ((False, (100, 102, 186, 238, 5011, 5050, 5079, 5140)),
                             (True, (114, 130, 142, 214))):
            for theme, seed in product(THEMES, seeds):
                with self.subTest(theme=theme, seed=seed, dense=dense):
                    data = seeded_swimlane(seed, dense=dense)
                    self.assert_checked(self.render(data, theme), len(data["links"]))

    def test_swimlane_can_route_at_the_width_limit(self):
        data = seeded_swimlane(287)
        next_col, stage_columns = Counter(), Counter()
        for step in data["steps"]:
            stage = step["stage"]
            cell = step["lane"], stage
            step["col"] = next_col[cell]
            next_col[cell] += 1
            stage_columns[stage] = max(stage_columns[stage], next_col[cell])
        data["stages"].append(dict(id="archive", label="보관"))
        data["steps"].extend(dict(id="record{}".format(i), label="문서 정리",
                                  lane=data["lanes"][0]["id"], stage="archive", col=i)
                             for i in range(13-sum(stage_columns.values())))
        for theme in THEMES:
            with self.subTest(theme=theme):
                canvas = self.render(data, theme)
                self.assertEqual(canvas.width, 2880)
                self.assert_checked(canvas, len(data["links"]))

    def test_swimlane_incident_flow_keeps_its_document_width(self):
        path = Path(__file__).parent / "fixtures" / "swimlane-incident.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for theme in THEMES:
            with self.subTest(theme=theme):
                canvas = self.render(data, theme)
                self.assertLessEqual(float(shape(canvas).get("viewBox").split()[2]), 1210)
                self.assert_checked(canvas, len(data["links"]))

    def test_swimlane_expense_flow_keeps_the_payment_handoff_short_in_every_tested_order(self):
        path = Path(__file__).parent / "fixtures" / "swimlane-expenses.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        orders = [data["links"], *(Random(seed).sample(data["links"], len(data["links"])) for seed in (0, 5, 11))]
        for theme in THEMES:
            expected = None
            for order in orders:
                with self.subTest(theme=theme, order=[link["id"] for link in order]):
                    canvas = self.render(dict(data, links=order), theme)
                    self.assert_checked(canvas, len(order))
                    root = shape(canvas)
                    self.assertLessEqual(float(root.get("viewBox").split()[2]), 1610)
                    paths = {link["id"]: spine(root, "swim-{}".format(i)) for i, link in enumerate(order)}
                    payment = paths["l5"]
                    (x, y), (u, v) = payment[0][0], payment[-1][1]
                    length = sum(abs(a-c)+abs(b-d) for (a, b), (c, d) in payment)
                    self.assertAlmostEqual(length, abs(u-x)+abs(v-y), places=3)
                    if expected is None:
                        expected = paths
                    self.assertEqual(paths, expected)

    def test_swimlane_board_backs_a_label_crossing_a_lane_border(self):
        path = Path(__file__).parent / "fixtures" / "swimlane-expenses.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        words = ("제출", "읽음", "확인", "승인", "작성", "결제", "송금", "완료", "반려")
        for link, word in zip(data["links"], words):
            link["label"] = word
        canvas = self.render(data, "board")
        self.assert_checked(canvas, len(words))
        nodes = list(shape(canvas).iter())
        label = next(node for node in nodes if node.tag == SVG+"text" and node.text == words[0])
        backing = nodes[nodes.index(label)-1]
        self.assertEqual((backing.tag, backing.get("id")), (SVG+"rect", "label-wire-swim-0"))
        self.assertEqual(backing.get("fill"), canvas.theme["card"])
        x, y, width, height = (float(backing.get(key)) for key in ("x", "y", "width", "height"))
        self.assertTrue(diagram_check.contains_rect((x, y, x+width, y+height),
                                                   diagram_check.numbers(label.get("data-diagram-box"))))
        self.assertTrue(set(words) <= labels(shape(canvas)))

    def test_swimlane_rejects_a_label_touching_a_neighboring_arrowhead(self):
        data = seeded_swimlane(81005)
        link = next(link for link in data["links"] if link["id"] == "x0")
        link["label"] = "계좌 번호 오류로 반려"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "label.json"
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            result = run("--theme", "stage", "--check", "--", path)
        self.assertEqual(result.returncode, 1, result.stdout+result.stderr)
        self.assertIn(b"links[5].label (x0) touches the arrowhead for l1; shorten the label", result.stdout)
        link["label"] = "반려"
        self.assert_checked(self.render(data, "stage"), len(data["links"]))

    def test_swimlane_side_fields_pin_card_and_row_ports(self):
        data = dict(BASE, form="swimlane",
                    lanes=[dict(id="r1", label="Reviewer", role="person")],
                    stages=[dict(id=id, label=id.title()) for id in ("review", "close")],
                    steps=[{"id": "s0", "label": "Review", "lane": "r1", "stage": "review", "blocks": [
                        {"type": "rows", "items": [{"id": "ok", "label": "Accepted"}]}]},
                           dict(id="s1", label="Close", lane="r1", stage="close")],
                    links=[{"id": "resolve", "from": "s0.ok", "to": "s1", "from_side": "right", "to_side": "top"}])
        for theme in THEMES:
            canvas = self.render(data, theme)
            self.assert_checked(canvas, 1)
            root = shape(canvas)
            a, b = box(root, "s0"), box(root, "s1")
            legs = spine(root, "swim-0")
            self.assertAlmostEqual(legs[0][0][0], float(a.get("x"))+float(a.get("width")), places=3)
            self.assertAlmostEqual(legs[-1][1][1], float(b.get("y")), places=3)
        data["links"][0]["from_side"] = "top"
        self.assert_invalid(data, "T1", "a named row port uses left or right")

    def test_swimlane_retries_a_handoff_with_a_side_facing_its_own_stage(self):
        path = Path(__file__).parent / "fixtures" / "swimlane-expenses.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["links"][5].update(from_side="left", to_side="top")
        canvas = self.render(data)
        self.assert_checked(canvas, len(data["links"]))
        first, *_, last = spine(shape(canvas), "swim-5")
        self.assertLess(first[1][0], first[0][0])
        self.assertGreater(last[1][1], last[0][1])

    def test_swimlane_repeating_inferred_sides_keeps_the_figure(self):
        lanes = [dict(id="r{}".format(i), label="Owner {}".format(i), role="person") for i in range(4)]
        data = dict(BASE, form="swimlane", lanes=lanes,
                    stages=[dict(id=id, label=id.title()) for id in ("review", "close")],
                    steps=[dict(id="s0", label="Review", lane="r0", stage="review")] + [
                        dict(id="s{}".format(i+1), label="Confirm", lane=lane["id"], stage="close")
                        for i, lane in enumerate(lanes)],
                    links=[swim_link(0, i+1, "assign{}".format(i)) for i in range(len(lanes))])
        for theme in THEMES:
            with self.subTest(theme=theme):
                natural = self.render(data, theme)
                links = [dict(link, to_side="left", from_side="right" if i == 0 else "bottom")
                         for i, link in enumerate(data["links"])]
                explicit = self.render(dict(data, links=links), theme)
                self.assertEqual(explicit.svg(), natural.svg())

    def test_swimlane_flow_order_respects_explicit_columns(self):
        steps = {id: dict(id=id, stage="review", lane=lane) for id, lane in (("s2", "r2"), ("s0", "r1"), ("s1", "r1"))}
        steps["s1"]["col"] = 7
        links = [swim_link(0, 1, "begin"), swim_link(1, 2, "finish"), swim_link(2, 0, "redo", kind="back")]
        self.assertEqual(table._swim_flow_slots(steps, links), {"s0": ("review", 0), "s1": ("review", 7),
                                                               "s2": ("review", 8)})
        unpinned = {id: dict(id=id, stage="review", lane=lane) for id, lane in
                    (("s0", "r0"), ("s1", "r2"), ("s2", "r1"))}
        self.assertEqual(table._swim_flow_slots(unpinned, links, lanes={"r0": 0, "r1": 1, "r2": 2}),
                         {"s0": ("review", 0), "s1": ("review", 0), "s2": ("review", 1)})

    def test_swimlane_failure_names_the_available_layout_fields(self):
        data = dict(BASE, form="swimlane",
                    lanes=[dict(id="r{}".format(i), label="Owner {}".format(i), role="person") for i in range(3)],
                    stages=[dict(id="g{}".format(i), label="Phase {}".format(i)) for i in range(2)],
                    steps=[dict(id="s{}".format(i), label="Card {}".format(i), col=0,
                                lane="r{}".format(i % 3), stage="g{}".format(i//3)) for i in range(6)],
                    links=[swim_link(a, b, "line{}{}".format(a, b), from_side="right", to_side="left")
                           for a, b in product(range(3), range(3, 6))])
        guidance = "Split the stage, set steps[].col, or choose or remove from_side/to_side"
        self.assert_invalid(data, "T3", guidance)
        with patch.object(table, "RouteBudget", return_value=table.RouteBudget(limit=0)):
            self.assert_invalid(data, "T3", guidance)

    def test_wbs_reflows_by_group_count_and_checks_predecessors(self):
        for count in (2, 4, 8):
            groups = [{"id": "group-{}".format(i), "label": "작업 그룹 {}".format(i),
                       "tasks": [task("TASK-{}".format(i), "기억 저장소의 준비 상태 확인",
                                      ["TASK-{}".format(i-1)] if i else ())]}
                      for i in range(count)]
            data = {**BASE, "form": "wbs", "groups": groups, "lang": "ko"}
            for theme in THEMES:
                canvas = self.render(data, theme)
                root = shape(canvas)
                panels = [box(root, "wbs-"+group["id"]) for group in groups]
                self.assertEqual(len({panel.get("x") for panel in panels}), 2)
                self.assertIn("1/1", labels(root))
                self.assertIn("선행 작업 –", labels(root))
                self.assert_checked(canvas, 0)
        groups[0]["tasks"][0]["depends"] = ["TASK-7"]
        self.assert_invalid(data, "T3", "cycle")
        groups[0]["tasks"][0]["depends"] = ["TASK-unknown"]
        self.assert_invalid(data, "T2", "depends")
        data["external_tasks"] = ["TASK-unknown"]
        self.assert_checked(self.render(data), 0)
        data["external_tasks"].append("TASK-0")
        self.assert_invalid(data, "T3", "external_tasks")

    def test_wbs_example_uses_one_line_work_names_and_balanced_columns(self):
        data = example("wbs-memory")
        for theme in THEMES:
            root = shape(self.render(data, theme))
            texts = labels(root)
            for group in data["groups"]:
                for task in group["tasks"]:
                    self.assertIn(task["label"], texts)
                    self.assertIn(task["status"], texts)
            self.assertTrue({"완료 (#123)", "예정", "진행 중"}.issubset(texts))
            bottoms = {}
            for group in data["groups"]:
                panel = box(root, "wbs-"+group["id"])
                x = float(panel.get("x"))
                bottoms[x] = max(bottoms.get(x, 0), float(panel.get("y"))+float(panel.get("height")))
            self.assertEqual(len(bottoms), 2)
            self.assertAlmostEqual(max(bottoms.values()), min(bottoms.values()), places=3)

    def test_journey_evidence_and_step_geometry(self):
        for count in (3, 8):
            stages = [{"id": "s{}".format(i), "label": "Step {}".format(i)} for i in range(count)]
            data = {**BASE, "form": "journey", "stages": stages,
                    "rows": [{"id": "do", "label": "Doing", "cells": [
                        {"stage": s["id"], "label": "길이가 긴 여러 한국어 단어를 차례대로 살펴보기"} for s in stages
                    ]}],
                    "emotions": [{"stage": s["id"], "value": (i % 5)-2} for i, s in enumerate(stages)]}
            for theme in THEMES:
                canvas = self.render(data, theme)
                self.assertGreaterEqual(canvas.width, 1200)
                self.assertIn("Example", labels(shape(canvas)))
                self.assert_checked(canvas, count-1)
            for point in data["emotions"]:
                point["evidence"] = "Interview notes"
            self.assertNotIn("Example", labels(shape(self.render(data))))
        data["rows"][0]["cells"][0]["stage"] = "not-there"
        self.assert_invalid(data, "T2", "rows[0].cells[0].stage")

    def test_journey_example_shows_context_without_claiming_measured_emotions(self):
        data = example("journey-memory")
        for theme in THEMES:
            canvas = self.render(data, theme)
            self.assertEqual(canvas.width, 1200)
            root = shape(canvas)
            self.assertTrue({"좋음", "보통", "나쁨", "예시", "동기화 꺼짐", "–"}.issubset(labels(root)))
            self.assertIn("지금 폴더 지정", " ".join(el.text for el in root.iter(SVG+"text")))
            nodes = list(root)
            label = next(node for node in nodes if node.text == "현재 대화")
            pill, icon = nodes[nodes.index(label)-2:nodes.index(label)]
            self.assertEqual((pill.tag, icon.tag), (SVG+"rect", SVG+"g"))
            left = float(pill.get("x"))
            icon_x = diagram_check.transform(icon.get("transform"))[2]
            text_right = float(label.get("x"))+text_advance(label.text, float(label.get("font-size")), 600)
            self.assertAlmostEqual(icon_x-left, left+float(pill.get("width"))-text_right, places=3)
        data["rows"][0]["cells"][3]["chips"] = [{"label": "Paused", "tone": "unknown"}]
        self.assert_invalid(data, "T1", "tone")

    def assert_invalid(self, data, code, text):
        findings, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertTrue(any(c == code and level == "error" and text in message for c, level, message in findings),
                        findings)

    def test_long_unbroken_text_reports_an_error_in_each_form(self):
        cases = [
            ("gantt-release", lambda d: d["rows"][0].update(label="쓰"*200), "Gantt"),
            ("swimlane-merge", lambda d: d["steps"][0].update(label="글"*200), "steps[].label"),
            ("wbs-memory", lambda d: d["groups"][0]["tasks"][0].update(label="일"*200), "groups[0].tasks[0].label"),
            ("journey-memory", lambda d: d["rows"][0]["cells"][0].update(label="길"*200), "rows[].cells[].label"),
        ]
        for name, mutate, message in cases:
            with self.subTest(example=name):
                data = example(name)
                mutate(data)
                self.assert_invalid(data, "T8", message)
