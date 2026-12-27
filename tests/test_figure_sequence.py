"""Message order, activation boundaries and note cards in sequence figures."""
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run


SAMPLE = SKILL / "assets" / "sequence-snapshot.json"
THEMES = ("board", "stage")


class SequenceTest(unittest.TestCase):
    def render(self, data, theme, count):
        findings, canvas = figure.evaluate(data, theme)
        self.assertEqual(findings, [])
        self.assertIsNotNone(canvas)
        found, _, connectors, complete = diagram_check.svg_check(canvas.svg())
        self.assertEqual((found, connectors, complete), ([], count, True))
        return canvas

    def test_example_checks_and_renders_deterministically_in_both_themes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for mode in THEMES:
                with self.subTest(theme=mode):
                    check = run("--theme", mode, "--check", "--", SAMPLE)
                    self.assertEqual(check.returncode, 0, check.stdout+check.stderr)
                    self.assertIn(b"0 findings", check.stdout)
                    dest = Path(tmp).resolve() / (mode+".svg")
                    result = run("--theme", mode, "-o", dest, "--", SAMPLE)
                    self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
                    canvas = self.render(example("sequence-snapshot"), mode, 8)
                    self.assertEqual(dest.read_bytes(), canvas.svg().encode())
                    root = ET.fromstring(canvas.svg())
                    texts = {el.text for el in root.iter(SVG+"text")}
                    self.assertIn("GET /api/snapshots/demo/held", texts)
                    self.assertIn("commit_not_replaced", texts)
                    self.assertIn("4", texts)
                    for id in ("actor-store", "note-request-body", "note-validate"):
                        self.assertIsNotNone(root.find(".//*[@data-diagram-id='{}']".format(id)))
                    self.assertTrue(all(float(el.get("font-size")) >= 11 for el in root.iter(SVG+"text")))
                    by_text = {el.text: el for el in root.iter(SVG+"text")}
                    detail, following, storage = (diagram_check.numbers(by_text[text].get("data-diagram-box"))
                                                  for text in ("GET /api/snapshots/demo/held", "보유 커밋 0a1b2c3",
                                                               "snapshots, document_blobs"))
                    self.assertGreaterEqual(following[1]-detail[3], 14-.001)
                    note = root.find(".//*[@data-diagram-id='note-drawn']")
                    outer = diagram_check.numbers(note.get("data-diagram-box"))
                    self.assertGreaterEqual(outer[1]-storage[3], 12-.001)
                    actor, role = (diagram_check.numbers(by_text[text].get("data-diagram-box"))
                                   for text in ("CORTHEX hub", "자동"))
                    self.assertAlmostEqual((actor[1]+actor[3])/2, (role[1]+role[3])/2, places=3)

    def test_self_message_conditions_and_through_lifeline(self):
        data = {
            "form": "sequence", "title": "Review order", "summary": "Walk the same series.",
            "caption": "Requests advance from one actor to another.",
            "actors": [
                {"id": "left", "label": "작업 기록을 준비하는 사용자", "role": "person"},
                {"id": "middle", "label": "Job queue", "role": "automatic"},
                {"id": "right", "label": "Runner", "role": "system"},
            ],
            "messages": [
                {"id": "a", "from": "left", "to": "middle", "label": "Queue"},
                {"id": "b", "from": "left", "to": "right", "label": "Read status", "sub": "GET /status"},
                {"id": "c", "from": "middle", "to": "right", "label": "Run next job"},
                {"id": "d", "from": "right", "to": "right", "label": "Run the preflight locally", "sub": "preflight"},
                {"id": "e", "from": "right", "to": "middle", "label": "Done", "kind": "back"},
            ],
            "activations": [{"actor": "middle", "from": "a", "to": "e"}],
            "phases": [
                {"from": "a", "to": "c", "kind": "condition", "label": "Queued",
                 "branches": [{"at": "c", "label": "Start"}]},
                {"from": "d", "to": "e", "kind": "loop", "label": "For a runner"},
            ],
        }
        for theme in THEMES:
            root = ET.fromstring(self.render(data, theme, 5).svg())
            self.assertIn("Q", root.find(".//*[@id='wire-message-d']").get("d"))
            self.assertIn("preflight", {el.text for el in root.iter(SVG+"text")})
        data["actors"] = data["actors"][-1:]
        data["messages"] = data["messages"][3:4]
        del data["phases"]
        del data["activations"]
        for theme in THEMES:
            self.render(data, theme, 1)

    def test_half_and_twice_the_number_of_messages(self):
        for n in (4, 16):
            data = example("sequence-snapshot")
            messages = data["messages"]
            if n == 4:
                data["messages"] = messages[:n]
            else:
                data["messages"] = messages + [dict(m, id="copy-"+m["id"]) for m in messages]
            for key in ("phases", "activations", "notes"):
                del data[key]
            for theme in THEMES:
                self.render(data, theme, n)

    def test_unknown_ids_long_labels_and_overlapping_ranges_fail(self):
        cases = [
            (lambda d: d["messages"][0].update(to="missing"), "T2", "messages[0].to"),
            (lambda d: d["notes"][0].update(at="missing"), "T2", "notes[0].at"),
            (lambda d: d["messages"][0].update(label="길"*200), "T8", "available width"),
            (lambda d: d["phases"][1].update({"from": "held"}), "T3", "may not overlap"),
            (lambda d: d["activations"][2].update(to="deliver"), "T3", "may not overlap"),
        ]
        for change, code, expected in cases:
            with self.subTest(code=code, expected=expected):
                data = example("sequence-snapshot")
                change(data)
                findings, canvas = figure.evaluate(data)
                self.assertIsNone(canvas)
                self.assertTrue(any(c == code and severity == "error" and expected in message
                                    for c, severity, message in findings), findings)
