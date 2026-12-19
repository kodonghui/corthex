"""Checks the corthex skill's perspective-check.py with fake reviewer programs: parallel runs, time limits and failures."""

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from _common import PLUGINS, read_text, section

SKILLS = PLUGINS / "corthex" / "skills"
SCRIPT = SKILLS / "corthex" / "scripts" / "perspective-check.py"

FAKE = r'''
import hashlib, json, os, sys, time
mode, args = sys.argv[1], sys.argv[2:]
if mode == "echo":
    data = sys.stdin.buffer.read()
    print(json.dumps({"sha256": hashlib.sha256(data).hexdigest(), "folder": sorted(os.listdir(".")),
                      "summary": open("summary.md", encoding="utf-8").read(), "prompt": data.decode("utf-8")}))
elif mode == "sleep":
    sys.stdin.read()
    time.sleep(float(args[0]))
    print("Missing: slept %s" % args[0])
elif mode == "fail":
    sys.stderr.write("not signed in\n")
    sys.exit(3)
elif mode == "none":
    sys.stdin.read()
    print("None")
elif mode == "silent":
    sys.stdin.read()
elif mode == "argument":
    print(json.dumps({"stdin": sys.stdin.read(), "prompt": args[0]}))
elif mode == "file":
    sys.stdin.read()
    with open(args[0], "w", encoding="utf-8") as handle:
        handle.write("Missing: from the output file")
    print("progress on standard output")
elif mode == "nofile":
    sys.stdin.read()
    print("Thinking... done")
elif mode == "pid":
    with open(args[0], "w") as handle:
        handle.write(str(os.getpid()))
    time.sleep(60)
elif mode == "clobber":
    import shutil
    sys.stdin.read()
    shutil.rmtree(args[0])
    with open(args[0], "w") as handle:
        handle.write("not a folder")
    print("Missing: a saved result")
'''


def load():
    spec = importlib.util.spec_from_file_location("corthex_perspective_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


perspective = load()


class PerspectiveCheckTest(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(self.folder), True)
        self.fake = self.folder / "fake_reviewer.py"
        self.fake.write_text(FAKE, encoding="utf-8")
        self.summary = self.folder / "summary.md"
        self.summary.write_text("# 기획 요약\n\n- 목적: 새 담당자가 첫날 미결 승인을 놓치지 않게 한다.\n", encoding="utf-8")
        # The script keeps its working files under the home folder's .corthex/tmp: use a home of the test's own.
        self.home = self.folder / "home"
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))

    def reviewer(self, name, *mode):
        return {"name": name, "command": [sys.executable, str(self.fake)] + list(mode)}

    def run_check(self, reviewers, *extra, timeout=60):
        settings = self.folder / "reviewers.json"
        settings.write_text(json.dumps({"reviewers": reviewers, "timeout_seconds": timeout}), encoding="utf-8")
        out = self.folder / "out"
        started = time.monotonic()
        done = subprocess.run([sys.executable, str(SCRIPT), str(self.summary), "--reviewers", str(settings),
                               "--out", str(out)] + list(extra),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180, env=self.env)
        elapsed = time.monotonic() - started
        report = None
        if (out / "perspective-check.json").exists():
            report = json.loads((out / "perspective-check.json").read_text(encoding="utf-8"))
        return done, report, elapsed

    def test_every_reviewer_gets_the_same_prompt_in_an_empty_folder(self):
        done, report, _ = self.run_check([self.reviewer("A", "echo"), self.reviewer("B", "echo")])
        self.assertEqual(done.returncode, 0, done.stderr)
        answers = [json.loads(item["answer"]) for item in report["reviewers"]]
        self.assertEqual(answers[0]["sha256"], answers[1]["sha256"])
        for answer in answers:
            with self.subTest():
                self.assertEqual(answer["folder"], ["summary.md"])
                self.assertIn("미결 승인", answer["summary"])
                self.assertTrue(answer["prompt"].startswith(perspective.INSTRUCTIONS))
                self.assertIn("미결 승인", answer["prompt"])
        self.assertEqual([item["status"] for item in report["reviewers"]], ["answered", "answered"])
        # The hash is the file's own, so that a later reader can check which summary informed a decision.
        self.assertEqual(report["summary"]["sha256"], hashlib.sha256(self.summary.read_bytes()).hexdigest())
        # Working files are removed after each reviewer.
        self.assertEqual(list((self.home / ".corthex" / "tmp").iterdir()), [])

    def test_reviewers_run_at_the_same_time(self):
        done, report, elapsed = self.run_check([self.reviewer(name, "sleep", "2") for name in "ABC"])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([item["status"] for item in report["reviewers"]], ["answered"] * 3)
        # One after another would take six seconds.
        self.assertLess(elapsed, 5.5)
        self.assertEqual([item["name"] for item in report["reviewers"]], ["A", "B", "C"])

    def test_a_slow_reviewer_is_stopped_and_the_others_are_kept(self):
        done, report, elapsed = self.run_check([self.reviewer("slow", "sleep", "60"), self.reviewer("quick", "none")],
                                               timeout=1)
        self.assertEqual(done.returncode, 0, done.stderr)
        slow, quick = report["reviewers"]
        self.assertEqual(slow["status"], "timeout")
        self.assertIn("no answer within 1 seconds", slow["error"])
        self.assertEqual(quick["status"], "none")
        self.assertLess(elapsed, 30)

    def test_failures_are_reported_apart_from_answers(self):
        done, report, _ = self.run_check([
            self.reviewer("broken", "fail"),
            self.reviewer("quiet", "silent"),
            {"name": "absent", "command": ["corthex-no-such-reviewer-program"]},
            self.reviewer("ok", "sleep", "0"),
        ])
        self.assertEqual(done.returncode, 0, done.stderr)
        by_name = {item["name"]: item for item in report["reviewers"]}
        self.assertEqual(by_name["broken"]["status"], "failed")
        self.assertEqual(by_name["broken"]["exit_code"], 3)
        self.assertIn("not signed in", by_name["broken"]["error"])
        self.assertEqual(by_name["quiet"]["status"], "empty")
        self.assertEqual(by_name["absent"]["status"], "not found")
        self.assertEqual(by_name["ok"]["status"], "answered")
        markdown = (self.folder / "out" / "perspective-check.md").read_text(encoding="utf-8")
        self.assertIn("## broken: failed", markdown)
        self.assertIn("not found: 1, of 4", markdown)
        # Windows writes standard output with CRLF line ends; the saved file keeps LF.
        self.assertIn(markdown, done.stdout.decode("utf-8").replace("\r\n", "\n"))

    def test_no_answer_at_all_exits_with_one(self):
        done, report, _ = self.run_check([self.reviewer("broken", "fail")])
        self.assertEqual(done.returncode, 1)
        self.assertEqual(report["reviewers"][0]["status"], "failed")

    def test_prompt_argument_and_output_file(self):
        done, report, _ = self.run_check([self.reviewer("argument", "argument", "--prompt={prompt}"),
                                          self.reviewer("file", "file", "{output_file}")])
        self.assertEqual(done.returncode, 0, done.stderr)
        by_argument, by_file = report["reviewers"]
        answer = json.loads(by_argument["answer"])
        self.assertEqual(answer["stdin"], "")
        self.assertTrue(answer["prompt"].startswith("--prompt=" + perspective.INSTRUCTIONS))
        self.assertEqual(by_file["answer"], "Missing: from the output file")
        # The command is recorded with its placeholders, never the prompt.
        self.assertEqual(by_argument["command"][-1], "--prompt={prompt}")

    def test_an_empty_output_file_is_no_answer(self):
        done, report, _ = self.run_check([self.reviewer("file", "nofile", "{output_file}")])
        self.assertEqual(done.returncode, 1)
        item = report["reviewers"][0]
        self.assertEqual((item["status"], item["answer"]), ("empty", ""))
        self.assertIn("Thinking... done", item["error"])

    def start_slow_check(self, **options):
        settings = self.folder / "reviewers.json"
        pid_file = self.folder / "reviewer.pid"
        settings.write_text(json.dumps({"reviewers": [self.reviewer("slow", "pid", str(pid_file))]}), encoding="utf-8")
        check = subprocess.Popen([sys.executable, str(SCRIPT), str(self.summary), "--reviewers", str(settings),
                                  "--out", str(self.folder / "out")], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 env=self.env, **options)
        deadline = time.monotonic() + 30
        while not (pid_file.exists() and pid_file.read_text()) and time.monotonic() < deadline:
            time.sleep(0.1)
        return check, int(pid_file.read_text())

    @unittest.skipIf(os.name == "nt", "signals are sent differently on Windows")
    def test_stopping_the_check_stops_the_reviewers(self):
        import signal
        check, reviewer = self.start_slow_check()
        check.send_signal(signal.SIGTERM)
        _, err = check.communicate(timeout=30)
        self.assertEqual(check.returncode, 128 + signal.SIGTERM)
        self.assertIn("stopped", err.decode("utf-8"))
        self.assertFalse((self.folder / "out").exists())
        with self.assertRaises(OSError):
            os.kill(reviewer, 0)
        # The summary and the prompt are not left behind.
        self.assertEqual(list((self.home / ".corthex" / "tmp").iterdir()), [])

    @unittest.skipIf(os.name == "nt", "no hangup signal on Windows")
    def test_a_hangup_ignored_by_the_caller_stays_ignored(self):
        import signal
        check, reviewer = self.start_slow_check(preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN))
        self.addCleanup(lambda: check.poll() is None and check.kill())
        check.send_signal(signal.SIGHUP)
        time.sleep(1)
        self.assertIsNone(check.poll())
        os.kill(reviewer, 0)
        check.send_signal(signal.SIGTERM)
        check.communicate(timeout=30)
        self.assertEqual(check.returncode, 128 + signal.SIGTERM)

    def test_earlier_results_are_never_replaced(self):
        done, report, _ = self.run_check([self.reviewer("A", "none")])
        self.assertEqual(done.returncode, 0, done.stderr)
        done, _, _ = self.run_check([self.reviewer("B", "echo")])
        self.assertEqual(done.returncode, 2)
        self.assertIn("already holds", done.stderr.decode("utf-8"))
        kept = json.loads((self.folder / "out" / "perspective-check.json").read_text(encoding="utf-8"))
        self.assertEqual(kept, report)

    def test_results_that_cannot_be_saved_exit_with_three(self):
        done, _, _ = self.run_check([self.reviewer("A", "clobber", str(self.folder / "out"))])
        self.assertEqual(done.returncode, 3)
        self.assertIn("could not be saved", done.stderr.decode("utf-8"))
        self.assertIn("Missing: a saved result", done.stdout.decode("utf-8"))

    def test_only_runs_the_named_reviewers(self):
        done, report, _ = self.run_check([self.reviewer("A", "none"), self.reviewer("B", "fail")], "--only", "A")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([item["name"] for item in report["reviewers"]], ["A"])
        settings = self.folder / "reviewers.json"
        done = subprocess.run([sys.executable, str(SCRIPT), "--only", "A", str(self.summary), "--reviewers", str(settings),
                               "--out", str(self.folder / "out2")], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=120, env=self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        report = json.loads((self.folder / "out2" / "perspective-check.json").read_text(encoding="utf-8"))
        self.assertEqual([item["name"] for item in report["reviewers"]], ["A"])

    def test_dry_run_runs_nothing(self):
        done, report, _ = self.run_check([self.reviewer("A", "fail"),
                                          {"name": "absent", "command": ["corthex-no-such-reviewer-program"]}],
                                         "--dry-run")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIsNone(report)
        self.assertIn("absent: not found", done.stdout.decode("utf-8"))
        self.assertIn("Nothing was run", done.stdout.decode("utf-8"))

    def test_bad_settings_and_summaries_are_refused(self):
        cases = {
            "no reviewers": [],
            "no name": [{"command": ["x"]}],
            "no command": [{"name": "A", "command": []}],
            "a string command": [{"name": "A", "command": "x --print"}],
            "two names": [self.reviewer("A", "none"), self.reviewer("A", "none")],
            "a placeholder for the program": [{"name": "A", "command": ["{prompt}"]}],
        }
        for label, reviewers in cases.items():
            with self.subTest(case=label):
                done, report, _ = self.run_check(reviewers)
                self.assertEqual(done.returncode, 2)
                self.assertIsNone(report)
        self.summary.write_text("가" * (perspective.MAX_CHARS + 1), encoding="utf-8")
        done, _, _ = self.run_check([self.reviewer("A", "none")])
        self.assertEqual(done.returncode, 2)
        self.assertIn("at most", done.stderr.decode("utf-8"))
        self.summary.write_text("  \n", encoding="utf-8")
        done, _, _ = self.run_check([self.reviewer("A", "none")])
        self.assertEqual(done.returncode, 2)
        self.summary.write_text("목적\x00", encoding="utf-8")
        done, _, _ = self.run_check([self.reviewer("A", "none")])
        self.assertEqual(done.returncode, 2)
        self.assertIn("NUL", done.stderr.decode("utf-8"))
        done = subprocess.run([sys.executable, str(SCRIPT), str(self.summary), "--reviewers", str(self.folder)],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120, env=self.env)
        self.assertEqual(done.returncode, 2)

    def test_the_profile_supplies_reviewers_and_a_project_cannot(self):
        profile = self.folder / "profile.json"
        profile.write_text(json.dumps({"language": "ko", "planning": {
            "question_led": True, "timeout_seconds": 60, "reviewers": [self.reviewer("A", "none")]}}), encoding="utf-8")
        done = subprocess.run([sys.executable, str(SCRIPT), str(self.summary), "--profile", str(profile),
                               "--out", str(self.folder / "out")], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=120, env=self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        profile.write_text(json.dumps({"language": "ko"}), encoding="utf-8")
        done = subprocess.run([sys.executable, str(SCRIPT), str(self.summary), "--profile", str(profile)],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120, env=self.env)
        self.assertEqual(done.returncode, 2)
        self.assertIn("planning.reviewers", done.stderr.decode("utf-8"))
        source = read_text(SCRIPT)
        self.assertNotIn("project.json", source)

    def test_none_is_read_in_either_language(self):
        for answer in ("None", "none.", "**None**", "없음", "없습니다."):
            with self.subTest(answer=answer):
                self.assertTrue(perspective.is_none(answer))
        self.assertFalse(perspective.is_none("None of the decisions covers refunds."))


class ProgramLookupTest(unittest.TestCase):
    def test_the_current_folder_never_supplies_a_reviewer(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        name = "corthex-fake-reviewer" + (".exe" if os.name == "nt" else "")
        path = os.path.join(folder, name)
        with open(path, "w") as handle:
            handle.write("")
        os.chmod(path, 0o755)
        here = os.getcwd()
        old_path = os.environ.get("PATH", "")
        try:
            os.chdir(folder)
            os.environ["PATH"] = os.pathsep.join([".", ""])
            self.assertIsNone(perspective.find_program("corthex-fake-reviewer"))
            self.assertIsNone(perspective.find_program(os.path.join(".", name)))
            # Named by its absolute path on PATH, the current folder is still the current folder.
            os.environ["PATH"] = folder
            self.assertIsNone(perspective.find_program("corthex-fake-reviewer"))
            # A path the user gives names the program itself.
            self.assertEqual(os.path.normcase(perspective.find_program(path)), os.path.normcase(path))
            os.chdir(here)
            self.assertEqual(os.path.normcase(perspective.find_program("corthex-fake-reviewer")),
                             os.path.normcase(path))
        finally:
            os.chdir(here)
            os.environ["PATH"] = old_path


class DocumentationTest(unittest.TestCase):
    def test_the_way_of_working_is_optional_and_keeps_the_stage_rules(self):
        text = section(read_text(SKILLS / "corthex" / "references" / "starting-conversation.md"),
                       "## Question-led planning")
        for rule in ("`planning.question_led` is `true`", "or when the user asks for it",
                     "It adds no stage, output, trace ID, checkpoint or snapshot field",
                     "every five substantive answers", "hard to undo", "whatever the count",
                     "independently and in parallel, once", "at most two items",
                     "apply now, hold", "leave it out of this scope",
                     "never counts as a second person", "[perspective-check.py](../scripts/perspective-check.py)"):
            with self.subTest(rule=rule):
                self.assertIn(rule, text)

    def test_principles_and_interviews_still_make_model_comparison_optional(self):
        principles = read_text(SKILLS / "corthex" / "references" / "principles.md")
        self.assertIn("without mandatory wikis, multi-model debate", principles)
        interviews = read_text(SKILLS / "corthex-discover" / "references" / "interviews.md")
        self.assertIn("Comparing the answers with another model is an option, not a step", interviews)

    def test_the_planning_stages_point_to_the_way_of_working(self):
        for path in (SKILLS / "corthex-define" / "references" / "brief.md",
                     SKILLS / "corthex-define" / "references" / "requirements.md",
                     SKILLS / "corthex-discover" / "references" / "domain.md",
                     SKILLS / "corthex" / "references" / "profile.md"):
            with self.subTest(path=path.name):
                self.assertIn("question-led planning", read_text(path).lower())

    def test_the_public_example_names_no_real_reviewer(self):
        profile = read_text(SKILLS / "corthex" / "references" / "profile.md")
        for word in ("claude-opus", "gpt-", "gemini", "agy"):
            with self.subTest(word=word):
                self.assertNotIn(word, profile.lower())


if __name__ == "__main__":
    unittest.main()
