"""Local event contract and six trace rules, using only constructed events."""

import ast
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from _common import PLUGINS, read_text, section

SKILLS = PLUGINS / "corthex" / "skills"
CORE = SKILLS / "corthex"
RECORD = SKILLS / "corthex-record"
SCRIPT = CORE / "scripts" / "trace-check.py"
CONTRACT = CORE / "references" / "stage-contract-events.md"
SHA = "a" * 40
OTHER_SHA = "b" * 40
BASE = datetime(2026, 1, 5, 14, 0, tzinfo=timezone(timedelta(hours=9)))


def stamp(minutes):
    return (BASE + timedelta(minutes=minutes)).isoformat()


def event(activity, minute, target, result, **extra):
    row = {
        "timestamp": stamp(minute), "activity": activity, "target_id": target,
        "actor": "worker", "evidence": "https://example.com/records/1", "result": result,
    }
    row.update(extra)
    return row


def decision(activity, minute, target, result, **extra):
    fields = {"actor": "user", "quote": "Approved as requested.", "where": "Review call",
              "decision_at": stamp(minute - 1)}
    fields.update(extra)
    return event(activity, minute, target, result, **fields)


def approval(minute, target, version, operation, result="approved", **extra):
    return decision("approval_recorded", minute, target, result, version=version, operation=operation, **extra)


def question(minute, question_id, item_id):
    return event("question_created", minute, question_id, "opened", item_id=item_id)


def question_log(minute, question_id):
    return event("question_log_recorded", minute, question_id, "recorded")


def answer(minute, question_id):
    return event("question_answered", minute, question_id, "answered", actor="user")


def document_check(minute, target, version, check, result="passed", count=0):
    return event("document_check_run", minute, target, result, version=version, check=check,
                 checker_version="1", candidate_count=count)


def ci(minute, pr, version, scope="full", result="passed"):
    return event("ci_checks_run", minute, pr, result, version=version, scope=scope)


def merge(minute, pr, version, mode="automatic"):
    return event("pr_merged", minute, pr, "merged", version=version, merge_mode=mode)


def jsonl(events):
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in events)


def load_script():
    spec = importlib.util.spec_from_file_location("trace_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ContractTest(unittest.TestCase):
    def test_stage_contract_keeps_the_single_repository_text_source(self):
        text = read_text(CORE / "references" / "stage-contract.md")
        self.assertIn("Six shared slots distinguish human views from text sources and trace work to earlier stages.", text)
        self.assertIn("each text source stays in one repository location, connected through MCP or exports.", text)
        self.assertIn("(stage-contract-events.md)", text)

    def test_storyboard_events_name_the_video_id_as_the_target(self):
        text = section(read_text(CONTRACT), "## Event dictionary")
        for activity in ("storyboard_agreed", "storyboard_agreement_withdrawn", "render_started"):
            with self.subTest(activity=activity):
                row = next(line for line in text.splitlines() if line.startswith("| `" + activity + "` |"))
                self.assertIn("`target_id`", row)
                self.assertIn("video ID", row)
        self.assertIn("not the storyboard document ID", text)

    def test_presentation_and_video_require_matching_agreement_before_render(self):
        present = read_text(SKILLS / "corthex-present" / "SKILL.md")
        video = read_text(SKILLS / "corthex-video" / "references" / "workflow.md")
        gates = {
            "corthex-present": next(line for line in present.splitlines() if "`render_started`" in line),
            "corthex-video": section(video, "## Render agreement"),
        }
        for skill, gate in gates.items():
            with self.subTest(skill=skill):
                for required in (
                    "`corthex-record`", "`corthex/references/stage-contract-events.md`",
                    "before each video render (including previews)",
                    "latest agreement or withdrawal record", "same video id (`target_id`)",
                    "immutable storyboard `version`", "`storyboard_agreed`",
                    "if missing or withdrawn, stop", "only at actual render start",
                ):
                    self.assertIn(required, gate.lower())
        self.assertIn("`render_started` with the same ID and version", gates["corthex-present"])
        self.assertIn("`render_started` with that same pair", gates["corthex-video"])
        self.assertIn("`storyboard_agreement_withdrawn`", gates["corthex-video"])

    def test_script_is_python_38_and_standard_library_only(self):
        source = read_text(SCRIPT)
        tree = ast.parse(source, feature_version=(3, 8))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                modules = [node.module]
            else:
                continue
            self.assertLessEqual(set(modules), {"argparse", "json", "re", "sys", "collections", "datetime", "pathlib"})

    def test_dictionary_is_the_script_contract(self):
        text = section(read_text(CONTRACT), "## Event dictionary")
        rows = re.findall(r"(?m)^\| `([a-z_]+)` \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", text)
        documented = {}
        for activity, boundary, korean, result in rows:
            self.assertNotIn(activity, documented)
            self.assertTrue(boundary.strip())
            self.assertRegex(korean, r"[가-힣]")
            documented[activity] = None if result.strip() == "summary" else tuple(re.findall(r"`([a-z_]+)`", result))
        script = load_script()
        self.assertEqual(documented, script.RESULTS)
        rules = section(read_text(CONTRACT), "## Check the recorded workflow")
        self.assertEqual(tuple(re.findall(r"(?m)^\| `([a-z_]+)` \|", rules)), script.RULES)

    def test_stage_and_record_skills_point_to_event_contract(self):
        entry = read_text(CORE / "SKILL.md")
        self.assertIn("(references/stage-contract-events.md)", entry)
        self.assertIn("require the latest term, writing-style and meta-text checks to pass on the same document version", entry)
        self.assertIn("(stage-contract-events.md)", read_text(CORE / "references" / "stage-contract.md"))
        record = read_text(RECORD / "SKILL.md")
        self.assertIn("(references/events.md)", record)
        self.assertIn("bot or worker fills", record)
        for name in ("decisions.md", "progress.md"):
            self.assertIn("(events.md)", read_text(RECORD / "references" / name))
        fields = read_text(RECORD / "references" / "events.md")
        self.assertIn("corthex/references/stage-contract-events.md", fields)
        self.assertIn("Dux question tab", fields)
        self.assertEqual(set(re.findall(r"(?m)^\| `([a-z_]+)` \|", fields)),
                         load_script().COMMON_FIELDS | {"version"})

    def test_record_and_approval_examples_are_valid_jsonl(self):
        script = load_script()
        for path in (CONTRACT, RECORD / "references" / "events.md"):
            examples = re.findall(r"```jsonl\n(.*?)```", read_text(path), re.S)
            self.assertTrue(examples)
            for example in examples:
                events = script.parse_events(example, BASE + timedelta(days=1))
                self.assertTrue(events)
                self.assertFalse(script.audit(events, BASE + timedelta(days=1), 60)[1])


class CommandTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "events.jsonl"

    def run_log(self, events, deadline=60, as_of=120, stdin=False):
        content = jsonl(events) if not isinstance(events, str) else events
        self.path.write_bytes(content.encode("utf-8"))
        args = [sys.executable, str(SCRIPT), "--question-deadline-minutes", str(deadline),
                "--as-of", stamp(as_of), "--", "-" if stdin else str(self.path)]
        # Text mode decodes UTF-8 and normalizes the console's platform line endings.
        result = subprocess.run(args, input=content if stdin else None, encoding="utf-8",
                                capture_output=True, timeout=20)
        self.assertEqual(self.path.read_bytes(), content.encode("utf-8"))
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
        return result.returncode, result.stdout, result.stderr

    def expect(self, events, code, **options):
        actual, out, error = self.run_log(events, **options)
        self.assertEqual(actual, code, out + error)
        if code != 2:
            self.assertFalse(error)
        return out, error

    def counts(self, out, rule, applicable, passed, failed, pending=0):
        self.assertIn("%s: applicable=%d passed=%d failed=%d pending=%d " %
                      (rule, applicable, passed, failed, pending), out)

    def test_all_six_rules_pass_with_matching_evidence(self):
        rows = [
            question(0, "q:1", "item:1"), question_log(1, "q:1"), answer(5, "q:1"),
            event("item_closed", 6, "item:1", "closed"),
            decision("storyboard_agreed", 7, "video:1", "approved", version="s2"),
            event("render_started", 8, "video:1", "started", version="s2"),
            document_check(9, "doc:tab1", "v3", "term_check", count=1),
            document_check(10, "doc:tab1", "v3", "writing_style"),
            document_check(11, "doc:tab1", "v3", "meta_text"),
            event("document_published", 12, "doc:tab1", "published", version="v3"),
            approval(13, "doc:folder", "v3", "upload"),
            event("upload_started", 14, "doc:folder", "started", version="v3"),
            approval(15, "deploy:staging", "v3", "deploy"),
            event("deployment_started", 16, "deploy:staging", "started", version="v3"),
            ci(17, "pr:repo#1", SHA),
            approval(18, "pr:repo#1", SHA, "merge"),
            merge(19, "pr:repo#1", SHA),
        ]
        # Ordering by actual time, not by the display's newest-first ordering.
        out, _ = self.expect(list(reversed(rows)), 0)
        for rule in load_script().RULES:
            total = 3 if rule == "approval_before_action" else 1
            self.counts(out, rule, total, total, 0)
        self.assertEqual(out.count("100.0%"), 6)
        self.assertIn("Violations: 0", out)
        self.assertIn("Waiting questions (oldest first): 0", out)

    def test_render_requires_earlier_agreement_for_exact_video_and_version(self):
        rows = [
            decision("storyboard_agreed", 0, "video:1", "approved", version="s1"),
            event("render_started", 1, "video:2", "started", version="s1"),
            event("render_started", 2, "video:1", "started", version="s2"),
            decision("storyboard_agreed", 3, "video:1", "approved", version="s2"),
            event("render_started", 4, "video:1", "started", version="s2"),
            decision("storyboard_agreement_withdrawn", 5, "video:1", "withdrawn", version="s2"),
            event("render_started", 6, "video:1", "started", version="s2"),
        ]
        out, _ = self.expect(rows, 1)
        self.counts(out, "storyboard_before_render", 4, 1, 3)
        self.assertIn("25.0% (1/4 decided)", out)
        self.assertIn("line 2 render_started target='video:2' version='s1'", out)
        self.assertIn("line 3 render_started target='video:1' version='s2'", out)
        self.assertIn("line 7 render_started", out)

    def test_storyboard_trace_does_not_substitute_for_picture_and_lines_agreement(self):
        rows = [
            decision("storyboard_agreed", 0, "video:1", "approved", version="s1"),
            event("render_started", 1, "video:1", "started", version="s1", evidence="Preview render"),
            event("render_started", 2, "video:1", "started", version="s1", evidence="Final narration video"),
        ]
        out, _ = self.expect(rows, 0)
        self.counts(out, "storyboard_before_render", 2, 2, 0)
        video = read_text(SKILLS / "corthex-video" / "references" / "workflow.md")
        gate = section(video, "## Render agreement")
        self.assertIn("Record initial agreement and any required picture-and-lines agreement separately", gate)
        self.assertIn("Check that scope separately before final narration or final rendering", gate)
        self.assertIn("`timeline-check.py --against`", section(video, "## 4. Finishing"))

    def test_storyboard_document_id_is_not_the_video_id(self):
        rows = [
            decision("storyboard_agreed", 0, "doc:storyboard", "approved", version="s1"),
            event("render_started", 1, "video:1", "started", version="s1"),
            decision("storyboard_agreed", 2, "video:1", "approved", version="s1"),
            event("render_started", 3, "video:1", "started", version="s1"),
        ]
        out, _ = self.expect(rows, 1)
        self.counts(out, "storyboard_before_render", 2, 1, 1)
        self.assertIn("line 2 render_started target='video:1' version='s1'", out)

    def test_publication_uses_latest_preceding_check_of_each_kind_for_same_version(self):
        rows = [
            document_check(0, "doc:1", "v1", "term_check"),
            document_check(1, "doc:1", "v1", "writing_style"),
            document_check(2, "doc:1", "v2", "meta_text"),
            document_check(3, "doc:2", "v1", "meta_text"),
            event("document_published", 4, "doc:1", "published", version="v1"),
            document_check(5, "doc:1", "v1", "meta_text"),
            event("document_published", 6, "doc:1", "published", version="v1"),
            document_check(7, "doc:1", "v1", "term_check", "failed", 4),
            document_check(8, "doc:1", "v1", "meta_text", "error", None),
            document_check(9, "doc:1", "v2", "term_check"),
            event("document_published", 10, "doc:1", "published", version="v1"),
            document_check(11, "doc:1", "v1", "term_check", count=4),
            document_check(12, "doc:1", "v1", "meta_text"),
            event("document_published", 13, "doc:1", "published", version="v1"),
        ]
        out, _ = self.expect(rows, 1)
        self.counts(out, "checks_before_publication", 4, 2, 2)
        self.assertIn("line 5 document_published", out)
        self.assertIn("latest passes missing for this document version: meta_text", out)
        self.assertIn("line 11 document_published", out)
        self.assertIn("latest passes missing for this document version: term_check, meta_text", out)

    def test_approval_matches_operation_target_version_record_time_and_current_state(self):
        rows = [
            approval(0, "artifact:one", "v1", "upload"),
            event("upload_started", 1, "artifact:two", "started", version="v1"),
            event("upload_started", 2, "artifact:one", "started", version="v2"),
            event("deployment_started", 3, "artifact:one", "started", version="v1"),
            event("upload_started", 4, "artifact:one", "started", version="v1"),
            approval(5, "artifact:one", "v1", "upload", "withdrawn"),
            event("upload_started", 6, "artifact:one", "started", version="v1"),
            approval(7, "artifact:one", "v1", "upload", actor="coordinator",
                     delegation="https://example.com/decisions/DEC-007"),
            event("upload_started", 8, "artifact:one", "started", version="v1"),
            event("upload_started", 9, "artifact:three", "started", version="v1"),
            approval(10, "artifact:three", "v1", "upload", decision_at=stamp(8)),
            approval(11, "artifact:one", "v1", "upload", "denied"),
            event("upload_started", 12, "artifact:one", "started", version="v1"),
            merge(13, "pr:repo#1", SHA, "manual"),
        ]
        out, _ = self.expect(rows, 1)
        self.counts(out, "approval_before_action", 9, 2, 7)
        self.assertIn("line 10 upload_started target='artifact:three'", out)
        self.assertIn("line 14 pr_merged", out)
        self.counts(out, "full_checks_before_auto_merge", 0, 0, 0)

    def test_scene_agreement_cannot_authorize_transferring_a_video_input(self):
        target = "video:1:plate:vendor"
        rows = [
            decision("storyboard_agreed", 0, "video:1", "approved", version="s1"),
            event("upload_started", 1, target, "started", version="plate1"),
            approval(2, target, "plate1", "upload"),
            event("upload_started", 3, target, "started", version="plate2"),
            event("upload_started", 4, target, "started", version="plate1"),
        ]
        out, _ = self.expect(rows, 1)
        self.counts(out, "approval_before_action", 3, 1, 2)

    def test_close_and_question_creation_while_closed_are_both_checked(self):
        rows = [
            question(0, "q:1", "item:1"), question_log(0, "q:1"),
            question(1, "q:2", "item:1"), question_log(1, "q:2"),
            answer(2, "q:1"),
            event("item_closed", 3, "item:1", "closed"),
            answer(4, "q:2"),
            question(5, "q:3", "item:1"), question_log(5, "q:3"),
            event("item_reopened", 6, "item:1", "reopened"),
            event("question_withdrawn", 7, "q:3", "withdrawn"),
            event("item_closed", 8, "item:1", "closed"),
            event("item_closed", 9, "item:2", "closed"),
        ]
        out, _ = self.expect(rows, 1)
        self.counts(out, "closed_item_no_open_questions", 3, 1, 2)
        self.assertIn("item closed with open questions: q:2", out)
        self.assertIn("question created on a closed item: item:1", out)
        self.assertIn("Waiting questions (oldest first): 0", out)
        self.counts(out, "question_recording_deadline", 3, 3, 0)

    def test_question_free_closures_are_not_applicable_but_preserve_closed_state(self):
        rows = [
            event("item_closed", 0, "item:1", "closed"),
            event("item_closed", 1, "item:2", "closed"),
        ]
        out, _ = self.expect(rows, 0)
        self.counts(out, "closed_item_no_open_questions", 0, 0, 0)
        self.assertIn("closed_item_no_open_questions: applicable=0 passed=0 failed=0 pending=0 "
                      "pass_rate=N/A (해당 없음)", out)
        # A question created after such a closure still violates the rule. The
        # earlier close never becomes applicable retroactively.
        rows += [
            question(2, "q:1", "item:1"), question_log(2, "q:1"),
            event("item_reopened", 3, "item:1", "reopened"),
            answer(4, "q:1"),
            event("item_closed", 5, "item:1", "closed"),
        ]
        out, _ = self.expect(rows, 1)
        self.counts(out, "closed_item_no_open_questions", 2, 1, 1)
        self.assertIn("question created on a closed item: item:1", out)
        self.assertIn("50.0% (1/2 decided)", out)

    def test_automatic_merge_needs_full_current_gate_at_exact_pr_head(self):
        rows = [
            ci(0, "pr:repo#1", SHA),
            approval(1, "pr:repo#1", OTHER_SHA, "merge"),
            merge(2, "pr:repo#1", OTHER_SHA),
            ci(3, "pr:repo#2", SHA, scope="partial"),
            approval(4, "pr:repo#2", SHA, "merge"),
            merge(5, "pr:repo#2", SHA),
            ci(6, "pr:repo#3", SHA),
            ci(7, "pr:repo#3", SHA, result="pending"),
            approval(8, "pr:repo#3", SHA, "merge"),
            merge(9, "pr:repo#3", SHA),
            ci(10, "pr:repo#4", SHA),
            ci(11, "pr:repo#4", SHA, result="failed"),
            ci(12, "pr:repo#4", SHA, scope="partial"),
            approval(13, "pr:repo#4", SHA, "merge"),
            merge(14, "pr:repo#4", SHA),
            approval(15, "pr:repo#5", SHA, "merge"),
            merge(16, "pr:repo#5", SHA, "manual"),
            ci(17, "pr:repo#6", SHA),
            approval(18, "pr:repo#6", SHA, "merge"),
            merge(19, "pr:repo#6", SHA),
        ]
        out, _ = self.expect(rows, 1)
        self.counts(out, "full_checks_before_auto_merge", 5, 1, 4)
        self.counts(out, "approval_before_action", 6, 6, 0)
        self.assertIn("line 3 pr_merged target='pr:repo#1'", out)
        self.assertIn("line 6 pr_merged target='pr:repo#2'", out)
        self.assertIn("line 10 pr_merged target='pr:repo#3'", out)
        self.assertIn("line 15 pr_merged target='pr:repo#4'", out)

    def test_deadline_counts_pending_late_answered_and_withdrawn_questions_and_sorts_waiting(self):
        rows = [
            question(0, "q:old", "item:1"), question_log(60, "q:old"),
            question(5, "q:late", "item:1"), question_log(66, "q:late"),
            question(10, "q:overdue", "item:2"),
            question(20, "q:answered", "item:2"), answer(21, "q:answered"),
            question(50, "q:pending", "item:1"),
            question(90, "q:young", "item:1"), question_log(95, "q:young"),
            question(96, "q:withdrawn", "item:3"), event("question_withdrawn", 97, "q:withdrawn", "withdrawn"),
        ]
        out, _ = self.expect(list(reversed(rows)), 1, as_of=100)
        self.counts(out, "question_recording_deadline", 7, 2, 3, 2)
        self.assertIn("pass_rate=40.0% (2/5 decided)", out)
        self.assertIn("question entered in the question log after the deadline", out)
        self.assertIn("target='q:answered'", out)
        waiting = out.split("Waiting questions (oldest first): 5\n", 1)[1]
        names = re.findall(r"(?m)^- '(q:[^']+)' item=", waiting)
        self.assertEqual(names, ["q:old", "q:late", "q:overdue", "q:pending", "q:young"])
        self.assertIn("age=100 min question_log=on_time", waiting)
        self.assertIn("age=95 min question_log=late", waiting)
        self.assertIn("age=90 min question_log=overdue", waiting)
        self.assertIn("age=50 min question_log=pending", waiting)

    def test_first_log_entry_and_exact_deadline(self):
        rows = [question(0, "q:1", "item:1"), question_log(15, "q:1"), question_log(16, "q:1"),
                question(0, "q:2", "item:2")]
        out, _ = self.expect(rows, 1, deadline=15, as_of=16)
        self.counts(out, "question_recording_deadline", 2, 1, 1)
        out, _ = self.expect(rows[:-1] + [question(1, "q:2", "item:2")], 1, deadline=15, as_of=16)
        self.counts(out, "question_recording_deadline", 2, 1, 1)

    def test_tied_timestamps_use_recorded_row_order(self):
        first = decision("storyboard_agreed", 0, "video:1", "approved", version="s1")
        second = event("render_started", 0, "video:1", "started", version="s1")
        first["timestamp"] = second["timestamp"] = "2026-01-05T14:00+09:00"
        self.expect([first, second], 0)
        out, _ = self.expect([second, first], 1)
        self.counts(out, "storyboard_before_render", 1, 0, 1)

    def test_mixed_precision_times_do_not_invent_a_preceding_approval(self):
        agreed = decision("storyboard_agreed", 0, "video:1", "approved", version="s1",
                          timestamp="2026-01-05T14:00+09:00")
        render = event("render_started", 0, "video:1", "started", version="s1",
                       timestamp="2026-01-05T14:00:25+09:00")
        self.expect([agreed, render], 0)
        out, _ = self.expect([render, agreed], 1)
        self.counts(out, "storyboard_before_render", 1, 0, 1)
        earlier = event("render_started", 0, "video:1", "started", version="s1",
                        timestamp="2026-01-05T14:00:02+09:00")
        _, error = self.expect([render, agreed, earlier], 2)
        self.assertIn("conflicting recorded order within a minute", error)

    def test_deadline_uses_recorded_minutes_if_seconds_are_unknown(self):
        created = question(0, "q:1", "item:1")
        created["timestamp"] = "2026-01-05T14:00+09:00"
        logged = question_log(1, "q:1")
        logged["timestamp"] = "2026-01-05T14:01:59+09:00"
        out, _ = self.expect([created, logged], 0, deadline=1, as_of=2)
        self.counts(out, "question_recording_deadline", 1, 1, 0)
        self.assertIn("since=2026-01-05T14:00+09:00 age=2 min", out)

    def test_no_applicable_events_and_all_pending_are_not_100_percent_passes(self):
        out, _ = self.expect([event("progress_recorded", 0, "TASK-001", "In progress")], 0)
        self.assertEqual(out.count("N/A (해당 없음)"), 6)
        self.assertNotIn("100.0%", out)
        out, _ = self.expect([question(0, "q:1", "item:1")], 0, as_of=1)
        self.counts(out, "question_recording_deadline", 1, 0, 0, 1)
        self.assertIn("pass_rate=N/A (pending)", out)
        out, error = self.expect([], 2)
        self.assertEqual(out.count("N/A (해당 없음)"), 6)
        self.assertIn("coverage is not established", error)

    def test_approval_without_required_proof_is_invalid_not_a_pass(self):
        for field in ("version", "quote", "where", "decision_at", "evidence"):
            with self.subTest(field=field):
                row = approval(0, "artifact:1", "v1", "upload")
                del row[field]
                out, error = self.expect([row], 2)
                self.assertEqual(out, "")
                self.assertIn("line 1: missing fields: " + field, error)
        for replacement in ({"quote": " "}, {"where": ""}, {"decision_at": stamp(1)},
                            {"actor": "worker"}, {"operation": "publish"}):
            with self.subTest(replacement=replacement):
                row = approval(0, "artifact:1", "v1", "upload")
                row.update(replacement)
                self.expect([row], 2)

    def test_input_errors_do_not_echo_bad_values_or_accept_unknown_events(self):
        broken = [
            "{not-json}\n", "[]\n", '{"activity":"a","activity":"b"}\n',
            jsonl([event("unknown", 0, "TASK-001", "unknown")]),
            jsonl([event("progress_recorded", 0, "TASK-001", "ok", secret_field="not-for-output")]),
            jsonl([event("progress_recorded", 0, "TASK-001", "ok", timestamp="2026-01-05")]),
            jsonl([event("progress_recorded", 0, "TASK-001", "ok", timestamp="2026-01-05T14:00+00:00")]),
            jsonl([event("progress_recorded", 0, "TASK-001", "ok", timestamp="2026-02-30T14:00+09:00")]),
            jsonl([event("progress_recorded", 121, "TASK-001", "ok")]),
            jsonl([merge(0, "pr:repo#1", "aaaaaaa")]),
            jsonl([question_log(0, "q:unseen"), question(1, "q:unseen", "item:1")]),
            jsonl([question(0, "q:1", "item:1"), answer(1, "q:1"), question(2, "q:1", "item:1")]),
            jsonl([question(0, "q:1", "item:1"), answer(1, "q:1"), answer(2, "q:1")]),
        ]
        for content in broken:
            with self.subTest(content=content):
                out, error = self.expect(content, 2)
                self.assertEqual(out, "")
                self.assertRegex(error, r"Invalid event log: line \d+:")
                self.assertNotIn("not-for-output", error)
        for count in (True, -1, "1", None):
            with self.subTest(count=count):
                _, error = self.expect([document_check(0, "doc:1", "v1", "term_check", count=count)], 2)
                self.assertIn("candidate_count", error)
        self.expect([document_check(0, "doc:1", "v1", "term_check", "error", None)], 0)

    def test_deadline_is_required_and_positive(self):
        for deadline in (0, -1, "1.5"):
            with self.subTest(deadline=deadline):
                self.expect([], 2, deadline=deadline)
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.path)], capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"--question-deadline-minutes", result.stderr)

    def test_utf8_input_and_reports_without_copying_evidence(self):
        row = question(0, "질문:1", "항목:1")
        row["evidence"] = "Private evidence; do not repeat."
        out, error = self.expect("\ufeff" + jsonl([row]), 1, stdin=True)
        self.assertIn("'질문:1' item='항목:1'", out)
        self.assertNotIn(row["evidence"], out + error)
        result = subprocess.run([sys.executable, str(SCRIPT), "--question-deadline-minutes", "60", "-"],
                                input=b"\xff\xfe", capture_output=True, timeout=20,
                                env=dict(os.environ, PYTHONIOENCODING="ascii"))
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"Cannot read the event log as UTF-8", result.stderr)


if __name__ == "__main__":
    unittest.main()
