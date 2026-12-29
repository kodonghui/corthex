"""Regressions for the figure review's small reproducible inputs."""
from copy import deepcopy
import importlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from contextlib import ExitStack

from _common import read_text
from test_concept_figure import figure as concept
from test_diagram import diagram_check
from test_form_figure import SKILL, SVG, figure
from test_stepped_figure import figure as stepped
from figurekit.draw import Canvas, boundary_text
from figurekit.route import RouteBudget
from figurekit.theme import ROLES, THEMES


SCRIPTS = SKILL / "scripts"
REFERENCES = SKILL / "references"


def minimums():
    forms = {}
    for reference in sorted(REFERENCES.glob("*.md")):
        for block in re.findall(r"```json\n(.*?)\n```", read_text(reference), re.S):
            data = json.loads(block)
            if "form" in data:
                forms[data["form"]] = data
            elif reference.stem in ("concept", "stepped"):
                forms[reference.stem] = data
    return forms


def asset(name):
    return json.loads(read_text(SKILL / "assets" / (name + ".json")))


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, timeout=90)


def published_views(name, data, theme):
    """Collect all views so focused text and per-frame notes are checked."""
    if name == "hnsw-search":
        spec = concept.Spec(data)
        return concept.check(spec), [concept.render(spec, n, theme).svg()
                                     for n in (None, *range(1, len(spec.frames)+1))]
    if name == "request-path":
        findings, model = stepped.evaluate(data, theme)
        return findings, [stepped.frame(model, i).svg() for i in range(len(model.steps))] if model else []
    findings, canvas = figure.evaluate(data, theme)
    if canvas is None:
        return findings, []
    if name == "context-umbrella":
        return findings, [canvas.frame(focus).svg() for focus in (*data["flows"], None)]
    return findings, [canvas.svg()]


READABLE_FIELDS = {
    "title", "summary", "caption", "source", "tag", "badge", "label", "sub", "value", "status",
    "text", "note", "notes", "detail", "description", "alternative", "image", "user", "memory", "cpu",
    "health", "environment", "condition", "work", "change", "contents", "retention", "branches",
    "items", "inputs", "outputs", "evidence", "chips", "asof", "event", "invariants", "actions",
    "address", "sees", "access", "sections", "size", "cardinality", "documents", "creates",
    "stage_key", "writers", "readers",
}


def readable_fields(value, path=()):
    """Find authored display strings. IDs, placement and style enums are data."""
    if isinstance(value, dict):
        for key, child in value.items():
            yield from readable_fields(child, (*path, key))
    elif isinstance(value, list):
        for child in value:
            yield from readable_fields(child, path)
    elif isinstance(value, str):
        at = ".".join(path)
        if path[-1] in ("role", "actor_role"):
            yield at, ROLES[value][1] if value in ROLES else value
        elif at == "steps.changes":
            yield at, value[2:]  # The prefix selects a type of change icon.
        elif path[-1] in READABLE_FIELDS or at in ("screens.path", "tables.columns.id", "tables.columns.keys",
                                                  "cards.attributes.type", "cards.methods.type", "groups.tasks.id",
                                                  "groups.tasks.depends"):
            yield at, value
        elif path[0] in ("labels", "marks") or path[:2] in (("steps", "metrics"), ("frames", "marks")):
            yield at, value


class DiagramReviewTest(unittest.TestCase):
    def checked(self, data, theme):
        findings, canvas = figure.evaluate(data, theme)
        self.assertEqual([item for item in findings if item[0] != "T15"], [])
        svg = canvas.svg()
        findings, _, _, complete = diagram_check.svg_check(svg)
        self.assertEqual((findings, complete), ([], True))
        return ET.fromstring(svg)

    def test_ordinary_labels_fit_a_two_column_architecture(self):
        for label in ("문서 조회 요청", "View documents"):
            data = minimums()["architecture"]
            data["links"][0]["label"] = label
            for theme in THEMES:
                with self.subTest(label=label, theme=theme):
                    self.checked(data, theme)

    def test_swimlane_keeps_owner_roles_and_subtitles(self):
        data = asset("swimlane-merge")
        for theme in THEMES:
            root = self.checked(data, theme)
            words = [node.text for node in root.iter(SVG + "text")]
            for lane in data["lanes"]:
                with self.subTest(theme=theme, lane=lane["id"]):
                    self.assertIn(lane["sub"], words)
                    self.assertIn(ROLES[lane["role"]][1], words)

    def test_stage_panel_lane_icons_use_a_light_badge(self):
        data = asset("swimlane-merge")
        root = self.checked(data, "stage")
        stage = THEMES["stage"]
        lane = next(lane for lane in data["lanes"] if lane["id"] == "claude")
        label = next(node for node in root.iter(SVG+"text") if node.text == lane["label"])
        x = float(label.get("x"))-stage["badge_size"]-12
        fill, ink = THEMES["board"]["tone"][lane["tone"]]
        colored = list(root)
        badges = [node for node in colored if node.tag == SVG+"rect" and node.get("fill") == fill
                  and float(node.get("x")) == x and float(node.get("width")) == stage["badge_size"]]
        self.assertTrue(badges)
        self.assertTrue(any(colored[colored.index(node)+1].get("stroke") == ink for node in badges))

    def test_stage_changed_metric_uses_the_card_halo(self):
        findings, model = stepped.evaluate(asset("request-path"), "stage")
        self.assertEqual(findings, [])
        i = next(i for i, state in enumerate(model.states) if i > 0 and state["metric_changed"])
        root = ET.fromstring(stepped.frame(model, i).svg())
        elements = list(root)
        chip = next(el for el in elements if el.get("data-metric-index") == "0")
        halo = elements[elements.index(chip)-1]
        theme = THEMES["stage"]
        self.assertEqual(halo.get("fill"), theme["key_border"])
        self.assertAlmostEqual(float(halo.get("width"))-float(chip.get("width")), 2*theme["key_radius"])

    def test_line_label_padding_in_review_examples(self):
        small = minimums()["data-flow"]
        small["links"][0]["label"] = "View documents"
        data = asset("data-flow-memory")
        del data["links"][0]
        for spec in (small, data):
            with self.subTest(title=spec["title"]):
                self.checked(spec, "stage")
        svg = ('<svg viewBox="0 0 160 60">'
               '<path id="edge" d="M20 30 H140"/>'
               '<circle data-diagram-port-for="edge" cx="20" cy="30" r="3" stroke="none"/>'
               '<rect data-diagram-label-for="edge" x="34" y="20" width="55" height="20"'
               ' fill="white" stroke="black" stroke-width="6"/></svg>')
        self.assertIn("R6", {rule for _, rule, _, _ in diagram_check.svg_check(svg)[0]})

    def test_board_title_tag_and_summary_fit_including_erd(self):
        forms = minimums()
        erd = asset("erd-nexus")
        erd["links"] = []
        for spec in (forms["event-storming"], forms["wbs"], erd):
            spec.update(title="Comment storage structure", tag="v0.2.6")
            with self.subTest(form=spec["form"]):
                self.checked(spec, "board")
        data = dict(title="Comment storage structure", tag="v0.2.6", caption="Comments.",
                    summary="Check the history of comments and their storage after approval.")
        root = ET.fromstring(Canvas(data, THEMES["board"], 620, 240).svg())
        positions = {el.text: float(el.get("y")) for el in root.iter(SVG + "text")}
        self.assertGreater(positions[data["summary"]], positions[data["title"]])

    def test_journey_emotion_labels_clear_the_risers(self):
        data = asset("journey-memory")
        data["rows"][1]["label"] = "Touchpoints and tools"
        for theme in THEMES:
            with self.subTest(theme=theme):
                self.checked(data, theme)

    def test_checker_checks_text_when_an_edge_is_present(self):
        body = ('<line x2="70"/><text data-diagram-box="10 20 55 40">One</text>'
                '<text data-diagram-box="30 22 85 42">Two</text>'
                '<text data-diagram-box="115 20 171 35">Outside</text>')
        checked, _, _, complete = diagram_check.svg_check('<svg viewBox="0 0 160 75">' + body + '</svg>')
        self.assertTrue(complete)
        self.assertIn("R3", {rule for _, rule, _, _ in checked})
        self.assertIn("R4", {rule for _, rule, _, _ in checked})

    def test_form_check_reports_text_leaving_the_canvas_and_overlaps(self):
        data = minimums()["wbs"]
        for with_edge in (False, True):
            for code in ("T9", "T10"):
                def draw(data, findings, theme, font):
                    canvas = Canvas(data, theme, 900, 360)
                    if with_edge:
                        canvas.wire("example", [(30, 180), (160, 180)], "pass")
                    canvas.text(54, 200, "First", where="rows[0].label")
                    canvas.text(890 if code == "T9" else 74, 200, "Second", where="rows[1].label")
                    return canvas

                with self.subTest(with_edge=with_edge, code=code), patch.object(figure, "renderer", return_value=draw):
                    findings, canvas = figure.evaluate(data)
                    self.assertIsNone(canvas)
                    self.assertEqual([key for key, _, _ in findings], [code])
                    self.assertIn("rows[1].label", findings[0][2])

    def test_routing_is_independent_of_the_clock(self):
        data = asset("data-flow-memory")
        expected = self.checked(data, "stage")
        with ExitStack() as stack:
            for name in ("route", "cards", "cards_graph", "flow_layout", "flow_route", "flow_user"):
                module = importlib.import_module("figurekit." + name)
                stack.enter_context(patch.object(module, "perf_counter", create=True,
                                                 side_effect=AssertionError("routing read a clock")))
            actual = self.checked(data, "stage")
        self.assertEqual(ET.tostring(actual), ET.tostring(expected))

    def test_published_examples_use_less_than_one_fifth_of_the_routing_limit(self):
        visit = RouteBudget.visit
        budgets = {}

        def record(budget, count=1):
            budgets[id(budget)] = budget
            return visit(budget, count)

        with patch.object(RouteBudget, "visit", record):
            for path in sorted((SKILL / "assets").glob("*.json")):
                for theme in THEMES:
                    with self.subTest(form=path.stem, theme=theme):
                        budgets.clear()
                        findings, _ = published_views(path.stem, asset(path.stem), theme)
                        expected = [("T15", "Warning")] if path.stem in ("wbs-memory", "stages-corthex") and theme == "stage" else []
                        self.assertEqual([item[:2] for item in findings], expected)
                        for budget in budgets.values():
                            self.assertLess(budget.used*5, budget.limit)

    def test_published_examples_include_authored_text(self):
        # The stage header omits the board badge. Transition evidence stays
        # in the JSON. Matrix counts repeat the group title with a derived count.
        omissions = {"transitions.source", "counts.label"}
        self.assertEqual(len(list((SKILL / "assets").glob("*.json"))), 24)
        for path in sorted((SKILL / "assets").glob("*.json")):
            data = asset(path.stem)
            for theme in THEMES:
                with self.subTest(form=path.stem, theme=theme):
                    findings, views = published_views(path.stem, data, theme)
                    expected = [("T15", "Warning")] if path.stem in ("wbs-memory", "stages-corthex") and theme == "stage" else []
                    self.assertEqual([item[:2] for item in findings], expected)
                    self.assertTrue(views)
                    plain = []
                    for svg in map(ET.fromstring, views):
                        elements = [node.text for node in svg.iter() if node.tag in
                                    (SVG + "text", SVG + "title", SVG + "desc") and node.text]
                        plain.append(" ".join(" ".join(elements).split()))
                    missing = [(field, word) for field, word in readable_fields(data)
                               if field not in omissions and (field != "badge" or theme != "stage")
                               and not any(" ".join(word.split()) in view for view in plain)]
                    self.assertEqual(missing, [])

    def test_check_measures_the_current_step_note(self):
        data = asset("request-path")
        data["steps"][0]["note"] = "supercalifragilistic-" * 5
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / "spec.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            result = run("stepped-figure.py", "--check", path)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(b"note", result.stdout)

    def test_invalid_journey_cell_has_a_location(self):
        data = minimums()["journey"]
        data["rows"][0]["cells"] = ["good"]
        findings, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertTrue(any("rows[0].cells[0]" in message for _, _, message in findings), findings)

    def test_route_appends_an_example_suffix_only_once(self):
        data = asset("route-request")
        data["stations"][1].update(label="임베딩 (예시)", example=True, alternative="그래프를 조회한다")
        root = self.checked(data, "board")
        self.assertIn("임베딩 (예시)", [node.text for node in root.iter(SVG + "text")])
        self.assertNotIn("임베딩 (예시) (예시)", "".join(root.itertext()))

    def test_four_stage_groups_fit(self):
        data = asset("stages-corthex")
        for group in deepcopy(data["groups"]):
            group["id"] += "-more"
            for step in group["stages"]:
                step["id"] += "-more"
            data["groups"].append(group)
        for theme in THEMES:
            with self.subTest(theme=theme):
                self.checked(data, theme)

    def test_project_stage_limits_name_the_arrays_to_shrink(self):
        from figurekit.flow_stages import MAX_GROUPS, MAX_STAGES

        for field, count in (("groups", MAX_GROUPS), ("groups[].stages", MAX_STAGES)):
            data = minimums()["stages"]
            if field == "groups":
                data["groups"] *= count+1
            else:
                data["groups"][0]["stages"] *= count+1
            with self.subTest(field=field):
                findings, canvas = figure.evaluate(data)
                self.assertIsNone(canvas)
                self.assertTrue(any(code == "T3" and field in message
                                    and str(count) in message for code, _, message in findings), findings)

    def test_checks_do_not_write_bytecode(self):
        with tempfile.TemporaryDirectory() as directory:
            scripts = Path(directory).resolve() / "scripts"
            shutil.copytree(SCRIPTS, scripts, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            for script, name in (("form-figure.py", "erd-nexus"), ("stepped-figure.py", "request-path"),
                                 ("concept-figure.py", "hnsw-search")):
                with self.subTest(script=script):
                    result = run(scripts / script, "--check", SKILL / "assets" / (name + ".json"))
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(list(scripts.rglob("*.pyc")), [])
            svg = scripts / "line.svg"
            svg.write_text('<svg viewBox="0 0 100 100"><line x2="80"/></svg>', encoding="utf-8")
            result = run(scripts / "diagram-check.py", "--require-check", svg)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(list(scripts.rglob("*.pyc")), [])

    def test_user_text_keeps_original_words_and_punctuation(self):
        data = dict(minimums()["wbs"], title="원 바깥 고리", summary="다시 시도...", caption="바깥 고리")
        root = self.checked(data, "board")
        words = [el.text for el in root.iter(SVG + "text")]
        self.assertIn(data["title"], words)
        self.assertIn(data["summary"], words)
        self.assertEqual(root.find(SVG + "desc").text, data["caption"])

    def test_t_codes_have_a_documented_owner(self):
        code_table = re.findall(r"^\| (T[0-9]+) \|", read_text(REFERENCES / "forms.md"), re.M)
        self.assertEqual(code_table, ["T{}".format(i) for i in range(1, 16)])
        implementation = "\n".join(read_text(path) for path in SCRIPTS.rglob("*.py")
                                   if path.name not in ("concept-figure.py", "stepped-figure.py"))
        self.assertEqual(set(re.findall(r'["\'](T[0-9]+)["\']', implementation)), set(code_table)-{"T11"})
        self.assertIn("| T11 | Error in the SVG checker (R3) |", read_text(REFERENCES / "forms.md"))

    def test_concept_frame_zero_and_empty_sheet_selection(self):
        path = SKILL / "assets" / "hnsw-search.json"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory).resolve() / "figure.svg"
            result = run("concept-figure.py", "--frame", 0, "-o", output, "--", path)
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(list(output.parent.iterdir()), [])
            result = run("concept-figure.py", "--sheet", "-o", output, "--", path)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            root = ET.fromstring(read_text(output))
            self.assertEqual(len(root.findall(SVG + "svg")), len(asset("hnsw-search")["frames"]))

    def test_malformed_concept_links_report_an_index(self):
        for links in (["A"], [["A"]]):
            data = minimums()["concept"]
            data["links"]["L0"] = links
            with self.subTest(links=links):
                checked = concept.check(concept.Spec(data))
                self.assertTrue(any(level == "error" and "links" in message and "[0]" in message
                                    for _, level, message in checked), checked)

    def test_marked_arrow_tips_land_on_the_line_and_target_boundary(self):
        for end, tip, valid in ((120, 120, True), (120, 135, False), (120, 90, False), (122, 122, False)):
            source = ('<svg viewBox="0 0 200 120"><rect x="120" y="30" width="45" height="40"/>'
                      '<path id="edge" d="M30 50 H{end}"/>'
                      '<path data-diagram-arrow-for="edge" data-diagram-box="{base} 44 {tip} 56" '
                      'd="M{base} 44 L{tip} 50 L{base} 56"/></svg>').format(end=end, tip=tip, base=tip-10)
            with self.subTest(end=end, tip=tip):
                findings, _, _, _ = diagram_check.svg_check(source)
                self.assertEqual(not findings, valid, findings)
                if not valid:
                    self.assertTrue(any("arrow" in message for _, _, _, message in findings), findings)

    def test_unmarked_arrowheads_are_flagged_even_with_decoration_markup(self):
        for shape in ('<polygon points="125 44 135 50 125 56" {} />',
                      '<path d="M79 44 L89 50 L79 56 Z" {} />'):
            for attribute in ('', 'data-diagram-decoration="true"'):
                with self.subTest(shape=shape, attribute=attribute):
                    source = ('<svg viewBox="0 0 200 120"><rect x="120" y="30" width="45" height="40"/>'
                              '<path id="edge" d="M30 50 H120"/>' + shape.format(attribute) + '</svg>')
                    findings, _, _, complete = diagram_check.svg_check(source)
                    self.assertEqual(complete, bool(attribute) or shape.startswith("<polygon"))
                    self.assertTrue(any(rule == "R7" and level == "warn" and "data-diagram-arrow-for" in msg
                                        for _, rule, level, msg in findings), findings)

    def test_gap_annotation_only_separates_text_that_is_present(self):
        self.assertEqual(boundary_text("", True, False, "ko"), "(원문에 없음)")
        self.assertEqual(boundary_text("", True, True, "en"), "(not in the source) · Outside")
        self.assertEqual(boundary_text("  Details ", True, False, "en"), "  Details  (not in the source)")

    def test_unknown_icons_point_to_the_catalog(self):
        data = minimums()["flowchart"]
        data["nodes"][0]["icon"] = "unlisted"
        got, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertTrue(any("nodes[0].icon" in msg and "scripts/figurekit/icons.py" in msg
                            for _, _, msg in got), got)
        data["icon"] = "unlisted"
        got, canvas = figure.evaluate(data)
        self.assertIsNone(canvas)
        self.assertTrue(any("spec.icon" in msg and "scripts/figurekit/icons.py" in msg
                            for _, _, msg in got), got)

    def test_concept_rejects_nonprinting_text(self):
        data = minimums()["concept"]
        data["title"] += "\x01"
        self.assertTrue(any(level == "error" and "title" in message
                            for _, level, message in concept.check(concept.Spec(data))))
