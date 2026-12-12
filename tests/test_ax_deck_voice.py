"""Regression tests for the corthex-ax deck and script-voice scripts (review findings 4, 8, 14-19, 25, 35, 36).

Standard library only; no browser, Node or media tools are needed.
"""

import contextlib
import csv
import importlib.util
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PLUGINS, read_text  # noqa: E402

SKILLS = PLUGINS / "corthex-ax" / "skills"
DECK = SKILLS / "corthex-ax-deck"
VOICE = SKILLS / "corthex-ax-script-voice"


def load(folder, script):
    path = folder / "scripts" / (script + ".py")
    spec = importlib.util.spec_from_file_location("axdv_%s" % script, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def png(width, height):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + b"\x00\x00\x00" * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


MP3_FRAME = struct.pack(">I", 0xFFFB9000) + b"\x00" * (417 - 4)  # MPEG-1 layer III, 128 kbit/s, 44.1 kHz


def write_wav(path, seconds, rate=8000):
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(b"\x00\x00" * int(seconds * rate))


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
        code = function(*args, **kwargs)
    return code, out.getvalue() + err.getvalue()


class Temp(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="ax-dv-"))
        self.addCleanup(shutil.rmtree, self.dir, True)


class SpecToDeckTest(Temp):
    """Finding 14: planned times, spoken lines apart from sources, silent and missing slides."""

    def test_example_round_trip_through_the_script_split(self):
        s2d = load(DECK, "spec_to_deck")
        split = load(VOICE, "split_script")
        slides = s2d.parse(read_text(DECK / "examples" / "slides-01-04.md"))
        self.assertEqual([s["time"] for s in slides], [20, 42, 30, 90])
        self.assertTrue(slides[1]["silent"])
        page = s2d.render(slides, "deck")
        self.assertEqual(len(re.findall(r'<section class="slide"[^>]* data-time="\d+"', page)), 4)
        self.assertIn('data-id="s2" data-time="42" data-silent="true"', page)
        deck = self.dir / "deck" / "index.html"
        deck.parent.mkdir()
        deck.write_text(page, encoding="utf-8")
        rows, over = split.run(deck, self.dir / "script")
        self.assertEqual([(r[1], r[2], r[5]) for r in rows],
                         [("s1", "spoken", 20.0), ("s2", "silent", 42.0), ("s3", "spoken", 30.0), ("s4", "spoken", 90.0)])
        self.assertEqual(over, [])
        s1 = read_text(self.dir / "script" / "s1.txt")
        self.assertTrue(s1.startswith("안녕하세요."))
        self.assertNotIn("근거", s1)
        self.assertNotIn("근거", read_text(self.dir / "script" / "s4.txt"))
        self.assertFalse((self.dir / "script" / "s2.txt").exists())
        check = load(DECK, "deck_check")
        self.assertEqual([f for f in check.check(deck, notes_required=True) if f[1] == "notes"], [])

    def test_missing_lines_are_marked_and_reported(self):
        s2d = load(DECK, "spec_to_deck")
        spec = ("### 1장 · 표지 (about 0:20)\n\n**가. 대사**\n\n- 대사: 안녕하세요, 시작하겠습니다.\n- 근거: 회의록\n\n"
                "### 2장 · 문제 (약 1분 30초)\n\n**다. 글자 배치**\n\n- 제목: 문제\n")
        slides = s2d.parse(spec)
        self.assertEqual([s["time"] for s in slides], [20, 90])
        self.assertEqual(slides[0]["talk"], ["안녕하세요, 시작하겠습니다."])
        self.assertEqual(slides[0]["evidence"], ["근거: 회의록"])
        page = s2d.render(slides, "deck")
        self.assertIn('data-missing="lines"', page)
        deck = self.dir / "index.html"
        deck.write_text(page, encoding="utf-8")
        check = load(DECK, "deck_check")
        notes = [f for f in check.check(deck, notes_required=True) if f[1] == "notes"]
        self.assertEqual(len(notes), 1)
        self.assertIn("s2", notes[0][2])
        split = load(VOICE, "split_script")
        code, output = quiet(split.main, [str(deck), "--out", str(self.dir / "script")])
        self.assertEqual(code, 1)
        self.assertIn("missing lines: s2", output)
        self.assertFalse((self.dir / "script" / "s2.txt").exists())

    def test_silent_slide_with_lines_is_an_error(self):
        s2d = load(DECK, "spec_to_deck")
        with self.assertRaises(s2d.SpecError):
            s2d.parse("### 1장 · 영상\n\n**가. 대사**\n\n- 대사: 없음\n  - 그래도 한 줄\n")


class DeckCheckTest(Temp):
    """Finding 15: resources in CSS, srcset, poster and SVG; exact font hosts; files inside the deck."""

    def deck(self, body, head=""):
        page = self.dir / "deck" / "index.html"
        page.parent.mkdir(exist_ok=True)
        page.write_text("<html><head>%s</head><body><section class=\"slide\" data-id=\"s1\" aria-label=\"one\">%s"
                        "<aside class=\"notes\">말</aside></section></body></html>" % (head, body), encoding="utf-8")
        return page

    def rules(self, page):
        return sorted((f[1], f[2].split(" ")[0]) for f in load(DECK, "deck_check").check(page, notes_required=True))

    def test_resources_outside_plain_attributes_are_checked(self):
        page = self.deck(
            '<div style="background:url(\'img/missing-inline.png\')"></div>'
            '<img srcset="img/a.png 1x, img/missing-2x.png 2x" alt="">'
            '<video poster="img/missing-poster.png"></video>'
            '<svg><image xlink:href="img/missing-svg.png"/></svg>',
            head="<style>.s{background:url(img/missing-style.png)} @import 'css/missing.css';</style>")
        (page.parent / "img").mkdir()
        (page.parent / "img" / "a.png").write_bytes(png(1, 1))
        missing = [m for rule, m in self.rules(page) if rule == "missing-file"]
        self.assertEqual(sorted(missing), sorted(["img/missing-inline.png", "img/missing-2x.png", "img/missing-poster.png",
                                                  "img/missing-svg.png", "img/missing-style.png", "css/missing.css"]))

    def test_font_hosts_are_matched_exactly_and_by_use(self):
        page = self.deck(
            "", head='<link rel="preconnect" href="https://fonts.gstatic.com">'
                     '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR">'
                     '<link rel="stylesheet" href="https://fonts.googleapis.com.evil.example/x.css">'
                     '<script src="https://fonts.googleapis.com/x.js"></script>'
                     '<style>@font-face{src:url(https://fonts.gstatic.com/s/x.woff2)}</style>'
                     '<a href="https://example.org/more">link</a>')
        findings = load(DECK, "deck_check").check(page, notes_required=True)
        external = [f[2].split(" ")[1].rstrip(";") for f in findings if f[1] == "external"]
        self.assertEqual(sorted(external), ["https://fonts.googleapis.com.evil.example/x.css", "https://fonts.googleapis.com/x.js"])

    def test_local_files_must_be_inside_the_deck_folder(self):
        page = self.deck('<img src="../outside.png" alt=""><img src="/abs.png" alt=""><video src="video"></video>')
        (self.dir / "outside.png").write_bytes(png(1, 1))
        (page.parent / "video").mkdir()
        rules = self.rules(page)
        self.assertIn(("outside", "../outside.png"), rules)
        self.assertIn(("outside", "/abs.png"), rules)
        self.assertIn(("missing-file", "video"), rules)

    def test_imports_of_every_form_and_srcset_candidates(self):
        """N7: @import with or without url() and quotes; srcset split by candidate, data: URLs kept whole."""
        dot = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgYGD4DwABBAEAwS2OUAAAAABJRU5ErkJggg=="
        (self.dir / "deck").mkdir(exist_ok=True)
        (self.dir / "deck" / "a.png").write_bytes(png(1, 1))
        page = self.deck('<img alt="" srcset="%s 1x, a.png 2x"><img alt="" srcset="a.png">' % dot,
                         head="<style>@import url(https://fonts.googleapis.com/css2?family=Pretendard);"
                              "@import url('https://fonts.googleapis.com/css2?family=A');"
                              "@import \"https://fonts.googleapis.com/css2?family=B\";</style>")
        self.assertEqual(self.rules(page), [])
        page = self.deck('<img alt="" srcset="b.png 1x, %s 2x">' % dot,
                         head="<style>@import url(https://cdn.example.org/x.css);</style>")
        self.assertEqual(self.rules(page), [("external", "loads"), ("missing-file", "b.png")])

    def test_linked_stylesheets_are_followed_inside_the_deck(self):
        """15: a local stylesheet's url() and local @import are resolved from its own folder."""
        folder = self.dir / "deck"
        (folder / "css" / "img").mkdir(parents=True)
        (folder / "css" / "img" / "ok.png").write_bytes(png(1, 1))
        (folder / "css" / "main.css").write_text(
            "@import 'parts.css';\n.a{background:url(img/ok.png)}\n.b{background:url(missing.png)}", encoding="utf-8")
        (folder / "css" / "parts.css").write_text(".c{background:url('../../outside.png')}\n"
                                                  ".d{background:url(https://cdn.example.org/x.png)}", encoding="utf-8")
        page = self.deck("", head='<link rel="stylesheet" href="css/main.css">')
        findings = load(DECK, "deck_check").check(page, notes_required=True)
        rules = sorted((f[1], f[2].split(" ")[0]) for f in findings)
        self.assertEqual(rules, [("external", "loads"), ("missing-file", "missing.png"), ("outside", "../../outside.png")])
        self.assertTrue(all("(in css/" in f[2] for f in findings))

    def test_a_step_without_a_value_is_a_finding(self):
        page = self.deck('<p data-step>one</p><p data-step="2">two</p>')
        findings = load(DECK, "deck_check").check(page)
        self.assertEqual([f[1] for f in findings], ["steps", "steps"])

    def test_cli_output_survives_a_non_utf8_console(self):
        """Finding 25: Korean findings print under a cp1252 console instead of crashing."""
        page = self.deck("<p>목업 화면</p>")
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        result = subprocess.run([sys.executable, str(DECK / "scripts" / "deck_check.py"), str(page)],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=60)
        self.assertEqual(result.returncode, 1, result.stderr.decode("utf-8", "replace"))
        self.assertIn("목업", result.stdout.decode("utf-8"))


class ExportPptxTest(Temp):
    """Finding 16: notes read with an HTML parser and matched one to one."""

    def shots(self, count):
        folder = self.dir / "shots"
        folder.mkdir()
        for index in range(1, count + 1):
            (folder / ("%02d.png" % index)).write_bytes(png(16, 9))
        return sorted(folder.iterdir())

    def test_notes_from_any_quoting(self):
        export = load(DECK, "export_pptx")
        deck = self.dir / "d.html"
        deck.write_text("<section class='slide'><aside class='notes'><p>Spoken line</p><p>둘째 줄</p></aside></section>"
                        "<section class=slide><aside class=notes>Two</aside></section>", encoding="utf-8")
        self.assertEqual(export.notes_from_deck(deck), ["Spoken line\n둘째 줄", "Two"])

    def test_notes_must_match_the_captures(self):
        export = load(DECK, "export_pptx")
        images = self.shots(2)
        out = self.dir / "deck.pptx"
        with self.assertRaises(export.ExportError):
            export.build(images, ["only one"], out)
        self.assertFalse(out.exists())
        listed = self.dir / "list.json"
        listed.write_text(json.dumps(["one"]), encoding="utf-8")
        with self.assertRaises(export.ExportError):
            export.notes_from_json(listed, images)
        keyed = self.dir / "keyed.json"
        keyed.write_text(json.dumps({"1": "one", "03.png": "stray"}), encoding="utf-8")
        with self.assertRaises(export.ExportError):
            export.notes_from_json(keyed, images)
        keyed.write_text(json.dumps({"1": "one", "2": "two"}), encoding="utf-8")
        self.assertEqual(export.notes_from_json(keyed, images), ["one", "two"])
        keyed.write_text(json.dumps({"01.png": "one", "02.png": "two"}), encoding="utf-8")
        self.assertEqual(export.notes_from_json(keyed, images), ["one", "two"])
        code, output = quiet(export.main, [str(self.dir / "shots"), "--out", str(out), "--notes", str(listed)])
        self.assertEqual(code, 2)
        self.assertFalse(out.exists())

    def test_keyed_notes_match_one_to_one(self):
        """N4: one key scheme, one note per capture, no key used twice."""
        export = load(DECK, "export_pptx")
        folder = self.dir / "shots"
        folder.mkdir()
        for name in ("2.png", "3.png"):
            (folder / name).write_bytes(png(16, 9))
        images = sorted(folder.iterdir())
        keyed = self.dir / "keyed.json"
        cases = [
            {"2": "only one"},                      # a number is a position: 1 is missing, 2 alone is not enough
            {"1": "one", "2": "two", "3": "three"},  # a position without a capture
            {"1": "one", "3.png": "three"},          # two key schemes
            {"2.png": "two", "2": "again", "3": "three"},
            {"2.png": "two", "3": "three", "3.png": "again"},  # all digits are positions; mixing names is an error
        ]
        for data in cases:
            with self.subTest(keys=sorted(data)):
                keyed.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaises(export.ExportError):
                    export.notes_from_json(keyed, images)
        keyed.write_text(json.dumps({"2.png": "two", "3.png": "three"}), encoding="utf-8")
        self.assertEqual(export.notes_from_json(keyed, images), ["two", "three"])
        folder2 = self.dir / "named"
        folder2.mkdir()
        for name in ("a.png", "a.jpg"):
            (folder2 / name).write_bytes(png(16, 9))
        keyed.write_text(json.dumps({"a": "shared"}), encoding="utf-8")
        with self.assertRaises(export.ExportError):  # one key matching two captures
            export.notes_from_json(keyed, sorted(folder2.iterdir()))
        keyed.write_text(json.dumps({"a.png": "", "a.jpg": "x"}), encoding="utf-8")
        with self.assertRaises(export.ExportError):  # an empty note
            export.notes_from_json(keyed, sorted(folder2.iterdir()))
        keyed.write_text(json.dumps({"a.png": None, "a.jpg": "x"}), encoding="utf-8")
        self.assertEqual(export.notes_from_json(keyed, sorted(folder2.iterdir())), ["x", None])

    def test_a_slide_without_notes_needs_data_silent(self):
        """16: with notes requested, a slide with no notes is an error unless it is marked silent."""
        export = load(DECK, "export_pptx")
        deck = self.dir / "d.html"
        deck.write_text("<section class=slide><aside class=notes>One</aside></section>"
                        "<section class=slide><p>video</p></section>", encoding="utf-8")
        with self.assertRaises(export.ExportError):
            export.notes_from_deck(deck)
        deck.write_text("<section class=slide><aside class=notes>One</aside></section>"
                        "<section class=slide data-silent><p>video</p></section>", encoding="utf-8")
        self.assertEqual(export.notes_from_deck(deck), ["One", None])
        images = self.shots(2)
        out = self.dir / "deck.pptx"
        self.assertEqual(export.build(images, export.notes_from_deck(deck), out), 2)

    def test_a_mode_is_required_and_no_notes_is_explicit(self):
        export = load(DECK, "export_pptx")
        self.shots(2)
        out = self.dir / "deck.pptx"
        with self.assertRaises(SystemExit):
            quiet(export.main, [str(self.dir / "shots"), "--out", str(out)])
        code, output = quiet(export.main, [str(self.dir / "shots"), "--out", str(out), "--no-notes"])
        self.assertEqual(code, 0)
        self.assertIn("no speaker notes", output)
        with zipfile.ZipFile(out) as archive:
            self.assertIn("ppt/slides/slide2.xml", archive.namelist())


class SplitScriptTest(Temp):
    """Findings 4, 8 and 17: ids, output folder, statuses and input checks before any write."""

    def deck(self, sections):
        path = self.dir / "deck.html"
        path.write_text("".join(sections), encoding="utf-8")
        return path

    def test_duplicate_and_colliding_ids_are_refused_before_writing(self):
        split = load(VOICE, "split_script")
        for ids in (("s1", "s1"), ("s1", "S1"), ("a b", "a_b")):
            with self.subTest(ids=ids):
                deck = self.deck(['<section class="slide" data-id="%s"><aside class="notes">말</aside></section>' % i for i in ids])
                out = self.dir / ("out-%s" % "-".join(i.replace(" ", "") for i in ids))
                with self.assertRaises(ValueError):
                    split.run(deck, out)
                self.assertFalse(out.exists())
        md = self.dir / "script.md"
        md.write_text("## s1\n첫째\n## s1\n둘째\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            split.run(md, self.dir / "md-out")

    def test_output_folder_must_be_new_or_empty(self):
        split = load(VOICE, "split_script")
        deck = self.deck(['<section class="slide" data-id="s1"><aside class="notes">말</aside></section>'])
        out = self.dir / "out"
        out.mkdir()
        (out / "s9.txt").write_text("stale", encoding="utf-8")
        with self.assertRaises(ValueError):
            split.run(deck, out)
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["s9.txt"])

    def test_rate_and_tolerance_are_checked_before_writing(self):
        split = load(VOICE, "split_script")
        deck = self.deck(['<section class="slide" data-id="s1"><aside class="notes">말</aside></section>'])
        for rate, tolerance in ((0, 10), (-5, 10), (float("nan"), 10), (300, -1)):
            with self.subTest(rate=rate, tolerance=tolerance):
                out = self.dir / "out"
                with self.assertRaises(ValueError):
                    split.run(deck, out, rate=rate, tolerance=tolerance)
                self.assertFalse(out.exists())

    def test_file_names_stay_inside_the_folder(self):
        split = load(VOICE, "split_script")
        deck = self.deck(['<section class="slide" data-id="../up"><aside class="notes">하나</aside></section>',
                          '<section class="slide" data-id="con"><aside class="notes">둘</aside></section>'])
        out = self.dir / "inner" / "out"
        split.run(deck, out)
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["_con.txt", "_up.txt", "timing.csv"])
        self.assertEqual(sorted(p.name for p in (self.dir / "inner").iterdir()), ["out"])

    def test_statuses_in_timing_csv(self):
        split = load(VOICE, "split_script")
        deck = self.deck([
            '<section class="slide" data-id="s1" data-time="1:30"><aside class="notes"><div class="talk-script">말</div>'
            '<p>근거: 회의록</p></aside></section>',
            '<section class="slide" data-id="s2" data-silent="true"><aside class="notes">(silent slide)</aside></section>',
            '<section class="slide" data-id="s3"><aside class="notes" data-missing="lines">(spoken lines missing)</aside></section>',
            '<section class="slide" data-id="s4"><aside class="notes"><p>근거: 자료만</p></aside></section>'])
        rows, _ = split.run(deck, self.dir / "out")
        self.assertEqual([(r[1], r[2]) for r in rows], [("s1", "spoken"), ("s2", "silent"), ("s3", "missing"), ("s4", "missing")])
        self.assertEqual(rows[0][5], 90.0)
        with open(self.dir / "out" / "timing.csv", encoding="utf-8", newline="") as handle:
            table = list(csv.DictReader(handle))
        self.assertEqual([r["status"] for r in table], ["spoken", "silent", "missing", "missing"])
        self.assertEqual(sorted(p.name for p in (self.dir / "out").iterdir()), ["s1.txt", "timing.csv"])
        md = self.dir / "script.md"
        md.write_text("## s1 [0:10]\n말 한 줄\n## s2 [0:42]\n(무음)\n", encoding="utf-8")
        rows, _ = split.run(md, self.dir / "md-out")
        self.assertEqual([r[2] for r in rows], ["spoken", "silent"])


class AudioCheckTest(Temp):
    """Finding 18: the audio files and the plan are reconciled both ways."""

    def plan(self, rows):
        path = self.dir / "timing.csv"
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["slide", "id", "status", "syllables", "estimated_seconds", "planned_seconds", "difference"])
            writer.writerows(rows)
        return path

    def test_missing_extra_duplicate_and_silent_files_fail(self):
        audio = load(VOICE, "audio_durations")
        folder = self.dir / "audio"
        folder.mkdir()
        plan = self.plan([[1, "s1", "spoken", 5, 1.0, 1, ""], [2, "s2", "spoken", 10, 2.0, 2, ""],
                          [3, "s3", "silent", 0, 0, 42, ""]])
        write_wav(folder / "s01.wav", 1)
        _, problems = audio.check(folder, plan)
        self.assertEqual([(k, n) for k, n, _ in problems], [("missing", "s2")])
        code, output = quiet(audio.main, ["check", str(folder), "--plan", str(plan)])
        self.assertEqual(code, 1)
        write_wav(folder / "s02.wav", 2)
        write_wav(folder / "s03.wav", 1)
        write_wav(folder / "s09.wav", 1)
        (folder / "s01.mp3").write_bytes(MP3_FRAME * 39)
        _, problems = audio.check(folder, plan)
        self.assertEqual(sorted((k, n) for k, n, _ in problems),
                         [("duplicate", "s1"), ("extra", "s03.wav"), ("extra", "s09.wav")])
        (folder / "s01.mp3").unlink()
        (folder / "s03.wav").unlink()
        (folder / "s09.wav").unlink()
        self.assertEqual(audio.check(folder, plan)[1], [])

    def test_a_slide_with_missing_lines_always_fails(self):
        """18: a row whose status is missing is a problem even when every spoken slide has audio."""
        audio = load(VOICE, "audio_durations")
        folder = self.dir / "audio"
        folder.mkdir()
        plan = self.plan([[1, "s1", "spoken", 5, 1.0, 1, ""], [2, "s2", "missing", 0, 0, 30, ""]])
        write_wav(folder / "s01.wav", 1)
        _, problems = audio.check(folder, plan)
        self.assertEqual([(k, n) for k, n, _ in problems], [("missing-lines", "s2")])
        code, _ = quiet(audio.main, ["check", str(folder), "--plan", str(plan)])
        self.assertEqual(code, 1)

    def test_off_plan_and_plan_without_status(self):
        audio = load(VOICE, "audio_durations")
        folder = self.dir / "audio"
        folder.mkdir()
        write_wav(folder / "s1.wav", 2)
        plan = self.dir / "plan.csv"
        plan.write_text("slide,id,planned_seconds\n1,s1,9\n", encoding="utf-8")
        _, problems = audio.check(folder, plan, tolerance=3, match_by="id")
        self.assertEqual([k for k, _, _ in problems], ["off-plan"])


class AudioInputTest(Temp):
    """Finding 19: complete frames, WAV data and cue bounds."""

    def test_truncated_audio_is_reported(self):
        audio = load(VOICE, "audio_durations")
        (self.dir / "cut.mp3").write_bytes(MP3_FRAME * 3 + MP3_FRAME[:100])
        with self.assertRaises(audio.AudioError):
            audio.mp3_seconds(self.dir / "cut.mp3")
        (self.dir / "header.mp3").write_bytes(MP3_FRAME[:4])
        with self.assertRaises(audio.AudioError):
            audio.mp3_seconds(self.dir / "header.mp3")
        write_wav(self.dir / "full.wav", 1)
        data = (self.dir / "full.wav").read_bytes()
        (self.dir / "cut.wav").write_bytes(data[:-4000])
        self.assertEqual(audio.wav_seconds(self.dir / "full.wav"), 1.0)
        with self.assertRaises(audio.AudioError):
            audio.wav_seconds(self.dir / "cut.wav")

    def test_cues_must_be_finite_ordered_and_within_the_video(self):
        audio = load(VOICE, "audio_durations")
        cues = self.dir / "cues.csv"
        for body, length in (("0,a,2\n7,b,1\n", 6.0), ("nan,a,2\n", 6.0), ("3,a,2\n1,b,1\n", 6.0),
                             ("0,a,-2\n", 6.0), ("0,a,inf\n", 6.0), ("0,a,1\n", 0.0)):
            with self.subTest(body=body, length=length):
                cues.write_text("cue_seconds,line,duration\n" + body, encoding="utf-8")
                with self.assertRaises(audio.AudioError):
                    audio.plan(cues, video_length=length)
        cues.write_text("cue_seconds,line,duration\n0,a,1\n", encoding="utf-8")
        with self.assertRaises(audio.AudioError):
            audio.plan(cues, video_length=6.0, lead=-0.1)
        self.assertTrue(math.isfinite(audio.plan(cues, video_length=6.0)[2]))


class TemplateTest(unittest.TestCase):
    """Findings 35 and 36, read statically from the template."""

    @classmethod
    def setUpClass(cls):
        cls.page = read_text(DECK / "assets" / "deck-template.html")

    def test_reduced_motion_keeps_the_blur_and_drops_movement(self):
        block = re.search(r"@media \(prefers-reduced-motion: reduce\)\{(.*?)\n\}", self.page, re.S).group(1)
        step_rule = re.search(r"\[data-step\],\[data-step\]\.in\{([^}]*)\}", block).group(1)
        self.assertIn("translate:none", step_rule)
        self.assertNotIn("filter", block)
        self.assertNotIn("opacity", step_rule)
        self.assertNotIn("transition:none", block)
        self.assertNotIn("animation:none", block)

    def test_highlights_lines_and_tables_work_nested_or_direct(self):
        self.assertIn(".in .glow,.glow.in{animation:glow", self.page)
        self.assertIn(".built .in .glow,.built .glow.in{animation:none", self.page)
        self.assertIn(".built [data-step]{transition:none}", self.page)

    def test_built_lines_do_not_redraw_on_back(self):
        """36: the built-state rule for lines comes after the drawing rule and outweighs it."""
        draw = self.page.index(".in .draw-path,.draw-path.in{stroke-dashoffset:0;transition:")
        built = self.page.index(".built .draw-path,.built .in .draw-path,.built .draw-path.in{transition:none}")
        self.assertLess(draw, built)
        self.assertNotIn(".built [data-step],.built .draw-path{", self.page)
        script = re.search(r"<script\b[^>]*>(.*?)</script\b[^>]*>", self.page, re.S | re.I).group(1)
        self.assertIn("path[data-step]", script)
        self.assertIn("table[data-step]", script)
        self.assertNotIn("prefers-reduced-motion", script)


if __name__ == "__main__":
    unittest.main()
