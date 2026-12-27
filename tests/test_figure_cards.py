"""The card forms use content ports and measured scopes in both themes."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run


def texts(source):
    return [node.text for node in ET.fromstring(source).iter(SVG+"text")]


class CardFormTest(unittest.TestCase):
    def assert_renders(self, name, count, labels):
        data = example(name)
        rendered = {}
        for mode in ("board", "stage"):
            with self.subTest(asset=name, theme=mode), tempfile.TemporaryDirectory() as temp:
                spec = SKILL / "assets" / (name+".json")
                file = Path(temp).resolve() / "figure.svg"
                check = run("--theme", mode, "--check", "--", spec)
                self.assertEqual(check.returncode, 0, check.stdout)
                result = run("--theme", mode, "-o", file, "--", spec)
                self.assertEqual(result.returncode, 0, result.stdout)
                source = file.read_text(encoding="utf-8")
                findings, canvas = figure.evaluate(data, mode)
                self.assertEqual(findings, [])
                self.assertEqual(source, canvas.svg())
                found, _, number, complete = diagram_check.svg_check(source)
                self.assertEqual((found, number, complete), ([], count, True))
                self.assertLessEqual(set(labels), set(texts(source)))
                root = rendered[mode] = ET.fromstring(source)
                self.assertTrue(all(float(node.get("font-size")) >= 11 for node in root.iter(SVG+"text")))
        return rendered

    def assert_rejected(self, data, code, field):
        findings, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertTrue(any(c == code and level == "error" and field in message
                            for c, level, message in findings), findings)

    def test_architecture_example(self):
        rendered = self.assert_renders("architecture-nexus", 14,
                                        ("NEXUS 컨테이너", "입장 확인", "gate.js", "실행 중", "복사", "쓰기"))
        for root in rendered.values():
            cards = [root.find(".//*[@data-diagram-id='{}']".format(id)) for id in ("browser", "hub", "connector")]
            for high, low in zip(cards, cards[1:]):
                gap = float(low.get("y"))-float(high.get("y"))-float(high.get("height"))
                self.assertGreaterEqual(gap, 36)
                self.assertLessEqual(gap, 46)
            wire = root.find(".//*[@id='wire-browser']")
            segments, _ = diagram_check.path_geometry(wire.get("d"), (1, 1, 0, 0))
            self.assertEqual(len(segments), 1)
            self.assertEqual(segments[0][0][1], segments[0][1][1])
        data = example("architecture-nexus")
        data["links"][1]["to"] = "admission.missing"
        self.assert_rejected(data, "T2", "links[1].to")
        data = example("architecture-nexus")
        data["cards"][0]["label"] = "아주긴제목"*100
        self.assert_rejected(data, "T8", "cards[0].label")
        data = example("architecture-nexus")
        for card in data["cards"][:len(data["cards"])//3 + 1]:
            card["accent"] = True
        self.assert_rejected(data, "T4", "accent at most one third")

    def test_architecture_accepts_changed_content_and_panel_trees(self):
        data = example("architecture-nexus")
        first, edge, admission = (deepcopy(data["cards"][i]) for i in (0, 3, 4))
        first.update(label="Owner", sub="Browser session")
        edge["blocks"][0]["items"] = edge["blocks"][0]["items"][:1]
        admission["blocks"][0]["items"] = admission["blocks"][0]["items"][:1]
        data.update(cards=[first, edge, admission], links=data["links"][:2], lang="en")
        for more in (False, True):
            variant = deepcopy(data)
            if more:
                variant["cards"][2]["blocks"][0]["items"].extend(
                    {"id": "extra"+str(i), "label": "Request category "+str(i), "sub": "validator.py"}
                    for i in range(5))
                variant["cards"][0]["label"] = "소유자의 브라우저에서 보내는 저장 요청"
            for mode in ("board", "stage"):
                findings, canvas = figure.evaluate(variant, mode)
                self.assertEqual(findings, [])
                self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])
        data["panels"][0]["parent"] = data["panels"][0]["id"]
        self.assert_rejected(data, "T2", "panels")

    def test_deployment_example_and_binding_names(self):
        rendered = self.assert_renders("deployment-nexus", 6, ("서울 서버", "Docker", "compose.yaml",
                                                                  "NEXUS_PORT", "NEXUS_DATA_PATH", "건강 검사 통과"))
        data = example("deployment-nexus")
        for mode, svg in rendered.items():
            for id, axis in (("mount-1-0", 0), ("mount-2-0", 1)):
                wire = svg.find(".//*[@id='wire-{}']".format(id))
                segments, _ = diagram_check.path_geometry(wire.get("d"), (1, 1, 0, 0))
                self.assertEqual(len(segments), 1)
                self.assertEqual(segments[0][0][axis], segments[0][1][axis])
            nexus_box = svg.find(".//*[@data-diagram-id='nexus']")
            left = float(nexus_box.get("x"))
            right = left+float(nexus_box.get("width"))
            labels = {e.text: e for e in svg.iter(SVG+"text") if left <= float(e.get("x")) <= right}
            nexus = data["cards"][2]
            for name in ("image", "health"):
                self.assertIn(nexus[name], labels)
            heights = [labels[name].get("y") for name in nexus["environment"]]
            self.assertEqual([heights.count(y) for y in set(heights)], [2, 2, 2])
            self.assertTrue({"1", "2"}.isdisjoint(e.text for e in svg.iter(SVG+"text")))
            visible = [e.text for e in svg.iter(SVG+"text")]
            self.assertEqual(visible.count("서울 서버"), 1)
            self.assertIn("Tunnel · 외부", visible)
            cloud = svg.find(".//*[@data-diagram-id='cloud']")
            card_right = float(cloud.get("x"))+float(cloud.get("width"))
            panel_left = min(float(e.get("x")) for e in svg.findall(SVG+"rect")
                             if e.get("stroke") == figure.THEMES[mode]["panel_border"])
            if mode == "stage":
                pill = svg.find(".//*[@data-diagram-label-for='wire-public']").find(SVG+"rect")
                label_left = float(pill.get("x"))
                label_right = label_left+float(pill.get("width"))
            else:
                label = next(e for e in svg.iter(SVG+"text") if e.text == "HTTPS")
                label_left, _, label_right, _ = map(float, label.get("data-diagram-box").split())
            self.assertGreaterEqual(min(label_left-card_right, panel_left-label_right), 8)
            self.assertAlmostEqual((label_left+label_right)/2, (card_right+panel_left)/2, places=3)
        data["cards"][1]["depends_on"][0]["id"] = "missing"
        self.assert_rejected(data, "T2", ".depends_on[0].id")
        data = example("deployment-nexus")
        data["cards"][2]["environment"] = ["NEXUS_PORT=1234"]
        self.assert_rejected(data, "T1", "cards[2].environment")
        data = example("deployment-nexus")
        data["cards"][2]["depends_on"] = [{"id": "tunnel"}]
        self.assert_rejected(data, "T2", "cards.depends_on")

    def test_erd_key_path_preserves_restrict_relationship(self):
        data = example("erd-nexus")
        item = next(link for link in data["links"] if link["id"] == "drawing-snapshot")
        item["kind"] = "block"
        for mode in ("board", "stage"):
            with self.subTest(theme=mode):
                findings, canvas = figure.evaluate(data, mode)
                self.assertEqual(findings, [])
                svg = canvas.svg()
                self.assertEqual(diagram_check.svg_check(svg)[0], [])
                wire = ET.fromstring(svg).find(".//*[@id='wire-drawing-snapshot']")
                self.assertEqual(wire.get("stroke"), figure.THEMES[mode]["wire"]["block"][0])

    def test_deployment_from_short_and_expanded_service_content(self):
        data = example("deployment-nexus")
        for names in (["APP_MODE"], ["APP_MODE", "APP_ZONE", "APP_PATH", "APP_REGION", "APP_OWNER", "APP_NAME",
                                     "APP_CACHE", "APP_RETRY"]):
            data["cards"][2].update(environment=names, label="애플리케이션 서버")
            for mode in ("board", "stage"):
                findings, canvas = figure.evaluate(data, mode)
                self.assertEqual(findings, [])
                self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])

    def test_class_example_and_relationship_end_types(self):
        self.assert_renders("class-memory", 7, ("C2Store", "CommandStore", "_DiagnosticStore", "클래스", "속성",
                                                "메서드", "+ 공개  ·  − 비공개", "포함", "의존"))
        data = example("class-memory")
        data["links"][0]["to"] = "absent"
        self.assert_rejected(data, "T2", "links[0].to")
        data = example("class-memory")
        first = data["links"][0]
        first["to"], first["from"] = first["from"], first["to"]
        self.assert_rejected(data, "T3", "links[0]")

    def test_class_interfaces_and_implementations_use_dashed_triangles(self):
        data = example("class-memory")
        interface, implementation = deepcopy(data["cards"][0]), deepcopy(data["cards"][2])
        interface.update(label="Store API", kind="interface")
        implementation.update(label="저장소 구현 클래스", methods=implementation["methods"][:1])
        data.update(cards=[interface, implementation],
                    links=[{"id": "impl", "from": interface["id"], "to": implementation["id"], "kind": "implement"}])
        for mode in ("board", "stage"):
            findings, canvas = figure.evaluate(data, mode)
            self.assertEqual(findings, [])
            self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])
            root = ET.fromstring(canvas.svg())
            wire = root.find(".//*[@id='wire-impl']")
            tip = root.find(".//*[@data-diagram-arrow-for='wire-impl']")
            self.assertEqual(wire.get("stroke-dasharray"), "5 4")
            self.assertTrue(tip.get("d").endswith(" Z"))
            self.assertIn("인터페이스", texts(canvas.svg()))

    def test_context_reuses_the_same_layout_with_changed_actors(self):
        data = example("context-umbrella")
        data["actors"] = data["actors"][:2] + data["actors"][3:4]
        ids = {actor["id"] for actor in data["actors"]}
        data["flows"] = [item for item in data["flows"] if item["actor"] in ids]
        data["actors"][0]["label"] = "우산을 대여하고 반납하는 이용자"
        data["actors"][1]["label"] = "Weather service (바깥)"
        data["actors"][1]["outside"] = True
        data["system"]["steps"][0].update(sub="신청을 접수하고 보관함을 찾습니다", icon="calendar")
        for mode in ("board", "stage"):
            findings, recap = figure.evaluate(data, mode)
            self.assertEqual(findings, [])
            first = recap.frame(data["flows"][0]).svg()
            self.assertEqual(diagram_check.svg_check(first)[0], [])
            self.assertIn("Weather service (바깥)", texts(first))
            self.assertIn("신청을 접수하고 보관함을 찾습니다", " ".join(texts(first)))
            _, step, icon, _ = recap.steps[0]
            self.assertEqual(icon, "calendar")
            self.assertLessEqual(step.height, 100)
            self.assertEqual(recap.width, int(ET.fromstring(first).get("width")))

    def test_data_flow_labels_are_backed_by_their_own_pills(self):
        self.assert_renders("data-flow-memory", 8,
                            ("가린 원문", "가린 턴", "검증한 변경", "현재 항목", "기본 100일", "외부 모델 API"))
        data = example("data-flow-memory")
        self.assertEqual(data["cards"][0]["role"], "system")
        for mode in ("board", "stage"):
            findings, canvas = figure.evaluate(data, mode)
            self.assertEqual(findings, [])
            root = ET.fromstring(canvas.svg())
            for link in data["links"]:
                backing = root.find(".//*[@id='label-wire-{}']".format(link["id"]))
                self.assertIsNotNone(backing, link["id"])
                self.assertEqual(backing.tag, SVG+"rect")
            starts = []
            for id in ("review", "suggest"):
                path = root.find(".//*[@id='wire-{}']".format(id)).get("d")
                start, end = (part.split() for part in path[1:].split("L"))
                self.assertEqual(start[1], end[1])
                starts.append(float(start[1]))
            self.assertLess(starts[0], starts[1])
        data["links"][0].pop("label")
        self.assert_rejected(data, "T1", "links[0].label")
        data = example("data-flow-memory")
        data["links"][1]["to"] = "missing"
        self.assert_rejected(data, "T2", "links[1].to")
        data = example("data-flow-memory")
        data["cards"][2]["label"] = "아주긴저장소이름"*100
        self.assert_rejected(data, "T8", "cards[2].label")

    def test_data_flow_supports_different_retention_and_process_text(self):
        data = example("data-flow-memory")
        for contents in (["가린 대화"], ["정리 전 턴", "원문 줄 ID", "타임스탬프", "프로젝트 출처"]):
            data["cards"][2]["contents"] = contents
            data["cards"][1]["label"] = "Append a checked conversation turn"
            data["cards"][4]["change"] = "원문에서 확인한 인용을 기억 항목의 출처로 함께 저장"
            for mode in ("board", "stage"):
                findings, canvas = figure.evaluate(data, mode)
                self.assertEqual(findings, [])
                self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])
