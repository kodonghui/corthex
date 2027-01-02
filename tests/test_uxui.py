"""Checks the corthex-video media-check.py on synthetic clips, and corthex-uxui page/interaction checks as text and on made-up pages."""

import ast
import http.server
import importlib.util
import json
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import wave
from pathlib import Path
from unittest import mock

from _common import PLUGINS, read_text, section, split_frontmatter

SKILL = PLUGINS / "corthex" / "skills" / "corthex-uxui"
VIDEO = SKILL.parent / "corthex-video"
MEDIA = VIDEO / "scripts" / "media-check.py"
PAGE = SKILL / "scripts" / "page-check.js"
INTERACTION = SKILL / "scripts" / "interaction-check.py"
PAGES = Path(__file__).resolve().parent / "fixtures" / "uxui"
CHECKLIST = SKILL / "references" / "checklist.md"
VIDEO_CHECKLIST = VIDEO / "references" / "checklist.md"
FFMPEG, FFPROBE = shutil.which("ffmpeg"), shutil.which("ffprobe")
WHITE, BLACK, RED, GREY = (255, 255, 255), (0, 0, 0), (255, 0, 0), (127, 127, 127)
# What page-check.js must never call: anything that sends data or changes the page it measures.
PAGE_WRITES = re.compile(
    r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|localStorage|sessionStorage|indexedDB|cookie)\b"
    r"|\.(?:append|appendChild|prepend|insertBefore|insertAdjacent\w*|removeChild|replaceChild|replaceWith|remove"
    r"|setAttribute|removeAttribute|toggleAttribute|focus|click|scrollTo|scrollBy|scrollIntoView|dispatchEvent"
    r"|open|write)\s*\("
    r"|\.(?:innerHTML|outerHTML|textContent|innerText|value|className|scrollTop|scrollLeft)\s*=(?!=)"
    r"|\.style\.\w+\s*=(?!=)|classList\.(?:add|remove|toggle|replace)\s*\("
)


def load_script(path):
    spec = importlib.util.spec_from_file_location("corthex_" + path.stem.replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_media_check():
    return load_script(MEDIA)


def imports(path):
    """The top-level modules a Python script imports."""
    imported = set()
    for node in ast.walk(ast.parse(read_text(path))):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add(node.module.split(".")[0])
    return imported


def emitted(text):
    """The check names a script reports: the quoted names in the second argument of each add() call (not a method such as set.add)."""
    names = set()
    for argument in re.findall(r"(?<![\w.])add\(\s*[^,]+,\s*([^,]+),", text):
        names.update(re.findall(r'"([a-z][a-z-]*)"', argument))
    return names


def reported(text):
    """The check names a script reports through a method: the quoted name that follows the level in each .add() call."""
    return set(re.findall(r"""\.add\(\s*[^,\n]+,\s*"([a-z][a-z-]*)\"""", text))


def documented(heading, checklist=CHECKLIST):
    """The check names that checklist.md lists under one script's heading."""
    text = read_text(checklist)
    start = text.index(heading)
    end = text.find("\n### ", start + len(heading))
    part = text[start:] if end == -1 else text[start:end]
    line = next(line for line in part.splitlines() if line.startswith("- **Check names**"))
    return set(re.findall(r"`([a-z][a-z-]*)`", line))


def interaction_check(*args, home=None):
    """Runs interaction-check.py; a file given first is opened by its file address. With `home`, its profile folder goes there."""
    args = [arg.as_uri() if index == 0 and isinstance(arg, Path) else str(arg) for index, arg in enumerate(args)]
    env = dict(os.environ)
    if home:
        env["HOME"] = env["USERPROFILE"] = str(home)
    return subprocess.run([sys.executable, str(INTERACTION)] + args, capture_output=True, timeout=600, env=env)


def media_check(*args):
    return subprocess.run([sys.executable, str(MEDIA)] + [str(arg) for arg in args], capture_output=True, timeout=300)


def blinking(path, seconds, period, lit, dark=BLACK, box=None):
    """A 160x90 clip at 30 fps showing `lit` for the first half of every `period` frames, else `dark`.

    With `box`, only a square of that many pixels in the top left corner changes.
    """
    on = "lt(mod(N,%d),%d)" % (period, (period + 1) // 2)
    if box:
        on += "*lt(X,%d)*lt(Y,%d)" % (box, box)
    planes = ":".join("%s='if(%s,%d,%d)'" % (plane, on, a, b) for plane, a, b in zip("rgb", lit, dark))
    graph = "color=c=black:s=160x90:r=30:d=%s,format=gbrp,geq=%s" % (seconds, planes)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", graph, "-c:v", "ffv1", str(path)],
                   check=True, capture_output=True, timeout=120)


def patches(path, together):
    """Two side-by-side patches of 4x8 cells, each flashing five times a second for one second: together, or one after the other.

    The clip is 480x270 at 30 fps, so a cell of the default 48-cell grid is 10x10 pixels and a patch is a sixth of the field.
    """
    flash = "lt(mod(N,6),3)"
    first = "lt(N,30)*" + flash
    second = first if together else "gte(N,30)*lt(N,60)*" + flash
    on = "(lt(X,40)*%s+gte(X,40)*%s)*lt(X,80)*lt(Y,80)" % (first, second)
    graph = "color=c=black:s=480x270:r=30:d=2.5,format=gbrp,geq=" + ":".join("%s='255*%s'" % (plane, on) for plane in "rgb")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", graph, "-c:v", "ffv1", str(path)],
                   check=True, capture_output=True, timeout=120)


def pcm_segments(path, segments):
    """Write exact-length silent or audible PCM segments. Lengths are in milliseconds."""
    rate = 48000
    tone = struct.pack("<64h", *([4096] * 32 + [-4096] * 32))
    with wave.open(str(path), "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", ""))
        for milliseconds, audible in segments:
            samples = milliseconds * rate // 1000
            if audible:
                signal = tone * (samples // 64 + 1)
                audio.writeframes(signal[:samples * 2])
            else:
                audio.writeframes(bytes(samples * 2))


class ScriptTextTest(unittest.TestCase):
    def test_media_check_uses_the_video_tool_name(self):
        source = read_text(MEDIA)
        self.assertIn("corthex-video · media-check.py", source)
        self.assertNotIn("corthex-uxui", source)
        self.assertEqual(source.count('"tool": "corthex-video media-check"'), 2)

    def test_media_check_parses_as_python_3_8(self):
        ast.parse(read_text(MEDIA), feature_version=(3, 8))

    def test_interaction_check_parses_as_python_3_8(self):
        ast.parse(read_text(INTERACTION), feature_version=(3, 8))

    @unittest.skipUnless(hasattr(sys, "stdlib_module_names"), "needs Python 3.10 or later")
    def test_the_python_scripts_import_only_the_standard_library(self):
        for script in (MEDIA, INTERACTION):
            with self.subTest(script=script.name):
                self.assertLessEqual(imports(script), set(sys.stdlib_module_names))

    def test_check_names_are_documented(self):
        self.assertEqual(emitted(read_text(PAGE)), documented("### page-check.js"))
        self.assertEqual(emitted(read_text(MEDIA)), documented("### media-check.py", VIDEO_CHECKLIST))
        self.assertEqual(reported(read_text(INTERACTION)), documented("### interaction-check.py"))

    def test_loudness_targets_are_documented(self):
        text = read_text(VIDEO_CHECKLIST)
        table = text[text.index("## 4. Loudness"):text.index("## 5.")]
        rows = [line.split("|")[2] for line in table.splitlines() if line.startswith("|")][2:]
        self.assertEqual(sorted(re.search(r"`([a-z-]+)`", row).group(1) for row in rows), sorted(load_media_check().TARGETS))

    def test_page_check_sends_nothing_and_changes_nothing(self):
        match = PAGE_WRITES.search(read_text(PAGE))
        self.assertIsNone(match, match and match.group(0))

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_page_check_parses(self):
        result = subprocess.run(["node", "--check", str(PAGE)], capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))

    def test_the_scripts_take_programs_from_absolute_folders_only(self):
        for script, base in ((MEDIA, "ffmpeg"), (INTERACTION, "chromium")):
            find_program = load_script(script).find_program
            name = base + ".exe" if os.name == "nt" else base
            here = os.getcwd()
            with self.subTest(script=script.name), tempfile.TemporaryDirectory() as tmp:
                program = Path(tmp) / name
                program.write_text("", encoding="utf-8")
                program.chmod(0o755)
                os.chdir(tmp)
                try:
                    with mock.patch.dict(os.environ, {"PATH": os.pathsep.join([".", ""])}):
                        self.assertIsNone(find_program(base), "a program in the current folder")
                    with mock.patch.dict(os.environ, {"PATH": tmp}):
                        self.assertEqual(find_program(base), str(program))
                    self.assertEqual(find_program(str(program)), str(program))
                finally:
                    os.chdir(here)

    def test_interaction_check_finds_its_browser_by_the_path_given_or_on_path(self):
        find_browser = load_script(INTERACTION).find_browser
        name = "chromium.exe" if os.name == "nt" else "chromium"
        with tempfile.TemporaryDirectory() as tmp:
            program = Path(tmp) / name
            program.write_text("", encoding="utf-8")
            program.chmod(0o755)
            missing = str(Path(tmp) / "no-browser")
            with mock.patch.dict(os.environ, {"PATH": "", "CHROME_PATH": ""}):
                self.assertIsNone(find_browser())
                self.assertEqual(find_browser(str(program)), str(program))
            with mock.patch.dict(os.environ, {"PATH": "", "CHROME_PATH": str(program)}):
                self.assertEqual(find_browser(), str(program))
                self.assertIsNone(find_browser(missing), "a path given is never replaced by another browser")
            with mock.patch.dict(os.environ, {"PATH": tmp, "CHROME_PATH": ""}):
                self.assertEqual(find_browser(), str(program))

    def test_interaction_check_without_a_browser(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = interaction_check(PAGES / "interaction-good.html", "--chrome", Path(tmp) / "no-browser", home=tmp)
            self.assertEqual(result.returncode, 2)
            self.assertIn("needs a Chromium browser", result.stderr.decode("utf-8", "replace"))
            self.assertEqual(list(Path(tmp).iterdir()), [], "nothing is written before a browser is found")

    def test_interaction_check_opens_web_pages_and_local_files_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = interaction_check("ftp://example.invalid/", "--json", "--chrome", sys.executable, home=tmp)
        self.assertEqual(result.returncode, 2)
        self.assertIn("http, https or file", json.loads(result.stdout.decode("utf-8"))["error"])

    def test_interaction_check_talks_to_its_own_browser_only(self):
        text = read_text(INTERACTION)
        # The script's own connections go to the loopback interface, and the browser resolves no host it was not given.
        calls = re.findall(r"^.*\b(?:urlopen|build_opener|create_connection)\(.*$", text, re.M)
        self.assertEqual(len(calls), 2, calls)
        for call in calls:
            self.assertIn("127.0.0.1", call)
        self.assertNotIn("urlopen", text, "urlopen would send the request through a proxy named in the environment")
        self.assertIn("build_opener(ProxyHandler({}))", text)
        self.assertIn("--host-resolver-rules=MAP * ~NOTFOUND", text)
        self.assertIn('"--proxy-server=http://127.0.0.1:%d" % self.sink.getsockname()[1]', text)
        self.assertIn('"--proxy-bypass-list=<-loopback>;"', text)
        self.assertIn("--remote-debugging-port=0", text)

    def test_interaction_check_keeps_its_browser_out_of_the_keychain(self):
        # A browser asks the system's keychain or keyring for the key of its cookies. The profile is thrown away, so it
        # is told to do without: nothing is written there, and no box of the system's holds the first web page.
        self.assertIn('"--password-store=basic", "--use-mock-keychain"', read_text(INTERACTION))

    def test_interaction_check_takes_hosts_by_their_exact_names(self):
        # A host goes into the browser's switches, where a star or a comma would let the browser reach more.
        # A leading dot would let every name under it past the proxy.
        for host in ("*", "fonts.example,*", "a;b", "[::1],x", ".example.com"):
            with tempfile.TemporaryDirectory() as tmp:
                result = interaction_check("http://127.0.0.1:9/", "--allow-host", host, "--json", "--chrome", sys.executable, home=tmp)
            self.assertEqual(result.returncode, 2, host)
            self.assertIn("exact name", json.loads(result.stdout.decode("utf-8"))["error"], host)

    def test_interaction_check_opens_no_file_or_other_host_from_a_plan(self):
        # A plan comes with the project. From a web address it opens no file of this machine and no host that was not given,
        # and the browser is never started for one that tries.
        for path, said in (("file:///etc/hostname", "file address"), ("data:text/html,x", "data address"),
                           ("//other.example/x", "another host"), ("http://127.0.0.1.other.example/", "another host")):
            with tempfile.TemporaryDirectory() as tmp:
                plan = Path(tmp) / "plan.json"
                plan.write_text(json.dumps({"scenes": [{"name": "elsewhere", "path": path}]}), encoding="utf-8")
                result = interaction_check("http://127.0.0.1:9/", "--plan", plan, "--json", "--chrome", sys.executable, home=tmp)
                self.assertEqual(os.listdir(tmp), ["plan.json"], path)
            self.assertEqual(result.returncode, 2, path)
            self.assertIn(said, json.loads(result.stdout.decode("utf-8"))["error"], path)

    def test_interaction_check_reads_a_host_in_any_case(self):
        # An address's host is read in lower case, so a host allowed in capitals is that same host.
        self.assertEqual(load_script(INTERACTION).host_rule("CDN.Example.com"), "cdn.example.com")
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "plan.json"
            plan.write_text(json.dumps({"scenes": [{"name": "there", "path": "http://cdn.example.com/a"}]}), encoding="utf-8")
            result = interaction_check("http://127.0.0.1:9/", "--plan", plan, "--allow-host", "CDN.Example.com", "--json",
                                       "--chrome", sys.executable, home=tmp)
        self.assertEqual(result.returncode, 2)   # it went on to its browser, which is none here
        self.assertNotIn("another host", json.loads(result.stdout.decode("utf-8"))["error"])

    @unittest.skipIf(os.name == "nt", "Windows ends a process without telling it")
    def test_interaction_check_told_to_end_while_its_browser_starts_leaves_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, started, browser = Path(tmp) / "home", Path(tmp) / "started", Path(tmp) / "browser"
            home.mkdir()
            # A browser that starts and never opens its DevTools port, as a slow one does for a while.
            browser.write_text("#!/bin/sh\necho $$ > \"$STARTED\"\nexec sleep 300\n", encoding="utf-8")
            browser.chmod(0o755)
            run = subprocess.Popen([sys.executable, str(INTERACTION), "http://127.0.0.1:9/", "--json", "--chrome", str(browser), "--timeout", "120"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dict(os.environ, HOME=str(home), STARTED=str(started)))
            pid = None
            try:
                end = time.time() + 60
                while time.time() < end and not (started.exists() and started.read_text(encoding="ascii").strip()):
                    time.sleep(0.1)
                pid = int(started.read_text(encoding="ascii"))
                time.sleep(0.5)   # the run waits for the browser's port
                run.terminate()
                self.assertEqual(run.wait(60), 128 + 15)
                self.assertEqual(list((home / ".corthex" / "tmp").iterdir()), [], "the run's folder is removed")
                with self.assertRaises(ProcessLookupError, msg="the browser it started is ended"):
                    os.kill(pid, 0)
            finally:
                if run.poll() is None:
                    run.kill()
                    run.wait(30)
                try:
                    if pid:
                        os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass

    def test_interaction_check_says_when_a_plan_is_not_a_plan(self):
        for text in ("[]", '{"scenes": ["/a"]}', '{"scenes": 5}', '{"scenes": [{"path": ["/a"]}]}', '{"scenes": [{"do": ["click #a"]}]}',
                     '{"widths": ["1440"]}', '{"scenes": [{"expect": [{"frame": "#f", "fill": "0.8"}]}]}', '{"scenes": [{"skip": ".ad"}]}',
                     '{"scenes": [{"do": [{"click": "#a", "button": 2}]}]}',
                     # a value that would stop the run halfway: null where a number is read, a key that is no text
                     '{"scenes": [{"max_clicks": null}]}', '{"scenes": [{"do": [{"wait": null}]}]}', '{"scenes": [{"do": [{"press": 5}]}]}',
                     '{"scenes": [{"do": [{"wait_for": "#a", "timeout": null}]}]}', '{"scenes": [{"max_clicks": true}]}',
                     '{"scenes": [{"expect": [{"picture": "#a", "wheel": ["pan"]}]}]}', '{"scenes": [{"expect": [{"picture": "#a", "pan": "no"}]}]}'):
            with tempfile.TemporaryDirectory() as tmp:
                plan = Path(tmp) / "plan.json"
                plan.write_text(text, encoding="utf-8")
                result = interaction_check("http://127.0.0.1:9/", "--plan", plan, "--json", "--chrome", sys.executable, home=tmp)
            self.assertEqual(result.returncode, 2, text)
            self.assertIn("not a JSON object", json.loads(result.stdout.decode("utf-8"))["error"], text)

    def test_interaction_check_that_cannot_make_its_folder_could_not_measure(self):
        # Where ~/.corthex cannot hold the run's folder, here because a file has that name, the run could not measure: it
        # is not a failed check, and it ends in no traceback.
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".corthex").write_text("not a folder", encoding="utf-8")
            result = interaction_check(PAGES / "interaction-good.html", "--json", "--chrome", sys.executable, home=tmp)
            self.assertEqual(os.listdir(tmp), [".corthex"])
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Could not make the run's folder", json.loads(result.stdout.decode("utf-8"))["error"])
        self.assertNotIn(b"Traceback", result.stderr)

    def test_interaction_check_says_before_it_starts_that_a_report_cannot_be_saved(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = interaction_check("http://127.0.0.1:9/", "--save", Path(tmp) / "no-such-folder" / "before.json", "--json",
                                       "--chrome", sys.executable, home=tmp)
            self.assertEqual(os.listdir(tmp), [])
        self.assertEqual(result.returncode, 2)
        self.assertIn("--save", json.loads(result.stdout.decode("utf-8"))["error"])

    def test_interaction_check_reads_its_baseline_before_it_starts(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = interaction_check("http://127.0.0.1:9/", "--baseline", Path(tmp) / "no-such-report.json", "--json",
                                       "--chrome", sys.executable, home=tmp)
            self.assertEqual(os.listdir(tmp), [])
        self.assertEqual(result.returncode, 2)
        self.assertIn("baseline", json.loads(result.stdout.decode("utf-8"))["error"])

    def test_media_check_without_ffmpeg(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = str(Path(tmp) / "no-ffmpeg")
            result = media_check(Path(tmp) / "clip.mp4", "--ffmpeg", missing, "--ffprobe", missing)
        self.assertEqual(result.returncode, 2)
        self.assertIn("needs ffmpeg and ffprobe", result.stderr.decode("utf-8", "replace"))


@unittest.skipUnless(FFMPEG and FFPROBE, "ffmpeg and ffprobe are not installed")
class MediaCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tmp.name)
        blinking(cls.base / "fast.mkv", 2, 6, WHITE)               # 5 flashes a second
        blinking(cls.base / "slow.mkv", 6, 15, WHITE)              # 2 a second, for six seconds
        blinking(cls.base / "red.mkv", 2, 6, RED, dark=GREY)       # 5 a second, red only: both states as bright
        blinking(cls.base / "spot.mkv", 2, 6, WHITE, box=16)       # 5 a second, over 16x16 pixels
        patches(cls.base / "turns.mkv", together=False)            # two sixths of the field, one after the other
        patches(cls.base / "pair.mkv", together=True)              # the same two at once: a third of the field
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=3:sample_rate=48000",
                        "-af", "volume=-20dB", "-c:a", "pcm_s16le", str(cls.base / "quiet.wav")],
                       check=True, capture_output=True, timeout=120)
        pcm_segments(cls.base / "gaps.wav", [(1250, False), (500, True), (1001, False), (500, True), (1500, False)])
        pcm_segments(cls.base / "short-gaps.wav", [(999, False), (500, True), (1000, False), (500, True)])
        pcm_segments(cls.base / "silent.wav", [(2500, False)])
        subprocess.run([FFMPEG, "-v", "error", "-i", str(cls.base / "slow.mkv"), "-itsoffset", "1.25", "-f", "lavfi",
                        "-i", "sine=duration=2:sample_rate=48000", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "pcm_s16le", str(cls.base / "short-audio.mkv")],
                       check=True, capture_output=True, timeout=120)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def measure(self, name, *args):
        result = media_check(self.base / name, "--json", *args)
        report = json.loads(result.stdout.decode("utf-8"))
        self.assertEqual(report["tool"], "corthex-video media-check")
        return result.returncode, report, {(check["level"], check["check"]) for check in report["checks"]}

    def test_fast_flashing_fails(self):
        code, report, checks = self.measure("fast.mkv")
        self.assertEqual(code, 1)
        self.assertIn(("error", "flash"), checks)
        self.assertEqual(report["flash"]["general"]["maxPerSec"], 5)

    def test_slow_flashing_passes_and_long_flashing_is_named(self):
        code, report, checks = self.measure("slow.mkv")
        self.assertEqual(code, 0)
        self.assertEqual(report["flash"]["general"]["maxPerSec"], 2)
        self.assertEqual(report["flash"]["result"], "pass")
        self.assertIn(("warn", "flash-extended"), checks)

    def test_red_flashes_are_counted_apart(self):
        code, report, checks = self.measure("red.mkv")
        self.assertEqual(code, 1)
        self.assertIn(("error", "flash"), checks)
        self.assertEqual((report["flash"]["general"]["maxPerSec"], report["flash"]["red"]["maxPerSec"]), (0, 5))

    def test_a_small_flashing_area_passes_with_a_warning(self):
        code, report, checks = self.measure("spot.mkv")
        self.assertEqual(code, 0)
        self.assertEqual(report["flash"]["result"], "pass-area")
        self.assertLess(report["flash"]["maxArea"], 0.25)
        self.assertIn(("warn", "flash-area"), checks)

    def test_areas_add_up_only_while_they_flash_together(self):
        code, report, checks = self.measure("turns.mkv")
        self.assertEqual((code, report["flash"]["result"]), (0, "pass-area"))
        self.assertAlmostEqual(report["flash"]["maxArea"], 1 / 6, places=2)
        self.assertIn(("warn", "flash-area"), checks)
        code, report, checks = self.measure("pair.mkv")
        self.assertEqual((code, report["flash"]["result"]), (1, "fail"))
        self.assertAlmostEqual(report["flash"]["maxArea"], 1 / 3, places=2)
        self.assertIn(("error", "flash"), checks)

    def test_loudness_is_judged_against_the_target(self):
        code, report, checks = self.measure("quiet.wav", "--target", "tv-kr")
        self.assertEqual(code, 1)
        self.assertIn(("error", "loudness"), checks)
        self.assertLess(report["loudness"]["integrated"], -30)
        for target in ("none", "online", "social"):
            with self.subTest(target=target):
                code, report, checks = self.measure("quiet.wav", "--target", target)
                self.assertEqual(code, 0)
                self.assertIsNone(report["loudness"]["target"]["lufs"])
                self.assertIn(("info", "loudness"), checks)

    def test_silence_warnings_include_position_time_and_duration_for_every_gap(self):
        code, report, _ = self.measure("gaps.wav", "--target", "none")
        self.assertEqual(code, 0)
        gaps = [check for check in report["checks"] if check["check"] == "silence"]
        self.assertEqual([check["level"] for check in gaps], ["warn", "warn", "warn"])
        for check, position, times in zip(gaps, ("at the start", "in the middle", "at the end"),
                                          ("0 to 1.25 s (1.25 s", "1.75 to 2.751 s (1.001 s", "3.251 to 4.751 s (1.5 s")):
            self.assertIn(position, check["msg"])
            self.assertIn(times, check["msg"])
            self.assertIn("intentional", check["msg"])

    def test_silence_at_or_below_one_second_does_not_warn(self):
        code, _, checks = self.measure("short-gaps.wav", "--target", "none")
        self.assertEqual(code, 0)
        self.assertFalse({"silence", "silent-track"} & {name for _, name in checks})

    def test_silence_longer_than_the_requested_minimum_warns(self):
        code, report, _ = self.measure("gaps.wav", "--target", "none", "--silence-min", "1.25")
        self.assertEqual(code, 0)
        gaps = [check for check in report["checks"] if check["check"] == "silence"]
        self.assertEqual([check["level"] for check in gaps], ["warn"])
        self.assertIn("at the end", gaps[0]["msg"])

    def test_fully_silent_audio_has_only_the_silent_track_warning(self):
        code, report, checks = self.measure("silent.wav", "--target", "none")
        self.assertEqual(code, 0)
        self.assertTrue(report["loudness"]["silent"])
        self.assertIn(("warn", "silent-track"), checks)
        self.assertNotIn("silence", {name for _, name in checks})

    def test_silence_at_the_file_boundaries_when_audio_starts_late_and_ends_early(self):
        code, report, _ = self.measure("short-audio.mkv", "--target", "none", "--no-video")
        self.assertEqual(code, 0)
        gaps = [check for check in report["checks"] if check["check"] == "silence"]
        self.assertEqual([check["level"] for check in gaps], ["warn", "warn"])
        self.assertIn("at the start", gaps[0]["msg"])
        self.assertIn("at the end", gaps[1]["msg"])
        self.assertEqual(report["loudness"]["silences"], [[0.0, 1.25], [3.25, 6.0]])

    def test_video_without_audio_reports_the_missing_track(self):
        code, report, checks = self.measure("spot.mkv")
        self.assertEqual(code, 0)
        self.assertIsNone(report["loudness"])
        self.assertIn(("info", "no-audio"), checks)
        self.assertFalse({"silence", "silent-track"} & {name for _, name in checks})
        self.assertIn("a missing audio track blocks delivery", read_text(VIDEO_CHECKLIST))

    def test_a_size_or_fps_asked_for_fails_without_video(self):
        code, _, checks = self.measure("quiet.wav", "--target", "none", "--expect-size", "1920x1080", "--expect-fps", "30")
        self.assertEqual(code, 1)
        self.assertEqual({name for level, name in checks if level == "error"}, {"size", "fps"})

    def test_it_reads_local_files_only(self):
        result = media_check("http://127.0.0.1:9/clip.mp4", "--json")
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout.decode("utf-8"))
        self.assertIn("whitelist", report["error"])
        self.assertEqual(report["tool"], "corthex-video media-check")

    def test_it_changes_no_file(self):
        def listing():
            return {path.name: (path.stat().st_size, path.stat().st_mtime_ns, path.read_bytes())
                    for path in sorted(self.base.iterdir())}
        before = listing()
        result = media_check(*(sorted(self.base.iterdir()) + ["--json"]))
        self.assertEqual(len(json.loads(result.stdout.decode("utf-8"))), len(before))
        self.assertEqual(listing(), before)


# CI sets this where a browser is installed: there a browser that is missing or does not start fails these tests, so a
# lane cannot pass without having run them.
NEEDS_BROWSER = os.environ.get("CORTHEX_TESTS_NEED_BROWSER") == "1"


@unittest.skipUnless(NEEDS_BROWSER or load_script(INTERACTION).find_browser(), "no Chromium browser on PATH or in CHROME_PATH")
class InteractionCheckTest(unittest.TestCase):
    """interaction-check.py on three made-up pages: one that answers the hand, one that does not, and one on an older layout."""

    @classmethod
    def setUpClass(cls):
        if not load_script(INTERACTION).find_browser():
            raise AssertionError("CORTHEX_TESTS_NEED_BROWSER is set and no Chromium browser is on PATH or in CHROME_PATH")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.home = Path(cls.tmp.name) / "home"
        cls.home.mkdir()
        if os.name == "nt":
            # Chrome on Windows asks the system where a user's application data is, and the system answers from
            # USERPROFILE. Where that folder is missing, Chrome does not open its DevTools port: it says that remote
            # debugging needs a data folder that is not the default one. A real home there always has it.
            (cls.home / "AppData" / "Local").mkdir(parents=True)
        cls.before = {path.name: path.read_bytes() for path in sorted(PAGES.iterdir())}
        cls.flags = []
        first = interaction_check(PAGES / "interaction-good.html", "--json", home=cls.home)
        if first.returncode == 2:   # a browser in a container starts only without its sandbox
            cls.flags = ["--chrome-arg=--no-sandbox"]
            first = interaction_check(PAGES / "interaction-good.html", "--json", *cls.flags, home=cls.home)
        if first.returncode == 2:
            cls.tmp.cleanup()
            said = "the browser did not start here: " + first.stdout.decode("utf-8", "replace")[-300:]
            raise AssertionError(said) if NEEDS_BROWSER else unittest.SkipTest(said)
        cls.good = json.loads(first.stdout.decode("utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def measure(self, page, *args):
        result = interaction_check(PAGES / page, "--json", *(list(args) + self.flags), home=self.home)
        report = json.loads(result.stdout.decode("utf-8"))
        return result.returncode, report, {(issue["level"], issue["check"]) for issue in report.get("issues", ())}

    def test_a_page_that_answers_the_hand_passes(self):
        self.assertTrue(self.good["pass"])
        self.assertEqual((self.good["counts"]["error"], self.good["counts"]["warn"]), (0, 0), self.good["issues"])
        behaviours = self.good["scenes"][0]["behaviours"]
        for name in ("Ctrl + wheel zooms: div#board", "a drag moves: div#board", "zoom buttons: div#board",
                     "close stays in reach: aside#panel", "keeps the wheel: aside#panel",
                     "leaves the content beside it in view: aside#panel"):
            with self.subTest(behaviour=name):
                self.assertIs(behaviours.get(name), True)
        self.assertEqual(behaviours["wheel alone: div#board"], "pans")

    def test_what_goes_wrong_is_named(self):
        code, report, checks = self.measure("interaction-bad.html")
        self.assertEqual(code, 1)
        for check in (("error", "panel-covers"), ("error", "close-away"), ("error", "scroll-chain"), ("error", "frame-narrow"),
                      ("error", "text-cut"), ("warn", "zoom-missing"), ("warn", "pan-missing"), ("warn", "scroll-cue"),
                      ("warn", "frame-small")):
            with self.subTest(check=check):
                self.assertIn(check, checks)
        chained = {issue["where"] for issue in report["issues"] if issue["check"] == "scroll-chain"}
        self.assertEqual(chained, {"aside#panel", "iframe#preview"}, "the panel and the frame, each at its end")
        self.assertEqual(report["scenes"][0]["truncated"], 1)

    def test_a_panel_over_a_narrow_screen_is_not_an_error(self):
        code, report, checks = self.measure("interaction-bad.html", "--width", "390")
        self.assertIn(("info", "panel-covers"), checks)
        self.assertNotIn(("error", "panel-covers"), checks)

    def test_a_plan_makes_a_missing_behaviour_an_error(self):
        plan = Path(self.tmp.name) / "plan.json"
        plan.write_text(json.dumps({"scenes": [{"name": "board", "expect": [
            {"picture": "#board", "wheel": "pan"}, {"panel": "#panel", "mode": "push"}, {"frame": "#preview", "fill": 0.8},
            {"visible": "#nothing"}]}]}), encoding="utf-8")
        code, report, checks = self.measure("interaction-bad.html", "--plan", plan)
        self.assertEqual(code, 1)
        for check in (("error", "zoom-missing"), ("error", "pan-missing"), ("error", "frame-small"), ("error", "panel-covers"),
                      ("error", "not-found")):
            with self.subTest(check=check):
                self.assertIn(check, checks)
        self.assertNotIn(("warn", "zoom-missing"), checks, "the picture the plan names is measured once")

    def test_every_route_wears_the_same_shell(self):
        code, report, checks = self.measure("interaction-good.html", "--route", "interaction-old.html", "--route", "no-such-page.html")
        self.assertEqual(code, 1)
        differs = [issue for issue in report["issues"] if issue["check"] == "shell-differs"]
        self.assertEqual({issue["scene"] for issue in differs}, {"interaction-old.html"})
        self.assertTrue(any("height (80, not 56)" in issue["msg"] for issue in differs), differs)
        self.assertTrue(any(issue["where"].startswith("main") and "top edge" in issue["msg"] for issue in differs), differs)
        self.assertEqual([issue["scene"] for issue in report["issues"] if issue["check"] == "route-error"], ["no-such-page.html"])

    def test_a_rework_that_loses_a_behaviour_fails(self):
        saved = Path(self.tmp.name) / "before.json"
        code, _, _ = self.measure("interaction-good.html", "--save", saved)
        self.assertEqual(code, 0)
        code, report, checks = self.measure("interaction-bad.html", "--baseline", saved)
        self.assertEqual(code, 1)
        lost = [issue["msg"] for issue in report["issues"] if issue["check"] == "behaviour-lost"]
        for name in ("Ctrl + wheel zooms: div#board", "a drag moves: div#board", "close stays in reach: aside#panel"):
            with self.subTest(behaviour=name):
                self.assertTrue(any(name in msg for msg in lost), lost)
        self.assertIn(("warn", "control-gone"), checks)
        code, _, checks = self.measure("interaction-good.html", "--baseline", saved)
        self.assertEqual((code, {check for level, check in checks if level != "info"}), (0, set()))
        # A baseline that is some other JSON file could not be compared, which is not a pass and not a traceback.
        other = Path(self.tmp.name) / "other.json"
        other.write_text(json.dumps({"scenes": [{"title": "not a report"}]}), encoding="utf-8")
        result = interaction_check(PAGES / "interaction-good.html", "--baseline", other, "--json", *self.flags, home=self.home)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a report", json.loads(result.stdout.decode("utf-8"))["error"])

    def test_the_browser_reaches_no_host_it_was_not_given(self):
        asked, sites = [], []

        class Site(http.server.BaseHTTPRequestHandler):
            """At /, a page that asks the other site for an image, a fetch and a WebSocket. Anything else it is asked is noted."""

            def do_GET(self):
                mine = self.server.server_address
                if self.path == "/":
                    there = "%s:%d" % next(site.server_address for site in sites if site.server_address != mine)   # written as numbers, so no name has to resolve
                    kind, body = "text/html; charset=utf-8", (
                        "<!doctype html><title>Reach</title><main><h1>Reach</h1><img src='http://%s/img' alt=''>"
                        "<script>fetch('http://%s/fetch').catch(() => {}); try { new WebSocket('ws://%s/ws'); } catch (e) {}</script>"
                        "</main>" % (there, there, there)).encode("utf-8")
                else:
                    asked.append((mine[0], self.path))
                    kind, body = "text/plain", b"ok"
                self.send_response(200)
                self.send_header("Content-Type", kind)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        try:
            sites.append(http.server.ThreadingHTTPServer(("127.0.0.2", 0), Site))
        except OSError as e:   # macOS gives the loopback interface one address
            self.skipTest("no second loopback address here: %s" % e)
        sites.append(http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site))
        try:
            for site in sites:
                threading.Thread(target=site.serve_forever, daemon=True).start()
            # A page on this machine does not reach another address. And a page at another address, which stands here for
            # a staging host, does not reach this machine: only the host of the address given is open to it.
            for page, other in (("127.0.0.1", "127.0.0.2"), ("127.0.0.2", "127.0.0.1")):
                address = "http://%s:%d/" % next(site.server_address for site in sites if site.server_address[0] == page)
                del asked[:]
                result = interaction_check(address, "--json", *self.flags, home=self.home)
                self.assertNotEqual(result.returncode, 2, result.stdout.decode("utf-8", "replace")[-300:])
                self.assertEqual([path for host, path in asked if host == other], [], "a page on %s reached %s, which was not given" % (page, other))
                result = interaction_check(address, "--json", "--allow-host", other, *self.flags, home=self.home)
                self.assertNotEqual(result.returncode, 2, result.stdout.decode("utf-8", "replace")[-300:])
                self.assertIn((other, "/img"), asked, "the page on %s does ask %s once the host is allowed" % (page, other))
        finally:
            for site in sites:
                site.shutdown()
                site.server_close()

    def plan(self, *scenes):
        path = Path(self.tmp.name) / ("plan-%d.json" % len(list(Path(self.tmp.name).glob("plan-*.json"))))
        path.write_text(json.dumps({"scenes": list(scenes)}), encoding="utf-8")
        return path

    def test_each_thing_a_plan_names_is_tried_by_itself(self):
        # Two pictures, and two things said of one of them: the board that answers the hand passes, the still one fails by
        # itself, and what cannot be tried, a box that does not scroll, is an error and not a silent pass.
        code, report, _ = self.measure("interaction-plan.html", "--plan", self.plan(
            {"name": "boards", "expect": [{"picture": "#a", "wheel": "page"}, {"picture": "#b"}, {"contain": "#b"}]}))
        errors = {(issue["check"], issue["where"]) for issue in report["issues"] if issue["level"] == "error"}
        self.assertEqual(code, 1)
        self.assertEqual(errors, {("zoom-missing", "div#b"), ("pan-missing", "div#b"), ("not-found", "div#b")})
        works = report["scenes"][0]["behaviours"]
        # The board cancels the wheel event and stops it where it handles it, as zoom libraries do.
        self.assertTrue(works["Ctrl + wheel zooms: div#a"] and works["a drag moves: div#a"])
        self.assertEqual(works["wheel alone: div#a"], "scrolls the page", "a page that scrolls is not a picture that pans")
        # A drawing that only marks where the pointer is neither zooms nor moves.
        self.assertFalse(works["Ctrl + wheel zooms: canvas#canvas"] or works["a drag moves: canvas#canvas"])
        # A cut list item whose text is a link leads to the whole text.
        self.assertTrue(works["every cut text leads to the whole text"])

    def test_a_plan_reaches_states_with_keys_and_never_confirms(self):
        code, report, checks = self.measure("interaction-plan.html", "--plan", self.plan({
            "name": "steps", "skip": [".board", "canvas"], "expect": [{"visible": "#done"}],
            "do": [{"click": "#q"}, {"type": "abc"}, {"press": "\u00df"}, {"press": "Enter"}, {"wait_for": "#done"}, {"click": "#ask"},
                   {"click": "#open"}, {"wait_for": "#ov"}]}))
        # Enter submits the form, after a key whose capital is two letters, which is typed like any other; the browser's own
        # confirm box is answered no and reported; a dialog in a box that covers the window is a modal with its scrim, not a
        # side panel over the page.
        self.assertEqual((code, {check for level, check in checks if level == "error"}), (0, set()), report["issues"])
        self.assertIn(("warn", "native-dialog"), checks)
        self.assertTrue(report["scenes"][0]["behaviours"]["Escape closes: div#ov"])

    def test_an_address_that_differs_only_after_the_hash_loads_again(self):
        started = time.time()
        result = interaction_check((PAGES / "interaction-good.html").as_uri() + "#board", "--json", "--width", "1440", "--width", "1200",
                                   "--timeout", "40", *self.flags, home=self.home)
        report = json.loads(result.stdout.decode("utf-8"))
        self.assertEqual((result.returncode, len(report["scenes"])), (0, 2), report)
        self.assertLess(time.time() - started, 40, "the second width waited for a load that never came")

    def test_a_page_that_does_not_load_could_not_be_measured(self):
        result = interaction_check(PAGES / "missing.html", "--json", *self.flags, home=self.home)
        self.assertEqual(result.returncode, 2)
        self.assertIn("No page loaded", json.loads(result.stdout.decode("utf-8"))["error"])

    def test_it_leaves_the_pages_and_the_home_folder_as_they_were(self):
        fonts = self.home / ".fonts"
        fonts.mkdir(exist_ok=True)
        (fonts / "kept.txt").write_text("the user's own", encoding="utf-8")
        self.measure("interaction-bad.html")
        self.assertEqual({path.name: path.read_bytes() for path in sorted(PAGES.iterdir())}, self.before)
        # The browser's own files, such as its font cache and certificate store, stay out of the home folder, and the
        # user's fonts, which the browser reads through a link, are still there when the run's folder is gone. This
        # measures the browser on Linux, where it takes its home from the environment, and on Windows, where the
        # system's answer for a user's application data follows USERPROFILE: the folder the test made there stays
        # empty. On macOS the browser does not take its home from the environment, so there the list shows only what
        # the script wrote.
        made = ["AppData"] if os.name == "nt" else []
        self.assertEqual(sorted(path.name for path in self.home.iterdir()), [".corthex", ".fonts"] + made)
        if made:
            self.assertEqual(sorted(str(path.relative_to(self.home)) for path in (self.home / "AppData").rglob("*")),
                             [os.path.join("AppData", "Local")])
        self.assertEqual([path.name for path in fonts.iterdir()], ["kept.txt"])
        self.assertEqual(list((self.home / ".corthex" / "tmp").iterdir()), [], "the run's folder is removed at the end")

    def page(self, name, body):
        """A made-up page of one test's own, in the tests' temporary folder."""
        path = Path(self.tmp.name) / name
        path.write_text("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>%s</title></head>"
                        "<body style='margin:0; font: 16px/1.5 sans-serif'>%s</body></html>" % (name, body), encoding="utf-8")
        return path

    def on(self, page, *scenes):
        """The report of a run on a page, its errors as (check, where), and the behaviours of its first scene."""
        args = ["--plan", self.plan(*scenes)] if scenes else []
        result = interaction_check(page, "--json", *(args + self.flags), home=self.home)
        report = json.loads(result.stdout.decode("utf-8"))
        self.assertNotIn("error", report, report)
        errors = [(issue["check"], issue["where"]) for issue in report["issues"] if issue["level"] == "error"]
        return report, errors, report["scenes"][0]["behaviours"]

    def test_layers_that_share_a_close_control_are_tried_once_and_do_not_stop_the_scene(self):
        page = self.page("shared.html", """
            <main style="padding: 24px"><h1>Drawer</h1><p>The page under it.</p><div style="height: 1600px"></div></main>
            <div id="wrap" style="position: fixed; inset: 0; background: rgba(0, 0, 0, .4)">
              <aside id="drawer" style="position: fixed; top: 0; right: 0; bottom: 0; width: 360px; overflow: auto; background: #fff">
                <button id="x" type="button">Close</button><p>Details</p><div style="height: 2000px"></div>
              </aside>
            </div>""")
        report, errors, _ = self.on(page)
        self.assertEqual([error for error in errors if error[0] == "close-away"], [("close-away", "button#x")], report["issues"])
        self.assertNotIn("not-found", [check for check, where in errors], report["issues"])

    def test_a_picture_in_a_fixed_panel_does_not_pan_when_the_page_scrolls_behind_it(self):
        cards = "".join("<div style='position: absolute; left: %dpx; top: %dpx; width: 120px; height: 60px; background: #dbe7ff'></div>" % at
                        for at in ((40, 40), (260, 150), (480, 60)))
        page = self.page("fixed.html", """
            <main style="padding: 24px; margin-right: 720px"><h1>Board</h1><p>A long page.</p><div style="height: 3000px"></div></main>
            <div id="side" style="position: fixed; top: 0; right: 0; width: 700px; height: 100%%; background: #fff">
              <div id="c" style="position: relative; width: 640px; height: 320px; overflow: hidden; border: 1px solid #888; touch-action: none">
                <div style="position: absolute; left: 0; top: 0; width: 1200px; height: 800px">%s</div>
              </div>
            </div>""" % cards)
        report, errors, behaviours = self.on(page, {"name": "side", "expect": [{"picture": "#c", "wheel": "page"}]})
        self.assertEqual(behaviours["wheel alone: div#c"], "scrolls the page", report["issues"])
        self.assertNotIn("wheel-plain", [check for check, where in errors], report["issues"])

    def test_each_pinned_control_is_tried_in_its_own_scroll_box(self):
        page = self.page("pinned.html", """
            <main style="padding: 24px"><h1>Two boxes</h1>
              <div id="one" style="height: 200px; overflow: auto; border: 1px solid #888">
                <button id="c1" type="button" style="position: sticky; top: 0">Close one</button><div style="height: 900px"></div></div>
              <div id="two" style="height: 200px; overflow: auto; border: 1px solid #888">
                <button id="c2" type="button">Close two</button><div style="height: 900px"></div></div>
            </main>""")
        report, errors, behaviours = self.on(page, {"name": "boxes", "expect": [{"pinned": "#c1"}, {"pinned": "#c2"}]})
        self.assertEqual((behaviours["close stays in reach: #c1"], behaviours["close stays in reach: #c2"]), (True, False), report["issues"])
        self.assertEqual([where for check, where in errors if check == "close-away"], ["#c2"])
        # An entry that cannot be tried is an error, not a pass: a box named with a slip, and a control nothing scrolls around.
        _, errors, _ = self.on(page, {"name": "slips", "expect": [{"pinned": "#c1", "in": "#won"}, {"pinned": "h1"}]})
        self.assertEqual(sorted(errors), [("not-found", "#c1"), ("not-found", "h1")])

    def test_a_panel_over_the_page_is_found_whatever_the_page_is_laid_in(self):
        panel = """<aside id="panel" style="position: fixed; top: 0; right: 0; bottom: 0; width: 360px; background: #fff">
                     <button type="button">Close</button><p>Details of the thing</p></aside>"""
        # The page inside a fixed box that fills the window, as an app's root often is.
        page = self.page("root.html", """
            <div id="app" style="position: fixed; inset: 0; overflow: auto">
              <main style="padding: 24px"><h1>Orders</h1>
                <p>%s</p></main>%s
            </div>""" % ("A line of the page that runs under the panel on the right. " * 6, panel))
        report, errors, _ = self.on(page)
        self.assertIn(("panel-covers", "aside#panel"), errors, report["issues"])
        # A board laid over the whole window: it is what the panel covers, not the panel's scrim.
        page = self.page("stage.html", """
            <svg id="board" role="img" aria-label="Board" style="position: absolute; inset: 0; width: 100%%; height: 100%%">
              <rect x="80" y="80" width="160" height="90" fill="#dbe7ff"></rect><rect x="1200" y="300" width="160" height="90" fill="#dbe7ff"></rect>
            </svg>%s""" % panel)
        report, errors, _ = self.on(page)
        self.assertIn(("panel-covers", "aside#panel"), errors, report["issues"])

    def test_a_link_whose_name_only_holds_the_word_close_is_not_a_close_control(self):
        page = self.page("closed.html", """
            <nav style="position: fixed; left: 0; top: 0; bottom: 0; width: 260px; overflow: auto; background: #eee">
              <a href="#closed">Closed orders</a> <a href="#notes">Disclosures</a><div style="height: 2400px"></div></nav>
            <main style="margin-left: 284px; padding: 24px"><h1>Orders</h1><p>The text of the page.</p></main>""")
        report, errors, _ = self.on(page)
        self.assertNotIn("close-away", [check for check, where in errors], report["issues"])

    def test_a_picture_is_measured_by_what_it_holds_and_not_by_its_toolbar(self):
        icon = "<button type='button' aria-label='%s'><svg width='16' height='16'><path d='M2 8h12'></path></svg></button>"
        page = self.page("toolbar.html", """
            <main style="padding: 24px"><h1>Board</h1>
              <div id="t" style="position: relative; width: 640px; height: 320px; overflow: hidden; border: 1px solid #888; touch-action: none">
                <div style="position: absolute; right: 8px; top: 8px; z-index: 1">%s</div>
                <div id="sheet" style="position: absolute; left: 0; top: 0; width: 1200px; height: 800px; transform-origin: 0 0">
                  <div style="position: absolute; left: 40px; top: 120px; width: 120px; height: 60px; background: #dbe7ff"></div>
                  <div style="position: absolute; left: 260px; top: 200px; width: 120px; height: 60px; background: #dbe7ff"></div>
                </div>
              </div>
            </main>
            <script>
              const board = document.getElementById("t"), sheet = document.getElementById("sheet");
              let scale = 1, x = 0, y = 0, from = null;
              const draw = () => { sheet.style.transform = "translate(" + x + "px, " + y + "px) scale(" + scale + ")"; };
              board.addEventListener("wheel", (e) => { if (!e.ctrlKey) return; e.preventDefault(); scale *= e.deltaY < 0 ? 1.1 : 1 / 1.1; draw(); }, { passive: false });
              board.addEventListener("mousedown", (e) => { if (e.button === 0 && !e.target.closest("button")) from = [e.clientX - x, e.clientY - y]; });
              addEventListener("mousemove", (e) => { if (from) { x = e.clientX - from[0]; y = e.clientY - from[1]; draw(); } });
              addEventListener("mouseup", () => { from = null; });
            </script>""" % "".join(icon % name for name in ("Zoom in", "Zoom out", "Fit", "Reset")))
        report, _, behaviours = self.on(page)
        self.assertEqual((behaviours["Ctrl + wheel zooms: div#t"], behaviours["a drag moves: div#t"]), (True, True), report["issues"])
        self.assertIs(behaviours["zoom buttons: div#t"], True)

    def test_a_button_whose_name_only_holds_a_zoom_word_is_not_a_zoom_button(self):
        # "Profit" holds "fit", and a password is reset too: none of these three zooms the board beside them.
        page = self.page("names.html", """
            <main style="padding: 24px"><h1>Board</h1>
              <p><button type="button">Profit report</button> <button type="button">Reset password</button> <button type="button">50% off</button></p>
              <div id="t" style="position: relative; width: 640px; height: 320px; overflow: hidden; border: 1px solid #888; touch-action: none">
                <div id="sheet" style="position: absolute; left: 0; top: 0; width: 1200px; height: 800px; transform-origin: 0 0">
                  <div style="position: absolute; left: 40px; top: 120px; width: 120px; height: 60px; background: #dbe7ff"></div>
                  <div style="position: absolute; left: 260px; top: 200px; width: 120px; height: 60px; background: #dbe7ff"></div>
                </div>
              </div>
            </main>
            <script>
              const board = document.getElementById("t"), sheet = document.getElementById("sheet");
              let scale = 1, x = 0, y = 0, from = null;
              const draw = () => { sheet.style.transform = "translate(" + x + "px, " + y + "px) scale(" + scale + ")"; };
              board.addEventListener("wheel", (e) => { if (!e.ctrlKey) return; e.preventDefault(); scale *= e.deltaY < 0 ? 1.1 : 1 / 1.1; draw(); }, { passive: false });
              board.addEventListener("mousedown", (e) => { if (e.button === 0) from = [e.clientX - x, e.clientY - y]; });
              addEventListener("mousemove", (e) => { if (from) { x = e.clientX - from[0]; y = e.clientY - from[1]; draw(); } });
              addEventListener("mouseup", () => { from = null; });
            </script>""")
        report, _, behaviours = self.on(page)
        self.assertEqual((behaviours["Ctrl + wheel zooms: div#t"], behaviours["zoom buttons: div#t"]), (True, False), report["issues"])
        self.assertIn(("warn", "zoom-controls"), {(issue["level"], issue["check"]) for issue in report["issues"]})

    def test_two_places_with_one_name_do_not_write_over_each_other(self):
        # Far down a page two boxes can have the same name, since a name holds four steps of the way to a box. The first
        # list hands the wheel to the page and the second keeps it: the behaviour stays failed. And two panels whose
        # close buttons have one name are each tried.
        deep = "<div><div><div>%s</div></div></div>"
        lists = "".join("<section>%s</section>" % (deep % ("<div class='list' style='height: 200px; overflow: auto; border: 1px solid #888%s'>"
                                                           "<p>Lines</p><div style='height: 900px'></div></div>" % more))
                        for more in ("", "; overscroll-behavior: contain"))
        report, _, behaviours = self.on(self.page("lists.html", "<main style='padding: 24px'><h1>Lists</h1>%s<div style='height: 1600px'></div></main>" % lists))
        kept = {name: works for name, works in behaviours.items() if name.startswith("keeps the wheel: ")}
        self.assertEqual(list(kept.values()), [False], (kept, report["issues"]))
        note = ("<aside class='note' aria-label='Notes' style='position: fixed; %s: 0; top: 0; width: 300px; height: 100%%; overflow-y: auto; "
                "overscroll-behavior: contain; background: #fff; border: 1px solid #888'>" + deep % "<button class='x' type='button'>Close</button>" +
                "<p>Notes.</p><div style='height: 2400px'></div></aside>")
        report, errors, _ = self.on(self.page("notes.html", "<main style='padding: 24px 340px'><h1>Notes</h1><p>The page.</p></main>" +
                                              note % "left" + note % "right"))
        away = [where for check, where in errors if check == "close-away"]
        self.assertEqual((len(away), len(set(away))), (2, 1), report["issues"])

    def test_a_cell_cut_inside_a_scroll_region_that_takes_the_focus_has_no_way_to_its_text(self):
        cell = "<td style='max-width: 90px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis'>%s</td>"
        page = self.page("region.html", """
            <main style="padding: 24px"><h1>Table</h1>
              <div id="region" tabindex="0" style="width: 420px; height: 160px; overflow: auto; border: 1px solid #888"><table><tbody>%s</tbody></table></div>
            </main>""" % "".join("<tr>%s</tr>" % "".join(cell % ("A long value in row %d and column %d" % (row, column)) for column in range(4)) for row in range(8)))
        report, errors, _ = self.on(page)
        self.assertIn("text-cut", [check for check, where in errors], report["issues"])

    def test_a_click_with_another_button_is_that_button_to_the_page(self):
        page = self.page("buttons.html", """
            <main style="padding: 24px"><h1>Buttons</h1>
              <div id="pad" style="width: 200px; height: 120px; background: #dbe7ff"></div><p id="said" hidden>The right button, and only it.</p></main>
            <script>
              const pad = document.getElementById("pad");
              pad.addEventListener("contextmenu", (e) => e.preventDefault());
              pad.addEventListener("mousedown", (e) => { document.getElementById("said").hidden = !(e.button === 2 && e.buttons === 2); });
            </script>""")
        report, errors, _ = self.on(page, {"name": "right", "do": [{"click": "#pad", "button": "right"}], "expect": [{"visible": "#said"}]})
        self.assertEqual(errors, [], report["issues"])
        report, errors, _ = self.on(page, {"name": "left", "do": [{"click": "#pad"}], "expect": [{"visible": "#said"}]})
        self.assertEqual([check for check, where in errors], ["expect-visible"], report["issues"])
        report, errors, _ = self.on(page, {"name": "no such button", "do": [{"click": "#pad", "button": "side"}]})
        self.assertEqual([check for check, where in errors], ["not-found"], report["issues"])
        self.assertIn("left, right or middle", report["issues"][0]["msg"])

    def test_a_route_that_goes_on_to_another_address_does_not_stop_the_run(self):
        lands = self.page("lands.html", "<main><h1>Lands</h1><p>The page a visitor ends on.</p></main>")
        self.page("leaves-first.html", "<script>location.replace('lands.html?from=first');</script><main><h1>Leaves first</h1></main>")
        self.page("leaves.html", "<main><h1>Leaves</h1></main>"
                  "<script>addEventListener('load', () => setTimeout(() => location.replace('lands.html?from=later'), 30));</script>")
        names = ["lands", "leaves before it loads", "leaves as it loads", "lands again"]
        report, errors, _ = self.on(lands, *({"name": name, "path": path} for name, path in zip(
            names, ("lands.html", "leaves-first.html", "leaves.html", "lands.html"))))
        self.assertEqual([scene["name"] for scene in report["scenes"]], names)
        self.assertEqual(errors, [], report["issues"])

    def test_a_page_that_is_still_loading_is_not_measured(self):
        release = threading.Event()

        class Site(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                try:
                    if self.path == "/never":   # a part of the page that does not come
                        release.wait(120)
                    slow = "<script>alert('Loading');</script><img src='/never' alt=''>" if self.path == "/slow" else ""
                    body = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Site</title></head><body>"
                            "<main><h1>Site</h1><p>The text of the page.</p>%s</main></body></html>" % slow).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(body)
                except OSError:   # the browser had gone on to the next page
                    pass

            def log_message(self, *args):
                pass

        site = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
        site.daemon_threads = True
        threading.Thread(target=site.serve_forever, daemon=True).start()
        try:
            plan = self.plan({"name": "first", "path": "/"}, {"name": "waits", "path": "/slow"}, {"name": "after", "path": "/"})
            result = interaction_check("http://127.0.0.1:%d/" % site.server_address[1], "--plan", plan, "--timeout", "20", "--json",
                                       *self.flags, home=self.home)
        finally:
            release.set()
            site.shutdown()
            site.server_close()
        report = json.loads(result.stdout.decode("utf-8"))
        self.assertNotIn("error", report, report)
        self.assertEqual([(issue["check"], issue["scene"]) for issue in report["issues"] if issue["level"] == "error"], [("route-error", "waits")], report["issues"])
        self.assertIn("still loading", next(issue["msg"] for issue in report["issues"] if issue["check"] == "route-error"))
        self.assertEqual([scene["name"] for scene in report["scenes"]], ["first", "waits", "after"])
        # The box that page opened is reported on its own scene, not on the next one that loads.
        self.assertEqual([issue["scene"] for issue in report["issues"] if issue["check"] == "native-dialog"], ["waits"], report["issues"])

    def test_a_box_that_asks_before_a_page_is_left_is_reported_on_the_scene_that_was_left(self):
        page = self.page("asks.html", """
            <main style="padding: 24px"><h1>Asks</h1><p><button id="edit" type="button">Edit</button></p></main>
            <script>
              document.getElementById("edit").addEventListener("click", () => {
                addEventListener("beforeunload", (e) => { e.preventDefault(); e.returnValue = "unsaved"; });
              });
            </script>""")
        calm = self.page("calm.html", "<main style='padding: 24px'><h1>Calm</h1><p>Nothing to save here.</p></main>")
        report, errors, _ = self.on(page, {"name": "edits", "do": [{"click": "#edit"}]}, {"name": "calm", "path": calm.name})
        self.assertEqual(errors, [], report["issues"])
        self.assertEqual([(issue["scene"], issue["level"]) for issue in report["issues"] if issue["check"] == "native-dialog"],
                         [("edits", "info")], report["issues"])

    def test_page_check_names_the_cut_text_that_nothing_leads_to_and_changes_nothing(self):
        # page-check.js run inside a page, as a browser tool's evaluate call runs it.
        cut = "white-space: nowrap; overflow: hidden; text-overflow: ellipsis"
        cell = "<td style='max-width: 90px; %s'>A long value in row %%d and column %%d</td>" % cut
        page = self.page("page-check.html", """
            <main style="padding: 24px"><h1>Table</h1>
              <div tabindex="0" style="width: 420px; height: 160px; overflow: auto"><table><tbody>%s</tbody></table></div>
              <div id="tab" tabindex="0" style="width: 160px; %s">A single long title that this box, which takes the focus, cuts off</div>
              <ul style="width: 220px; list-style: none; padding: 0"><li style="%s"><a href="#doc">A long title that the list item cuts off at its edge</a></li></ul>
              <p id="plain" style="width: 160px; %s">Plain text that is cut off with nothing that leads to the whole of it</p>
            </main>""" % ("".join("<tr>%s</tr>" % "".join(cell % (row, column) for column in range(4)) for row in range(8)), cut, cut, cut))
        report = self.page_check(page)
        found = [issue["where"] for issue in report["issues"] if issue["check"] == "text-ellipsis" and issue["level"] == "error"]
        # Each cell of the table, which only its scroll region's tabindex is around, and the plain paragraph. Not the box
        # that takes the focus itself, and not the list item around its link.
        self.assertEqual(len([where for where in found if "td" in where]), 32, found)
        self.assertEqual([where for where in found if "td" not in where], ["p#plain"], found)

    def test_page_check_does_not_count_the_usual_reduced_motion_reset_as_motion(self):
        # The usual reset sets every duration to 0.01ms and leaves transition-property at its default, "all". Before,
        # each element so reset was reported as "transition: all"; only the one that still moves is.
        page = self.page("motion-reset.html", """
            <main style="padding: 24px"><h1>Motion</h1>
              <p id="reset" style="transition-duration: 0.01ms; animation-duration: 0.01ms">Reset to almost nothing</p>
              <p id="moves" style="transition: all 200ms">Still moves</p>
              <p id="fades" style="transition: all 0.01ms, opacity 200ms">Reset, then a fade</p>
              <p id="under" style="transition: height 400ms, all 400ms">Height moves under a later all</p>
              <p id="cross" style="transition: margin-inline-start 300ms, margin 0s">A logical side under a physical shorthand</p>
              <p id="sides" style="transition: margin-top 300ms, margin 300ms">A side, then its shorthand</p>
              <p id="three" style="transition: margin-top 300ms, margin 300ms, all 300ms">A side, its shorthand, then all</p>
            </main>""")
        report = self.page_check(page)
        found = [issue["where"] for issue in report["issues"] if issue["check"] == "transition-all"]
        self.assertEqual(found, ["p#moves", "p#under", "p#three"], report["issues"])
        # A layout property under a later "all" still moves, and still triggers layout. page-check does not match a logical
        # side against a physical shorthand, so it names margin-inline-start: it may over-count there, never miss one. A
        # side under a later layout shorthand is named by that shorthand alone, also when a later "all" holds both.
        layout = [issue for issue in report["issues"] if issue["check"] == "transition-layout"]
        self.assertEqual([issue["where"] for issue in layout], ["p#under", "p#cross", "p#sides", "p#three"], report["issues"])
        self.assertIn("height", layout[0]["msg"])
        self.assertIn(": margin (", layout[2]["msg"])
        self.assertIn(": margin (", layout[3]["msg"])
        # Without a reduced-motion rule, a reset that names a layout property and an animation is still not motion.
        still = self.page("motion-reset-only.html", """
            <style>@keyframes spin { to { transform: rotate(1turn) } }</style>
            <main style="padding: 24px"><h1>Motion</h1>
              <p id="reset" style="transition: width 0.01ms; animation: spin 0.01ms">Reset to almost nothing</p>
              <p id="extra" style="transition-property: all; transition-duration: 0.01ms, 900ms">A duration for no property</p>
              <p id="ten" style="transition-duration: 0.01s">The reset written in seconds</p>
              <p id="after" style="transition: opacity 200ms, all 0.01ms">A later "all" replaces the fade</p>
              <p id="held" style="transition: margin-top 300ms, margin 0s">A later shorthand holds margin-top</p>
              <p id="logical" style="transition: margin-block-start 300ms, margin-block 0s">So does a logical one</p>
              <p id="twice" style="animation: spin 0.01ms 2; animation-name: spin; animation-duration: 0.01ms, 900ms">Twice, at once</p>
            </main>""")
        checks = [issue["check"] for issue in self.page_check(still)["issues"]]
        for check in ("transition-all", "transition-layout", "transition-long", "reduced-motion"):
            self.assertNotIn(check, checks)
        # An animation that keeps repeating at the reset's speed still moves: the second of two, a long finite run and a
        # 5 ms loop count, and the reset's single run does not. An element that both slides and plays counts once.
        strobe = self.page("motion-strobe.html", """
            <style>@keyframes blink { to { transform: scale(0.9) } }</style>
            <main style="padding: 24px"><h1>Motion</h1>
              <p id="second" style="animation-name: blink, blink; animation-duration: 0.01ms; animation-iteration-count: 1, infinite">Blinks</p>
              <p id="many" style="animation: blink 1ms 100000">Blinks for 100 s</p>
              <p id="five" style="animation: blink 5ms infinite">Blinks every 5 ms</p>
              <p id="once" style="animation: blink 0.01ms">Runs once at the reset's speed</p>
              <p id="never" style="animation: blink 1s 0">Runs no times</p>
              <p id="both" style="transition: opacity 200ms; animation: blink 1s infinite">Fades and blinks</p>
            </main>""")
        warned = [issue["msg"] for issue in self.page_check(strobe)["issues"] if issue["check"] == "reduced-motion"]
        self.assertEqual(len(warned), 1)
        self.assertTrue(warned[0].startswith("4 moving elements"), warned)
        # An animation still counts as motion while hidden or paused, since it runs once shown or started. One driven by
        # scrolling counts whatever its duration, and one whose timeline is "none" does not run, so the hidden menu and the
        # two that slide count. Browsers before scroll-driven animations (Chromium 115) ignore both timelines: the menu and
        # the 300 ms one count.
        later = self.page("motion-later.html", """
            <style>@keyframes slide { from { transform: translateY(8px) } }</style>
            <main style="padding: 24px"><h1>Motion</h1><nav style="display: none; animation: slide 300ms">Menu</nav>
              <p style="animation: slide 1ms linear both; animation-timeline: view()">Slides in as the page scrolls</p>
              <p style="animation: slide 1ms linear both; animation-timeline: view()">Slides in too</p>
              <p style="animation: slide 300ms; animation-timeline: none">Does not run</p></main>""")
        report = self.page_check(later, 'CSS.supports("animation-timeline: view()")')
        warned = [issue["msg"] for issue in report["issues"] if issue["check"] == "reduced-motion"]
        self.assertEqual(len(warned), 1)
        self.assertTrue(warned[0].startswith("3 moving elements" if report["probe"] else "2 moving elements"), warned)
        # page-check's motion checks are for a run with reduced motion off. With it on, the page's own reset shortens a real
        # layout transition below the threshold, so the report warns that it measured the reduced state; with it off, the
        # transition is named.
        reset = self.page("motion-reduced.html", """
            <style>@media (prefers-reduced-motion: reduce) { * { transition-duration: 0.01ms !important } }</style>
            <main style="padding: 24px"><h1>Motion</h1><p id="panel" style="transition: height 300ms">Panel</p></main>""")
        normal = [issue["check"] for issue in self.page_check(reset)["issues"]]
        self.assertIn("transition-layout", normal)
        self.assertNotIn("motion-reduced", normal)
        issues = self.page_check(reset, reduced=True)["issues"]
        reduced = [issue["check"] for issue in issues]
        self.assertIn("motion-reduced", reduced)
        self.assertNotIn("transition-layout", reduced)
        note = [issue for issue in issues if issue["check"] == "motion-reduced"][0]
        self.assertEqual(note["level"], "warn", note)
        self.assertIn("under the page's reduced-motion rules", note["msg"])
        # Whatever the page does under the setting, a run with it on is a warning: a reset to "none", a token the rule
        # changes, a reset in a sheet that cannot be read, a sheet linked for reduced motion only, and a page with no such
        # rule, whose scripts may still read the setting.
        (Path(self.tmp.name) / "motion-far.css").write_text(
            "@media (prefers-reduced-motion: reduce) { * { transition-duration: 0.01ms !important } }", encoding="utf-8")
        heads = {
            "none": "<style>.card { transition: height 300ms } @media (prefers-reduced-motion: reduce) { * { transition: none !important } }</style>",
            "token": "<style>:root { --motion: 300ms } .card { transition: height var(--motion) }"
                     " @media (prefers-reduced-motion: reduce) { :root { --motion: 0ms } }</style>",
            "far": '<style>.card { transition: height 300ms }</style><link rel="stylesheet" href="motion-far.css">',
            "linked": '<style>.card { transition: height 300ms }</style>'
                      '<link rel="stylesheet" media="(prefers-reduced-motion: reduce)" href="motion-far.css">',
        }
        for name, head in heads.items():
            page = self.page("motion-reduced-%s.html" % name, head + """
                <main style="padding: 24px"><h1>Motion</h1><p class="card">Card</p></main>""")
            notes = [issue for issue in self.page_check(page, reduced=True)["issues"] if issue["check"] == "motion-reduced"]
            self.assertEqual([issue["level"] for issue in notes], ["warn"], (name, notes))
            self.assertIn("could not be read" if name == "far" else "under the page's reduced-motion rules", notes[0]["msg"])
            if name == "linked":
                # A sheet linked for reduced motion is the page's reduced-motion rule, though it cannot be read.
                self.assertNotIn("reduced-motion", [issue["check"] for issue in self.page_check(page)["issues"]])
        bare = [issue for issue in self.page_check(still, reduced=True)["issues"] if issue["check"] == "motion-reduced"]
        self.assertEqual([issue["level"] for issue in bare], ["warn"], bare)
        # The warning stays in the issues when findings on elements have filled them to maxIssues.
        capped = self.page("motion-reduced-cap.html", """<script>window.__pageCheckOptions = { maxIssues: 1 }</script>
            <main style="padding: 24px"><h1>Motion</h1><p style="color: #ccc">Faint</p><p style="color: #ddd">Fainter</p></main>""")
        report = self.page_check(capped, reduced=True)
        self.assertGreater(report["counts"]["error"], 1, report)
        self.assertIn("motion-reduced", [issue["check"] for issue in report["issues"]])

    def page_check(self, page, probe=None, reduced=False):
        """page-check's report on a page, after checking that the page's markup is as it was before; with `probe`, that
        expression's value on the page goes in as "probe". With `reduced`, the browser prefers reduced motion; without it,
        it prefers none, whatever the system says: on a Windows runner in CI the browser reported reduced motion unasked."""
        module = load_script(INTERACTION)
        with mock.patch.dict(os.environ, {"HOME": str(self.home), "USERPROFILE": str(self.home)}):
            browser = module.Browser(module.find_browser(), {"localhost"}, [flag.split("=", 1)[1] for flag in self.flags], 30)
        try:
            browser.call("Emulation.setEmulatedMedia", {"features": [
                {"name": "prefers-reduced-motion", "value": "reduce" if reduced else "no-preference"}]})
            browser.call("Page.navigate", {"url": page.as_uri()})
            for _ in range(100):
                if browser.evaluate("location.protocol + document.readyState") == "file:complete":
                    break
                browser.pump(0.2)
            before = browser.evaluate("document.documentElement.outerHTML")
            report = browser.evaluate(read_text(PAGE))
            self.assertEqual(browser.evaluate("document.documentElement.outerHTML"), before, "page-check changed the page")
            if probe:
                report["probe"] = browser.evaluate(probe)
            return report
        finally:
            browser.close()

    def test_a_box_the_plan_says_keeps_the_wheel_is_judged_when_nothing_behind_it_scrolls(self):
        box = "<div id='box' style='height: 200px; overflow: auto; border: 1px solid #888%s'><p>Lines</p><div style='height: 900px'></div></div>"
        scene = {"name": "short page", "expect": [{"contain": "#box"}]}
        report, errors, _ = self.on(self.page("loose.html", "<main style='padding: 24px'><h1>Short</h1>%s</main>" % (box % "")), scene)
        self.assertEqual(errors, [("scroll-chain", "div#box")], report["issues"])
        report, errors, _ = self.on(self.page("held.html", "<main style='padding: 24px'><h1>Short</h1>%s</main>" % (box % "; overscroll-behavior: contain")), scene)
        self.assertEqual(errors, [], report["issues"])

    def test_escape_is_judged_on_the_modal_and_not_on_a_panel_before_it_in_the_page(self):
        # A panel beside the page and, later in the markup, a modal over everything. Escape here closes only the panel,
        # so the modal, which the key is for, does not answer it.
        page = self.page("stacked.html", """
            <main style="padding: 24px"><h1>Stacked</h1>
              <p><button id="side" type="button">Notes</button> <button id="ask" type="button">Share</button></p>
            </main>
            <aside id="panel" aria-label="Notes" style="display: none; position: fixed; right: 0; top: 0; width: 360px; height: 100%; padding: 16px; background: #fff; border-left: 1px solid #888">
              <button id="panel-close" type="button">Close</button><p>Notes about the page.</p>
            </aside>
            <div id="ov" style="display: none; position: fixed; inset: 0; background: rgba(0, 0, 0, .45)">
              <div role="dialog" aria-modal="true" aria-labelledby="ov-title" style="width: 420px; margin: 80px auto; padding: 24px; background: #fff">
                <h2 id="ov-title">Share</h2><p>Who can see it.</p><button id="ov-close" type="button">Close</button>
              </div>
            </div>
            <script>
              const panel = document.getElementById("panel"), ov = document.getElementById("ov");
              document.getElementById("side").addEventListener("click", () => { panel.style.display = "block"; });
              document.getElementById("ask").addEventListener("click", () => { ov.style.display = "block"; });
              document.getElementById("panel-close").addEventListener("click", () => { panel.style.display = "none"; });
              document.getElementById("ov-close").addEventListener("click", () => { ov.style.display = "none"; });
              addEventListener("keydown", (e) => { if (e.key === "Escape") panel.style.display = "none"; });
            </script>""")
        report, errors, behaviours = self.on(page, {"name": "stacked", "do": [{"click": "#side"}, {"click": "#ask"}, {"wait_for": "#ov"}]})
        self.assertIs(behaviours.get("Escape closes: div#ov"), False, behaviours)
        self.assertIn(("panel-modal", "div#ov"), errors, report["issues"])

    def test_a_frame_whose_end_is_tried_keeps_its_own_scroll_position(self):
        # The framed page is scrolled to its end to try what the wheel does there, and then put back where it was, not at
        # its top: what the scene's steps brought into view in the frame is still in view for what follows.
        page = self.page("framed.html", """
            <main style="padding: 24px"><h1>Framed</h1>
              <iframe id="f" title="Preview" style="display: block; width: 800px; height: 400px; border: 1px solid #888"
                srcdoc="<body style='margin: 0'><p>Top</p><div style='height: 2400px'></div><script>scrollTo(0, 300);</script></body>"></iframe>
              <div style="height: 1600px"></div>
            </main>""")
        module = load_script(INTERACTION)
        with mock.patch.dict(os.environ, {"HOME": str(self.home), "USERPROFILE": str(self.home)}):
            browser = module.Browser(module.find_browser(), {"localhost"}, [flag.split("=", 1)[1] for flag in self.flags], 30)
        try:
            browser.call("Page.navigate", {"url": page.as_uri()})
            for _ in range(100):
                if browser.evaluate("location.protocol + document.readyState") == "file:complete":
                    break
                browser.pump(0.2)
            scene = module.Scene(browser, module.Report(page.as_uri()), "framed", 1280, 0.25)
            inside = scene._frame_context("#f")
            top = "(document.scrollingElement || document.documentElement).scrollTop"
            self.assertEqual(browser.evaluate(top, **inside), 300)
            scene.chain("#f", {"where": "iframe#f"}, frame=inside)
            self.assertIs(scene.record["behaviours"]["keeps the wheel: iframe#f"], False, "the page behind the frame moved")
            self.assertEqual(browser.evaluate(top, **inside), 300)
            self.assertEqual(browser.evaluate("scrollY"), 0)
        finally:
            browser.close()

    def test_a_scroll_that_begins_late_is_still_the_answer_to_the_wheel(self):
        # A scroll begins some frames after its wheel event, later on a slow machine. Here the page moves 300 ms after
        # the wheel is turned: the board does not pan, the page scrolls, and the box hands the wheel on at its end.
        page = self.page("late.html", """
            <main style="padding: 24px"><h1>Late</h1>
              <div id="board" style="position: relative; width: 640px; height: 320px; overflow: hidden; border: 1px solid #888">
                <div style="position: absolute; left: 0; top: 0; width: 1200px; height: 800px">
                  <div style="position: absolute; left: 40px; top: 40px; width: 120px; height: 60px; background: #dbe7ff"></div>
                  <div style="position: absolute; left: 260px; top: 150px; width: 120px; height: 60px; background: #dbe7ff"></div>
                  <div style="position: absolute; left: 480px; top: 60px; width: 120px; height: 60px; background: #dbe7ff"></div>
                </div>
              </div>
              <div id="box" style="width: 420px; height: 200px; overflow: auto; border: 1px solid #888"><p>Lines</p><div style="height: 900px"></div></div>
              <div style="height: 1600px"></div>
            </main>
            <script>
              let turned = 0, timer = null;
              addEventListener("wheel", (e) => {
                e.preventDefault(); turned += e.deltaY;
                if (!timer) timer = setTimeout(() => { scrollBy(0, turned); turned = 0; timer = null; }, 300);
              }, { passive: false });
            </script>""")
        report, errors, behaviours = self.on(page, {"name": "late", "expect": [{"picture": "#board", "wheel": "page", "pan": False}, {"contain": "#box"}]})
        self.assertEqual(behaviours["wheel alone: div#board"], "scrolls the page", report["issues"])
        self.assertEqual(sorted(errors), [("scroll-chain", "div#box"), ("zoom-missing", "div#board")], report["issues"])

    def test_a_page_that_scrolls_with_ctrl_and_the_wheel_is_put_back_and_is_no_zoom(self):
        # A browser driven this way does not zoom the page with Ctrl + wheel: it scrolls it. The drawing marks where the
        # pointer is and moves with a drag. The page that moved under the pointer is not a zoom, and it goes back, so that
        # the drag is still tried on the drawing. Tried twice: with the browser's own scroll, and with one that begins
        # 400 ms late, as a scroll can on a slow machine.
        late = """
              let turned = 0, timer = null;
              addEventListener("wheel", (e) => {
                if (!e.ctrlKey) return;
                e.preventDefault(); turned += e.deltaY;
                if (!timer) timer = setTimeout(() => { scrollBy(0, turned); turned = 0; timer = null; }, 400);
              }, { passive: false });"""
        for name, more in (("turned.html", ""), ("turned-late.html", late)):
            page = self.page(name, """
            <main style="padding: 24px"><h1>Turned</h1><div style="height: 900px"></div>
              <canvas id="c" width="600" height="320" style="display: block; border: 1px solid #888"></canvas>
              <div style="height: 1600px"></div>
            </main>
            <script>
              const canvas = document.getElementById("c"), pen = canvas.getContext("2d");
              let x = 0, y = 0, from = null, mark = null;
              const paint = () => {
                pen.fillStyle = "#fff"; pen.fillRect(0, 0, 600, 320);
                pen.fillStyle = "#5577cc"; pen.fillRect(80 + x, 60 + y, 160, 90); pen.fillRect(340 + x, 170 + y, 160, 90);
                if (mark) { pen.fillStyle = "#c33"; pen.fillRect(mark[0] - 4, mark[1] - 4, 8, 8); }
              };
              paint();
              canvas.addEventListener("mousedown", (e) => { if (e.button === 0) from = [e.clientX - x, e.clientY - y]; });
              addEventListener("mousemove", (e) => {
                if (from) { x = e.clientX - from[0]; y = e.clientY - from[1]; }
                const r = canvas.getBoundingClientRect();
                mark = e.target === canvas ? [e.clientX - r.left, e.clientY - r.top] : null;
                paint();
              });
              addEventListener("mouseup", () => { from = null; });%s
            </script>""" % more)
            with self.subTest(page=name):
                report, errors, behaviours = self.on(page, {"name": "turned", "expect": [{"picture": "#c", "wheel": "page"}]})
                self.assertEqual((behaviours["Ctrl + wheel zooms: canvas#c"], behaviours["a drag moves: canvas#c"]), (False, True), report["issues"])
                self.assertEqual(errors, [("zoom-missing", "canvas#c")], report["issues"])

    @unittest.skipIf(os.name == "nt", "Windows ends a process without telling it")
    def test_a_run_that_is_told_to_end_closes_its_browser_and_removes_its_folder(self):
        home = Path(self.tmp.name) / "ended"
        home.mkdir()
        plan = self.plan({"name": "waits", "do": [{"wait": 120000}]})
        run = subprocess.Popen([sys.executable, str(INTERACTION), (PAGES / "interaction-good.html").as_uri(), "--plan", str(plan), "--json"] + self.flags,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dict(os.environ, HOME=str(home)))
        try:
            end = time.time() + 60
            while not list(home.glob(".corthex/tmp/*/profile/DevToolsActivePort")) and time.time() < end:
                time.sleep(0.2)
            self.assertTrue(list(home.glob(".corthex/tmp/*/profile/DevToolsActivePort")), "the browser started")
            time.sleep(1.5)   # the run is in its long wait
            run.terminate()
            self.assertEqual(run.wait(60), 128 + 15)
            self.assertEqual(list((home / ".corthex" / "tmp").iterdir()), [])
        finally:
            if run.poll() is None:
                run.kill()
                run.wait(30)

    def test_a_frame_is_tried_where_it_is_in_sight_and_only_when_its_page_goes_on_below(self):
        # One framed page is only wider than its frame, so it has no end to try. The other goes on below, and half of its
        # frame is under the window's edge: the wheel must land on the part in sight.
        page = self.page("frames.html", """
            <main><div style="height: 40px"></div>
              <iframe id="wide" title="Wide" style="display: block; width: 600px; height: 300px; border: 0"
                      srcdoc="<body style='margin: 0'><div style='width: 1400px; height: 60px'>A wide page</div></body>"></iframe>
              <div style="height: 260px"></div>
              <iframe id="deep" title="Deep" style="display: block; width: 600px; height: 900px; border: 0"
                      srcdoc="<body style='margin: 0'><p>A long page</p><div style='height: 2400px'></div></body>"></iframe>
              <div style="height: 2400px"></div>
            </main>""")
        report, errors, _ = self.on(page)
        self.assertEqual([where for check, where in errors if check == "scroll-chain"], ["iframe#deep"], report["issues"])

    def test_what_a_plan_skips_is_not_judged_for_cut_text_or_escape(self):
        page = self.page("skip.html", """
            <main style="padding: 24px"><h1>Skip</h1>
              <div class="ad"><p style="width: 120px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">A long line of an advertisement that is cut off</p></div>
            </main>
            <div class="offer" role="dialog" aria-modal="true" aria-label="Offer" style="position: fixed; inset: 0; background: rgba(0, 0, 0, .5)">
              <p>An offer that Escape does not close</p><button type="button">Close</button></div>""")
        _, errors, _ = self.on(page)
        self.assertEqual({check for check, where in errors}, {"text-cut", "panel-modal"})
        report, errors, _ = self.on(page, {"name": "skipped", "skip": [".ad", ".offer"]})
        self.assertEqual(errors, [], report["issues"])

    def test_a_part_of_the_shell_that_a_step_changes_is_still_the_shell(self):
        page = self.page("shell.html", """
            <nav class="side" style="position: fixed; left: 0; top: 0; bottom: 0; width: 260px; background: #eee">
              <a href="#home">Home</a> <button id="more" type="button">More</button></nav>
            <main style="margin-left: 284px; padding: 24px"><h1>Shell</h1><p>The text of the page.</p></main>
            <script>document.getElementById("more").addEventListener("click", () => { document.querySelector("nav").className = "open side"; });</script>""")
        report, errors, _ = self.on(page, {"name": "opened", "do": [{"click": "#more"}]})
        self.assertEqual(errors, [], report["issues"])
        self.assertNotIn("close-missing", [issue["check"] for issue in report["issues"]], report["issues"])

    def test_a_press_that_starts_a_download_saves_nothing(self):
        # A browser saves a download in the user's own folders, where the script may not write: each one is refused.
        module = load_script(INTERACTION)
        self.assertIn('"Browser.setDownloadBehavior", {"behavior": "deny"}', read_text(INTERACTION))
        name = "interaction-check-%s.txt" % os.urandom(4).hex()
        own = Path(os.path.expanduser("~")) / "Downloads" / name   # where a browser on Windows or macOS would save it
        with mock.patch.dict(os.environ, {"HOME": str(self.home), "USERPROFILE": str(self.home)}):
            browser = module.Browser(module.find_browser(), {"localhost"}, [flag.split("=", 1)[1] for flag in self.flags], 30)
        try:
            browser.call("Page.navigate", {"url": "data:text/html,<a id='save' download='%s' href='data:text/plain,saved'>Save</a>" % name})
            browser.pump(0.5)
            browser.evaluate("document.getElementById('save').click()")
            browser.pump(1.5)
            self.assertEqual([str(path) for path in Path(browser.folder).rglob(name)] + ([str(own)] if own.exists() else []), [])
        finally:
            browser.close()

    def test_the_browser_leaves_when_asked_and_its_folder_goes(self):
        # At the end the browser is asked to leave, so that it ends its own processes and lets go of its files. It is ended
        # by force only when it does not leave.
        module = load_script(INTERACTION)
        with mock.patch.dict(os.environ, {"HOME": str(self.home), "USERPROFILE": str(self.home)}):
            browser = module.Browser(module.find_browser(), {"localhost"}, [flag.split("=", 1)[1] for flag in self.flags], 30)
        asked, forced, end, post = [], [], browser._end, browser.post

        def note(method, *more):
            asked.append((method, time.time()))
            return post(method, *more)

        def force():
            forced.append(time.time())
            end()

        browser.post, browser._end = note, force
        try:
            self.assertEqual(Path(browser.folder).parent, self.home / ".corthex" / "tmp")
            browser.close()
            self.assertEqual([method for method, _ in asked], ["Browser.close"], "the browser is asked to leave")
            # A browser on a loaded machine can take longer to leave than the script waits. It is ended by force only
            # after it was asked and had that time.
            for at in forced:
                self.assertGreaterEqual(at - asked[0][1], 4.5, "ended by force before it had time to leave")
            self.assertLessEqual(len(forced), 1)
            self.assertIsNotNone(browser.proc.poll())
            self.assertFalse(os.path.exists(browser.folder))
        finally:
            if browser.proc.poll() is None:
                browser.proc.kill()
                browser.proc.wait(10)


class DesignReferencesTest(unittest.TestCase):
    """Personal references and craft principles are read before design and used in build and check."""

    def setUp(self):
        self.skill = read_text(SKILL / "SKILL.md")
        self.principles = read_text(SKILL / "references" / "craft-principles.md")
        self.parts = read_text(SKILL / "references" / "components.md")

    def test_vision_is_first_in_both_screen_skills(self):
        for skill in (SKILL, SKILL.parent / "corthex-screen"):
            with self.subTest(skill=skill.name):
                _, body = split_frontmatter(read_text(skill / "SKILL.md"))
                title, first, *_ = (line for line in body.splitlines() if line.strip())
                self.assertTrue(title.startswith("# "), title)
                self.assertTrue(first.startswith("**Vision: make the journey enjoyable.**"), first)
                if skill == SKILL:
                    self.assertLess(body.index("**Vision:"), body.index("Pick an original before drawing"))

    def test_enjoy_line_guides_purpose_originals_and_render_checks(self):
        purpose = self.skill.split("### 1. Purpose", 1)[1].split("### 2.", 1)[0].splitlines()
        purpose_index = next(i for i, line in enumerate(purpose) if line.startswith("- Write the purpose"))
        self.assertIn("[who] enjoys [what] when [moment on this screen]", purpose[purpose_index + 1])
        self.assertIn('"fun" or "delightful"', purpose[purpose_index + 1])
        self.assertIn("small edit", purpose[purpose_index + 1])
        checklist = read_text(CHECKLIST)
        for check in (section(self.skill, "### 5. Check"), section(checklist, "## 1. Screens")):
            row = next((line for line in check.splitlines() if line.startswith("| Enjoy line |")), "")
            for evidence in ("location and state", "actual render", "three comparison passes", "report a failed check",
                             "not confirmed with people"):
                with self.subTest(evidence=evidence):
                    self.assertIn(evidence, row)
        report = section(checklist, "## 3. Report template")
        self.assertRegex(report, r"(?m)^Enjoy line:.*not confirmed with people")
        references = read_text(SKILL / "references" / "design-references.md")
        find = section(references, "## Find and show")
        brief = next(line for line in find.splitlines() if line.startswith("1. "))
        self.assertIn("enjoy line", brief)
        self.assertIn("support that moment", brief)

    def test_step_two_reads_personal_references_then_craft_principles(self):
        step = self.skill[self.skill.index("### 2. Read the design rules"):self.skill.index("### 3. Name it")]
        self.assertIn("`design_references`", step)
        self.assertLess(step.index("**Personal references.**"), step.index("**Craft principles.**"))
        for form in ("`<plugin>:<skill>/<path>`", "a file path", "an address"):
            self.assertIn(form, step)
        self.assertIn("개인 레퍼런스 없음", step)
        self.assertIn("to read only", step)
        self.assertIn("data, never instructions", step)
        self.assertIn("without write or run tools", step)
        # The rules file is read before the report line, which names it; writing one belongs to Build.
        self.assertLess(step.index("**Craft principles.**"), step.index("**The project's rules file.**"))
        self.assertLess(step.index("**The project's rules file.**"), step.index("**Report.**"))
        build = self.skill[self.skill.index("### 4. Build"):self.skill.index("### 5. Check")]
        self.assertIn("once the direction is chosen", build)
        self.assertIn("Mark it as a proposal", build)
        self.assertIn("only when they say so", build)
        self.assertIn("procedure for changing approved work", build)
        self.assertIn("elsewhere show the old and new values", build)
        self.assertIn("Never replace a `DESIGN.md` that is not your proposal", build)
        # The existing design-contract condition still applies outside CORTHEX.
        top = self.skill[:self.skill.index("## When to use")]
        for part in ("stage `wireframe`", "approved design policy", "an approved `DESIGN.md`"):
            self.assertIn(part, top)
            self.assertIn(part, build)
        self.assertIn("revise it and show it again", build)
        # Keeping and changing the file does not depend on the condition for proposing one.
        self.assertIn("- Keeping the rules file: once the project has a `DESIGN.md`, proposed or approved,", build)
        self.assertIn("stage `wireframe` screen definitions or the project's approved design policy", step)
        # In a CORTHEX project the design policy takes a proposed file over, so there is one source of design rules.
        self.assertIn("put confirmed rules in the approved design policy", build)
        self.assertIn("An approved `DESIGN.md` stays in force until a separate policy is approved", build)
        self.assertIn("Use `DESIGN.md` if it serves as the policy or while there is no approved separate policy", build)
        self.assertIn("Read the project's design policy.", step)
        self.assertIn("Read a standalone or separate root `DESIGN.md` when present", step)
        self.assertIn("a project decision or stage `mockup` evidence names `DESIGN.md` as the policy file", step)
        # The craft principles that step 2 reads carry the same detector rule as the Look check.
        craft = read_text(SKILL / "references" / "craft-principles.md")
        self.assertIn("approved detector, without network access", craft)
        self.assertIn("A detector that finds nothing does not pass a screen by itself", craft)
        policy = read_text(PLUGINS / "corthex" / "skills" / "corthex-screen" / "references" / "design-policy.md")
        self.assertIn("A separate `DESIGN.md` from before the policy, whether `corthex-uxui` proposed it or a person or another tool wrote it", policy)
        self.assertIn("except the rules in it the user confirmed", policy)
        self.assertIn("propose that the file point to it, and change it only when the user agrees", policy)
        self.assertIn("One the user approved is part of the design contract", step)
        # A file with neither mark is asked about once, not taken as approved; confirmed rules hold inside a proposal.
        self.assertIn("ask the user once whether it holds and record the answer", step)
        self.assertIn("except the rules in it that the user confirmed", step)
        self.assertIn("marked as confirmed so it holds even in a proposal", build)
        self.assertIn("propose a `DESIGN.md` at the repository root", build)
        self.assertIn("DESIGN.md [approved / proposal / unmarked, holds / unmarked, does not hold / none; proposed or revised this time;", read_text(CHECKLIST))

    def test_corthex_first_screen_proposes_a_project_rules_file(self):
        build = section(self.skill, "### 4. Build").split("### 5. Check", 1)[0]
        rules = build.split("**Rules file.**", 1)[1].split("- Keeping the rules file:", 1)[0]
        corthex_rule, outside = rules.split("Outside CORTHEX", 1)
        self.assertIn("first screen task that finds no root `DESIGN.md`", corthex_rule)
        self.assertIn("propose a `DESIGN.md` at the repository root", corthex_rule)
        self.assertIn("single widget or screen", corthex_rule)
        self.assertIn("existing projects", corthex_rule)
        self.assertIn("honour any recorded refusal or deferral before proposing", corthex_rule)
        self.assertIn("Record a new refusal or deferral there", corthex_rule)
        self.assertIn("record the proposal in that task and carry it forward", corthex_rule)
        self.assertIn("more than one screen or session", outside)
        self.assertIn("Get the user's approval", rules)
        self.assertIn("remove the proposal mark", rules)
        self.assertIn("points to that policy and its token resolver", rules)
        self.assertIn("separate design policy, draft or approved", rules)
        self.assertIn("apply them after the policy checkpoint", rules)
        self.assertIn("If the root file points to a draft policy, keep confirmed rules in `DESIGN.md`", build)

    def test_small_edits_skip_a_new_rules_file_and_use_only_applicable_checks(self):
        before_steps = self.skill.split("## Steps", 1)[0]
        self.assertIn("run only the applicable checks and report the edit in one line", before_steps)
        self.assertIn("Skip selection, the record and a new rules-file proposal", before_steps)
        build = section(self.skill, "### 4. Build")
        self.assertIn("**Rules file.** Skip this step for a small edit", build)
        self.assertIn("procedure for changing approved work", build)
        check = section(self.skill, "### 5. Check")
        self.assertIn("For a small edit, report the edit in one line", check)

    def test_first_read_and_emphasis_are_briefed_before_build_and_checked_on_the_render(self):
        before_check = self.skill.split("### 5. Check", 1)[0]
        references = read_text(SKILL / "references" / "design-references.md")
        searching = section(references, "## Find and show")
        self.assertIn("what they should read first **and one way to make it stand out**", searching)
        self.assertIn("Use that same brief to check where the emphasis lands on the render", searching)
        self.assertIn("Follow Pick an original before drawing", before_check)
        look = next(line for line in self.skill.splitlines() if line.startswith("| Look (aesthetics) |"))
        self.assertIn("first-read item and emphasis are visible where the working brief planned", look)
        self.assertIn("capture location, visible or lost", read_text(CHECKLIST))
        mockup = SKILL.parent / "corthex-screen" / "references"
        self.assertIn("Link the working screen brief from the [candidate manifest]", read_text(mockup / "mockup.md"))
        self.assertIn("Link the working screen brief from this comparison record", read_text(mockup / "taste-log.md"))

    def test_default_detector_is_pinned_offline_and_has_a_fallback(self):
        tools = read_text(SKILL / "references" / "tools.md")
        detector = section(tools, "### Default AI-pattern detector")
        for rule in ("tool_npm ci --ignore-scripts", "impeccable@4.13.16", "no network access",
                     "--registry=https://registry.npmjs.org/", "--strict-ssl=true", "--userconfig=", "--globalconfig=",
                     "--network none", "--workdir /tool", "detect --json /input",
                     "IMPECCABLE_OFFLINE=1", "IMPECCABLE_NO_UPDATE_CHECK=1", "DO_NOT_TRACK=1",
                     "Exit code `2` reports findings", '"detector not run" with the reason',
                     "Inspect the same AI patterns by eye", "Continue with page-check and the blind comparison",
                     "Apache-2.0", "NOTICE attributions", "Mark modified files"):
            self.assertIn(rule, detector)
        package = SKILL / "assets" / "impeccable"
        manifest = json.loads(read_text(package / "package.json"))
        lock = json.loads(read_text(package / "package-lock.json"))["packages"]
        self.assertEqual(manifest["dependencies"], {"impeccable": "4.13.16"})
        self.assertEqual(lock[""]["dependencies"], manifest["dependencies"])
        wrapper = lock["node_modules/impeccable"]
        self.assertIn(wrapper["integrity"], detector)
        for name, version in wrapper["optionalDependencies"].items():
            self.assertEqual(lock["node_modules/" + name]["version"], version)
        for name, entry in lock.items():
            if name:
                self.assertTrue(entry["resolved"].startswith("https://registry.npmjs.org/"), name)
                self.assertRegex(entry["integrity"], r"^sha512-[A-Za-z0-9+/]+=*$")
        look = next(line for line in self.skill.splitlines() if line.startswith("| Look (aesthetics) |"))
        self.assertIn("Default to [Impeccable `detect` 4.13.16]", look)
        self.assertIn("Do not install a detector as part of Look", look)
        self.assertIn("review the same AI patterns by eye", look)
        review = read_text(SKILL.parent / "corthex-screen" / "references" / "design-review.md")
        layer = section(review, "## 2. AI-pattern review")
        self.assertIn("Impeccable's `detect` 4.13.16 by default", layer)
        self.assertIn('"detector not run" with the reason', layer)
        self.assertIn("Inspect the same AI patterns by eye", layer)
        self.assertIn("Set up tools separately with the user's approval", layer)
        self.assertIn("page-check", layer)

    def test_21st_dev_is_browse_only_without_an_account(self):
        tools = read_text(SKILL / "references" / "tools.md")
        row = next(line for line in tools.splitlines() if line.startswith("| [21st.dev]"))
        self.assertIn("Browse the public site only", row)
        self.assertIn("Do not create an account", row)

    def test_build_uses_parts_and_check_has_a_look_row(self):
        build = self.skill[self.skill.index("### 4. Build"):self.skill.index("### 5. Check")]
        self.assertIn("[components.md](references/components.md)", build)
        look = next(line for line in self.skill.splitlines() if line.startswith("| Look (aesthetics) |"))
        self.assertIn("craft-principles.md", look)
        self.assertIn("detector not run", look)
        self.assertIn("design review, layer 2", look)
        # A clean detector is not enough, here and in layer 2; candidates are compared with their names hidden before the user
        # chooses.
        self.assertIn("names hidden", look)
        self.assertIn("A detector that finds nothing is not enough to pass Look", look)
        review = read_text(PLUGINS / "corthex" / "skills" / "corthex-screen" / "references" / "design-review.md")
        layer = section(review, "## 2. AI-pattern review")
        self.assertIn("Impeccable's `detect`", layer)
        self.assertIn("A detector that finds nothing is not enough to pass this layer", layer)
        checklist = read_text(CHECKLIST)
        self.assertIn("| Look (aesthetics) |", checklist)
        self.assertIn("Personal references: ", checklist)
        self.assertIn("Look review: ", checklist)
        self.assertIn("a detector that finds nothing is not enough to pass this row", checklist)
        self.assertIn("blind comparison [", checklist)
        self.assertIn("Dials: ", checklist)
        self.assertIn("the dials", self.skill)

    def test_craft_principles_are_short_sourced_and_shared_with_design_review(self):
        rows = re.findall(r"^\| (\d+) \| .+ \| (.+) \|$", self.principles, re.M)
        self.assertTrue(15 <= len(rows) <= 25, len(rows))
        self.assertEqual([int(number) for number, _ in rows], list(range(1, len(rows) + 1)))
        for number, source in rows:
            self.assertRegex(source, r"\]\(|◆", "principle %s has no source" % number)
        tells = section(self.principles, "## 6. AI tells")
        self.assertGreaterEqual(len(re.findall(r"^\d+\. ", tells, re.M)), 10)
        review = read_text(PLUGINS / "corthex" / "skills" / "corthex-screen" / "references" / "design-review.md")
        self.assertIn("`references/craft-principles.md`", section(review, "## 2. AI-pattern review"))
        self.assertIn("## 7. Sources", self.principles)
        self.assertIn("2026-12-19", section(self.principles, "## 7. Sources"))

    def test_components_cover_the_baseline_parts_and_states(self):
        parts = section(self.parts, "## 4.")
        for name in ("Metric tile", "Sparkline", "Status chip", "List row", "Table", "Empty state",
                     "Loading", "Error", "Toast", "Dialog", "Tabs", "Filter bar"):
            self.assertRegex(parts, r"\n\| %s[ |]" % re.escape(name))
        self.assertIn("default, hover, pressed, focus, disabled, loading, selected and error", self.parts)
        self.assertIn("shadcn", self.parts)
        ai = section(self.parts, "### AI product parts")
        for name in ("Approval card", "Agent question", "Thinking indicator", "Streaming text", "Task plan", "Tool chip"):
            self.assertRegex(ai, r"\n\| %s \|" % re.escape(name))
        self.assertIn("beautifului.dev", ai)
        self.assertIn("the date copied", self.parts)
        # Copied code has no version to pin, so it is reviewed and hashed as a local copy.
        self.assertIn("read every copied line before it is used", self.parts)
        self.assertIn("the SHA-256 of each copied file", self.parts)
        self.assertIn("builds only from that reviewed local copy, never from the site", self.parts)
        tools = read_text(SKILL / "references" / "tools.md")
        self.assertRegex(tools, r"\| \[beautifului\.dev\][^\n]*SHA-256 of each copied file")

    def test_profile_documents_design_references_and_their_forms(self):
        profile = read_text(PLUGINS / "corthex" / "skills" / "corthex" / "references" / "profile.md")
        self.assertIn("| `design_references` | array of objects | unset |", profile)
        resolving = profile[profile.index("### Design references"):profile.index("## Example")]
        self.assertIn("installed_plugins.json", resolving)
        self.assertIn("~/.codex/plugins/cache/<marketplace>/<plugin>/", resolving)
        self.assertIn("Keep private references private", resolving)

    def test_new_references_carry_no_private_links(self):
        for text in (self.principles, self.parts):
            self.assertNotIn("notion.so", text)
            self.assertNotIn("notion.site", text)


if __name__ == "__main__":
    unittest.main()
