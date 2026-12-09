"""Regression checks for the corthex-ax demo-recording scripts: video_qa, obs_control and
seed_self_mail. FFmpeg, OBS, Windows and SMTP are replaced by fakes."""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import smtplib
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins" / "corthex-ax" / "skills" / "corthex-ax-demo-recording" / "scripts"


def load(script):
    spec = importlib.util.spec_from_file_location("ax_rec_" + script, SCRIPTS / (script + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
        code = function(*args, **kwargs)
    return code, out.getvalue(), err.getvalue()


def box(kind, payload=b""):
    return struct.pack(">I4s", 8 + len(payload), kind) + payload


class FakeRaw:
    """Stands in for the FFmpeg process that writes raw mask frames."""

    def __init__(self, data, code=0, err=b""):
        self.stdout, self.stderr, self.code = io.BytesIO(data), io.BytesIO(err), code

    def wait(self):
        return self.code


class Temp(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="ax-rec-"))
        self.addCleanup(shutil.rmtree, self.dir, True)


class VideoQaTest(Temp):
    def setUp(self):
        super().setUp()
        self.qa = load("video_qa")
        self.video = self.dir / "demo.mp4"
        self.video.write_bytes(box(b"ftyp", b"isom") + box(b"moov") + box(b"mdat", b"\x00" * 64))
        self.info = {"streams": [{"codec_type": "video", "codec_name": "h264", "profile": "High", "pix_fmt": "yuv420p",
                                  "width": 1920, "height": 1080, "r_frame_rate": "30/1", "avg_frame_rate": "30/1"}],
                     "format": {"duration": "40.3"}}
        self.opts = {"size": (1920, 1080), "fps": 30.0, "min_s": None, "max_s": None, "max_mb": None, "allow_audio": False,
                     "sheets": None, "profile": None, "faststart": False, "masks": [], "dark_below": 100, "max_dark": 2}
        self.commands = []

    def fake_run(self, detector_code=0):
        def run(command, binary=False, timeout=600):
            self.commands.append(command)
            if "-show_streams" in command:
                return 0, json.dumps(self.info), ""
            if any("detect=" in c for c in command):
                return detector_code, "", "" if detector_code == 0 else "Error opening filter"
            return 0, "", ""
        return run

    def check(self, raw=None, detector_code=0, **opts):
        raw = raw or (lambda command: FakeRaw(b""))

        def open_raw(command):
            self.commands.append(command)
            return raw(command)

        with mock.patch.object(self.qa, "run", self.fake_run(detector_code)), mock.patch.object(self.qa, "open_raw", open_raw):
            return self.qa.check_file(self.video, "/abs/ffmpeg", "/abs/ffprobe", dict(self.opts, **opts))

    # Finding 1: never the current folder's copy of a program.
    @unittest.skipIf(os.name == "nt", "POSIX executable bits")
    def test_program_in_the_current_folder_is_not_chosen(self):
        here, elsewhere = self.dir / "here", self.dir / "bin"
        for folder in (here, elsewhere):
            folder.mkdir()
            program = folder / "ffmpeg"
            program.write_text("#!/bin/sh\n", encoding="utf-8")
            program.chmod(program.stat().st_mode | stat.S_IXUSR)
        old = os.getcwd()
        os.chdir(str(here))
        try:
            with mock.patch.dict(os.environ, {"PATH": os.pathsep.join([".", str(here), str(elsewhere)])}):
                self.assertEqual(self.qa.find_program("ffmpeg", "ffmpeg"), str(elsewhere / "ffmpeg"))
            with mock.patch.dict(os.environ, {"PATH": os.pathsep.join([".", str(here)])}):
                with self.assertRaises(self.qa.UsageError):
                    self.qa.find_program("ffmpeg", "ffmpeg")
        finally:
            os.chdir(old)
        with self.assertRaises(self.qa.UsageError):
            self.qa.find_program("./ffmpeg", "ffmpeg")

    # Finding 2: every input opened as a local file only; only .mp4 accepted.
    def test_every_input_is_local_only_and_only_mp4_is_taken(self):
        self.check(sheets=str(self.dir / "sheets"), masks=[self.qa.parse_mask("0,0,4,5@1-2")],
                   raw=lambda c: FakeRaw(bytes([250] * 20) * 30))
        self.assertGreaterEqual(len(self.commands), 6)
        for command in self.commands:
            position = command.index("-protocol_whitelist")
            self.assertEqual(command[position + 1], "file")
            target = command.index("-i") if "-i" in command else len(command) - 1
            self.assertLess(position, target)
        playlist = self.dir / "list.m3u8"
        playlist.write_text("#EXTM3U\n", encoding="utf-8")
        with mock.patch.object(self.qa, "find_program", lambda value, name: "/abs/" + name):
            code, _, err = quiet(self.qa.main, [str(playlist), "--ffmpeg", "x", "--ffprobe", "y"])
        self.assertEqual(code, 2)
        self.assertIn(".mp4", err)

    # Finding 8: a tool that does not finish is a usage error, not a crash.
    def test_a_timeout_is_reported(self):
        def slow(*args, **kwargs):
            raise subprocess.TimeoutExpired("ffprobe", 600)

        with mock.patch.object(self.qa.subprocess, "run", slow), \
                mock.patch.object(self.qa, "find_program", lambda value, name: "/abs/" + name):
            code, _, err = quiet(self.qa.main, [str(self.video), "--ffmpeg", "x", "--ffprobe", "y"])
        self.assertEqual(code, 2)
        self.assertIn("did not finish", err)

    # Finding 23: frame cadence, profile and faststart.
    def test_variable_rate_missing_rate_profile_and_faststart(self):
        self.assertEqual(self.check(profile="High", faststart=True)["findings"], [])
        self.info["streams"][0]["avg_frame_rate"] = "23/1"
        self.assertIn("not constant", self.check()["findings"][0][1])
        self.info["streams"][0]["avg_frame_rate"] = "0/0"
        self.assertIn("missing or zero", self.check()["findings"][0][1])
        self.info["streams"][0]["avg_frame_rate"] = "30/1"
        self.info["streams"][0]["profile"] = "Baseline"
        self.assertIn("profile", self.check(profile="High")["findings"][0][1])
        self.video.write_bytes(box(b"ftyp", b"isom") + box(b"mdat", b"\x00" * 64) + box(b"moov"))
        self.assertIn("not faststart", self.check(faststart=True)["findings"][0][1])
        self.assertEqual(self.check(faststart=False)["findings"], [])

    # Finding 24: detectors and masks fail closed.
    def test_detector_failure_is_a_finding(self):
        rules = [f[0] for f in self.check(detector_code=1)["findings"]]
        self.assertEqual(rules, ["detect", "detect"])

    def test_masks_fail_closed(self):
        frame = bytes([250] * 20)
        cases = {
            "no frames": ("0,0,4,5@1-2", lambda c: FakeRaw(b""), "read 0 frames"),
            "partial frame": ("0,0,4,5@1-2", lambda c: FakeRaw(frame * 30 + b"\x01\x02"), "partial"),
            "reader error": ("0,0,4,5@1-2", lambda c: FakeRaw(b"", code=1, err=b"bad crop"), "could not read"),
            "outside frame": ("1919,0,4,5", lambda c: FakeRaw(frame * 1209), "outside the 1920x1080"),
            "past the end": ("0,0,4,5@41-42", lambda c: FakeRaw(frame * 30), "outside the 40.30 s"),
        }
        for name, (spec, raw, words) in cases.items():
            with self.subTest(case=name):
                findings = self.check(masks=[self.qa.parse_mask(spec)], raw=raw)["findings"]
                self.assertTrue(findings, name)
                self.assertIn(words, findings[0][1])
        whole = self.check(masks=[self.qa.parse_mask("0,0,4,5@1-2")], raw=lambda c: FakeRaw(frame * 30))
        self.assertEqual(whole["findings"], [])
        with self.assertRaises(self.qa.UsageError):
            self.qa.parse_mask("0,0,4,5@2-1")

    # Second review, finding 24: too few frames for the mask's range is a finding.
    def test_too_few_frames_for_the_range(self):
        frame = bytes([250] * 20)
        short = self.check(masks=[self.qa.parse_mask("0,0,4,5@1-2")], raw=lambda c: FakeRaw(frame * 27))["findings"]
        self.assertIn("read 27 frames, expected about 30", short[0][1])
        edge = self.check(masks=[self.qa.parse_mask("0,0,4,5@1-2")], raw=lambda c: FakeRaw(frame * 29))["findings"]
        self.assertEqual(edge, [])

    # Second review, N5: a stuck FFmpeg is stopped after the deadline; its messages never fill a pipe.
    def test_a_stuck_reader_is_stopped(self):
        class Stuck:
            def __init__(self):
                self.killed = threading.Event()
                self.err_file = io.BytesIO(b"x" * 10000 + b"last words")
                outer = self

                class Out:
                    def read(self, n):
                        outer.killed.wait(5)
                        return b""

                    def close(self):
                        pass

                self.stdout = Out()

            def poll(self):
                return 0 if self.killed.is_set() else None

            def kill(self):
                self.killed.set()

            def wait(self):
                return -9 if self.killed.is_set() else 0

        stuck = Stuck()
        with mock.patch.object(self.qa, "RAW_TIMEOUT", 0.2):
            findings = self.check(masks=[self.qa.parse_mask("0,0,4,5@1-2")], raw=lambda c: stuck)["findings"]
        self.assertTrue(stuck.killed.is_set())
        self.assertIn("did not finish within 0.2 s", findings[0][1])
        tail = self.qa._err_tail(type("P", (), {"err_file": io.BytesIO(b"x" * 10000 + b"last words")})())
        self.assertTrue(tail.endswith("last words"))
        self.assertLessEqual(len(tail), self.qa.ERR_TAIL)

    def test_a_read_error_stops_the_reader(self):
        class Broken(FakeRaw):
            killed = False

            def poll(self):
                return None

            def kill(self):
                Broken.killed = True

        broken = Broken(b"")
        broken.stdout.read = mock.Mock(side_effect=OSError("pipe broke"))
        with self.assertRaises(OSError):
            self.check(masks=[self.qa.parse_mask("0,0,4,5@1-2")], raw=lambda c: broken)
        self.assertTrue(Broken.killed)

    # Second review, N8: a damaged box header is a format finding, not a crash.
    def test_damaged_mp4_boxes_are_findings(self):
        cases = {
            "cut header": box(b"ftyp", b"isom") + b"\x00\x00\x00",
            "cut extended size": box(b"ftyp", b"isom") + struct.pack(">I4s", 1, b"mdat") + b"\x00\x00",
            "extended size too small": box(b"ftyp", b"isom") + struct.pack(">I4sQ", 1, b"mdat", 12),
            "past the end": box(b"ftyp", b"isom") + struct.pack(">I4s", 4096, b"moov"),
        }
        for name, data in cases.items():
            with self.subTest(case=name):
                self.video.write_bytes(data)
                problem = self.qa.faststart(self.video)
                self.assertIsInstance(problem, str)
                findings = self.check(faststart=True)["findings"]
                self.assertEqual(findings[0][0], "format")
        good = box(b"ftyp", b"isom") + box(b"moov") + struct.pack(">I4sQ", 1, b"mdat", 24) + b"\x00" * 8
        self.video.write_bytes(good)
        self.assertIsNone(self.qa.faststart(self.video))

    def test_masks_are_read_in_bounded_chunks(self):
        reads = []

        class Counting(FakeRaw):
            def __init__(self, data):
                FakeRaw.__init__(self, data)
                original = self.stdout.read
                self.stdout.read = lambda n: reads.append(n) or original(n)

        self.check(masks=[self.qa.parse_mask("0,0,4,5@1-2")], raw=lambda c: Counting(bytes([250] * 20) * 30))
        self.assertTrue(reads)
        self.assertTrue(all(0 < n <= 20 * self.qa.RAW_CHUNK_FRAMES for n in reads))


class Clock:
    def __init__(self, now=0.0):
        self.now = now

    def time(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class Host:
    def __init__(self, videos, running=False, windows=None, writes=None):
        self.videos, self.running, self._windows, self.writes = videos, running, windows or [], writes

    def obs_pids(self):
        return [42] if self.running else []

    def launch(self, *args):
        self.running = True
        if self.writes is not None:
            (self.videos / "take.mp4").write_bytes(self.writes)

    def windows(self, pids):
        return self._windows

    def close(self, hwnd):
        self.running = False


class ObsControlTest(Temp):
    def setUp(self):
        super().setUp()
        self.obs = load("obs_control")
        self.videos = self.dir / "videos"
        self.videos.mkdir()
        self.exe = self.dir / "obs64.exe"
        self.exe.write_bytes(b"")
        self.one = [(1, "OBS 33 - Profile: P")]

    def start(self, writes=b"data"):
        host = Host(self.videos, writes=writes)
        code, _ = self.obs.start(host, str(self.exe.resolve()), "P", "C", self.videos, clock=Clock(), wait=3)
        return code

    # Finding 20: stop names only a file from this take.
    def test_stop_without_a_take_record_names_no_file(self):
        (self.videos / "previous.mp4").write_bytes(b"old take")
        code, data = self.obs.stop(Host(self.videos, running=True, windows=self.one), self.videos, clock=Clock())
        self.assertEqual(code, self.obs.NO_TAKE)
        self.assertNotIn("file", data)

    def test_an_older_file_is_not_this_take(self):
        (self.videos / "previous.mp4").write_bytes(b"old take")
        self.assertEqual(self.start(writes=None), self.obs.START_FAILED)
        code, data = self.obs.stop(Host(self.videos, running=True, windows=self.one), self.videos, clock=Clock())
        self.assertEqual(code, self.obs.EMPTY)
        self.assertNotIn("previous.mp4", json.dumps(data))

    def test_this_take_must_not_be_empty(self):
        self.assertEqual(self.start(writes=b""), self.obs.OK)
        code, data = self.obs.stop(Host(self.videos, running=True, windows=self.one), self.videos, clock=Clock())
        self.assertEqual((code, data["file"]), (self.obs.EMPTY, "take.mp4"))

    def test_a_good_take(self):
        (self.videos / "previous.mp4").write_bytes(b"old take")
        self.assertEqual(self.start(), self.obs.OK)
        code, data = self.obs.stop(Host(self.videos, running=True, windows=self.one), self.videos, clock=Clock())
        self.assertEqual((code, data["file"]), (self.obs.OK, "take.mp4"))

    # Second review, finding 20: two new files since start are not guessed between.
    def test_two_new_files_name_none(self):
        self.assertEqual(self.start(), self.obs.OK)
        (self.videos / "copied-in.mp4").write_bytes(b"another file")
        code, data = self.obs.stop(Host(self.videos, running=True, windows=self.one), self.videos, clock=Clock())
        self.assertEqual(code, self.obs.AMBIGUOUS)
        self.assertNotIn("file", data)
        self.assertEqual(data["files"], ["copied-in.mp4", "take.mp4"])

    def test_a_failed_process_query_is_an_error(self):
        failed = mock.Mock(returncode=1, stdout=b"", stderr=b"ERROR")
        with mock.patch.object(self.obs.subprocess, "run", return_value=failed):
            with self.assertRaises(RuntimeError):
                self.obs.WindowsHost().obs_pids()
            code, out, _ = quiet(self.obs.main, ["status", "--output-dir", str(self.videos)], host=self.obs.WindowsHost())
        self.assertEqual(code, self.obs.ERROR)
        self.assertIn("tasklist failed", out)


class FakeSMTP:
    log = []
    refuse = {}

    def __init__(self, *args, **kwargs):
        pass

    def starttls(self, context=None):
        pass

    def login(self, user, password):
        pass

    def send_message(self, message, from_addr=None, to_addrs=None):
        FakeSMTP.log.append((from_addr, tuple(to_addrs)))
        if FakeSMTP.refuse == "all":
            raise smtplib.SMTPRecipientsRefused({a: (550, b"no") for a in to_addrs})
        return dict(FakeSMTP.refuse)

    def quit(self):
        pass


class SelfMailTest(Temp):
    def setUp(self):
        super().setUp()
        self.mail = load("seed_self_mail")
        self.allow = self.dir / "allow.txt"
        self.allow.write_text("me@example.org\nme2@example.org\n", encoding="utf-8")
        FakeSMTP.log, FakeSMTP.refuse = [], {}

    def spec(self, messages):
        path = self.dir / ("spec-%d.json" % len(list(self.dir.glob("spec-*.json"))))
        path.write_text(json.dumps(messages, ensure_ascii=False), encoding="utf-8")
        return path

    def build(self, messages, out="out"):
        return quiet(self.mail.main, ["build", str(self.spec(messages)), "--allow", str(self.allow), "--out", str(self.dir / out)])

    def send(self, out="out"):
        with mock.patch.dict(os.environ, {"U": "me@example.org", "P": "pw"}):
            return quiet(self.mail.main, ["send", str(self.dir / out), "--allow", str(self.allow), "--smtp-host", "smtp.example.org",
                                          "--user-env", "U", "--password-env", "P", "--send"], transport=FakeSMTP)

    good = [{"from": "me@example.org", "to": ["me@example.org", "me2@example.org"], "subject": "일일 보고", "body": "b"}]

    # Finding 21: no partial outbox; check needs the manifest and its hashes.
    def test_a_missing_attachment_leaves_no_outbox(self):
        messages = self.good + [dict(self.good[0], attachments=["missing.xlsx"])]
        code, _, err = self.build(messages)
        self.assertEqual(code, 2)
        self.assertIn("nothing written", err)
        self.assertFalse((self.dir / "out").exists())
        self.assertEqual([p.name for p in self.dir.iterdir() if p.name.startswith("out")], [])

    def test_check_needs_the_manifest_and_matching_hashes(self):
        self.assertEqual(self.build(self.good)[0], 0)
        check = ["check", str(self.dir / "out"), "--allow", str(self.allow)]
        self.assertEqual(quiet(self.mail.main, check)[0], 0)
        eml = self.dir / "out" / "01.eml"
        eml.write_bytes(eml.read_bytes().replace(b"me2@example.org", b"me@example.org"))
        self.assertEqual(quiet(self.mail.main, check)[0], 2)
        loose = self.dir / "loose"
        loose.mkdir()
        (loose / "01.eml").write_bytes(b"Subject: hi\r\n\r\nbody\r\n")
        self.assertEqual(quiet(self.mail.main, ["check", str(loose), "--allow", str(self.allow)])[0], 2)

    def test_headers_are_validated_even_with_a_manifest(self):
        folder = self.dir / "hand"
        folder.mkdir()
        cases = {"no-from.eml": b"To: me@example.org\r\nSubject: x\r\n\r\nb\r\n",
                 "two-to.eml": b"From: me@example.org\r\nTo: me@example.org\r\nTo: me2@example.org\r\nSubject: x\r\n\r\nb\r\n"}
        for name, data in cases.items():
            with self.subTest(case=name):
                for old in folder.iterdir():
                    old.unlink()
                (folder / name).write_bytes(data)
                import hashlib
                (folder / "manifest.json").write_text(json.dumps([{"file": name, "sha256": hashlib.sha256(data).hexdigest()}]), encoding="utf-8")
                code, _, err = quiet(self.mail.main, ["check", str(folder), "--allow", str(self.allow)])
                self.assertEqual(code, 1)

    # Second review, finding 21: a repeated manifest entry and a defective header fail.
    def test_repeated_manifest_entries_and_defective_headers_fail(self):
        self.assertEqual(self.build(self.good)[0], 0)
        manifest = self.dir / "out" / "manifest.json"
        entries = json.loads(manifest.read_text(encoding="utf-8"))
        manifest.write_text(json.dumps(entries + entries), encoding="utf-8")
        code, _, err = quiet(self.mail.main, ["check", str(self.dir / "out"), "--allow", str(self.allow)])
        self.assertEqual(code, 2)
        self.assertIn("more than once", err)
        folder = self.dir / "defect"
        folder.mkdir()
        data = b"From: me@example.org\r\nTo: me@example.org, <broken@\r\nSubject: x\r\n\r\nb\r\n"
        (folder / "01.eml").write_bytes(data)
        import hashlib
        (folder / "manifest.json").write_text(json.dumps([{"file": "01.eml", "sha256": hashlib.sha256(data).hexdigest()}]), encoding="utf-8")
        code, _, err = quiet(self.mail.main, ["check", str(folder), "--allow", str(self.allow)])
        self.assertEqual(code, 1)
        self.assertIn("malformed", err)

    # Second review, finding 29: previews show only the first letter and the domain.
    def test_previews_mask_addresses(self):
        self.assertEqual(self.build(self.good)[0], 0)
        code, out, _ = quiet(self.mail.main, ["send", str(self.dir / "out"), "--allow", str(self.allow)])
        self.assertEqual(code, 0)
        self.assertIn("m***@example.org", out)
        self.assertIn("일일 보고", out)
        self.assertNotIn("me@example.org", out)
        self.assertNotIn("me2@example.org", out)

    # Finding 22: a refused recipient fails the run, and nothing is sent twice.
    def test_partial_and_total_refusal_fail(self):
        self.assertEqual(self.build(self.good)[0], 0)
        FakeSMTP.refuse = {"me2@example.org": (550, b"no")}
        code, _, err = self.send()
        self.assertEqual(code, 1)
        self.assertEqual(len(FakeSMTP.log), 1)
        self.assertIn("1 of 2 recipients refused", err)
        self.assertIn("after 1 sent", err)
        self.assertNotIn("pw", err)
        FakeSMTP.refuse = "all"
        code, _, err = self.send()
        self.assertEqual(code, 1)
        self.assertIn("all 2 recipients refused", err)

    def test_a_clean_send(self):
        self.assertEqual(self.build(self.good)[0], 0)
        code, out, _ = self.send()
        self.assertEqual(code, 0)
        self.assertEqual(FakeSMTP.log, [("me@example.org", ("me@example.org", "me2@example.org"))])

    # Finding 29: addresses outside the list are masked.
    def test_addresses_outside_the_list_are_masked(self):
        code, _, err = self.build([dict(self.good[0], to=["me@example.org", "someone@example.com"])], out="bad")
        self.assertEqual(code, 1)
        self.assertIn("***@example.com", err)
        self.assertNotIn("someone@", err)

    # Finding 25: Korean output survives a non-UTF-8 console.
    def test_korean_output_on_a_non_utf8_console(self):
        self.assertEqual(self.build(self.good)[0], 0)
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        result = subprocess.run([sys.executable, str(SCRIPTS / "seed_self_mail.py"), "send", str(self.dir / "out"),
                                 "--allow", str(self.allow)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
        self.assertIn("일일 보고", result.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
