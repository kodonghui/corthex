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
                self.assertTrue(all(float(node.get("font-size")) >= 11 for node in
                                    ET.fromstring(source).iter(SVG+"text")))

    def assert_rejected(self, data, code, field):
        findings, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertTrue(any(c == code and level == "error" and field in message
                            for c, level, message in findings), findings)

    def test_architecture_example(self):
        self.assert_renders("architecture-nexus", 14,
                            ("NEXUS 컨테이너", "입장 확인", "gate.js", "실행 중", "복사", "쓰기"))
        data = example("architecture-nexus")
        data["links"][1]["to"] = "admission.missing"
        self.assert_rejected(data, "T2", "links[1].to")
        data = example("architecture-nexus")
        data["cards"][0]["label"] = "아주긴제목"*100
        self.assert_rejected(data, "T8", "cards[0].label")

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
        self.assert_renders("deployment-nexus", 6, ("서울 서버", "Docker", "compose.yaml",
                                                      "NEXUS_PORT", "NEXUS_DATA_PATH", "건강 검사 통과"))
        data = example("deployment-nexus")
        data["cards"][1]["depends_on"][0]["id"] = "missing"
        self.assert_rejected(data, "T2", ".depends_on[0].id")
        data = example("deployment-nexus")
        data["cards"][2]["environment"] = ["NEXUS_PORT=1234"]
        self.assert_rejected(data, "T1", "cards[2].environment")
        data = example("deployment-nexus")
        data["cards"][2]["depends_on"] = [{"id": "tunnel"}]
        self.assert_rejected(data, "T2", "cards.depends_on")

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
        data["actors"][1]["label"] = "Weather service"
        data["actors"][1]["outside"] = True
        for mode in ("board", "stage"):
            findings, recap = figure.evaluate(data, mode)
            self.assertEqual(findings, [])
            first = recap.frame(data["flows"][0]).svg()
            self.assertEqual(diagram_check.svg_check(first)[0], [])
            self.assertIn("Weather service", texts(first))
            self.assertEqual(recap.width, int(ET.fromstring(first).get("width")))

    def test_data_flow_labels_are_backed_by_their_own_pills(self):
        self.assert_renders("data-flow-memory", 8,
                            ("가린 원문", "가린 턴", "검증한 변경", "현재 항목", "기본 100일", "외부 모델 API"))
        data = example("data-flow-memory")
        for mode in ("board", "stage"):
            findings, canvas = figure.evaluate(data, mode)
            self.assertEqual(findings, [])
            root = ET.fromstring(canvas.svg())
            self.assertEqual(sum("data-diagram-label-for" in node.attrib for node in root.iter()), len(data["links"]))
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
