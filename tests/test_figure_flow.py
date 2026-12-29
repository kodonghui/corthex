"""Content, deterministic rendering and geometry for the themed flow forms."""
import json
from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run


THEMES = ("board", "stage")
BASE = {"title": "A flow", "summary": "An ordered run with side paths.", "caption": "An ordered run."}


def validate_svg(test, svg, count):
    findings, _, connectors, complete = diagram_check.svg_check(svg)
    test.assertEqual((findings, connectors, complete), ([], count, True))
    root = ET.fromstring(svg)
    test.assertTrue(all(float(el.get("font-size")) >= 11 for el in root.iter(SVG + "text")))
    return root


def rect_bounds(el):
    x, y, width, height = (float(el.get(key)) for key in ("x", "y", "width", "height"))
    return x, y, x+width, y+height


def text_bounds(el):
    return tuple(float(value) for value in el.get("data-diagram-box").split())


class FlowTest(unittest.TestCase):
    def render(self, data, theme, count):
        findings, canvas = figure.evaluate(data, theme)
        self.assertEqual([item for item in findings if item[0] != "T15"], [])
        if findings:
            self.assertEqual((data["form"], theme), ("stages", "stage"))
        return validate_svg(self, canvas.svg(), count)

    def assert_example(self, name, count):
        asset = SKILL / "assets" / (name + ".json")
        data = json.loads(asset.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            for theme in THEMES:
                with self.subTest(theme=theme):
                    check = run("--check", "--theme", theme, "--", asset)
                    self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
                    warn = name == "stages-corthex" and theme == "stage"
                    self.assertIn(b"T15 Warning" if warn else b"0 findings", check.stdout)
                    output = Path(temporary).resolve() / (theme + ".svg")
                    rendered = run("-o", output, "--theme", theme, "--", asset)
                    self.assertEqual(rendered.returncode, 0, rendered.stdout + rendered.stderr)
                    source = output.read_text(encoding="utf-8")
                    validate_svg(self, source, count)
                    findings, again = figure.evaluate(data, theme)
                    self.assertEqual([item[:2] for item in findings], [("T15", "Warning")] if warn else [])
                    self.assertEqual(source, again.svg())

    def assert_error(self, data, code, location):
        findings, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertTrue(any(c == code and level == "error" and location in detail
                            for c, level, detail in findings), findings)

    def test_flowchart_example(self):
        self.assert_example("flowchart-curate", 9)

    def test_main_column_and_branch_ports_follow_the_decision_rows(self):
        data = example("flowchart-curate")
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = self.render(data, theme, 9)
                main = [svg.find(".//*[@id='wire-{}']".format(id)).get("d")
                        for id in ("event", "threshold", "start", "return")]
                x_values = []
                gaps = []
                for segment in main:
                    line = re.fullmatch(r"M([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+)", segment)
                    self.assertIsNotNone(line, segment)
                    x, start, end_x, end = line.groups()
                    x_values.extend((x, end_x))
                    gaps.append(float(end)-float(start))
                self.assertEqual(len(set(x_values)), 1)
                self.assertLessEqual(max(gaps)-min(gaps), 8)
                self.assertEqual(len(svg.findall(".//*[@data-diagram-number='true']")), 8)
                branch_y = [float(svg.find(".//*[@data-diagram-port-for='wire-{}']".format(id)).get("cy"))
                            for id in ("running", "stopped", "permission")]
                self.assertTrue(branch_y[0] < branch_y[1] < branch_y[2])

    def test_flowchart_scales_and_returns_outside_the_main_column(self):
        for size in (4, 17):
            nodes = [{"id": "step-{}".format(i),
                      "label": "기록에 남은 새 턴의 정리 진행 상태를 확인" if i == 2 else "Step {}".format(i),
                      "sub": "record.status",
                      "inputs": ["Pending turns"], "outputs": ["A result"]} for i in range(size)]
            links = [{"id": "next-{}".format(i), "from": nodes[i]["id"], "to": nodes[i+1]["id"]}
                     for i in range(size-1)]
            links.append({"id": "again", "from": nodes[-1]["id"], "to": nodes[0]["id"], "kind": "back"})
            data = {**BASE, "form": "flowchart", "nodes": nodes, "links": links}
            for theme in THEMES:
                with self.subTest(size=size, theme=theme):
                    svg = self.render(data, theme, size)
                    wire = svg.find(".//*[@id='wire-again']").get("d")
                    xs = [float(value) for value in re.findall(r"([\d.]+) [\d.]+", wire)]
                    first = svg.find(".//*[@data-diagram-id='step-0']")
                    self.assertLess(min(xs), float(first.get("x")))

    def test_flowchart_names_unknown_rows_missing_ids_and_long_fields(self):
        data = example("flowchart-curate")
        data["links"][1]["from"] = "trigger.unknown"
        self.assert_error(data, "T2", "links[1].from")
        data = example("flowchart-curate")
        data["nodes"][0].pop("id")
        self.assert_error(data, "T1", "nodes[0].id")
        data = example("flowchart-curate")
        data["nodes"][1]["label"] = "너무 긴 질문 " * 90
        self.assert_error(data, "T8", "nodes[1]")

    def test_state_example(self):
        self.assert_example("state-change-set", 5)
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = self.render(example("state-change-set"), theme, 5)
                path = svg.find(".//*[@id='wire-cancel-edit']").get("d")
                straight = re.fullmatch(r"M([\d.]+) ([\d.]+) L\1 ([\d.]+)", path)
                self.assertIsNotNone(straight, path)
                x, start, end = map(float, straight.groups())
                pill = rect_bounds(svg.find(".//*[@id='label-wire-cancel-edit']/"+SVG+"rect"))
                self.assertAlmostEqual(pill[0]-x, 8, places=3)
                self.assertGreaterEqual(min(pill[1]-start, end-pill[3]), 16)
                condition = next(el for el in svg.iter(SVG+"text") if el.text == "직접 편집 · 반영 전")
                guard = text_bounds(condition)
                self.assertGreater(guard[0], pill[2])
                self.assertAlmostEqual((pill[1]+pill[3])/2, (guard[1]+guard[3])/2, places=3)

    def test_state_opposite_arrows_and_self_loop(self):
        data = {**BASE, "form": "state", "states": [
            {"id": "queued", "label": "초안을 검토한 뒤 승인을 기다리는 상태", "value": "queued",
             "initial": True, "invariants": ["Draft exists"], "actions": ["Submit"]},
            {"id": "active", "label": "Active", "value": "active", "final": True,
             "actions": ["Pause", "Refresh"]},
        ], "transitions": [
            {"id": "submit", "from": "queued", "to": "active", "event": "Submit", "condition": "When ready"},
            {"id": "pause", "from": "active", "to": "queued", "event": "Pause"},
            {"id": "refresh", "from": "active", "to": "active", "event": "Refresh"},
        ]}
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = self.render(data, theme, 3)
                texts = [node.text for node in svg.iter(SVG + "text")]
                for label in ("Start", "End", "queued", "active", "When ready"):
                    self.assertIn(label, texts)
                for id in ("submit", "pause", "refresh"):
                    self.assertIsNotNone(svg.find(".//*[@id='label-wire-{}']".format(id)))
                submit = svg.find(".//*[@data-diagram-port-for='wire-submit']").attrib
                pause = svg.find(".//*[@data-diagram-arrow-for='wire-pause']").attrib
                self.assertNotEqual(float(submit["cy"]), float(pause["data-diagram-box"].split()[1]))

    def test_state_handles_a_longer_chain_and_names_bad_transitions(self):
        nodes = [{"id": "state-{}".format(i), "label": "State {}".format(i), "value": "value-{}".format(i),
                  "invariants": ["Stored"]} for i in range(10)]
        data = {**BASE, "form": "state", "states": nodes, "transitions": [
            {"id": "move-{}".format(i), "from": nodes[i]["id"], "to": nodes[i+1]["id"], "event": "Move"}
            for i in range(len(nodes)-1)
        ]}
        for theme in THEMES:
            with self.subTest(theme=theme):
                self.render(data, theme, 9)
        data["transitions"][0]["event"] = "A very long event label " * 100
        self.assert_error(data, "T8", "transitions[0]")
        data["transitions"][0]["to"] = "lost"
        self.assert_error(data, "T2", "transitions[0].to")

    def test_user_flow_example(self):
        self.assert_example("user-flow-confirm", 6)
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = self.render(example("user-flow-confirm"), theme, 6)
                texts = [el.text for el in svg.iter(SVG + "text")]
                for label in ("PC", "휴대폰", "확정하고 기록 요청", "실패 · 그림 버전이 바뀜", "시스템", "AI"):
                    self.assertIn(label, texts)
                button = next(el for el in svg.iter(SVG + "text") if el.text == "확정하고 기록 요청")
                action = next(el for el in svg.iter(SVG + "text") if el.text == "이 그림 확정")
                bounds = text_bounds(action)
                port = svg.find(".//*[@data-diagram-port-for='wire-show-confirm']")
                self.assertAlmostEqual((bounds[1]+bounds[3])/2, float(port.get("cy")), places=3)
                shape = svg.find(".//*[@data-diagram-button='send']")
                self.assertEqual(shape.get("fill"), figure.THEMES[theme]["pill"]["status"][0])
                self.assertEqual(button.get("text-anchor"), "middle")
                left, _, right, _ = rect_bounds(shape)
                self.assertAlmostEqual(float(button.get("x")), (left+right)/2, places=3)
                self.assertEqual(svg.find(".//*[@data-diagram-button='exit']").get("fill"), "none")
                self.assertIn("그림 확정 이후 변경 내역 보기", texts)
                self.assertIn("확정 취소하고 다음 단계 멈추기", texts)
                failure = svg.find(".//*[@id='wire-changed']")
                self.assertTrue(failure.get("stroke-dasharray"))
                screen = svg.find(".//*[@data-diagram-id='changes']")
                process = svg.find(".//*[@data-diagram-id='store']")
                self.assertNotEqual(screen.get("rx"), process.get("rx"))

    def test_user_flow_windows_and_background_processes_fit_two_rows(self):
        data = example("user-flow-confirm")
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = self.render(data, theme, 6)
                cards = {el.get("data-diagram-id"): el for el in svg.findall(".//*[@data-diagram-id]")}
                self.assertEqual(len({card.get("y") for card in cards.values()}), 2)
                self.assertEqual({cards[id].get("y") for id in ("confirmed", "store", "record")},
                                 {cards["confirmed"].get("y")})
                for id, card in cards.items():
                    box = rect_bounds(card)
                    accent = (card.get("stroke") == figure.THEMES[theme]["key_border"]
                              if theme == "board" else text_bounds(card)[0] < box[0])
                    self.assertEqual(accent, id == "prompt")
                windows = svg.findall(".//*[@data-diagram-window-for]")
                self.assertEqual(len(windows), 4)
                for frame in windows:
                    id = frame.get("data-diagram-window-for")
                    field = svg.find(".//*[@data-diagram-address-for='{}']/{}text".format(id, SVG))
                    content = text_bounds(field)
                    self.assertTrue(diagram_check.contains_rect(rect_bounds(frame), content))
                    self.assertGreaterEqual(rect_bounds(frame)[3]-content[3], 8)
                failure = rect_bounds(svg.find(".//*[@id='label-wire-changed']/"+SVG+"rect"))
                for card in cards.values():
                    self.assertFalse(diagram_check.touches_rect(failure, text_bounds(card), 15.999))
                for id in ("see-changes", "show-confirm"):
                    path = svg.find(".//*[@id='wire-{}']".format(id)).get("d")
                    self.assertRegex(path, r"^M[\d.]+ ([\d.]+) L[\d.]+ \1$")
                main = svg.find(".//*[@id='wire-write-confirm']")
                failure_wire = svg.find(".//*[@id='wire-changed']")
                path, _ = diagram_check.path_geometry(main.get("d"), (1, 1, 0, 0))
                failed_path, _ = diagram_check.path_geometry(failure_wire.get("d"), (1, 1, 0, 0))
                self.assertEqual([diagram_check.axis(a, b) for a, b in path if a != b], [1, 0, 1])
                store = rect_bounds(cards["store"])
                cx = (store[0]+store[2])/2
                self.assertAlmostEqual(path[0][0][1], text_bounds(cards["prompt"])[3], places=3)
                self.assertAlmostEqual(path[-1][1][1], store[1], places=3)
                self.assertAlmostEqual(failed_path[0][0][1], store[1], places=3)
                self.assertLess(failed_path[0][0][0], cx)
                self.assertGreater(path[-1][1][0], cx)
        data["screens"][0]["accent"] = data["screens"][1]["accent"] = True
        self.assert_error(data, "T4", "screens")

    def test_user_flow_uses_facing_ports_for_three_destinations(self):
        cases = ((2, 0, [0]), (1, 1, [1]), (0, 1, [1, 0, 1]))
        for col, row, axes in cases:
            data = {**BASE, "form": "user-flow", "screens": [
                {"id": "form", "label": "Confirm", "buttons": [{"id": "send", "label": "Save"}],
                 "col": 1, "row": 0},
                {"id": "save", "label": "Save on server", "kind": "process", "role": "system",
                 "col": col, "row": row},
            ], "links": [{"id": "saved", "from": "form.send", "to": "save", "path": "key"}]}
            for theme in THEMES:
                with self.subTest(col=col, row=row, theme=theme):
                    svg = self.render(data, theme, 1)
                    wire = svg.find(".//*[@id='wire-saved']")
                    path, _ = diagram_check.path_geometry(wire.get("d"), (1, 1, 0, 0))
                    self.assertEqual([diagram_check.axis(a, b) for a, b in path if a != b], axes)
                    source = rect_bounds(svg.find(".//*[@data-diagram-id='form']"))
                    target = rect_bounds(svg.find(".//*[@data-diagram-id='save']"))
                    self.assertAlmostEqual(path[0][0][1] if row else path[0][0][0], source[3 if row else 2], places=3)
                    self.assertAlmostEqual(path[-1][1][1] if row else path[-1][1][0], target[1 if row else 0], places=3)

    def test_user_flow_scaled_content_and_bad_button_reference(self):
        for count in (2, 8):
            data = {**BASE, "form": "user-flow", "screens": [
                {"id": "screen-{}".format(i), "label": "Screen {}".format(i), "address": "/page",
                 "buttons": [{"id": "next", "label": "Continue"}],
                 "sees": ["주문에 담긴 항목과 현재 배송 상태를 확인"]} for i in range(count)
            ], "links": [
                {"id": "show-{}".format(i), "from": "screen-{}.next".format(i),
                 "to": "screen-{}".format(i+1)} for i in range(count-1)
            ]}
            for theme in THEMES:
                with self.subTest(count=count, theme=theme):
                    self.render(data, theme, count-1)
        data["screens"][0]["buttons"][0]["disabled"] = True
        self.assert_error(data, "T2", "enabled button")
        data["screens"][0]["buttons"][0]["disabled"] = False
        data["screens"][0]["label"] = "화면에 들어가지 않는 이름 " * 100
        self.assert_error(data, "T8", "screens[0]")

    def test_request_route_example(self):
        self.assert_example("route-request", 8)
        rows = [("question", "embed", "similarity", "hint"), ("answer", "top", "merge", "expand")]
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = self.render(example("route-request"), theme, 8)
                cards = []
                for row in rows:
                    cells = [svg.find(".//*[@data-diagram-id='{}']".format(id)) for id in row]
                    cards.extend(cells)
                    self.assertEqual(len({cell.get("y") for cell in cells}), 1)
                    lefts = [float(cell.get("x")) for cell in cells]
                    self.assertEqual(lefts, sorted(lefts))
                self.assertEqual(len({card.get("width") for card in cards}), 1)
                self.assertEqual(len({card.get("height") for card in cards}), 1)
                text = {el.text: el for el in svg.iter(SVG+"text")}
                for subtitle, badge in (("top-k", "Key step"), ("merge()", "Missing evidence")):
                    sub_box, badge_box = text_bounds(text[subtitle]), text_bounds(text[badge])
                    self.assertAlmostEqual(sub_box[1]+sub_box[3], badge_box[1]+badge_box[3], places=3)
                    self.assertLess(sub_box[2], badge_box[0])
                self.assertRegex(svg.find(".//*[@id='wire-graph-1']").get("d"),
                                 r"^M([\d.]+) [\d.]+ L\1 [\d.]+$")
                self.assertRegex(svg.find(".//*[@id='wire-graph-2']").get("d"),
                                 r"^M[\d.]+ ([\d.]+) L[\d.]+ \1$")

    def test_route_wraps_the_full_subtitle_before_its_badge(self):
        data = example("route-request")
        data["stations"][4]["sub"] = "Evidence source with a detailed description from the service log"
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = self.render(data, theme, 8)
                text = list(svg.iter(SVG+"text"))
                badge = next(el for el in text if el.text == "Missing evidence")
                start = next(i for i, el in enumerate(text) if el.text.startswith("Evidence"))
                end = next(i for i in range(start, len(text)) if text[i].text.endswith("log"))
                subtitle = text[start:end+1]
                self.assertEqual(" ".join(el.text for el in subtitle), data["stations"][4]["sub"])
                self.assertTrue(all(text_bounds(el)[2] < text_bounds(badge)[0] for el in subtitle))

    def test_request_route_wraps_and_shows_optional_station_content(self):
        for size in (3, 12):
            stations = [{"id": "station-{}".format(i), "kind": "proc", "actor_role": "automatic",
                         "label": "문서 기본 경로를 조회하는 처리" if i == 1 else "Station {}".format(i),
                         "sub": "lookup()", "duration": "35 ms", "inputs": ["Search term"],
                         "outputs": ["Related pages"]} for i in range(size)]
            data = {**BASE, "form": "route", "stations": stations, "lines": [
                {"id": "main", "kind": "main", "stations": [item["id"] for item in stations]}
            ]}
            for theme in THEMES:
                with self.subTest(size=size, theme=theme):
                    svg = self.render(data, theme, size-1)
                    texts = [el.text for el in svg.iter(SVG + "text")]
                    for label in ("Automatic", "35 ms", "Search term", "Related pages"):
                        self.assertIn(label, texts)
                    self.assertEqual(len(svg.findall(".//*[@data-diagram-number='true']")), size)
        data["lines"][0]["stations"][1] = "missing"
        self.assert_error(data, "T2", "lines[0]")

    def test_project_stages_example(self):
        self.assert_example("stages-corthex", 15)
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = self.render(example("stages-corthex"), theme, 15)
                text = [el.text for el in svg.iter(SVG + "text")]
                self.assertIn("프로젝트마다 한 번", text)
                self.assertIn("기능마다 되풀이", text)
                self.assertIn("docs/00-conversation/summary.md", text)
                self.assertEqual(text.count("산출물"), 1)
                self.assertEqual(text.count("단계마다 사람 확인"), 1)
                self.assertEqual(text.count("확인 없음"), 1)
                self.assertNotIn("사람 확인", text)
                for label in ("서비스 기획서", "도메인 설계", "서비스 흐름도", "와이어프레임", "ERD", "통합 명세", "WBS", "QA"):
                    self.assertIn(label, text)
                cards = svg.findall(".//*[@data-diagram-id]")
                self.assertEqual(len({c.get("width") for c in cards}), 1)
                self.assertEqual(len({c.get("x") for c in cards}), 1)
                self.assertEqual(len({c.get("y") for c in cards}), 16)
                row_left = min(float(c.get("x")) for c in cards)
                row_right = max(rect_bounds(c)[2] for c in cards)
                panels = [e for e in svg.iter(SVG+"rect") if e.get("fill") == figure.THEMES[theme]["panel"]]
                self.assertEqual(len(panels), 2)
                for panel in panels:
                    self.assertGreater(row_left-rect_bounds(panel)[0], 24)
                    self.assertLessEqual(rect_bounds(panel)[2]-row_right, 26)
                self.assertEqual(len(svg.findall(".//*[@data-diagram-number='true']")), 16)
                for i in range(1, 16):
                    edge = svg.find(".//*[@id='wire-next-{}']".format(i))
                    match = re.fullmatch(r"M([\d.]+) [\d.]+ L\1 [\d.]+", edge.get("d"))
                    self.assertIsNotNone(match)
                    self.assertLess(float(match[1]), row_left)

    def test_project_stages_accept_statuses_and_wrap_different_lengths(self):
        for size in (8, 32):
            stages = [{"id": "stage-{}".format(i), "number": i, "stage_key": "step-{}".format(i),
                       "label": "기능 구현 전 문서와 시험 계획 확인" if i == 2 else "Step {}".format(i),
                       "documents": ["Notes"], "creates": ["DOC"],
                       "status": "done" if i < 2 else "current" if i == 2 else "remaining"}
                      for i in range(size)]
            data = {**BASE, "form": "stages", "groups": [
                {"id": "basis", "label": "Foundation", "cadence": "once", "stages": stages[:3]},
                {"id": "feature", "label": "Delivery", "cadence": "repeat", "stages": stages[3:]},
            ]}
            for theme in THEMES:
                with self.subTest(size=size, theme=theme):
                    svg = self.render(data, theme, size-1)
                    text = [el.text for el in svg.iter(SVG + "text")]
                    self.assertEqual(text.count("Current"), 1)
                    self.assertEqual(text.count("Done"), 2)
                    self.assertEqual(text.count("Remaining"), size-3)
        data["groups"][0]["stages"][0].pop("id")
        self.assert_error(data, "T1", "groups[0].stages[0].id")
        data["groups"][0]["stages"][0]["id"] = "first"
        data["groups"][0]["stages"][0]["label"] = "긴"*200
        self.assert_error(data, "T8", "groups[].stages")
