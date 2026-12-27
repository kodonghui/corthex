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
                self.assertEqual(run("--theme", mode, "--check", "--", spec).returncode, 0)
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
        self.assert_renders("deployment-nexus", 1, ("서울 서버", "Docker", "Compose 서비스",
                                                      "NEXUS_BIND_PORT", "NEXUS_DATA_PATH", "건강 검사 통과"))
        data = example("deployment-nexus")
        data["cards"][0]["depends_on"][0]["id"] = "missing"
        self.assert_rejected(data, "T2", ".depends_on[0].id")
        data = example("deployment-nexus")
        data["cards"][1]["ports"] = ["NEXUS_PORT=1234"]
        self.assert_rejected(data, "T1", "cards[1].ports")
        data = example("deployment-nexus")
        data["cards"][1]["depends_on"] = [{"id": "tunnel"}]
        self.assert_rejected(data, "T2", "cards.depends_on")

    def test_deployment_from_short_and_expanded_service_content(self):
        data = example("deployment-nexus")
        for names in (["APP_MODE"], ["APP_MODE", "APP_ZONE", "APP_PATH", "APP_REGION", "APP_OWNER", "APP_NAME",
                                     "APP_CACHE", "APP_RETRY"]):
            data["cards"][1].update(environment=names, label="애플리케이션 실행 컨테이너")
            for mode in ("board", "stage"):
                findings, canvas = figure.evaluate(data, mode)
                self.assertEqual(findings, [])
                self.assertEqual(diagram_check.svg_check(canvas.svg())[0], [])
