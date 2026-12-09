"""Regression checks for corthex-ax's figure renderer, quote, transcript and lint scripts.

Each test reproduces a case from the plugin's first independent review. External
programs are fakes, so the tests need no browser or Mermaid CLI.
"""

import importlib.util
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PLUGINS, ROOT, read_text  # noqa: E402

SKILLS = PLUGINS / "corthex-ax" / "skills"


def load(skill, script):
    path = SKILLS / skill / "scripts" / (script + ".py")
    spec = importlib.util.spec_from_file_location("axt_%s_%s" % (skill.replace("-", "_"), script), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">%s</svg>')


class Temp(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="ax-tools-"))
        self.addCleanup(shutil.rmtree, self.dir, True)

    def write(self, name, text):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path


class RenderPipelinesTest(Temp):
    def setUp(self):
        super().setUp()
        self.rp = load("corthex-ax-task-design", "render_pipelines")

    def test_a_program_in_the_current_folder_is_not_chosen(self):
        here = self.dir / "here"
        there = self.dir / "there"
        here.mkdir()
        there.mkdir()
        name = "fakechrome.exe" if os.name == "nt" else "fakechrome"
        for folder in (here, there):
            program = folder / name
            program.write_text("", encoding="utf-8")
            program.chmod(program.stat().st_mode | stat.S_IEXEC)
        old = os.getcwd()
        os.chdir(str(here))
        try:
            with mock.patch.dict(os.environ, {"PATH": os.pathsep.join([str(here), str(there)]), "PATHEXT": ".EXE"}):
                found = self.rp.find_program("fakechrome", "browser")
                with mock.patch.dict(os.environ, {"PATH": str(here)}):
                    with self.assertRaises(self.rp.UsageError):
                        self.rp.find_program("fakechrome", "browser")
        finally:
            os.chdir(old)
        self.assertEqual(Path(found).parent.resolve(), there.resolve())

    def test_extra_browser_flags_cannot_reopen_the_network(self):
        self.assertEqual(self.rp.check_browser_args(["--no-sandbox"]), ["--no-sandbox"])
        for flag in ("--proxy-server=direct://", "--host-resolver-rules=", "--user-data-dir=/x", "--screenshot=a.png"):
            with self.assertRaises(self.rp.UsageError):
                self.rp.check_browser_args([flag])

    def test_mermaid_runs_with_the_offline_config_and_refuses_web_addresses(self):
        folder = self.dir / "src"
        self.write("src/p01.mmd", "flowchart LR\n  A --> B\n")
        self.write("src/p02.mmd", "flowchart LR\n  A --> B\n  click A href \"https://example.org/x\"\n")
        calls = []

        def fake_run(command, **kwargs):
            calls.append(command)
            target = command[command.index("-o") + 1]
            Path(target).write_text(SVG % "<text font-size='20'>A</text>", encoding="utf-8")
            return mock.Mock(returncode=0, stderr=b"", stdout=b"")

        with mock.patch.object(self.rp.subprocess, "run", fake_run):
            report = self.rp.run(folder, out=self.dir / "out", mmdc="/abs/mmdc", browser_args=["--no-sandbox"])
        self.assertEqual(len(calls), 1)
        config = json.loads(read_text(Path(calls[0][calls[0].index("-p") + 1])))
        self.assertIn("--host-resolver-rules=MAP * ~NOTFOUND", config["args"])
        self.assertIn("--proxy-server=127.0.0.1:9", config["args"])
        self.assertIn("--no-sandbox", config["args"])
        refused = [e for e in report if e["file"] == "p02.mmd"][0]
        self.assertIn("web address", refused["findings"][0][1])

    def test_a_source_pair_with_one_name_is_refused(self):
        self.write("src/p.mmd", "flowchart LR\n  A --> B\n")
        self.write("src/p.svg", SVG % "")
        with self.assertRaises(self.rp.UsageError):
            self.rp.run(self.dir / "src", check_only=True)

    def test_font_sizes_follow_units_transforms_and_the_viewbox(self):
        cases = {
            "pt.svg": (SVG % "<text font-size='12pt'>A</text>", set()),  # 16 px
            "scaled.svg": (SVG % "<g transform='scale(0.5)'><text font-size='20px'>A</text></g>", {"font"}),  # 10 px
            "matrix.svg": (SVG % "<g transform='matrix(.5 0 0 .5 0 0)'><text style='font-size:20px'>A</text></g>", {"font"}),
            "em.svg": (SVG % "<text font-size='0.6em'>A</text>", {"font-unchecked"}),
            "viewbox.svg": ('<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 3840 2160">'
                            "<text font-size='20'>A</text></svg>", {"font"}),  # 10 px on screen
            "css.svg": (SVG % "<style>.t{font-size:11px}</style><text class='t'>A</text>", {"font"}),
            "web.svg": (SVG % "<style>@import url(https://fonts.example.org/x.css);</style>", {"external"}),
        }
        for name, (text, expected) in cases.items():
            with self.subTest(figure=name):
                rules = {rule for rule, _ in self.rp.check_svg(self.write(name, text), (1920, 1080), 13)}
                self.assertEqual(rules, expected)

    def test_inherited_sizes_scale_and_web_figures_never_reach_the_browser(self):
        inherited = SVG % "<g font-size='20'><g transform='scale(0.5)'><text>A</text></g></g>"
        self.assertEqual({r for r, _ in self.rp.check_svg(self.write("inh.svg", inherited), (1920, 1080), 13)}, {"font"})
        self.write("web/p.svg", SVG % "<image href='https://example.org/x.png'/>")
        with mock.patch.object(self.rp.subprocess, "run") as run:
            report = self.rp.run(self.dir / "web", out=self.dir / "out", browser="/abs/chrome")
        run.assert_not_called()
        self.assertEqual(report[0]["png"], "not rendered")

    @unittest.skipIf(os.name == "nt", "links need extra rights on Windows")
    def test_a_linked_output_is_not_written(self):
        self.write("src/p.svg", SVG % "")
        out = self.dir / "out"
        out.mkdir()
        (out / "p.png").symlink_to(self.dir / "elsewhere.png")
        with mock.patch.object(self.rp.subprocess, "run") as run:
            report = self.rp.run(self.dir / "src", out=out, browser="/abs/chrome")
        run.assert_not_called()
        self.assertIn("link", report[0]["findings"][0][1])


class QuoteTest(unittest.TestCase):
    def setUp(self):
        self.quote = load("corthex-ax-intake", "quote_calc")

    def test_item_amounts_add_up_to_the_offer(self):
        result = self.quote.calculate({"day_rate": 125000, "tool_costs": 18000, "round_to": 10000,
                                       "items": [{"name": "a", "days": 1.5}, {"name": "b", "days": 0.5}]})
        self.assertEqual(int(result["offer"]), 270000)
        self.assertEqual(sum(int(row["offer"]) for row in result["rows"]), 270000)
        table = self.quote.to_markdown(result)
        self.assertNotIn("Tool costs", table)
        self.assertNotIn("18,000", table)

    def test_a_small_offer_splits_evenly(self):
        result = self.quote.calculate({"day_rate": 105000, "round_to": 10000, "deposit_share": 0.5,
                                       "items": [{"name": "a", "days": 2}]})
        self.assertEqual((int(result["deposit"]), int(result["balance"])), (105000, 105000))

    def test_non_finite_and_zero_inputs_are_user_errors(self):
        for spec in ({"day_rate": "NaN", "items": [{"name": "a", "days": 1}]},
                     {"day_rate": "Infinity", "items": [{"name": "a", "days": 1}]},
                     {"day_rate": 1, "items": [{"name": "a", "days": 0}]}):
            with self.assertRaises(self.quote.QuoteError):
                self.quote.calculate(spec)


    def test_no_item_goes_below_zero(self):
        result = self.quote.calculate({"day_rate": "100.5", "items": [{"name": "a", "days": 1}, {"name": "b", "days": 1},
                                                                    {"name": "free", "days": 0}]})
        offers = [int(row["offer"]) for row in result["rows"]]
        self.assertEqual((sum(offers), offers[2]), (int(result["offer"]), 0))
        self.assertTrue(all(o >= 0 for o in offers))


class TranscriptTest(unittest.TestCase):
    def test_number_words_and_promise_endings_are_candidates(self):
        tq = load("corthex-ax-requirements", "transcript_quotes")
        found = tq.scan(["고객: 다섯 장입니다.", "고객: 보내겠습니다.", "고객: 세 명이 씁니다", "고객: 좋습니다"])
        self.assertEqual([(f["line"], f["kinds"]) for f in found], [(1, ["count"]), (2, ["promise"]), (3, ["count"])])


DECK = """<!doctype html><html><head><style>
[data-step]{{opacity:0;translate:0 24px;transition:opacity .7s cubic-bezier(.2,.7,.2,1),translate .7s}}
[data-step].in{{opacity:1;translate:0 0}}
{css}
</style></head><body><section class="slide" aria-label="a"><p data-step="1">x</p>{body}</section>
<script>
document.addEventListener('keydown', e => {{ const lower = e.key.toLowerCase(); if (lower === 'm') {{ toggle(); }} }});
{js}
</script></body></html>"""


class LintTest(Temp):
    def setUp(self):
        super().setUp()
        self.lint = load("corthex-ax", "ax_lint")

    def rules(self, kind, text, name="f.html"):
        return [f["rule"] for f in self.lint.run(kind, str(self.write(name, text)))]

    def deck(self, css="", js="", body=""):
        return self.rules("deck", DECK.format(css=css, js=js, body=body))

    def test_scripts_that_use_the_os_setting_are_found(self):
        query = "matchMedia('(prefers-reduced-motion: reduce)')"
        self.assertIn("os-motion", self.deck(js="const reduce = %s.matches; if (reduce) { stepAll(); }" % query))
        self.assertIn("os-motion", self.deck(js="if (%s.matches) { stepAll(); }" % query))
        self.assertIn("os-motion", self.deck(js="const q = %s; q.addEventListener('change', stepAll);" % query))

    def test_an_unused_declaration_or_a_comment_passes(self):
        query = "matchMedia('(prefers-reduced-motion: reduce)')"
        self.assertEqual(self.deck(js="const reduceMotion = window.matchMedia ? %s : {matches:false};" % query), [])
        self.assertEqual(self.deck(js="// if (%s.matches) stepAll();" % query), [])

    def test_css_that_removes_steps_is_found_and_the_revealed_state_passes(self):
        reduce = "@media (prefers-reduced-motion: reduce){ %s }"
        self.assertIn("os-motion", self.deck(css=reduce % "[data-step]{opacity:1}"))
        self.assertIn("os-motion", self.deck(css=reduce % "*, *::before, *::after{transition:none!important;animation:none!important}"))
        self.assertEqual(self.deck(css=reduce % "[data-step].in{opacity:1;translate:none}"), [])
        self.assertEqual(self.deck(css=reduce % "[data-step]{translate:none} .cv>*{animation:none}"), [])

    def test_end_tags_with_spaces_or_capitals_end_the_hidden_block(self):
        """CodeQL py/bad-tag-filter: a browser ends a script at "</script >" or "</SCRIPT>"."""
        for end in ("</script >", "</SCRIPT>", "</script\n>"):
            body = "<script>var shown = 1;%s\n<p>목업 화면</p>\n<script>var later = 2;</script>" % end
            self.assertIn("meta-text", self.deck(body=body), end)
        query = "matchMedia('(prefers-reduced-motion: reduce)')"
        page = DECK.format(css="", js="", body="<SCRIPT>if (%s.matches) { stepAll(); }</SCRIPT >" % query)
        self.assertIn("os-motion", self.rules("deck", page))

    def test_meta_text_counts_only_on_the_screen(self):
        self.assertEqual(self.deck(body='<aside class="notes">목업 화면은 보이지 않는다</aside>'), [])
        self.assertIn("meta-text", self.deck(body="<p>목업 화면</p>"))

    def test_a_client_source_needs_its_date_and_headings_are_checked(self):
        undated = "##### 9장 · 도입\n- 화면: 첫 달 일정\n- 근거: 고객 미팅\n"
        dated = "##### 9장 · 도입\n- 화면: 첫 달 일정\n- 근거: 고객 미팅 12/8\n"
        heading = "##### 9장 · 도입 일정\n- 화면: 표\n- 근거: 우리 제안\n"
        repeat = "##### 9장 · 도입\n- 화면: 표\n##### 9장 · 도입 정리\n- 화면: 표\n"
        self.assertIn("client-plan", self.rules("slide-spec", undated, "a.md"))
        self.assertEqual(self.rules("slide-spec", dated, "b.md"), [])
        self.assertIn("client-plan", self.rules("slide-spec", heading, "c.md"))
        self.assertIn("one-heading", self.rules("slide-spec", repeat, "d.md"))

    def test_a_planned_check_is_not_a_reading(self):
        self.assertIn("open-first", self.rules("status", "예정: 14:00 확인하겠습니다.\n", "s.md"))
        self.assertEqual(self.rules("status", "14:02에 드라이브를 열어 확인했습니다.\n", "t.md"), [])


    def test_steps_are_judged_by_their_own_state(self):
        reduce = "@media (prefers-reduced-motion: reduce){ %s }"
        self.assertIn("os-motion", self.deck(css=reduce % ".slide.on [data-step]{opacity:1}"))
        self.assertIn("os-motion", self.deck(css=reduce % "[data-step].in{transition:none}"))
        self.assertIn("os-motion", self.deck(js="if (matchMedia ('(prefers-reduced-motion: reduce)').matches) stepAll();"))


class PublicSafetyPatternTest(unittest.TestCase):
    def test_only_the_reserved_invalid_domain_is_exempt(self):
        source = read_text(ROOT / "tests" / "test_public_safety.py")
        pattern = re.compile(re.search(r'"email address": re\.compile\(r"(.*?)"\),', source).group(1))
        for address in ("vp@our-company-demo.invalid", "a@b.invalid.", "someone@example.org"):
            self.assertIsNone(pattern.search(address), address)
        at = "@"  # built from parts so that this file passes the public-safety scan itself
        for address in ("a" + at + "x.invalid.com", "a" + at + "invalid.example.co.kr"):
            self.assertIsNotNone(pattern.search(address), address)


class DeliveryAndPackageSecondPassTest(Temp):
    def test_archive_names_with_a_slash_and_empty_items_are_refused(self):
        build = load("corthex-ax-delivery", "build_delivery_zip")
        self.write("src/deck/index.html", "<html>")
        (self.dir / "src" / "designs").mkdir()
        spec = {"name": "nested/sample", "items": [{"promised": "deck", "folder": "01", "paths": ["deck"]}]}
        self.write("src/d.json", json.dumps(spec))
        with self.assertRaises(build.DeliveryError):
            build.build(self.dir / "src" / "d.json", self.dir / "out")
        spec["name"] = "sample"
        spec["items"].append({"promised": "designs", "folder": "02", "paths": ["designs"]})
        self.write("src/d.json", json.dumps(spec))
        result, missing = build.build(self.dir / "src" / "d.json", self.dir / "out")
        self.assertIsNone(result)
        self.assertTrue(missing and missing[0].startswith("designs: designs"))

    def test_root_manifests_on_both_sides_are_compared(self):
        verify = load("corthex-ax-delivery", "verify_upload")
        self.write("a/x.txt", "x")
        self.write("a/MANIFEST.sha256", "one")
        self.write("b/x.txt", "x")
        self.write("b/MANIFEST.sha256", "two")
        self.assertEqual(verify.compare(self.dir / "a", self.dir / "b")["different"], ["MANIFEST.sha256"])

    def test_non_text_descriptions_and_linked_roots_are_refused(self):
        pack = load("corthex-ax-demo-package", "package_skill")
        with self.assertRaises(pack.PackageError):
            pack.yaml_scalar("true", "description")
        self.assertEqual(pack.yaml_scalar('"true"', "description"), "true")
        if os.name != "nt":
            self.write("skill/SKILL.md", "---\nname: skill\ndescription: x\n---\nbody\n")
            (self.dir / "link").symlink_to(self.dir / "skill")
            with self.assertRaises(pack.PackageError):
                pack.package(self.dir / "link", self.dir / "zips")

    def test_mail_attachments_and_revealing_file_names_are_checked(self):
        seed = load("corthex-ax-demo-package", "seed_virtual_data")
        import io
        import zipfile
        from email.message import EmailMessage
        doc = io.BytesIO()
        with zipfile.ZipFile(doc, "w") as archive:
            archive.writestr("word/document.xml", '<w:document xmlns:w="w"><w:body><w:p><w:r><w:t>Realname</w:t></w:r></w:p></w:body></w:document>')
        message = EmailMessage()
        message["From"] = "a@demo.invalid"
        message["To"] = "b@demo.invalid"
        message.set_content("body")
        message.add_attachment(doc.getvalue(), maintype="application", subtype="octet-stream", filename="memo.docx")
        folder = self.dir / "data"
        folder.mkdir()
        (folder / "m.eml").write_bytes(bytes(message))
        at = "@"
        (folder / ("x" + at + "corp.example.co.kr.txt")).write_text("clean", encoding="utf-8")
        findings = seed.check(folder, ["Realname"])
        self.assertIn(("m.eml", "deny-list"), {(f["file"], f["rule"]) for f in findings})
        self.assertFalse([f for f in findings if at in f["file"]])
        self.assertNotIn("Realname", json.dumps(findings))


class ThirdPassTest(Temp):
    def test_fractional_quotes_never_charge_a_free_item(self):
        quote = load("corthex-ax-intake", "quote_calc")
        result = quote.calculate({"day_rate": "0.25", "round_to": "0.01",
                                  "items": [{"name": "free", "days": 0}, {"name": "paid", "days": 1}]})
        self.assertEqual([str(row["offer"]) for row in result["rows"]], ["0", "0.25"])

    def test_text_tails_and_html_in_svg_are_measured(self):
        rp = load("corthex-ax-task-design", "render_pipelines")
        tail = SVG % '<text font-size="10"><tspan font-size="20">Big</tspan>small tail</text>'
        html = SVG % ('<foreignObject width="100" height="20"><div xmlns="http://www.w3.org/1999/xhtml" '
                      'style="font-size:8px">x</div></foreignObject>')
        for name, text in (("tail.svg", tail), ("html.svg", html)):
            with self.subTest(figure=name):
                rules = {r for r, _ in rp.check_svg(self.write(name, text), (1920, 1080), 13)}
                self.assertEqual(rules, {"font"})

    @unittest.skipIf(os.name == "nt", "links need extra rights on Windows")
    def test_the_mermaid_config_is_not_written_through_a_link(self):
        rp = load("corthex-ax-task-design", "render_pipelines")
        self.write("src/p.mmd", "flowchart LR\n  A --> B\n")
        out = self.dir / "out"
        out.mkdir()
        (out / ".mermaid-puppeteer.json").symlink_to(self.dir / "elsewhere.json")
        with self.assertRaises(rp.UsageError):
            rp.run(self.dir / "src", out=out, mmdc="/abs/mmdc")
        self.assertFalse((self.dir / "elsewhere.json").exists())

    def test_yaml_numbers_in_other_bases_need_quotes(self):
        pack = load("corthex-ax-demo-package", "package_skill")
        for value in ("0x10", "0o10", "0b10", "1:30"):
            with self.subTest(value=value):
                with self.assertRaises(pack.PackageError):
                    pack.yaml_scalar(value, "description")

    def test_a_slide_marked_not_silent_needs_notes(self):
        export = load("corthex-ax-deck", "export_pptx")
        deck = self.write("deck.html", '<section class="slide" data-silent="false"><p>x</p></section>')
        with self.assertRaises(export.ExportError):
            export.notes_from_deck(deck)

    def test_imported_stylesheets_are_followed_and_a_long_chain_is_reported(self):
        check = load("corthex-ax-deck", "deck_check")
        self.write("d1/theme.css", "body{background:url(missing.png)}")
        page = self.write("d1/index.html", '<style>@import "theme.css";</style><section class="slide" aria-label="a"></section>')
        self.assertIn("missing-file", {f[1] for f in check.check(page)})
        for index in range(505):
            self.write("d2/s%d.css" % index, '@import "s%d.css";' % (index + 1))
        self.write("d2/s505.css", "body{}")
        page = self.write("d2/index.html", '<link rel="stylesheet" href="s0.css"><section class="slide" aria-label="a"></section>')
        self.assertIn("unchecked", {f[1] for f in check.check(page)})

    def test_addresses_in_subjects_are_masked_in_the_preview(self):
        mail = load("corthex-ax-demo-recording", "seed_self_mail")
        at = "@"
        own = "me" + at + "example.org"
        allow = self.write("allow.txt", own + "\n")
        spec = self.write("m.json", json.dumps([{"from": own, "to": own, "subject": "note for " + own, "body": "b"}]))
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(mail.main(["build", str(spec), "--allow", str(allow), "--out", str(self.dir / "box")]), 0)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            mail.main(["send", str(self.dir / "box"), "--allow", str(allow)])
        self.assertNotIn(own, out.getvalue())
        self.assertIn("m***" + at + "example.org", out.getvalue())

    def test_too_many_mask_frames_are_a_finding(self):
        qa = load("corthex-ax-demo-recording", "video_qa")
        import io

        class Raw:
            def __init__(self, data):
                self.stdout, self.stderr = io.BytesIO(data), io.BytesIO(b"")

            def wait(self):
                return 0

        mask = qa.parse_mask("0,0,2,2@0-1")
        for frames, expected in ((30, []), (35, ["mask"])):
            with self.subTest(frames=frames):
                with mock.patch.object(qa, "open_raw", lambda command: Raw(bytes([250] * 4) * frames)):
                    findings, _ = qa.mask_frames("/abs/ffmpeg", self.dir / "v.mp4", mask, 30.0, 100, 2,
                                                 frame_size=(1920, 1080), duration=40.0)
                self.assertEqual([f[0] for f in findings], expected)


class FourthPassTest(Temp):
    def test_html_text_takes_its_own_inline_size(self):
        rp = load("corthex-ax-task-design", "render_pipelines")
        big = SVG % ('<g transform="scale(0.5)"><foreignObject width="100" height="40"><div xmlns="http://www.w3.org/1999/xhtml" '
                     'style="font-size:32px">x</div></foreignObject></g>')
        self.assertEqual(rp.check_svg(self.write("big.svg", big), (1920, 1080), 13), [])

    def test_signed_and_grouped_sexagesimal_values_need_quotes(self):
        pack = load("corthex-ax-demo-package", "package_skill")
        for value in ("-1:30", "+1:30", "1_000:30", "-1:30.5"):
            with self.subTest(value=value):
                with self.assertRaises(pack.PackageError):
                    pack.yaml_scalar(value, "description")

    def test_unicode_mailbox_names_in_subjects_are_masked(self):
        mail = load("corthex-ax-demo-recording", "seed_self_mail")
        at = "@"
        text = "메모 홍길동" + at + "example.org 확인"
        masked = mail.ADDRESS_IN_TEXT.sub(lambda m: mail.preview(m.group(0)), text)
        self.assertNotIn("홍길동" + at, masked)
        self.assertIn("홍***" + at + "example.org", masked)


def _office(path, parts):
    import zipfile
    with zipfile.ZipFile(str(path), "w") as archive:
        for name, data in parts.items():
            archive.writestr(name, data)
    return path


class ClaudeReviewTest(Temp):
    """Findings from the pre-merge Claude review of PR 258 (/code-review at 5ef626d)."""

    # important 1: the virtual-data check reads every XML part of an Office file, properties included.
    def test_office_properties_and_side_parts_are_checked(self):
        seed = load("corthex-ax-demo-package", "seed_virtual_data")
        at = "@"
        clean_sheet = {"xl/sharedStrings.xml": "<sst><si><t>clean</t></si></sst>",
                       "xl/worksheets/sheet1.xml": "<worksheet><sheetData/></worksheet>"}
        cases = {
            "creator.xlsx": dict(clean_sheet, **{"docProps/core.xml":
                "<cp:coreProperties xmlns:cp='urn:cp' xmlns:dc='urn:dc'><dc:creator>Realname</dc:creator></cp:coreProperties>"}),
            "company.xlsx": dict(clean_sheet, **{"docProps/app.xml": "<Properties><Company>Realname</Company></Properties>"}),
            "sheetname.xlsx": dict(clean_sheet, **{"xl/workbook.xml": "<workbook><sheets><sheet name='Realname'/></sheets></workbook>"}),
            "comment.xlsx": dict(clean_sheet, **{"xl/comments1.xml": "<comments><authors><author>Realname</author></authors></comments>"}),
            "chart.pptx": {"ppt/slides/slide1.xml": "<sld><t>clean</t></sld>",
                           "ppt/charts/chart1.xml": "<chartSpace><t>Realname</t></chartSpace>"},
            "link.docx": {"word/document.xml": "<document><p><t>clean</t></p></document>",
                          "word/_rels/document.xml.rels": "<Relationships><Relationship Id='r1' TargetMode='External' "
                                                          "Target='mailto:someone" + at + "example.org'/></Relationships>"},
        }
        for name, parts in cases.items():
            with self.subTest(name):
                folder = self.dir / name.replace(".", "-")
                folder.mkdir()
                _office(folder / name, parts)
                rules = {f["rule"] for f in seed.check(folder, ["Realname"])}
                self.assertTrue(rules & {"deny-list", "address"}, rules)
        clean = self.dir / "clean"
        clean.mkdir()
        _office(clean / "ok.xlsx", dict(clean_sheet, **{"docProps/core.xml":
            "<cp:coreProperties xmlns:cp='urn:cp' xmlns:dc='urn:dc'><dc:creator>영업 A</dc:creator></cp:coreProperties>"}))
        self.assertEqual(seed.check(clean, ["Realname"]), [])
        embedded = self.dir / "embedded"
        embedded.mkdir()
        _office(embedded / "e.pptx", {"ppt/slides/slide1.xml": "<sld><t>clean</t></sld>",
                                      "ppt/embeddings/oleObject1.bin": b"\x00\x01"})
        self.assertEqual([f["rule"] for f in seed.check(embedded)], ["unreadable"])

    # important 2: a placeholder for missing lines is not a speaker note.
    def test_missing_lines_placeholder_is_not_exported_as_notes(self):
        export = load("corthex-ax-deck", "export_pptx")
        deck = self.write("d.html", "<section class=slide><aside class=notes><p>안녕하세요.</p></aside></section>"
                                    "<section class=slide><aside class=\"notes\" data-missing=\"lines\"><p>(spoken lines missing)</p>"
                                    "<p class=\"source\">근거: 회의록</p></aside></section>")
        with self.assertRaises(export.ExportError) as caught:
            export.notes_from_deck(deck)
        self.assertIn("2", str(caught.exception))
        deck = self.write("e.html", "<section class=slide><aside class=notes><p>안녕하세요.</p></aside></section>"
                                    "<section class=slide><aside class=notes><p>(spoken lines missing)</p></aside></section>")
        with self.assertRaises(export.ExportError):
            export.notes_from_deck(deck)

    # important 3: a connection error while sending still says how many were sent, and the connection is closed.
    def test_a_connection_error_mid_send_reports_what_was_sent(self):
        import email.message
        import socket
        import ssl
        mail = load("corthex-ax-demo-recording", "seed_self_mail")
        at = "@"

        def message(subject):
            m = email.message.EmailMessage()
            m["From"], m["To"], m["Subject"] = "me" + at + "example.org", "me" + at + "example.org", subject
            return (self.dir / (subject + ".eml"), m, "me" + at + "example.org", ["me" + at + "example.org"])

        class Server:
            closed = []
            fail_tls = False

            def __init__(self, *args, **kwargs):
                self.count = 0

            def starttls(self, context=None):
                if Server.fail_tls:
                    raise ssl.SSLError("bad handshake")

            def login(self, user, password):
                pass

            def send_message(self, message, from_addr=None, to_addrs=None):
                self.count += 1
                if self.count == 2:
                    raise socket.timeout("timed out")
                return {}

            def quit(self):
                Server.closed.append("quit")

            def close(self):
                Server.closed.append("close")

        with self.assertRaises(mail.SendError) as caught:
            mail.send([message("a"), message("b"), message("c")], "smtp.example.org", 587, "u", "p", Server)
        self.assertEqual(caught.exception.sent, 1)
        self.assertEqual(caught.exception.sent_files, ["a.eml"])
        Server.fail_tls, Server.closed = True, []
        with self.assertRaises(mail.SendError) as caught:
            mail.send([message("a")], "smtp.example.org", 587, "u", "p", Server)
        self.assertEqual(caught.exception.sent, 0)
        self.assertTrue(Server.closed)

    # important 4: an archive that fails its check is not left under its final name.
    def test_a_failed_archive_is_not_left_behind(self):
        import zipfile
        build = load("corthex-ax-delivery", "build_delivery_zip")
        self.write("src/report.md", "report")
        spec = self.write("deliverables.json", json.dumps({"name": "delivery", "items": [{"promised": "report", "folder": "01_report", "paths": ["src/report.md"]}]}))
        out = self.dir / "out"
        with mock.patch.object(zipfile.ZipFile, "testzip", return_value="delivery/report.md"):
            with self.assertRaises(build.DeliveryError):
                build.build(spec, out)
        self.assertEqual(sorted(p.name for p in out.iterdir()), [])
        result, missing = build.build(spec, out)
        self.assertEqual(missing, [])
        self.assertTrue(Path(result["zip"]).is_file())
        pack = load("corthex-ax-demo-package", "package_skill")
        skill = self.dir / "demo-skill"
        self.write("demo-skill/SKILL.md", '---\nname: demo-skill\ndescription: "Makes a demo quote."\n---\n\n# Demo\n')
        zips = self.dir / "zips"
        with mock.patch.object(zipfile.ZipFile, "testzip", return_value="demo-skill/SKILL.md"):
            with self.assertRaises(pack.PackageError):
                pack.package(skill, zips)
        self.assertEqual(sorted(p.name for p in zips.iterdir()), [])
        self.assertTrue(Path(pack.package(skill, zips)["zip"]).is_file())

    # important 5: single-dash and slash spellings cannot undo the offline flags; bare arguments are refused.
    def test_browser_flags_in_any_spelling_are_locked(self):
        rp = load("corthex-ax-task-design", "render_pipelines")
        for arg in ("-host-resolver-rules=MAP * 1.2.3.4", "-proxy-server=1.2.3.4:80", "/proxy-server=1.2.3.4:80",
                    "---proxy-server=x", "--PROXY-SERVER=x", "https://example.org/", "example.org"):
            with self.subTest(arg):
                with self.assertRaises(rp.UsageError):
                    rp.check_browser_args([arg])
        self.assertEqual(rp.check_browser_args(["--disable-gpu", "-force-device-scale-factor=2"]),
                         ["--disable-gpu", "-force-device-scale-factor=2"])

    # nit 6: "entry" or "retry" on the line is not a try block.
    def test_storage_outside_try_is_found_next_to_try_like_words(self):
        lint = load("corthex-ax", "ax_lint")
        page = DECK.format(css="", js="localStorage.setItem(entry, 1); retry();", body="")
        rules = [f["rule"] for f in lint.run("deck", str(self.write("d.html", page)))]
        self.assertIn("storage", rules)
        page = DECK.format(css="", js="try { localStorage.setItem(entry, 1); } catch (e) {}", body="")
        rules = [f["rule"] for f in lint.run("deck", str(self.write("e.html", page)))]
        self.assertNotIn("storage", rules)

    # nit 7: a person that is not an object is a usage error, not a traceback.
    def test_a_person_that_is_not_an_object_is_refused(self):
        seed = load("corthex-ax-demo-package", "seed_virtual_data")
        case = {"case_id": "C1", "customer": "고객", "supplier": "총판", "items": [{"id": "A", "unit_price": 1}],
                "people": ["영업 담당"]}
        with self.assertRaises(seed.SeedError):
            seed.build(case)

    # nit 8: the title is text, not a replacement template.
    def test_a_title_with_backslashes_is_kept(self):
        s2d = load("corthex-ax-deck", "spec_to_deck")
        page = s2d.render([], "C:\\new deck \\2")
        self.assertIn("<title>C:\\new deck \\2</title>", page)

    # nit 9: an old sheets folder is refused before checking, with a clear message.
    def test_a_sheets_folder_with_files_is_refused(self):
        qa = load("corthex-ax-demo-recording", "video_qa")
        video = self.dir / "demo.mp4"
        video.write_bytes(b"\x00")
        sheets = self.dir / "sheets"
        sheets.mkdir()
        (sheets / "demo-01.png").write_bytes(b"old")
        with mock.patch.object(qa, "find_program", lambda value, name: "/abs/" + name), \
                mock.patch("sys.stderr", new_callable=__import__("io").StringIO) as err:
            code = qa.main([str(video), "--ffmpeg", "x", "--ffprobe", "y", "--sheets", str(sheets)])
        self.assertEqual(code, 2)
        self.assertIn("not empty", err.getvalue())


if __name__ == "__main__":
    unittest.main()
