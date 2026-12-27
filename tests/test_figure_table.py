"""Layout and public input checks for the four planning forms."""
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, example, figure, run


BASE = {"title": "Schedule", "summary": "Work in order.", "caption": "Stages and their evidence."}
SAMPLES = ("gantt-release", "swimlane-merge", "wbs-memory", "journey-memory")
THEMES = ("board", "stage")


def shape(canvas):
    return ET.fromstring(canvas.svg())


def box(root, id):
    return root.find(".//*[@data-diagram-id='{}']".format(id))


def labels(root):
    return {node.text for node in root.iter(SVG+"text")}


def task(id, label, depends=()):
    return {"id": id, "label": label, "role": "ai", "size": "S", "status": "done (#12)", "depends": list(depends)}


class TableFormsTest(unittest.TestCase):
    def render(self, data, theme="board"):
        findings, canvas = figure.evaluate(data, theme)
        self.assertEqual(findings, [])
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
                        self.assertIn(b"0 findings", assert_check.stdout)
                        output = Path(tmp).resolve() / (name+"-"+theme+".svg")
                        result = run(*arguments, "-o", output, "--", spec)
                        self.assertEqual(result.returncode, 0, result.stdout+result.stderr)
                        repeated = self.render(data, theme)
                        self.assertEqual(output.read_bytes(), repeated.svg().encode())
                        self.assert_checked(repeated)
                        self.assertTrue(all(float(t.get("font-size")) >= 11 for t in shape(repeated).iter(SVG+"text")))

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
                self.assertAlmostEqual(value("point", "x")+2-value("long", "x"),
                                       17*value("short", "width"), places=2)
                text = next(node for node in root.iter(SVG+"text") if node.text == "A waiting interval")
                self.assertIn(text.get("text-anchor"), ("start", "end"))
                self.assertEqual(box(root, "short").get("fill"), "url(#hatch)")
                self.assertIn("Today", labels(root))
                self.assert_checked(canvas, 0)

    def test_gantt_clock_time_and_time_zone(self):
        for start, end, a, b in (
            ("09:00", "10:00", "09:15", "09:30"),
            ("2026-12-27T09:00:00+09:00", "2026-12-27T01:00:00Z", "2026-12-27T00:15:00Z",
             "2026-12-27T09:30:00+09:00"),
        ):
            data = {**BASE, "form": "gantt", "axis": {"start": start, "end": end},
                    "rows": [{"id": "job", "label": "Build", "bars": [
                        {"id": "span", "start": a, "end": b}
                    ]}]}
            canvas = self.render(data)
            self.assertIn("15m", labels(shape(canvas)))
            self.assert_checked(canvas, 0)

    def test_gantt_two_sizes_and_invalid_references(self):
        data = example("gantt-release")
        data["rows"] = data["rows"][:2]
        data["links"] = data["links"][:1]
        del data["total"]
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
            self.assertIn("6. 병합 커밋 만들기", labels(root))
        data["links"][2]["from"] = "ci.missing"
        self.assert_invalid(data, "T2", "links[2].from")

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
                self.assertEqual(len({panel.get("x") for panel in panels}), 3 if count == 8 else 2)
                self.assertIn("1/1", labels(root))
                self.assert_checked(canvas, 0)
        groups[0]["tasks"][0]["depends"] = ["TASK-7"]
        self.assert_invalid(data, "T3", "cycle")
        groups[0]["tasks"][0]["depends"] = ["TASK-unknown"]
        self.assert_invalid(data, "T2", "depends")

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
                self.assertIn("Example", labels(shape(canvas)))
                self.assert_checked(canvas, count-1)
            for point in data["emotions"]:
                point["evidence"] = "Interview notes"
            self.assertNotIn("Example", labels(shape(self.render(data))))
        data["rows"][0]["cells"][0]["stage"] = "not-there"
        self.assert_invalid(data, "T2", "rows[0].cells[0].stage")

    def assert_invalid(self, data, code, text):
        findings, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertTrue(any(c == code and level == "error" and text in message for c, level, message in findings),
                        findings)

    def test_long_unbroken_text_reports_an_error_in_each_form(self):
        cases = [
            ("gantt-release", lambda d: d["rows"][0].update(label="쓰"*200), "Gantt"),
            ("swimlane-merge", lambda d: d["steps"][0].update(label="글"*200), "swimlane"),
            ("wbs-memory", lambda d: d["groups"][0]["tasks"][0].update(label="일"*200), "WBS"),
            ("journey-memory", lambda d: d["rows"][0]["cells"][0].update(label="길"*200), "journey"),
        ]
        for name, mutate, message in cases:
            with self.subTest(example=name):
                data = example(name)
                mutate(data)
                self.assert_invalid(data, "T8", message)
