"""Checks the corthex-diagram skill: its grammar reference and the lint that checks Mermaid flowcharts against it."""

import ast
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _common import PLUGINS, read_text

SKILLS = PLUGINS / "corthex" / "skills"
SKILL = SKILLS / "corthex-diagram"
SCRIPT = SKILL / "scripts" / "diagram-check.py"
GRAMMAR = SKILL / "references" / "grammar.md"

CONFIG = "---\nconfig:\n  flowchart:\n    curve: step\n---\n"
HEADER = CONFIG + """flowchart TB
  classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
  classDef store fill:#e6fcf5,stroke:#0c8599,color:#212529
  classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
  classDef decide fill:#f3f0ff,stroke:#7048e8,color:#212529
  classDef grade fill:#ffffff,stroke:#868e96,stroke-dasharray:6 4,color:#212529
"""


def load():
    spec = importlib.util.spec_from_file_location("corthex_diagram_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


diagram_check = load()


def rules(src, wrap=None):
    """The (rule, severity) pairs the lint finds in a Mermaid source, in order."""
    findings, _, _ = diagram_check.check(src, wrap)
    return [(rule, severity) for _, rule, severity, _ in findings]


def messages(src):
    findings, _, _ = diagram_check.check(src)
    return [message for _, _, _, message in findings]


def example():
    """The worked example in the grammar reference."""
    return re.search(r"```mermaid\n(.*?)```", read_text(GRAMMAR), re.S).group(1)


def run(*args, stdin=None, environment=None, cwd=None):
    if environment is None:
        environment = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, str(SCRIPT)] + [str(arg) for arg in args], input=stdin,
                          capture_output=True, timeout=60, env=environment, cwd=cwd)


class ScriptShapeTest(unittest.TestCase):
    def test_parses_as_python_3_8(self):
        ast.parse(read_text(SCRIPT), feature_version=(3, 8))

    def test_imports_only_the_standard_library_and_writes_nothing(self):
        allowed = {"argparse", "math", "re", "sys", "xml"}
        for node in ast.walk(ast.parse(read_text(SCRIPT))):
            if isinstance(node, ast.Import):
                names = [alias.name.split(".")[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module.split(".")[0]]
            else:
                continue
            for name in names:
                with self.subTest(module=name):
                    self.assertIn(name, allowed)
        source = read_text(SCRIPT)
        self.assertNotRegex(source, r"open\([^)]*['\"][wax]")
        self.assertIn("It only reads: it changes no file and sends nothing.", source)

    def test_the_skill_documents_the_command_with_quoted_paths(self):
        text = read_text(SKILL / "SKILL.md")
        self.assertIn("`python3 '<absolute skill directory>/scripts/diagram-check.py' -- '<file>'`", text)

    def test_the_drawing_step_selects_a_generator_before_render_checks(self):
        text = read_text(SKILL / "SKILL.md")
        drawing = text.split("### 2. Draw by the grammar", 1)[1].split("### 3. Fit the target", 1)[0]
        self.assertIn("For replies, documents, records and presentations, write the content as JSON", drawing)
        self.assertIn("before writing the SVG by hand", drawing)
        cases = json.loads(read_text(Path(__file__).with_name("fixtures") / "diagram-generation-evals.json"))
        for case in cases:
            script = case["generator"]
            with self.subTest(prompt=case["prompt"]):
                self.assertIn("(scripts/{})".format(script), drawing)
                command = [sys.executable, str(SKILL / "scripts" / script)]
                spec = str(SKILL / "assets" / case["spec"])
                checked = subprocess.run(command + ["--check", "--", spec], capture_output=True, timeout=30)
                self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp).resolve() / "figure.svg"
                    options = case.get("options", []) + ["-o", str(path), "--", spec]
                    drawn = subprocess.run(command + options, capture_output=True, timeout=30)
                    self.assertEqual(drawn.returncode, 0, drawn.stdout + drawn.stderr)
                    self.assertTrue(list(path.parent.glob("figure*.svg")))


class GrammarTest(unittest.TestCase):
    def test_the_worked_example_passes(self):
        findings, boxes, lines = diagram_check.check(example())
        self.assertEqual(findings, [])
        self.assertEqual((boxes, lines), (5, 4))

    def test_the_tables_name_the_classes_the_lint_knows(self):
        text = read_text(GRAMMAR)
        rows = re.findall(r"^\| [^|]+ \| `(\w+)` \|", text, re.M)
        known = set(diagram_check.KINDS) | diagram_check.LINES | diagram_check.MODIFIERS
        self.assertEqual(set(rows), known - {"ghost"})
        for kind, form in (("term", "stadium"), ("doc", "doc"), ("store", "cyl"), ("proc", "rect"),
                           ("decide", "diam"), ("llm", "fr-rect"), ("grade", "rect")):
            with self.subTest(kind=kind):
                self.assertIn(form, diagram_check.KINDS[kind])
                self.assertRegex(text, r"\| `%s` \| `@\{ shape: %s \}`" % (kind, re.escape(form)))

    def test_the_colour_block_is_the_example_s_and_every_pair_is_readable(self):
        text = read_text(GRAMMAR)
        block = re.search(r"```text\n(classDef .*?)```", text, re.S).group(1).split("\n")
        block = [line for line in block if line]
        example_lines = [line.strip() for line in example().split("\n") if line.strip().startswith("classDef")]
        self.assertEqual(block, example_lines)
        self.assertNotIn("G7", [rule for rule, _ in rules("flowchart TB\n" + "\n".join(block))])

    def test_the_version_matches(self):
        self.assertEqual(diagram_check.GRAMMAR_VERSION, "6")
        self.assertIn("Version %s." % diagram_check.GRAMMAR_VERSION, read_text(GRAMMAR))

    def test_caption_rules_identify_chosen_examples_and_alternatives(self):
        skill = read_text(SKILL / "SKILL.md")
        caption = skill.split("### 5. Caption", 1)[1].split("## Changing the grammar", 1)[0]
        for text in (caption, read_text(GRAMMAR).split("## Look at the PNG", 1)[1].split("## Mermaid source", 1)[0]):
            self.assertIn("(예시)", text)
            self.assertIn("(example)", text)
        self.assertIn("Name the other way", caption)


class CheckTest(unittest.TestCase):
    def test_a_missing_read_line_is_found(self):
        src = HEADER + """
  A@{ shape: rect, label: "Embed" }
  S@{ shape: cyl, label: "Index" }
  B@{ shape: rect, label: "Search" }
  A e1@==> S
  A e2@--> B
  class A,B proc
  class S store
  class e1 write
  class e2 pass
"""
        found = rules(src)
        self.assertIn(("G9", "warn"), found)
        self.assertIn(("G8", "warn"), found)
        self.assertIn(("G5", "warn"), found)

    def test_lines_that_touch_a_store_must_be_write_or_read(self):
        src = HEADER + """
  S@{ shape: cyl, label: "Index" }
  B@{ shape: rect, label: "Search" }
  C@{ shape: rect, label: "Rank" }
  S e1@--> B
  B e2@==> C
  class S store
  class B,C proc
  class e1 pass
  class e2 read
"""
        found = messages(src)
        self.assertTrue(any("S->B touches a store, so it is a 'read' line; it is 'pass'" in m for m in found), found)
        self.assertTrue(any("B->C is 'read' but touches no store" in m for m in found), found)

    def test_kinds_and_shapes(self):
        src = HEADER + """
  A[(Index)]
  B@{ shape: rect, label: "Ask" }
  C["Plain"]
  class A proc
  class B term
"""
        found = messages(src)
        self.assertTrue(any("box A is proc but drawn as 'cyl'" in m for m in found), found)
        self.assertTrue(any("box B is term but drawn as 'rect'; draw it with `@{ shape: stadium }`" in m for m in found), found)
        self.assertTrue(any("box C needs exactly one kind class" in m for m in found), found)

    def test_a_decision_needs_labelled_branches(self):
        src = HEADER + """
  D{Found?}
  X[Use it]
  Y[Search again]
  D e1@-->|yes| X
  D e2@--> Y
  class D decide
  class X,Y proc
  class e1,e2 pass
"""
        self.assertIn(("G4", "error"), rules(src))
        src = src.replace("D e2@--> Y", "D e2@-- no --> Y")
        self.assertNotIn(("G4", "error"), rules(src))

    def test_korean_lines_that_break_inside_words_are_found(self):
        def box(label):
            return HEADER + '  A@{ shape: rect, label: "%s" }\n  class A proc\n' % label

        self.assertIn(("G6", "warn"), rules(box("출처 페이지 적중")))
        self.assertIn(("G6", "warn"), rules(box("Notion 문서 11개")))
        self.assertNotIn(("G6", "warn"), rules(box("출처 페이지<br/>적중")))
        self.assertNotIn(("G6", "warn"), rules(box("문서 참조 단서")))
        self.assertNotIn(("G6", "warn"), rules(box("Key facts in the answer text")))
        self.assertNotIn(("G6", "warn"), rules(box("출처 페이지 적중"), wrap=240))
        # The frontmatter cannot widen the limit: Notion honours it, but GitHub is not known to, and one source often goes to both.
        self.assertIn(("G6", "warn"), rules("---\nconfig:\n  flowchart:\n    wrappingWidth: 240\n---\n" + box("출처 페이지 적중")))

    def test_colours_need_a_readable_text_colour(self):
        found = rules("flowchart TB\n  classDef a fill:#fff9db,stroke:#e67700\n  classDef b fill:#ffffff,color:#cccccc\n"
                      "  style X fill:#000,color:#111\n")
        self.assertEqual(found.count(("G7", "warn")), 1)
        self.assertEqual(found.count(("G7", "error")), 2)
        # Basic named colours are read; other values are named as not checked rather than as missing.
        self.assertEqual(rules("flowchart TB\n  classDef a fill:#ffffff,color:black\n"), [])
        self.assertEqual(rules("flowchart TB\n  classDef a fill:#fff,color:lightgrey\n"), [("G7", "error")])
        found = messages("flowchart TB\n  classDef a fill:#fff,color:var(--ink)\n  classDef ghost fill:none,stroke:none\n")
        self.assertEqual(len(found), 1, found)
        self.assertIn("contrast not checked, because 'var(--ink)'", found[0])

    def test_a_class_after_the_shape_syntax_does_not_parse(self):
        src = HEADER + '  A@{ shape: rect, label: "Embed" }:::proc\n'
        self.assertIn(("G0", "error"), rules(src))

    def test_marks_tags_and_the_legend(self):
        src = HEADER + """
  subgraph LEG["범례"]
    k1@{ shape: rect, label: "Process" }
    t1["[chunk] part of a page"]
  end
  A@{ shape: rect, label: "[chunk] Embed" }
  B@{ shape: rect, label: "[page] Expand" }
  C@{ shape: rect, label: "Merge rule" }
  D@{ shape: rect, label: "[row] Pick" }
  E@{ shape: rect, label: "[table] Join" }
  A e1@--> B
  B e2@--> C
  C e3@--> D
  D e4@--> E
  E e5@--> A
  class k1,A,B,C,D,E proc
  class C gap
  class t1 ghost
  class e1,e2,e3,e4,e5 pass
"""
        found = messages(src)
        self.assertTrue(any("box C is marked not in the source" in m for m in found), found)
        self.assertTrue(any("4 tag kinds" in m for m in found), found)
        self.assertTrue(any("the legend does not show: pass, [page], [row], [table], gap" in m for m in found), found)
        self.assertNotIn(("G5", "warn"), rules(src.replace('subgraph LEG["범례"]', "subgraph LEG").replace(
            "  end\n", "  end\n  %% legend: below\n", 1)))

    def test_line_kinds_use_their_arrows(self):
        src = HEADER + """
  A@{ shape: rect, label: "Pick" }
  G@{ shape: rect, label: "Hit" }
  B@{ shape: rect, label: "Answer" }
  A e1@--> G
  A e2@-.-> B
  class A,B proc
  class G grade
  class e1 gradeLine
  class e2 pass
"""
        found = messages(src)
        self.assertTrue(any("line A->G is 'gradeLine', drawn '-.->' in this grammar, but uses '-->'" in m for m in found), found)
        self.assertTrue(any("line A->B is 'pass', drawn '-->' in this grammar, but uses '-.->'" in m for m in found), found)

    def test_reads_the_common_ways_to_write_lines(self):
        src = HEADER + """
  A[One] & B[Two] e1@--> C[Three]
  C-->D[Four]; D -- yes --> E[Five]
  E ==>|done| F([End])
  E ~~~ A
  class A,B,C,D,E proc
  class F term
"""
        diagram = diagram_check.parse(src)
        pairs = [(e["src"], e["dst"], e["label"], e["family"]) for e in diagram["edges"]]
        self.assertEqual(pairs, [("A", "C", "", "normal"), ("B", "C", "", "normal"), ("C", "D", "", "normal"),
                                 ("D", "E", "yes", "normal"), ("E", "F", "done", "thick"), ("E", "A", "", "invisible")])
        self.assertEqual(diagram["nodes"]["F"]["shape"], "stadium")
        self.assertEqual(diagram["nodes"]["A"]["label"], "One")

    def test_reads_a_dotted_line_with_its_label_inline(self):
        src = HEADER + """
  D{ok?} e1@-. no .-> B[b]
  D e2@-->|yes| C[c]
  B e3@--> G[g]
  class D decide
  class B,C proc
  class G grade
  class e1,e2 pass
  class e3 gradeLine
"""
        diagram = diagram_check.parse(src)
        pairs = [(e["src"], e["dst"], e["label"], e["family"]) for e in diagram["edges"]]
        self.assertEqual(pairs, [("D", "B", "no", "dotted"), ("D", "C", "yes", "normal"), ("B", "G", "", "normal")])
        self.assertEqual(diagram["nodes"]["D"]["shape"], "diam")
        found = rules(src)
        self.assertNotIn(("G2", "error"), found)
        self.assertNotIn(("G4", "error"), found)

    def test_reads_korean_ids_and_names_statements_it_cannot_read(self):
        findings, boxes, lines = diagram_check.check(CONFIG + "flowchart TB\n  수집[수집] --> 저장[(색인)]\n")
        self.assertEqual((boxes, lines), (2, 1))
        self.assertEqual([(rule, severity) for _, rule, severity, _ in findings], [("G1", "error"), ("G1", "error")])
        found = messages(HEADER + '  "A quoted statement" --> B\n')
        self.assertTrue(any("could not read this statement" in m for m in found), found)

    def test_skips_a_description_written_over_several_lines(self):
        src = HEADER + """  accTitle: Order flow
  accDescr {
    Shows how the order flows
    from the cart to the confirmation
  }
  A([Start]) e1@--> B([End])
  class A,B term
  class e1 pass
"""
        self.assertEqual(rules(src), [])

    def test_a_mark_alone_needs_a_legend(self):
        src = HEADER + """
  A([Start]) e1@--> B[Merge] e2@--> C([End])
  class A,C term
  class B proc
  class B key
  class e1,e2 pass
"""
        self.assertEqual(rules(src), [("G5", "warn")])
        self.assertEqual(rules(src.replace("  class B key\n", "")), [])

    def test_a_structure_is_checked_for_syntax_line_breaks_colours_and_routing(self):
        src = CONFIG + """flowchart LR
  %% grammar: structure
  ordering["CTX-001 Ordering"] -->|"order number"| payment["CTX-002 결제와 환불을 맡는 컨텍스트"]
  payment -.->|"Payment failed"| ordering
  classDef ctx fill:#ffffff,color:#cccccc
"""
        findings, boxes, lines = diagram_check.check(src)
        self.assertEqual((boxes, lines), (2, 2))
        self.assertEqual(sorted(rule for _, rule, _, _ in findings), ["G6", "G7"])
        self.assertIn(("G1", "error"), rules(src.replace("  %% grammar: structure\n", "")))
        self.assertIn(("G13", "error"), rules(src.replace(CONFIG, "")))

    def test_every_flowchart_in_the_skills_passes(self):
        for path in sorted(SKILLS.glob("*/**/*.md")):
            for start, src in diagram_check.read_blocks(str(path), read_text(path)):
                if diagram_check.kind_name(src) not in ("flowchart", "graph"):
                    continue
                with self.subTest(path=path.relative_to(SKILLS).as_posix(), line=start):
                    self.assertEqual(diagram_check.check(src)[0], [])

    def test_flowcharts_require_a_noncurved_curve_setting(self):
        graph = "flowchart LR\n  %% grammar: structure\n  A --> B\n"
        self.assertIn(("G13", "error"), rules(graph))
        for value in ("linear", "step", "stepBefore", "stepAfter"):
            with self.subTest(curve=value):
                self.assertEqual(rules(CONFIG.replace("curve: step", "curve: "+value)+graph), [])
        for value in ("basis", "cardinal", "natural", "monotoneY"):
            with self.subTest(curve=value):
                self.assertIn(("G13", "error"), rules(CONFIG.replace("curve: step", "curve: "+value)+graph))
        self.assertIn(("G13", "error"), rules(CONFIG.replace("curve: step", "# curve: step")+graph))
        self.assertIn(("G13", "error"), rules(graph.replace("A --> B", 'A["curve: step"] --> B')))
        self.assertEqual(rules('%%{init: {"flowchart":{"curve":"step"}}}%%\n'+graph), [])
        self.assertIn(("G13", "error"), rules('%%{init: {"flowchart":{"curve":"basis"}}}%%\n'+graph))

    def test_curved_edge_overrides_are_rejected(self):
        graph = CONFIG + "flowchart LR\n  %% grammar: structure\n  A e1@--> B\n"
        self.assertIn(("G13","error"), rules(graph+"  e1@{ curve: basis }\n"))
        self.assertIn(("G13","error"), rules(graph+"  linkStyle 0 interpolate natural\n"))
        self.assertEqual(rules(graph+"  e1@{ curve: stepAfter }\n"),[])
        self.assertEqual(rules(graph+"  linkStyle 0 interpolate linear\n"),[])


class RenderedGeometryTest(unittest.TestCase):
    def check_svg(self, body):
        return diagram_check.svg_check('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">'+body+"</svg>")

    def codes(self, body):
        return {rule for _,rule,level,_ in self.check_svg(body)[0] if level == "error"}

    def test_service_flow_example_has_checked_orthogonal_geometry(self):
        path = SKILLS / "corthex-define" / "assets" / "service-flow-example.svg"
        findings, _, edges, complete = diagram_check.svg_check(read_text(path))
        self.assertEqual(findings, [])
        self.assertEqual(edges, 4)
        self.assertTrue(complete)

    def test_orthogonal_paths_transforms_and_shapes(self):
        body = """
          <rect width="400" height="300"/>
          <defs><marker id="tip" markerUnits="userSpaceOnUse"><path d="M0,0 L5,3 L0,6 Z"/></marker></defs>
          <rect x="5" y="80" width="40" height="40"/>
          <g transform="translate(130, 0)">
            <rect x="5" y="130" width="50" height="50"/>
          </g>
          <path marker-end="url(#tip)" d="M45 100 h50 v55 h40" fill="none"/>
          <text x="66" y="86" font-size="12" text-anchor="middle">Input</text>
          <path data-diagram-box="250 70 290 120" d="M250 90 Q250 70 290 70 L290 120 Z"/>
          <path data-diagram-decoration="true" d="M0 0 C10 20 30 40 50 60"/>
        """
        findings,_,edges,complete=self.check_svg(body)
        self.assertEqual(findings,[])
        self.assertEqual(edges,1)
        self.assertTrue(complete)

    def test_scaled_markers_warn_without_invalidating_geometry(self):
        for units in ('', ' markerUnits="strokeWidth"', ' markerUnits="userSpaceOnUse"'):
            with self.subTest(units=units):
                findings, _, edges, complete = self.check_svg(
                    '<defs><marker id="tip"{}><path d="M0 0 L10 5 L0 10 Z"/></marker></defs>'
                    '<line x2="80" stroke-width="3" marker-end="url(#tip)"/>'.format(units))
                expected = [] if "userSpaceOnUse" in units else [("R5", "warn")]
                self.assertEqual([(rule, level) for _, rule, level, _ in findings], expected)
                self.assertTrue(complete)
                self.assertEqual(edges, 1)
        findings, _, _, _ = self.check_svg(
            '<defs><marker id="unused"/></defs><line x2="80"/>')
        self.assertEqual(findings, [])
        findings, _, _, _ = self.check_svg(
            "<defs><marker id='tip'/></defs><line x2='80' style='marker-end:url(\"#tip\")'/>")
        self.assertEqual([(rule, level) for _, rule, level, _ in findings], [("R5", "warn")])

    def test_curves_diagonals_and_disconnected_paths(self):
        for path in ("M0 5 C20 3 40 7 80 5", "M0 5 q20 20 40 0", "M0 0 A10 10 0 0 1 20 20",
                     "M0 0 L20 20", "M0 5 H20 M30 5 H40", "M10 10 l20 20"):
            with self.subTest(path=path):
                self.assertIn("R2",self.codes('<path d="'+path+'" fill="none"/>'))
        self.assertIn("R2",self.codes('<polyline points="2,2 10,10 20,10"/>'))
        self.assertIn("R2",self.codes('<line x1="10" y1="10" x2="50" y2="51"/>'))

    def test_plotted_graph_segments_can_be_diagonal_and_cross(self):
        a = '<line data-diagram-geometry="true" x1="10" y1="10" x2="70" y2="70"/>'
        b = '<line data-diagram-geometry="true" x1="10" y1="70" x2="70" y2="10"/>'
        findings, _, count, complete = self.check_svg(a+b)
        self.assertEqual((findings, count, complete), ([], 2, True))
        connector = a.replace("<line ", '<line data-diagram-edge="true" ')
        self.assertIn("R2", self.codes(connector+b))

    def test_tangent_quadratic_and_arc_turns_are_checked_as_square_spines(self):
        for path in ("M10 20 H62 Q70 20 70 28 V80", "M10 20 h52 q8 0 8 8 v52",
                     "M10 20 H62 A8 8 0 0 1 70 28 V80", "M70 80 v-52 a8 8 0 0 0 -8 -8 H10"):
            with self.subTest(path=path):
                arrow = '<path d="'+path+'" fill="none"/>'
                findings, _, count, complete = self.check_svg(arrow)
                self.assertEqual((findings, count, complete), ([], 1, True))
                # This intersection is in the small area cut off by the
                # fillet. The lint checks the original orthogonal spine.
                self.assertIn("R4", self.codes(arrow+'<line x1="69" y1="10" x2="69" y2="21"/>'))

    def test_invalid_rounded_turns_are_rejected(self):
        for path in ("M10 20 H55 Q70 20 70 35 V80",
                     "M10 20 H55 A15 15 0 0 1 70 35 V80",
                     "M10 20 H62 Q69 21 70 28 V80",
                     "M10 20 H62 Q70 20 70 27 V80",
                     "M10 20 H62 A8 8 0 0 0 70 28 V80",
                     "M10 20 H62 A8 8 0 1 1 70 28 V80",
                     "M10 20 H62 Q70 20 70 28 V22",
                     "M10 20 L62 21 Q70 21 70 29 V80"):
            with self.subTest(path=path):
                self.assertIn("R2", self.codes('<path d="'+path+'" fill="none"/>'))
        self.assertIn("R2", self.codes('<path transform="scale(2)" '
                                       'd="M10 20 H62 Q70 20 70 28 V80" fill="none"/>'))

    def test_an_opaque_pill_with_visible_line_on_both_sides_passes(self):
        body = ('<path id="send" d="M10 60 H152 Q160 60 160 68 V120" fill="none"/>'
                '<circle cx="10" cy="60" r="3" data-diagram-port-for="send"/>'
                '<g data-diagram-label-for="send"><rect x="45" y="48" width="70" height="24" rx="12" fill="#fff"/>'
                '<text font-size="12" x="62" y="64">Message</text></g>')
        findings, _, count, complete = self.check_svg(body)
        self.assertEqual((findings, count, complete), ([], 1, True))
        standalone = ('<line id="send" x1="20" y1="60" x2="120" y2="60"/>'
                      '<rect data-diagram-label-for="send" x="30" y="48" width="80" height="24" fill="#fff"/>')
        self.assertEqual(self.check_svg(standalone)[0], [])

    def test_pill_exemption_cannot_hide_another_line_or_cover_the_whole_line(self):
        edge = '<line id="send" x1="20" y1="60" x2="120" y2="60"/>'
        pill = ('<rect data-diagram-label-for="send" x="45" y="48" width="55" height="24" rx="12" fill="#fff"/>')
        for body in (
            edge + '<line x1="70" y1="10" x2="70" y2="48"/>' + pill,
            edge + '<line x1="70" y1="10" x2="70" y2="50"/>' + pill,
            edge + pill.replace('x="45"', 'x="20"').replace('width="55"', 'width="100"'),
            edge + pill.replace('width="55"', 'width="66"'),
            edge + pill.replace('fill="#fff"', 'fill="none"'),
            edge + '<g opacity=".9">'+pill+'</g>',
            edge + '<rect x="100" y="35" width="30" height="13"/>' + pill,
            edge + pill.replace('for="send"', 'for="missing"'),
            edge + '<line id="send" x2="10"/>' + pill,
            pill + edge,
            edge + pill.replace('x="45"', 'x="32"') +
            '<circle cx="20" cy="60" r="4" data-diagram-port-for="send"/>',
            '<path id="send" d="M20 60 H152 Q160 60 160 68 V120" fill="none"/>' +
            pill.replace('x="45"', 'x="98"'),
        ):
            with self.subTest(body=body):
                self.assertIn("R6", self.codes(body))

    def test_line_box_and_text_intersections(self):
        line='<line x1="10" y1="100" x2="160" y2="100"/>'
        self.assertIn("R3",self.codes(line+'<rect x="70" y="90" width="20" height="20"/>'))
        self.assertIn("R3",self.codes(line+'<text x="70" y="106" font-size="12">Word</text>'))
        self.assertIn("R3",self.codes(line+'<g transform="translate(70 90)"><foreignObject width="30" height="20"/></g>'))
        self.assertIn("R3",self.codes(line+'<text data-diagram-box="70 90 100 110">Measured</text>'))
        self.assertIn("R3",self.codes(line+'<rect x="70" y="100" width="20" height="20"/>'))
        thick=line.replace("/>",' stroke-width="10"/>')
        self.assertIn("R3",self.codes(thick+'<text data-diagram-box="70 89 100 96">Measured</text>'))
        self.assertNotIn("R3",self.codes(line+'<rect x="160" y="80" width="30" height="40"/>'))

    def test_line_crossings_overlap_and_bend_touch(self):
        a='<polyline points="10,30 80,30 80,90"/>'
        for b in ('<line x1="50" y1="10" x2="50" y2="50"/>',
                  '<line x1="40" y1="30" x2="90" y2="30"/>',
                  '<polyline points="110,30 80,30 80,20"/>',
                  '<line x1="80" y1="0" x2="80" y2="30"/>'):
            with self.subTest(path=b):
                self.assertIn("R4",self.codes(a+b))
        self.assertNotIn("R4",self.codes(a+'<line x1="80" y1="90" x2="130" y2="90"/>'))

    def test_unsupported_is_not_a_checked_render_and_cli_reads_only(self):
        findings,_,_,complete=self.check_svg('<g transform="rotate(45)"><line x2="20"/></g>')
        self.assertFalse(complete)
        self.assertIn("R1",{rule for _,rule,_,_ in findings})
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"render.svg"
            path.write_text('<svg><path d="M2 2 H30 V40"/></svg>',encoding="utf-8")
            before=path.read_bytes()
            self.assertEqual(run("--require-check",path).returncode,0)
            self.assertEqual(path.read_bytes(),before)
            path.write_text('<svg><path d="M2 2 C10 10 20 20 40 40"/></svg>',encoding="utf-8")
            self.assertEqual(run("--require-check",path).returncode,1)

    def test_stylesheets_cannot_silently_certify_unmeasured_geometry(self):
        # The XML attributes by themselves would look orthogonal and clear.
        # A stylesheet can make the rendered arrow diagonal or move/enlarge
        # the text over it. Styles in defs can also apply to the whole SVG.
        for body in (
            '<style>line { transform: rotate(45deg); }</style><line x2="100"/>',
            '<defs><style>text { font-size: 40px; }</style></defs>'
            '<line x2="100" y1="30" y2="30"/><text x="20" y="60">Label</text>',
            '<style>path { d: path("M 0 0 L 50 50"); }</style><path d="M0 0 H50"/>',
            '<style>@import "layout.css";</style><line x2="100"/>',
            '<link rel="stylesheet" href="layout.css"/><line x2="100"/>',
        ):
            with self.subTest(body=body):
                findings,_,_,complete=self.check_svg(body)
                self.assertFalse(complete)
                self.assertIn(("R1", "warn"), {(rule,level) for _,rule,level,_ in findings})
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"render.svg"
            path.write_text(
                '<?xml-stylesheet type="text/css" href="layout.css"?>'
                '<svg><line x2="100"/></svg>', encoding="utf-8")
            self.assertEqual(run("--require-check",path).returncode,1)
            path.write_text('<svg><style>line { transform: rotate(45deg); }</style>'
                            '<line x2="100"/></svg>', encoding="utf-8")
            before=path.read_bytes()
            result=run("--require-check",path)
            self.assertEqual(result.returncode,1)
            self.assertIn(b"R1 warn",result.stdout)
            self.assertIn(b"0 checked, 1 not checked",result.stdout)
            self.assertEqual(path.read_bytes(),before)
            # A browser-measured snapshot preserves the actual geometry.
            path.write_text('<svg><line x2="70.7107" y2="70.7107"/></svg>',encoding="utf-8")
            self.assertEqual(run("--require-check",path).returncode,1)
            path.write_text('<svg><line x2="100"/><text data-diagram-box="20 12 50 30">'
                            'Label</text></svg>',encoding="utf-8")
            self.assertEqual(run("--require-check",path).returncode,0)


class StaticSvgTest(unittest.TestCase):
    def svg(self, body, static=True):
        mark = ' data-diagram-static="true"' if static else ""
        return '<svg viewBox="0 0 200 100"' + mark + '>' + body + "</svg>"

    def test_static_svg_with_bounds_passes_require_check(self):
        source = self.svg('<rect x="10" y="10" width="100" height="60"/>'
                          '<text data-diagram-box="20 20 90 40">Task</text>'
                          '<line data-diagram-decoration="true" x1="10" x2="110" y1="55" y2="55"/>')
        self.assertEqual(diagram_check.svg_check(source), ([], 2, 0, True))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "static.svg"
            path.write_text(source, encoding="utf-8")
            self.assertEqual(run("--require-check", path).returncode, 0)

    def test_static_declaration_cannot_hide_connectors(self):
        for connector in (
            '<line x1="50" y1="25" x2="95" y2="25"/>',
            '<path data-diagram-edge="true" data-diagram-decoration="true" d="M50 25 H95"/>',
            '<path data-diagram-arrow-for="wire-link" data-diagram-box="86 21 95 30" d="M86 21 L95 25 L86 30"/>',
            '<path marker-end="url(#arrow)" d="M50 25 H95"/>',
        ):
            with self.subTest(connector=connector):
                src = self.svg('<rect x="10" y="10" width="40" height="30"/>'
                               '<rect x="95" y="10" width="40" height="30"/>' + connector)
                findings, _, _, complete = diagram_check.svg_check(src)
                self.assertFalse(complete)
                self.assertIn((1, "R1", "error", "static SVG contains connector geometry; remove its static declaration"),
                              findings)

    def test_missing_declaration_and_missing_bounds_remain_unchecked(self):
        plain = self.svg('<text x="10" y="20">Task</text>', static=False)
        empty = self.svg('<title>Unmeasured</title>')
        for src, message in ((plain, "no connectors were checked"), (empty, "no bounds were checked in the static SVG")):
            with self.subTest(message=message):
                findings, _, count, complete = diagram_check.svg_check(src)
                self.assertEqual((findings, count, complete), ([(1, "R1", "warn", message)], 0, False))

    def test_text_outside_a_static_box_or_canvas_is_rejected(self):
        source = self.svg('<rect x="10" y="10" width="100" height="60"/>'
                          '<text data-diagram-box="20 20 128 40">Task outside its card</text>'
                          '<text data-diagram-box="170 20 202 40">Beyond the canvas</text>')
        findings, _, _, _ = diagram_check.svg_check(source)
        self.assertIn((1, "R3", "error", "text 3 extends outside box 2"), findings)
        self.assertIn((1, "R3", "error", "text 4 extends outside the canvas"), findings)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "overflow.svg"
            path.write_text(source, encoding="utf-8")
            self.assertEqual(run("--require-check", path).returncode, 1)

    def test_overlapping_static_labels_are_rejected(self):
        source = self.svg('<text data-diagram-box="20 20 80 40">Overlapping</text>'
                          '<text data-diagram-box="55 30 90 50">Labels</text>')
        findings, _, _, _ = diagram_check.svg_check(source)
        self.assertEqual(findings, [(1, "R4", "error", "text 3 overlaps text 2")])

    def test_text_that_overflows_a_box_is_rejected_with_a_connector(self):
        body = ('<rect x="10" y="10" width="80" height="55"/>'
                '{}'
                '<line x1="90" y1="58" x2="180" y2="58" stroke="black"/>')
        short = '<text x="18" y="42" font-size="14">Task</text>'
        self.assertEqual(diagram_check.svg_check(self.svg(body.format(short), static=False))[0], [])
        for label in ('<text x="18" y="42" font-size="14">Label exceeds its card</text>',
                      '<text data-diagram-box="18 25 123 47">Measured label</text>'):
            with self.subTest(label=label):
                source = self.svg(body.format(label), static=False)
                self.assertEqual(diagram_check.svg_check(source),
                                 ([(1, "R3", "error", "text 3 extends outside box 2")], 2, 1, True))
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "overflow.svg"
                    path.write_text(source, encoding="utf-8")
                    self.assertEqual(run("--require-check", path).returncode, 1)

    def test_linked_card_reports_a_short_label_that_starts_near_the_edge(self):
        for text in ('<text x="78" y="40" font-size="14">Check</text>',
                     '<text data-diagram-box="75 28 105 46">Check</text>'):
            with self.subTest(text=text):
                source = self.svg('<rect x="10" y="10" width="80" height="55"/>' + text +
                                  '<line x1="90" y1="55" x2="180" y2="55"/>', static=False)
                self.assertEqual(diagram_check.svg_check(source),
                                 ([(1, "R3", "error", "text 3 extends outside box 2")], 2, 1, True))

    def test_linked_labeled_cards_may_nest_and_partial_overlap_is_reported(self):
        cards = ('<rect x="10" y="10" width="80" height="55"/>'
                 '<text x="20" y="34" font-size="12">Sort</text>'
                 '<rect x="65" y="30" width="{}" height="26"/>'
                 '<text x="68" y="50" font-size="11">File</text>'
                 '<line x1="10" y1="85" x2="180" y2="85"/>')
        self.assertEqual(diagram_check.svg_check(self.svg(cards.format(24), static=False)), ([], 4, 1, True))
        self.assertEqual(diagram_check.svg_check(self.svg(cards.format(65), static=False)),
                         ([(1, "R4", "warn", "box 4 overlaps box 2")], 4, 1, True))

    def test_linked_mermaid_node_uses_its_own_html_label(self):
        source = self.svg('<g class="node"><rect x="10" y="10" width="80" height="50"/>'
                          '<foreignObject x="61" y="25" width="36" height="20">'
                          '<div xmlns="http://www.w3.org/1999/xhtml">File</div></foreignObject></g>'
                          '<g class="edgeLabel"><foreignObject x="35" y="62" width="70" height="15">'
                          '<div xmlns="http://www.w3.org/1999/xhtml">Submit</div></foreignObject></g>'
                          '<line x1="10" y1="85" x2="180" y2="85"/>', static=False)
        self.assertEqual(diagram_check.svg_check(source),
                         ([(1, "R3", "error", "text 4 extends outside box 3")], 3, 1, True))

    def test_linked_mermaid_gantt_section_band_allows_a_heading_between_rows(self):
        source = self.svg('<rect class="section section0" x="5" y="30" width="165" height="14"/>'
                          '<rect class="section section0" x="5" y="44" width="165" height="14"/>'
                          '<text class="sectionTitle" data-diagram-box="12 38 50 53">Review</text>'
                          '<line x1="10" y1="85" x2="180" y2="85"/>', static=False)
        source = source.replace("<svg ", '<svg aria-roledescription="gantt" ', 1)
        self.assertEqual(diagram_check.svg_check(source), ([], 3, 1, True))

    def test_linked_svg_allows_a_connector_label_near_a_card_edge(self):
        for text in ('<text x="83" y="45" font-size="14">Submit</text>',
                     '<g class="edgeLabel"><text x="83" y="27" font-size="14">Submit</text></g>'):
            with self.subTest(text=text):
                source = self.svg('<rect x="10" y="10" width="80" height="50"/>' + text +
                                  '<line x1="90" y1="50" x2="175" y2="50"/>', static=False)
                self.assertEqual(diagram_check.svg_check(source), ([], 2, 1, True))

        wide = self.svg('<rect x="10" y="10" width="80" height="50"/>'
                        '<text data-diagram-box="20 24 172 38">Review the account information</text>'
                        '<line x1="90" y1="42" x2="175" y2="42"/>', static=False)
        self.assertEqual(diagram_check.svg_check(wide),
                         ([(1, "R3", "error", "text 3 extends outside box 2")], 2, 1, True))

    def test_linked_svg_allows_text_beside_a_card_without_overlap(self):
        for text in ('<text x="100" y="40" font-size="14">42</text>',
                     '<text x="20" y="40" text-anchor="end" data-diagram-box="2 26 20 43">42</text>'):
            with self.subTest(text=text):
                source = self.svg('<rect x="20" y="10" width="80" height="50"/>' + text +
                                  '<line x1="10" y1="85" x2="175" y2="85"/>', static=False)
                self.assertEqual(diagram_check.svg_check(source), ([], 2, 1, True))

    def test_linked_svg_allows_vertical_labels_bars_and_explicit_text_metrics(self):
        for content in (
            '<rect x="15" y="9" width="32" height="76"/>'
            '<g writing-mode="vertical-rl"><text x="31" y="14" font-size="12">Watch lane</text></g>',
            '<rect x="57" y="10" width="10" height="67"/>'
            '<text x="62" y="45" text-anchor="middle" font-size="12">Approval message</text>',
            '<rect x="10" y="10" width="64" height="45"/>'
            '<text x="16" y="40" textLength="50" lengthAdjust="spacingAndGlyphs">A very long caption</text>',
            '<rect x="10" y="10" width="42" height="30"/>'
            '<g style="dominant-baseline:hanging"><text x="20" y="44">Label below icon</text></g>',
            '<rect x="10" y="10" width="75" height="20"/>'
            '<text x="20" y="20" font-size="14" dominant-baseline="middle">Ready</text>',
            '<rect x="10" y="12" width="75" height="30"/>'
            '<text x="3" y="18" dx="17" dy="6" font-size="14">Ready</text>',
            '<rect x="10" y="12" width="75" height="30"/>'
            '<text x="20" y="19" dy="0.35em 0" font-size="14">Ready</text>',
        ):
            with self.subTest(content=content):
                source = self.svg(content + '<line x1="10" y1="91" x2="180" y2="91"/>', static=False)
                self.assertEqual(diagram_check.svg_check(source), ([], 2, 1, True))

    def test_connector_svg_allows_narrow_text_and_cluster_headings(self):
        source = self.svg(
            '<rect x="10" y="10" width="74" height="36"/>'
            '<text x="18" y="32" font-size="14">illicit filling</text>'
            '<g class="cluster"><rect x="150" y="9" width="30" height="60"/>'
            '<text x="167" y="53" font-size="14" text-anchor="middle">Subgraph</text>'
            '<foreignObject x="130" y="58" width="60" height="12"/></g>'
            '<line x1="10" y1="85" x2="180" y2="85" stroke="black"/>', static=False)
        self.assertEqual(diagram_check.svg_check(source), ([], 5, 1, True))

    def test_measured_text_accepts_percentage_and_per_glyph_coordinates(self):
        for coordinate in ("30%", "30 42 51 59"):
            for connector in ('', '<line x1="90" y1="58" x2="180" y2="58"/>'):
                with self.subTest(coordinate=coordinate, linked=bool(connector)):
                    source = self.svg(
                        '<rect x="10" y="10" width="80" height="55"/>'
                        '<text x="{}" data-diagram-box="30 24 70 45"><tspan>Task</tspan></text>'
                        .format(coordinate) + connector, static=not connector)
                    self.assertEqual(diagram_check.svg_check(source), ([], 2, int(bool(connector)), True))


class LinkedCardOverlapTest(unittest.TestCase):
    payment = ('<rect x="100" y="60" width="140" height="60" fill="#eef" stroke="#333"/>'
               '<text x="170" y="98" font-size="14" text-anchor="middle">Payment</text>')
    connector = '<path d="M20 280 L580 280" fill="none" stroke="#333" data-diagram-edge="true"/>'

    def svg(self, body, connector=None):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 300">'
                '<rect width="600" height="300" fill="#fff"/>'
                + body + (self.connector if connector is None else connector) + '</svg>')

    def test_card_edge_badges_tabs_and_title_backing_pass(self):
        overlays = (
            ('number badge', '<rect x="90" y="50" width="22" height="22" rx="11" fill="#eef" stroke="#333"/>'
             '<text x="101" y="65" font-size="12" text-anchor="middle">1</text>'),
            ('NEW pill', '<rect x="150" y="50" width="44" height="20" rx="10" fill="#ffd"/>'
             '<text x="172" y="64" font-size="12" text-anchor="middle">NEW</text>'),
            ('count badge', '<rect x="222" y="66" width="40" height="20" rx="10" fill="#ffd"/>'
             '<text x="242" y="80" font-size="12" text-anchor="middle">99+</text>'),
            ('step tab', '<rect x="105" y="49" width="60" height="20" fill="#eef"/>'
             '<text x="135" y="63" font-size="12" text-anchor="middle">Step 1</text>'),
            ('optional tag', '<rect x="136" y="112" width="60" height="20" rx="4" fill="#ffd"/>'
             '<text x="166" y="126" font-size="12" text-anchor="middle">optional</text>'),
            ('icon tile', '<rect x="107" y="43" width="32" height="32" rx="4" fill="#eef"/>'
             '<text x="123" y="64" font-size="16" text-anchor="middle">i</text>'),
            ('group title backing', '<rect x="114" y="50" width="76" height="20" fill="#fff"/>'
             '<text x="152" y="64" font-size="12" text-anchor="middle">Accounts</text>'),
        )
        for label, overlay in overlays:
            with self.subTest(overlay=label):
                self.assertEqual(diagram_check.svg_check(self.svg(self.payment + overlay)), ([], 4, 1, True))

        badge = overlays[0][1]
        receipt = ('<g transform="translate(260)">'
                   + self.payment.replace("Payment", "Receipt") + badge.replace(">1<", ">2<") + '</g>')
        arrow = ('<defs><marker id="arrow" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8"'
                 ' refX="8" refY="4"><path d="M0 0 L8 4 L0 8 Z"/></marker></defs>'
                 '<path d="M240 90 H360" fill="none" stroke="#333" marker-end="url(#arrow)"/>')
        self.assertEqual(diagram_check.svg_check(self.svg(self.payment + badge + receipt, arrow)), ([], 8, 1, True))

    def test_overlaid_cards_keep_visible_labels(self):
        for label, overlay, expected in (
            ('stacked card', '<rect x="130" y="105" width="140" height="60" fill="#ffd"/>'
             '<text x="200" y="146" font-size="14" text-anchor="middle">Version 2</text>',
             [(1, "R4", "warn", "box 5 overlaps box 3")]),
            ('tooltip', '<rect x="204" y="42" width="110" height="41" rx="8" fill="#ffd"/>'
             '<text x="259" y="68" font-size="14" text-anchor="middle">Ready</text>',
             [(1, "R4", "warn", "box 3 overlaps box 5")]),
            ('phase column', '<g opacity=".25"><rect x="180" y="20" width="85" height="200" fill="#ccd"/>'
             '<text x="222" y="40" font-size="14" text-anchor="middle">Phase</text></g>',
             [(1, "R4", "warn", "box 3 overlaps box 6")]),
        ):
            with self.subTest(overlay=label):
                self.assertEqual(diagram_check.svg_check(self.svg(self.payment + overlay)), (expected, 4, 1, True))

    def test_a_later_opaque_rect_over_a_label_is_an_error(self):
        card, text = self.payment.split('<text', 1)
        for label in ('<text' + text, '<text data-diagram-box="145 87 195 99">Payment</text>'):
            for paint in ('fill="#fff"', 'style="fill:rgb(255,255,255);fill-opacity:100%"'):
                with self.subTest(label=label, paint=paint):
                    # The cover is smaller than a quarter of the card and has no label of its own.
                    cover = '<g {}><rect x="140" y="79" width="60" height="26" rx="7"/></g>'.format(paint)
                    self.assertEqual(diagram_check.svg_check(self.svg(card + label + cover)),
                                     ([(1, "R4", "error", "box 6 obscures text 4")], 3, 1, True))
                    self.assertEqual(diagram_check.svg_check(self.svg(card + cover + label)), ([], 3, 1, True))

        cover = ('<rect x="180" y="72" width="36" height="41" fill="#fff"/>'
                 '<text x="198" y="80" font-size="10" text-anchor="middle">2</text>')
        self.assertEqual(diagram_check.svg_check(self.svg(self.payment + cover)),
                         ([(1, "R4", "error", "box 5 obscures text 4")], 4, 1, True))

        card = ('<rect x="180" y="70" width="100" height="80" fill="#ffd"/>'
                '<text x="230" y="130" font-size="14" text-anchor="middle">Receipt</text>')
        self.assertEqual(diagram_check.svg_check(self.svg(self.payment + card)),
                         ([(1, "R4", "error", "box 5 obscures text 4")], 4, 1, True))

    def test_a_later_fill_can_obscure_text_without_a_card(self):
        text = '<text x="20" y="98" font-size="14">Payment service</text>'
        cover = '<rect x="40" y="70" width="200" height="60" fill="#fff"/>'
        self.assertEqual(diagram_check.svg_check(self.svg(text + cover)),
                         ([(1, "R4", "error", "box 4 obscures text 3")], 2, 1, True))

    def test_round_fills_can_obscure_a_label(self):
        for cover in ('<circle cx="170" cy="98" r="24" fill="#fff"/>',
                      '<rect x="140" y="79" width="60" height="26" rx="10%" fill="#fff"/>'):
            with self.subTest(cover=cover):
                self.assertEqual(diagram_check.svg_check(self.svg(self.payment + cover)),
                                 ([(1, "R4", "error", "box 5 obscures text 4")], 3, 1, True))

    def test_fills_that_keep_the_label_visible_do_not_obscure_text(self):
        card, _ = self.payment.split('<text', 1)
        text = '<text data-diagram-box="131 81 135 86">i</text>'
        for cover in (
            '<rect x="130" y="80" width="80" height="40" fill="none"/>',
            '<rect x="130" y="80" width="80" height="40" fill="#fff" fill-opacity=".5"/>',
            '<rect x="130" y="80" width="80" height="40" rx="30" ry="20" fill="#fff"/>',
            '<g style="mix-blend-mode:multiply"><rect x="130" y="80" width="80" height="40" fill="#ffd"/></g>',
        ):
            with self.subTest(cover=cover):
                self.assertEqual(diagram_check.svg_check(self.svg(card + text + cover)), ([], 3, 1, True))

    def test_subpixel_intrusion_does_not_obscure_text(self):
        card, _ = self.payment.split('<text', 1)
        text = '<text data-diagram-box="145 87 195 99">Payment</text>'
        for cover in ('<rect x="194.5" y="80" width="40" height="20" fill="#ffd"/>',
                      '<circle cx="209" cy="113" r="20" fill="#ffd"/>'):
            with self.subTest(cover=cover):
                self.assertEqual(diagram_check.svg_check(self.svg(card + text + cover)), ([], 3, 1, True))

    def test_measured_large_glyph_descender_obscured_below_the_baseline(self):
        card = '<rect x="120" y="40" width="300" height="160" fill="#eef" stroke="#333"/>'
        label = ('<text x="130" y="150" font-size="100" font-family="DejaVu Sans"'
                 ' data-diagram-box="130 57 253 171">Ág</text>')
        cover = '<rect x="200" y="163" width="60" height="10" fill="#335"/>'
        self.assertEqual(diagram_check.svg_check(self.svg(card + label + cover)),
                         ([(1, "R4", "error", "box 5 obscures text 4")], 3, 1, True))

    def test_measured_accent_and_descender_covers_at_each_baseline(self):
        card = '<rect x="120" y="40" width="300" height="230" fill="#eef" stroke="#333"/>'
        label = ('<text x="130" y="150" font-size="100" font-family="DejaVu Sans"'
                 ' dominant-baseline="{}" data-diagram-box="130 {} 261.89 {}">Ág</text>')
        for baseline, top, bottom, accent_y, descender_y in (
            ("auto", 57, 174, 57, 164),
            ("alphabetic", 57, 174, 57, 164),
            ("middle", 84.34, 201.34, 84, 191),
            ("central", 91.5, 208.5, 92, 199),
            ("hanging", 131.4, 248.4, 131, 238),
        ):
            for x, y in ((130, accent_y), (200, descender_y)):
                with self.subTest(baseline=baseline, cover_y=y):
                    cover = '<rect x="{}" y="{}" width="60" height="8" fill="#335"/>'.format(x, y)
                    self.assertEqual(diagram_check.svg_check(self.svg(card + label.format(baseline, top, bottom) + cover)),
                                     ([(1, "R4", "error", "box 5 obscures text 4")], 3, 1, True))

    def test_measured_box_is_kept_for_uncalibrated_ink(self):
        card = '<rect x="120" y="5" width="300" height="190" fill="#eef" stroke="#333"/>'
        label = ('<text x="130" y="150" font-size="100" font-family="{}"'
                 ' data-diagram-box="130 10 260 175">{}</text>')
        cover = '<rect x="130" y="10" width="60" height="14" fill="#335"/>'
        for family, text in (("DejaVu Sans", "A\u0302\u0301\u0302\u0301g"), ("Unmeasured Font", "Ág")):
            with self.subTest(family=family, text=text):
                self.assertEqual(diagram_check.svg_check(self.svg(card + label.format(family, text) + cover)),
                                 ([(1, "R4", "error", "box 5 obscures text 4")], 3, 1, True))

    def test_empty_space_in_a_measured_line_box_does_not_obscure_ink(self):
        card = '<rect x="280" y="100" width="200" height="100" fill="#eef" stroke="#333"/>'
        for coordinate, measured, covers in (
            ('y="150"', '296 131 359 155', (126, 143)),
            ('y="150"', '296 131 359 159', (153, 144)),
        ):
            with self.subTest(coordinate=coordinate, measured=measured):
                label = ('<text x="296" {} font-size="16" font-family="Noto Sans CJK KR"'
                         ' data-diagram-box="{}">결제 승인</text>').format(coordinate, measured)
                space = '<rect x="280" y="{}" width="200" height="8" fill="#335"/>'.format(covers[0])
                ink = '<rect x="320" y="{}" width="80" height="8" fill="#335"/>'.format(covers[1])
                self.assertEqual(diagram_check.svg_check(self.svg(card + label + space)), ([], 3, 1, True))
                self.assertEqual(diagram_check.svg_check(self.svg(card + label + ink)),
                                 ([(1, "R4", "error", "box 5 obscures text 4")], 3, 1, True))

        label = ('<g font-size="16" font-family="Noto Sans CJK KR">'
                 '<text x="296" y="150" data-diagram-box="296 131 359 155">'
                 '결제 승인</text></g>')
        cover = '<rect x="280" y="126" width="200" height="8" fill="#335"/>'
        self.assertEqual(diagram_check.svg_check(self.svg(card + label + cover)), ([], 3, 1, True))

    def test_measured_text_uses_ink_when_the_baselines_match(self):
        card = '<rect x="280" y="100" width="200" height="80" fill="#eef" stroke="#333"/>'
        label = ('<text x="296" y="141" dy="2px" font-size="16" font-family="Noto Sans CJK KR"'
                 ' dominant-baseline="middle" alignment-baseline="middle" baseline-shift="0"'
                 ' data-diagram-box="296 128 359 153">'
                 '결제 승인</text>')
        cover = '<rect x="280" y="123" width="200" height="8" fill="#335"/>'
        self.assertEqual(diagram_check.svg_check(self.svg(card + label + cover)), ([], 3, 1, True))

    def test_measured_text_keeps_its_full_box_with_unknown_font_size_or_baseline(self):
        card = '<rect x="280" y="100" width="200" height="80" fill="#eef" stroke="#333"/>'
        large = '<text x="296" y="150" {} data-diagram-box="296 128 393 156">결제 승인</text>'
        shorthand = large.format('style="font:600 24px sans-serif"')
        large_cover = '<rect x="280" y="107" width="200" height="30" fill="#ffd"/>'
        for label, cover in (
            (large.format(""), large_cover),
            (shorthand, large_cover),
            ('<g font-size="16">' + shorthand + '</g>', large_cover),
            ('<g style="font:600 24px sans-serif">' + large.format("") + '</g>', large_cover),
            ('<text x="296" y="135" font-size="16" font-family="Noto Sans CJK KR"'
             ' dominant-baseline="text-before-edge" data-diagram-box="296 135 359 159">결제 승인</text>',
             '<rect x="280" y="149" width="200" height="30" fill="#ffd"/>'),
            ('<text x="296" y="154" font-size="16" font-family="Noto Sans CJK KR"'
             ' dominant-baseline="text-after-edge" data-diagram-box="296 130 359 154">결제 승인</text>',
             '<rect x="280" y="126" width="200" height="10" fill="#ffd"/>'),
        ):
            with self.subTest(label=label):
                findings, count, connectors, complete = diagram_check.svg_check(self.svg(card + label + cover))
                self.assertEqual((count, connectors, complete), (3, 1, True))
                self.assertEqual([(rule, level) for _, rule, level, _ in findings], [("R4", "error")])
                self.assertIn("obscures text", findings[0][3])

    def test_measured_text_keeps_its_full_box_with_unhandled_svg_text_layout(self):
        card = '<rect x="280" y="100" width="200" height="145" fill="#eef" stroke="#333"/>'
        label = ('<text x="296" y="145" font-size="24" font-family="Noto Sans CJK KR"'
                 ' data-diagram-box="296 123.5 391 158.5" {}>{}</text>')
        plain = '결제 승인'
        lower_cover = '<rect x="280" y="147" width="200" height="30" fill="#ffd"/>'
        upper_cover = '<rect x="280" y="111" width="200" height="15" fill="#ffd"/>'
        cases = [
            (label.format('alignment-baseline="middle"', plain), lower_cover),
            (label.format('alignment-baseline="text-before-edge"', plain), lower_cover),
            (label.format('baseline-shift="6"', plain), upper_cover),
            ('<g style="baseline-shift: super">'+label.format('', plain)+'</g>', upper_cover),
            ('<g font-size-adjust="0.75">'+label.format('', plain)+'</g>', lower_cover),
            ('<g style="font:600 26px sans-serif">'+label.format('', plain)+'</g>', lower_cover),
            (label.format('rotate="15"', plain), lower_cover),
            (label.format('dy="0 8"', plain), lower_cover),
            (label.format('dy="10%"', plain), lower_cover),
            (label.format('textLength="90" lengthAdjust="spacingAndGlyphs"', plain), lower_cover),
            (label.format('', plain).replace(' y="145"', ''), lower_cover),
            (label.format('', plain).replace(' y="145"', ' y="160"'), upper_cover),
            (label.format('', '결제 <tspan dy="8">승인</tspan>'), lower_cover),
            (label.format('', '결제 <tspan rotate="12">승인</tspan>'), lower_cover),
            (label.format('', '결제 <tspan font-size="28">승인</tspan>'), lower_cover),
            (label.format('', '<textPath href="#path">결제 승인</textPath>'), lower_cover),
            ('<text x="310" y="128" font-size="24" writing-mode="vertical-rl"'
             ' data-diagram-box="296 123.5 331 218.5">결제 승인</text>',
             '<rect x="325" y="140" width="30" height="30" fill="#ffd"/>'),
        ]
        for style in ("vertical-align:super", "baseline-source:last", "font-variant-position:sub",
                      "font-variation-settings:'opsz' 32", "font-optical-sizing:none", "line-height:2",
                      "inline-size:80px", "shape-inside:circle(80px)", "white-space:pre-wrap",
                      "text-orientation:upright", "glyph-orientation-horizontal:90", "text-combine-upright:all",
                      "zoom:1.5", "rotate:15deg", "translate:0 5px", "scale:1.2"):
            cases.append((label.format('style="{}"'.format(style), plain), lower_cover))
        for label, cover in cases:
            with self.subTest(label=label):
                findings, count, connectors, complete = diagram_check.svg_check(self.svg(card + label + cover))
                self.assertEqual((count, connectors, complete), (3, 1, True))
                self.assertEqual([(rule, level) for _, rule, level, _ in findings], [("R4", "error")])
                self.assertIn("obscures text", findings[0][3])

    def test_unpainted_text_is_skipped_and_visible_strokes_are_checked(self):
        transparent = '<text x="120" y="98" font-size="14" {}>Hidden name</text>'
        cover = '<rect x="100" y="60" width="140" height="60" fill="#eef"/>'
        for label in (transparent.format('opacity="0"'),
                      transparent.format('fill="none"'),
                      transparent.format('fill="none" stroke="#333" stroke-opacity="0%"'),
                      transparent.format('fill="none" stroke="#333" stroke-width="0px"'),
                      transparent.format('style="fill-opacity: 0"'),
                      '<g style="opacity: 0%">' + transparent.format('opacity="1"') + '</g>',
                      '<g fill="none">' + transparent.format("") + '</g>',
                      '<text data-diagram-box="120 90 194 102" fill="#1110">Hidden name</text>'):
            with self.subTest(label=label):
                self.assertEqual(diagram_check.svg_check(self.svg(label + cover)), ([], 1, 1, True))
        for label in (transparent.format('fill="none" stroke="#333"'), transparent.format('opacity=".5"'),
                      '<g fill="none">' + transparent.format('fill="#333"') + '</g>'):
            with self.subTest(label=label):
                findings, bounds, connectors, complete = diagram_check.svg_check(self.svg(label + cover))
                self.assertEqual((bounds, connectors, complete), (2, 1, True))
                self.assertEqual([(rule, level) for _, rule, level, _ in findings], [("R4", "error")])

    def test_external_fill_from_stylesheet_is_not_assumed_opaque(self):
        body = ('<style>.focus{fill:none;stroke:red}</style>' + self.payment +
                '<rect class="focus" x="105" y="65" width="130" height="50"/>')
        findings, _, _, complete = diagram_check.svg_check(self.svg(body))
        self.assertFalse(complete)
        self.assertEqual([(rule, level) for _, rule, level, _ in findings], [("R1", "warn")])

    def test_clipping_is_checked_even_if_an_outline_is_painted_after_the_text(self):
        body = ('<rect x="70" y="48" width="300" height="140" fill="#fff"/>'
                '<text data-diagram-box="105 80 260 100">Payment authorization</text>'
                '<rect x="100" y="60" width="140" height="60" fill="none" stroke="#333"/>')
        self.assertEqual(diagram_check.svg_check(self.svg(body)),
                         ([(1, "R3", "error", "text 4 extends outside box 5")], 3, 1, True))


class CommandTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_exit_codes_lines_and_other_diagram_types(self):
        good = self.base / "good.mmd"
        good.write_text(example(), encoding="utf-8")
        page = self.base / "page.md"
        page.write_text("# Page\n\n```mermaid\nsequenceDiagram\n  A->>B: hi\n```\n\nText\n\n```mermaid\n" + HEADER
                        + '  A@{ shape: rect, label: "Embed" }:::proc\n```\n', encoding="utf-8")
        svg = self.base / "figure.svg"
        svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
        plain = self.base / "plain.md"
        plain.write_text("# No diagram", encoding="utf-8")
        sequence = self.base / "sequence.mmd"
        sequence.write_text("sequenceDiagram\n  A->>B: hi\n", encoding="utf-8")
        before = sorted(path.name for path in self.base.iterdir())

        result = run(good)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("good.mmd:1: 5 boxes, 4 lines, 0 findings", result.stdout.decode("utf-8"))
        self.assertIn("1 files: 1 checked, 0 not checked", result.stdout.decode("utf-8"))

        result = run(good, page)
        self.assertEqual(result.returncode, 1, result.stderr)
        out = result.stdout.decode("utf-8")
        self.assertIn("page.md:4: sequenceDiagram block, not checked", out)
        self.assertIn("page.md:11: 1 boxes, 0 lines, 2 findings", out)
        self.assertIn("page.md:22: G0 error:", out)
        self.assertIn("2 files: 1 checked, 1 not checked", out)

        result = run(good, svg, plain, sequence)
        self.assertEqual(result.returncode, 0)
        out = result.stdout.decode("utf-8")
        self.assertIn("figure.svg:1: R1 warn: no connectors were checked", out)
        self.assertIn("plain.md: not checked: no Mermaid block", out)
        self.assertIn("sequence.mmd:1: sequenceDiagram block, not checked", out)
        self.assertIn("4 files: 1 checked, 3 not checked", out)
        self.assertEqual(run("--require-check", good).returncode, 0)
        self.assertEqual(run("--require-check", svg).returncode, 1)
        self.assertEqual(run("--require-check", plain).returncode, 1)
        self.assertEqual(run("--require-check", sequence).returncode, 1)
        self.assertEqual(run("--require-check", self.base / "missing.svg").returncode, 2)

        result = run("-", stdin="﻿".encode("utf-8") + example().encode("utf-8"),
                     environment={key: value for key, value in os.environ.items() if key != "PYTHONIOENCODING"})
        self.assertEqual(result.returncode, 0, result.stderr)

        result = run(self.base / "missing.mmd", good)
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot read", result.stderr.decode("utf-8"))
        self.assertEqual(sorted(path.name for path in self.base.iterdir()), before)


class LinksTest(unittest.TestCase):
    def test_other_skills_hand_diagrams_to_this_one(self):
        for path in (SKILLS / "corthex" / "SKILL.md", SKILLS / "corthex-record" / "SKILL.md",
                     SKILLS / "corthex-study" / "references" / "structure.md",
                     SKILLS / "corthex-define" / "references" / "user-flow.md",
                     SKILLS / "corthex-uxui" / "SKILL.md"):
            with self.subTest(path=path.relative_to(SKILLS).as_posix()):
                self.assertIn("`corthex-diagram`", read_text(path))


if __name__ == "__main__":
    unittest.main()
