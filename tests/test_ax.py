"""Checks the corthex-ax plugin: its scripts on small fixtures, its eval cases, agents and commands.

External programs (browser, Mermaid CLI, FFmpeg, OBS, SMTP) are replaced by fakes, so these
tests run on Windows, macOS and Linux without them.
"""

import ast
import contextlib
import importlib.util
import io
import json
import shutil
import struct
import sys
import tempfile
import unittest
import wave
import zipfile
import zlib
from pathlib import Path
from unittest import mock
from xml.dom import minidom

sys.path.insert(0, str(Path(__file__).resolve().parent))  # also lets `python -m unittest tests.test_ax` run from the root
from _common import PLUGINS, load_json, read_text, split_frontmatter  # noqa: E402

AX = PLUGINS / "corthex-ax"
SKILLS = AX / "skills"
STDLIB_EXTRA = {"__future__"}


def load(skill, script):
    path = SKILLS / skill / "scripts" / (script + ".py")
    spec = importlib.util.spec_from_file_location("ax_%s_%s" % (skill.replace("-", "_"), script), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def png(width, height):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + b"\x00\x00\x00" * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
        code = function(*args, **kwargs)
    return code, out.getvalue()


class Temp(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="ax-test-"))
        self.addCleanup(shutil.rmtree, self.dir, True)


class PluginShapeTest(unittest.TestCase):
    def test_skills_agents_commands_and_evals_are_present(self):
        skills = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
        self.assertEqual(skills, {
            "corthex-ax", "corthex-ax-intake", "corthex-ax-requirements", "corthex-ax-task-design",
            "corthex-ax-demo-package", "corthex-ax-deck", "corthex-ax-script-voice",
            "corthex-ax-demo-recording", "corthex-ax-delivery",
        })
        for folder in ("agents", "commands"):
            files = sorted((AX / folder).glob("*.md"))
            self.assertTrue(files, folder)
            for path in files:
                with self.subTest(file=path.name):
                    fields, body = split_frontmatter(read_text(path))
                    self.assertTrue(fields.get("description", "").strip())
                    self.assertTrue(body.strip())
                    if folder == "agents":
                        self.assertEqual(fields.get("name"), path.stem)

    def test_scripts_use_the_standard_library_only(self):
        names = getattr(sys, "stdlib_module_names", None)
        if not names:
            self.skipTest("sys.stdlib_module_names needs Python 3.10")
        allowed = set(names) | STDLIB_EXTRA
        for path in sorted(SKILLS.glob("*/scripts/*.py")):
            tree = ast.parse(read_text(path))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module]
                for name in names:
                    with self.subTest(script=path.name, module=name):
                        self.assertIn(name.split(".")[0], allowed)

    def test_every_script_documents_its_use(self):
        for path in sorted(SKILLS.glob("*/scripts/*.py")):
            with self.subTest(script=path.name):
                tree = ast.parse(read_text(path))
                self.assertTrue((ast.get_docstring(tree) or "").strip())
                self.assertTrue(read_text(path).startswith("#!/usr/bin/env python3"))


class PresentationGateTest(unittest.TestCase):
    def test_spoken_lines_set_the_message_before_screens(self):
        entry = read_text(SKILLS / "corthex-ax/SKILL.md")
        self.assertIn("The lines decide what each slide must convey before anyone decides how it looks", entry)
        self.assertIn("Write the spoken lines for every slide first, then the screen spec, then build", entry)
        self.assertIn("the lines against the checked screens before narration", entry)
        self.assertIn("edited picture and lines before any requested voice-over", entry)

    def test_final_lines_are_personally_agreed_before_any_audio(self):
        voice = read_text(SKILLS / "corthex-ax-script-voice/SKILL.md")
        order = ["2. **Time it.**", "3. **Check the lines against the screens with the user.**",
                 "4. **Choose the voice with the user.**", "5. **Make the audio**",
                 "6. **Check the audio.**", "7. **Fit voice-overs to demo videos.**", "8. Gate:"]
        positions = [voice.index(item) for item in order]
        self.assertEqual(positions, sorted(positions))
        gate = voice[positions[1]:positions[2]]
        for phrase in ("each final screen with its polished line", "before any audio is made",
                       "the user's words and time", "exact reviewed revision",
                       "Even unchanged lines need this agreement", "no paid scratch narration or generated voice samples"):
            self.assertIn(phrase, gate)
        self.assertIn("from the revision agreed in step 3", voice)
        self.assertIn("renewing the line agreement and making the affected audio again", voice)
        refs = read_text(SKILLS / "corthex-ax-script-voice/references/voice.md")
        self.assertIn("Before generating a voice sample or line, require the user's recorded agreement", refs)

    def test_deck_recording_and_worker_handoffs_keep_the_voice_gate(self):
        deck = read_text(SKILLS / "corthex-ax-deck/SKILL.md")
        self.assertIn("checked final captures", deck)
        self.assertIn("before any narration audio; keep the fixed deck template", deck)
        recording = read_text(SKILLS / "corthex-ax-demo-recording/SKILL.md")
        self.assertIn("locked picture, its cue table and lines", recording)
        self.assertIn("user's recorded picture-and-line agreement before any narration audio", recording)
        self.assertIn("Recheck the composed voice version before the final video gate", recording)
        approval = read_text(SKILLS / "corthex-ax/references/approval.md")
        self.assertIn("| Deck narration and demo voice-overs | the user |", approval)
        for ref in ("references/delegation.md", "assets/orca-task.md", "SKILL.md"):
            with self.subTest(ref=ref):
                text = read_text(SKILLS / "corthex-ax" / ref)
                self.assertIn("final-line agreement before narration", text)
        self.assertIn("never generate audio while that agreement is missing",
                      read_text(SKILLS / "corthex-ax/SKILL.md"))


class EvalCasesTest(unittest.TestCase):
    def test_bad_cases_raise_their_rule_and_good_cases_pass(self):
        lint = load("corthex-ax", "ax_lint")
        evals = load_json(AX / "evals" / "ax-mistakes.json")
        self.assertGreaterEqual(len(evals["cases"]), 4)
        for case in evals["cases"]:
            with self.subTest(case=case["id"]):
                bad = lint.run(case["kind"], str(AX / "evals" / case["bad"]))
                self.assertIn(case["rule"], {f["rule"] for f in bad})
                good = lint.run(case["kind"], str(AX / "evals" / case["good"]))
                self.assertEqual(good, [])

    def test_the_deck_template_and_examples_pass_the_lint(self):
        lint = load("corthex-ax", "ax_lint")
        self.assertEqual(lint.run("deck", str(SKILLS / "corthex-ax-deck" / "assets" / "deck-template.html")), [])
        for name in ("slides-01-04.md", "slide-mcp.md"):
            self.assertEqual(lint.run("slide-spec", str(SKILLS / "corthex-ax-deck" / "examples" / name)), [])
        self.assertEqual(lint.run("delivery-mail", str(SKILLS / "corthex-ax-delivery" / "assets" / "delivery-mail.md")), [])

    def test_a_reduced_motion_block_that_only_drops_movement_passes(self):
        lint = load("corthex-ax", "ax_lint")
        lines = ["@media (prefers-reduced-motion: reduce){", " [data-step]{translate:none}", "}",
                 "<script>if (lower === 'm') {}</script>", ".x{transition:opacity .5s cubic-bezier(.2,.7,.2,1)}"]
        self.assertEqual([f for f in lint.check_deck(lines) if f[1] == "os-motion"], [])
        lines[1] = " [data-step]{opacity:1;transition:none}"
        self.assertIn("os-motion", {f[1] for f in lint.check_deck(lines)})


class IntakeAndRequirementsTest(unittest.TestCase):
    def test_quote_for_fictional_engagement(self):
        quote = load("corthex-ax-intake", "quote_calc")
        result = quote.calculate({
            "day_rate": 360000, "reference_day_rate": 480000, "round_to": 10000, "vat_rate": "0.10",
            "withholding_rate": "0.033", "deposit_share": "0.3",
            "items": [{"name": "design", "days": 3}, {"name": "deck", "days": 2}, {"name": "demos", "days": 2},
                      {"name": "videos", "days": 2}, {"name": "revisions", "days": 1}],
        })
        self.assertEqual(int(result["days_total"]), 10)
        self.assertEqual(int(result["offer"]), 3600000)
        self.assertEqual(int(result["vat"]), 360000)
        self.assertEqual(int(result["withheld"]), 118800)
        self.assertEqual(int(result["deposit"]) + int(result["balance"]), 3600000)
        with self.assertRaises(quote.QuoteError):
            quote.calculate({"day_rate": 360000, "items": [{"name": "x", "days": -1}]})

    def test_transcript_lines_with_numbers_and_promises(self):
        tq = load("corthex-ax-requirements", "transcript_quotes")
        found = tq.scan(["고객: 14일까지 자료 보내 드리겠습니다", "우리: 네", "고객: 5명이 씁니다"], speaker="고객")
        self.assertEqual([f["line"] for f in found], [1, 3])
        self.assertIn("promise", found[0]["kinds"])
        self.assertIn("count", found[1]["kinds"])


class TaskDesignTest(Temp):
    def test_example_figure_passes_and_a_bad_one_is_reported(self):
        rp = load("corthex-ax-task-design", "render_pipelines")
        self.assertEqual(rp.check_svg(SKILLS / "corthex-ax-task-design" / "examples" / "pipeline-sales-quote.svg", (1920, 1080), 13), [])
        bad = self.dir / "bad.svg"
        bad.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720">'
                       '<text font-size="9">해커톤에서 만든 가상의 이야기</text></svg>', encoding="utf-8")
        rules = {rule for rule, _ in rp.check_svg(bad, (1920, 1080), 13)}
        self.assertEqual(rules, {"size", "font", "meta"})

    def test_rendering_uses_the_given_browser_with_the_network_blocked(self):
        rp = load("corthex-ax-task-design", "render_pipelines")
        folder = self.dir / "figures"
        folder.mkdir()
        shutil.copy(SKILLS / "corthex-ax-task-design" / "examples" / "pipeline-sales-quote.svg", folder / "p01.svg")
        calls = []

        def fake_run(command, **kwargs):
            calls.append(command)
            target = [c for c in command if c.startswith("--screenshot=")][0].split("=", 1)[1]
            Path(target).write_bytes(png(1920, 1080))
            return mock.Mock(returncode=0, stderr=b"", stdout=b"")

        with mock.patch.object(rp.subprocess, "run", fake_run):
            report = rp.run(folder, out=self.dir / "out", browser="/abs/chrome", size=(1920, 1080))
        self.assertEqual(report[0]["findings"], [])
        self.assertIn("--host-resolver-rules=MAP * ~NOTFOUND", calls[0])
        self.assertEqual(calls[0][0], "/abs/chrome")

    def test_programs_are_not_taken_from_the_current_folder(self):
        rp = load("corthex-ax-task-design", "render_pipelines")
        with self.assertRaises(rp.UsageError):
            rp.find_program("./chrome", "browser")


class DemoPackageTest(Temp):
    def test_new_skill_package_and_manifest(self):
        new = load("corthex-ax-demo-package", "new_demo_skill")
        pack = load("corthex-ax-demo-package", "package_skill")
        root = new.create("sales-quote", "매출 견적서", "가상 견적에서 초안을 만든다.", self.dir / "skills", "SB-01")
        self.assertIn("SB-01", read_text(root / "SKILL.md"))
        with self.assertRaises(new.SkillError):
            new.create("sales-quote", "t", "d", self.dir / "skills")
        (root / "tests").mkdir()
        (root / "tests" / "answers.json").write_text("{}", encoding="utf-8")
        (root / "observations_for_test_only.json").write_text("{}", encoding="utf-8")
        result = pack.package(root, self.dir / "zips")
        with zipfile.ZipFile(result["zip"]) as archive:
            names = archive.namelist()
        self.assertIn("sales-quote/SKILL.md", names)
        self.assertFalse([n for n in names if "tests" in n or "for_test_only" in n])
        with self.assertRaises(pack.PackageError):
            pack.package(root, self.dir / "zips")
        long_skill = new.create("long-one", "t", "x" * 300, self.dir / "skills")
        with self.assertRaises(pack.PackageError):
            pack.package(long_skill, self.dir / "zips2", max_description=200)
        target, count = pack.manifest(self.dir / "skills")
        self.assertGreater(count, 3)
        self.assertTrue(read_text(target).splitlines()[0].split("  ")[0])

    def test_virtual_data_numbers_and_the_address_check(self):
        seed = load("corthex-ax-demo-package", "seed_virtual_data")
        files = seed.build({
            "case_id": "SB-01", "customer": "새봄은행", "customer_slug": "saebom", "supplier": "한빛IT솔루션",
            "margin_percent": 20, "people": [{"role": "구매 담당", "side": "customer", "role_slug": "purchase"}],
            "items": [{"id": "A", "qty": 2, "unit_price": 38500000}, {"id": "B", "qty": 1, "unit_price": 9800000},
                      {"id": "C", "qty": 1, "unit_price": 4200000}],
        }, seed=1)
        sales = json.loads(files["원가_영업전용/영업건정보.json"])
        self.assertEqual((sales["supply_total"], sales["sales_total"]), ("91000000", "109200000"))
        self.assertNotIn("supply", files["공용/items_public.csv"])
        self.assertIn("@saebom.invalid", files["contacts.csv"])
        seed.write(files, self.dir / "data")
        self.assertEqual(seed.check(self.dir / "data"), [])
        (self.dir / "data" / "note.txt").write_text("someone@example.org 02-123-4567 Realname", encoding="utf-8")
        rules = {f["rule"] for f in seed.check(self.dir / "data", ["Realname"])}
        self.assertEqual(rules, {"address", "phone", "deny-list"})


class DeckTest(Temp):
    def test_spec_to_deck_keeps_the_template_engine(self):
        s2d = load("corthex-ax-deck", "spec_to_deck")
        slides = s2d.parse(read_text(SKILLS / "corthex-ax-deck" / "examples" / "slides-01-04.md"))
        self.assertEqual([s["number"] for s in slides], ["1", "2", "3", "4"])
        page = s2d.render(slides, "deck")
        self.assertIn("toggleAuto", page)
        self.assertEqual(page.count('class="slide"'), 4)
        out = self.dir / "index.html"
        out.write_text(page, encoding="utf-8")
        check = load("corthex-ax-deck", "deck_check")
        self.assertEqual([f for f in check.check(out) if f[1] != "notes"], [])

    def test_deck_check_finds_screen_meta_gaps_and_outside_resources(self):
        check = load("corthex-ax-deck", "deck_check")
        page = self.dir / "d.html"
        page.write_text(
            '<section class="slide" data-id="s1"><h2>Opus가 만든 목업</h2><p data-step="2">x</p></section>'
            '<script src="https://cdn.example.org/x.js"></script><video data-src="video/none.mp4"></video>',
            encoding="utf-8")
        rules = {f[1] for f in check.check(page, notes_required=True)}
        self.assertEqual(rules, {"label", "notes", "steps", "screen-meta", "model-name", "external", "missing-file"})

    def test_export_pptx_writes_a_readable_package_with_notes(self):
        export = load("corthex-ax-deck", "export_pptx")
        shots = self.dir / "shots"
        shots.mkdir()
        (shots / "01.png").write_bytes(png(16, 9))
        (shots / "02.png").write_bytes(png(32, 9))
        out = self.dir / "deck.pptx"
        self.assertEqual(export.build(sorted(shots.iterdir()), ["첫 장 대사", "둘째 & <장>"], out), 2)
        with zipfile.ZipFile(out) as archive:
            names = set(archive.namelist())
            for name in names:
                if name.endswith((".xml", ".rels")):
                    minidom.parseString(archive.read(name))
            types = archive.read("[Content_Types].xml").decode()
            notes = archive.read("ppt/notesSlides/notesSlide2.xml").decode()
        self.assertIn("ppt/media/image2.png", names)
        self.assertIn("/ppt/slides/slide2.xml", types)
        self.assertIn("둘째 &amp; &lt;장&gt;", notes)
        with self.assertRaises(export.ExportError):
            export.build(sorted(shots.iterdir()), [], out)
        notes_from_template = export.notes_from_deck(SKILLS / "corthex-ax-deck" / "assets" / "deck-template.html")
        self.assertEqual(len(notes_from_template), 3)


class ScriptVoiceTest(Temp):
    def test_split_script_times_each_slide(self):
        split = load("corthex-ax-script-voice", "split_script")
        deck = self.dir / "deck.html"
        deck.write_text(
            '<section class="slide" data-id="s1" data-time="5"><aside class="notes"><strong>1장 · 0:05</strong>'
            '<div class="talk-script">' + "가" * 300 + '</div><p>참고 · 노트</p></aside></section>'
            '<section class="slide" data-id="s2" data-time="60"><aside class="notes">안녕하세요</aside></section>',
            encoding="utf-8")
        rows, over = split.run(deck, self.dir / "out", rate=300, tolerance=10)
        self.assertEqual(rows[0][2:5], ["spoken", 300, 60.0])
        self.assertEqual([o[0] for o in over], ["s1"])
        self.assertEqual(read_text(self.dir / "out" / "s1.txt").strip(), "가" * 300)
        self.assertEqual(read_text(self.dir / "out" / "s2.txt").strip(), "안녕하세요")

    def test_audio_lengths_and_voice_over_freezes(self):
        audio = load("corthex-ax-script-voice", "audio_durations")
        header = struct.pack(">I", 0xFFFB9000)  # MPEG-1 layer III, 128 kbit/s, 44.1 kHz
        frame = header + b"\x00" * (417 - 4)
        (self.dir / "s01.mp3").write_bytes(b"ID3\x03\x00\x00\x00\x00\x00\x00" + frame * 100)
        self.assertAlmostEqual(audio.mp3_seconds(self.dir / "s01.mp3"), 100 * 1152 / 44100, places=3)
        with wave.open(str(self.dir / "s02.wav"), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(8000)
            handle.writeframes(b"\x00\x00" * 16000)
        lengths, _ = audio.check(self.dir)
        self.assertEqual(dict(lengths)["s02.wav"], 2.0)
        cues = self.dir / "cues.csv"
        cues.write_text("cue_seconds,line,duration\n0,a,5\n3,b,2\n", encoding="utf-8")
        placed, freezes, length = audio.plan(cues, video_length=6.0)
        self.assertEqual(placed[1][1], 5.4)
        self.assertEqual(freezes[0], (3.0, 2.2))
        self.assertGreater(length, 6.0)


class DemoRecordingTest(Temp):
    def test_mail_goes_only_between_listed_addresses(self):
        mail = load("corthex-ax-demo-recording", "seed_self_mail")
        allow = self.dir / "allow.txt"
        allow.write_text("me@example.org\n", encoding="utf-8")
        good = self.dir / "good.json"
        good.write_text(json.dumps([{"from": "영업팀 <me@example.org>", "to": "me@example.org", "subject": "s", "body": "b"}]), encoding="utf-8")
        bad = self.dir / "bad.json"
        bad.write_text(json.dumps([{"from": "me@example.org", "to": ["me@example.org", "x@example.com"], "subject": "s"}]), encoding="utf-8")
        code, _ = quiet(mail.main, ["build", str(bad), "--allow", str(allow), "--out", str(self.dir / "bad")])
        self.assertEqual(code, 1)
        self.assertFalse((self.dir / "bad").exists())
        code, _ = quiet(mail.main, ["build", str(good), "--allow", str(allow), "--out", str(self.dir / "out")])
        self.assertEqual(code, 0)
        sent = []

        class FakeSMTP:
            def __init__(self, *a, **k):
                pass

            def starttls(self, context=None):
                pass

            def login(self, user, password):
                sent.append(("login", user))

            def send_message(self, message, from_addr=None, to_addrs=None):
                sent.append(("send", from_addr, tuple(to_addrs)))

            def quit(self):
                pass

        code, out = quiet(mail.main, ["send", str(self.dir / "out"), "--allow", str(allow)], transport=FakeSMTP)
        self.assertEqual((code, sent), (0, []))
        self.assertIn("dry run", out)
        with mock.patch.dict("os.environ", {"U": "me@example.org", "P": "secret"}):
            code, out = quiet(mail.main, ["send", str(self.dir / "out"), "--allow", str(allow), "--smtp-host", "smtp.example.org",
                                          "--user-env", "U", "--password-env", "P", "--send"], transport=FakeSMTP)
        self.assertEqual(code, 0)
        self.assertEqual(sent[-1], ("send", "me@example.org", ("me@example.org",)))
        self.assertNotIn("secret", out)

    def test_obs_control_codes(self):
        obs = load("corthex-ax-demo-recording", "obs_control")
        videos = self.dir / "videos"
        videos.mkdir()

        class Clock:
            now = 0.0

            def time(self):
                return self.now

            def sleep(self, seconds):
                self.now += seconds

        class Host:
            def __init__(self, running=False, windows=None, exits=True, writes=b"data"):
                self.running, self._windows, self.exits, self.writes, self.closed = running, windows or [], exits, writes, []

            def obs_pids(self):
                return [42] if self.running else []

            def launch(self, *args):
                self.running = True
                (videos / "take.mp4").write_bytes(self.writes)

            def windows(self, pids):
                return self._windows

            def close(self, hwnd):
                self.closed.append(hwnd)
                if self.exits:
                    self.running = False

        exe = self.dir / "obs64.exe"
        exe.write_bytes(b"")
        self.assertEqual(obs.start(Host(running=True), str(exe.resolve()), "P", "C", videos, clock=Clock())[0], obs.ALREADY)
        self.assertEqual(obs.start(Host(), str(exe.resolve()), "P", "C", videos, clock=Clock())[0], obs.OK)
        self.assertEqual(obs.stop(Host(), videos, clock=Clock())[0], obs.NOTHING)
        self.assertEqual(obs.stop(Host(running=True), videos, clock=Clock())[0], obs.NO_WINDOW)
        two = [(1, "OBS 33 - Profile: P"), (2, "OBS 33 - Profile: P")]
        self.assertEqual(obs.stop(Host(running=True, windows=two), videos, clock=Clock())[0], obs.NO_WINDOW)
        one = [(1, "OBS 33 - Profile: P")]
        self.assertEqual(obs.stop(Host(running=True, windows=one, exits=False), videos, timeout=5, clock=Clock())[0], obs.TIMEOUT)
        code, data = obs.stop(Host(running=True, windows=one), videos, clock=Clock())
        self.assertEqual((code, data["file"]), (obs.OK, "take.mp4"))
        # The take was stopped; a second stop has no open take to tie a file to.
        self.assertEqual(obs.stop(Host(running=True, windows=one), videos, clock=Clock())[0], obs.NO_TAKE)

    def test_video_qa_reads_format_and_masks(self):
        qa = load("corthex-ax-demo-recording", "video_qa")
        video = self.dir / "demo.mp4"
        video.write_bytes(b"\x00" * 1000)
        info = {"streams": [{"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p", "width": 1920,
                             "height": 1080, "r_frame_rate": "30/1", "avg_frame_rate": "30/1"}], "format": {"duration": "40.3"}}
        # 30 grey 4x5 frames for the 1 s mask; the last one shows text.
        mask_pixels = bytes([250] * 20) * 29 + bytes([250] * 15 + [20] * 5)

        def fake_run(command, binary=False, timeout=600):
            self.assertIn("-protocol_whitelist", command)
            if "-show_streams" in command:
                return 0, json.dumps(info), ""
            if any("freezedetect" in c for c in command):
                return 0, "", "freeze_start: 7.7\nfreeze_end: 11.8\n"
            return 0, "", ""

        def fake_raw(command):
            self.assertEqual(command[command.index("-protocol_whitelist") + 1], "file")
            return mock.Mock(stdout=io.BytesIO(mask_pixels), stderr=io.BytesIO(b""), wait=lambda: 0)

        opts = {"size": (1920, 1080), "fps": 30.0, "min_s": 30, "max_s": 45, "max_mb": 15, "allow_audio": False,
                "sheets": None, "masks": [qa.parse_mask("0,0,4,5@1-2")], "dark_below": 100, "max_dark": 2}
        with mock.patch.object(qa, "run", fake_run), mock.patch.object(qa, "open_raw", fake_raw):
            report = qa.check_file(video, "/abs/ffmpeg", "/abs/ffprobe", opts)
        self.assertEqual([f[0] for f in report["findings"]], ["mask"])
        self.assertIn("1 of 30 frames", report["findings"][0][1])
        self.assertEqual(report["stills"], [[7.7, 11.8]])
        info["streams"].append({"codec_type": "audio"})
        with mock.patch.object(qa, "run", fake_run):
            report = qa.check_file(video, "/abs/ffmpeg", "/abs/ffprobe", dict(opts, masks=[]))
        self.assertEqual([f[0] for f in report["findings"]], ["format"])


class DeliveryTest(Temp):
    def test_archive_upload_check_and_missing_promises(self):
        build = load("corthex-ax-delivery", "build_delivery_zip")
        verify = load("corthex-ax-delivery", "verify_upload")
        src = self.dir / "src"
        (src / "deck").mkdir(parents=True)
        (src / "deck" / "index.html").write_text("<html>", encoding="utf-8")
        (src / "deck" / "index.html.bak-v1").write_text("old", encoding="utf-8")
        spec = {"name": "261214_client", "exclude": ["*.bak*"], "items": [
            {"promised": "HTML deck", "folder": "01_deck", "paths": ["deck"]},
            {"promised": "PowerPoint", "folder": "01_deck", "paths": ["deck.pptx"]}]}
        (src / "d.json").write_text(json.dumps(spec), encoding="utf-8")
        result, missing = build.build(src / "d.json", self.dir / "out")
        self.assertEqual((result, missing), (None, ["PowerPoint: deck.pptx"]))
        spec["items"].pop()
        (src / "d.json").write_text(json.dumps(spec), encoding="utf-8")
        result, missing = build.build(src / "d.json", self.dir / "out")
        with zipfile.ZipFile(result["zip"]) as archive:
            self.assertEqual(sorted(archive.namelist()), ["261214_client/01_deck/index.html", "261214_client/MANIFEST.sha256"])
            archive.extractall(self.dir / "down")
        check = verify.compare(self.dir / "out" / "MANIFEST.sha256", self.dir / "down")
        self.assertEqual((check["matching"], check["different"], check["missing"]), (["01_deck/index.html"], [], []))
        (self.dir / "down" / "261214_client" / "01_deck" / "index.html").write_text("changed", encoding="utf-8")
        self.assertEqual(verify.compare(self.dir / "out" / "MANIFEST.sha256", self.dir / "down")["different"], ["01_deck/index.html"])
        self.assertEqual(verify.compare(result["zip"], result["zip"])["different"], [])


if __name__ == "__main__":
    unittest.main()
