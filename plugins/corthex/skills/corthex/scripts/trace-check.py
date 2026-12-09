#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check a local CORTHEX event log (JSON Lines). It changes no file and sends nothing."""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
TIME_FORMAT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(?::[0-9]{2})?\+09:00")
COMMIT_FORMAT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
ACTORS = ("user", "coordinator", "bot", "worker", "delegate")
DOCUMENT_CHECKS = ("term_check", "writing_style", "meta_text")
OPERATIONS = {"upload_started": "upload", "deployment_started": "deploy", "pr_merged": "merge"}

# None means a human-readable result, not a state transition.
RESULTS = {
    "stage_started": ("started",),
    "checkpoint_requested": ("requested",),
    "checkpoint_passed": ("passed",),
    "checkpoint_withdrawn": ("withdrawn",),
    "progress_recorded": None,
    "decision_recorded": None,
    "handoff_recorded": None,
    "question_created": ("opened",),
    "question_answered": ("answered",),
    "question_withdrawn": ("withdrawn",),
    "question_log_recorded": ("recorded",),
    "item_closed": ("closed",),
    "item_reopened": ("reopened",),
    "approval_recorded": ("approved", "denied", "withdrawn"),
    "storyboard_agreed": ("approved",),
    "storyboard_agreement_withdrawn": ("withdrawn",),
    "render_started": ("started",),
    "document_check_run": ("passed", "failed", "error"),
    "document_published": ("published",),
    "upload_started": ("started",),
    "deployment_started": ("started",),
    "ci_checks_run": ("pending", "passed", "failed", "cancelled", "error"),
    "pr_merged": ("merged",),
}

COMMON_FIELDS = {"timestamp", "activity", "actor", "target_id", "evidence", "result"}
APPROVAL_EVENTS = {
    "approval_recorded", "checkpoint_passed", "checkpoint_withdrawn",
    "storyboard_agreed", "storyboard_agreement_withdrawn",
}
DECISION_EVENTS = APPROVAL_EVENTS | {"decision_recorded"}
VERSIONED = APPROVAL_EVENTS | {
    "checkpoint_requested", "render_started", "document_check_run", "document_published",
    "upload_started", "deployment_started", "ci_checks_run", "pr_merged",
}
EXTRA_FIELDS = {
    "question_created": {"item_id"},
    "approval_recorded": {"operation"},
    "document_check_run": {"check", "checker_version", "candidate_count"},
    "ci_checks_run": {"scope"},
    "pr_merged": {"merge_mode"},
}
RULES = (
    "storyboard_before_render",
    "checks_before_publication",
    "approval_before_action",
    "closed_item_no_open_questions",
    "full_checks_before_auto_merge",
    "question_recording_deadline",
)


class TraceError(ValueError):
    """An incomplete or malformed log, as distinct from a recorded rule violation."""


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def identifier(value):
    return nonempty(value) and value.isprintable() and not any(c.isspace() for c in value)


def parse_time(value):
    if not isinstance(value, str) or not TIME_FORMAT.fullmatch(value):
        raise TraceError("time must include minutes and the +09:00 offset")
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        raise TraceError("invalid calendar time") from None


def minute(time):
    return time.replace(second=0, microsecond=0)


def elapsed_seconds(start, end, minute_precision):
    # Do not invent seconds when either endpoint is only recorded to the minute.
    if minute_precision:
        start, end = minute(start), minute(end)
    return (end - start).total_seconds()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise TraceError("duplicate JSON key")
        result[key] = value
    return result


def validate(row, as_of):
    if not isinstance(row, dict):
        raise TraceError("expected a JSON object")
    if not COMMON_FIELDS <= row.keys():
        raise TraceError("missing fields: " + ", ".join(sorted(COMMON_FIELDS - row.keys())))
    for field in COMMON_FIELDS:
        if not nonempty(row[field]):
            raise TraceError(field + " must be nonempty text")
    activity = row["activity"]
    if activity not in RESULTS:
        raise TraceError("unknown activity")
    if row["actor"] not in ACTORS:
        raise TraceError("unknown actor role")
    choices = RESULTS[activity]
    if choices and row["result"] not in choices:
        raise TraceError("invalid result for activity")

    required = COMMON_FIELDS | EXTRA_FIELDS.get(activity, set())
    if activity in VERSIONED:
        required = required | {"version"}
    if activity in DECISION_EVENTS:
        required = required | {"decision_at", "quote", "where"}
    if activity in APPROVAL_EVENTS and row["actor"] != "user":
        required = required | {"delegation"}
    allowed = required | {"version"}
    if activity in DECISION_EVENTS:
        allowed = allowed | {"delegation"}
    if not required <= row.keys():
        raise TraceError("missing fields: " + ", ".join(sorted(required - row.keys())))
    if row.keys() - allowed:
        raise TraceError("unexpected fields for activity")
    for field in ("target_id", "version", "item_id"):
        if field in row and not identifier(row[field]):
            raise TraceError(field + " must be a nonempty identifier without whitespace")
    for field in ("quote", "where", "delegation", "checker_version"):
        if field in row and not nonempty(row[field]):
            raise TraceError(field + " must be nonempty text")

    row["_minute_precision"] = len(row["timestamp"]) == 22
    row["timestamp"] = parse_time(row["timestamp"])
    if row["timestamp"] > as_of:
        raise TraceError("event time is after the audit time")
    if activity in DECISION_EVENTS:
        decision_time = parse_time(row["decision_at"])
        if elapsed_seconds(decision_time, row["timestamp"],
                           row["_minute_precision"] or len(row["decision_at"]) == 22) < 0:
            raise TraceError("decision_at is after the record time")
    if activity == "approval_recorded" and row["operation"] not in OPERATIONS.values():
        raise TraceError("unknown approval operation")
    if activity == "document_check_run":
        if row["check"] not in DOCUMENT_CHECKS:
            raise TraceError("unknown document check")
        count = row["candidate_count"]
        if not (row["result"] == "error" and count is None) and (type(count) is not int or count < 0):
            raise TraceError("candidate_count must be a nonnegative integer (or null for an error)")
    if activity == "ci_checks_run" and row["scope"] not in ("full", "partial"):
        raise TraceError("CI scope must be full or partial")
    if activity == "pr_merged" and row["merge_mode"] not in ("automatic", "manual"):
        raise TraceError("merge_mode must be automatic or manual")
    if activity in ("ci_checks_run", "pr_merged") or (activity == "approval_recorded" and row["operation"] == "merge"):
        if not COMMIT_FORMAT.fullmatch(row["version"]):
            raise TraceError("PR version must be a full commit SHA")


def parse_events(content, as_of):
    by_minute = defaultdict(list)
    for line, text in enumerate(content.split("\n"), 1):
        if not text.strip():
            continue
        try:
            row = json.loads(text, object_pairs_hook=unique_object)
            validate(row, as_of)
        except TraceError as error:
            raise TraceError("line %d: %s" % (line, error)) from None
        except (ValueError, RecursionError):
            raise TraceError("line %d: invalid JSON" % line) from None
        row["_line"] = line
        by_minute[minute(row["timestamp"])].append(row)
    events = []
    for at in sorted(by_minute):
        rows = by_minute[at]
        if any(row["_minute_precision"] for row in rows):
            # A minute-only timestamp does not mean the event happened at :00.
            # In a mixed-precision minute the recorded row order must establish the sequence.
            known = [row["timestamp"] for row in rows if not row["_minute_precision"]]
            if known != sorted(known):
                raise TraceError("line %d: conflicting recorded order within a minute" % rows[0]["_line"])
            events.extend(rows)
        else:
            events.extend(sorted(rows, key=lambda row: row["timestamp"]))
    for index, row in enumerate(events):
        row["_sequence"] = index
    return events


def audit(events, as_of, deadline_minutes):
    counts = {rule: Counter() for rule in RULES}
    violations = []
    storyboards, checks, approvals, ci = {}, {}, {}, {}
    questions, recorded = {}, {}
    open_questions = set()
    open_by_item = defaultdict(set)
    closed_items = set()

    def assess(rule, row, reason=None, pending=False):
        if pending:
            counts[rule]["pending"] += 1
        elif reason:
            counts[rule]["failed"] += 1
            violations.append((rule, row, reason))
        else:
            counts[rule]["passed"] += 1

    for row in events:
        activity = row["activity"]
        target = row["target_id"]
        key = (target, row.get("version"))
        if activity == "storyboard_agreed":
            storyboards[key] = True
        elif activity == "storyboard_agreement_withdrawn":
            storyboards[key] = False
        elif activity == "render_started":
            assess("storyboard_before_render", row, None if storyboards.get(key) else
                   "no preceding, unwithdrawn agreement for this video and storyboard version")
        elif activity == "document_check_run":
            checks[key + (row["check"],)] = row["result"]
        elif activity == "document_published":
            missing = [kind for kind in DOCUMENT_CHECKS if checks.get(key + (kind,)) != "passed"]
            assess("checks_before_publication", row,
                   "latest passes missing for this document version: " + ", ".join(missing) if missing else None)
        elif activity == "approval_recorded":
            approvals[key + (row["operation"],)] = row["result"]
        elif activity == "ci_checks_run" and row["scope"] == "full":
            ci[key] = row["result"]
        elif activity == "question_created":
            if target in questions:
                raise TraceError("line %d: question attempt ID reused" % row["_line"])
            questions[target] = row
            item = row["item_id"]
            open_questions.add(target)
            open_by_item[item].add(target)
            if item in closed_items:
                assess("closed_item_no_open_questions", row, "question created on a closed item: %s" % item)
        elif activity in ("question_answered", "question_withdrawn", "question_log_recorded"):
            if target not in questions:
                raise TraceError("line %d: no preceding question_created for this question" % row["_line"])
            if activity == "question_log_recorded":
                recorded.setdefault(target, row)
            else:
                if target not in open_questions:
                    raise TraceError("line %d: question already answered or withdrawn" % row["_line"])
                open_questions.remove(target)
                open_by_item[questions[target]["item_id"]].remove(target)
        elif activity == "item_closed":
            # Empty sets retain the history of answered or withdrawn questions.
            # A closure without any preceding question is not an applicable case.
            if target in open_by_item:
                still_open = open_by_item[target]
                assess("closed_item_no_open_questions", row,
                       "item closed with open questions: " + ", ".join(sorted(still_open)) if still_open else None)
            closed_items.add(target)
        elif activity == "item_reopened":
            closed_items.discard(target)

        if activity in OPERATIONS:
            operation = OPERATIONS[activity]
            assess("approval_before_action", row, None if approvals.get(key + (operation,)) == "approved" else
                   "no preceding, in-force approval record for this operation, target and version")
        if activity == "pr_merged" and row["merge_mode"] == "automatic":
            assess("full_checks_before_auto_merge", row, None if ci.get(key) == "passed" else
                   "no preceding full-check pass at the merged PR head commit")

    waiting = []
    deadline_seconds = deadline_minutes * 60
    for target, row in questions.items():
        entry = recorded.get(target)
        age = elapsed_seconds(row["timestamp"], as_of, row["_minute_precision"])
        if entry is not None:
            delay = elapsed_seconds(row["timestamp"], entry["timestamp"],
                                    row["_minute_precision"] or entry["_minute_precision"])
            status = "on_time" if delay <= deadline_seconds else "late"
            assess("question_recording_deadline", row, "question entered in the question log after the deadline (line %d)" %
                   entry["_line"] if status == "late" else None)
        elif age >= deadline_seconds:
            status = "overdue"
            assess("question_recording_deadline", row, "no question-log record by the deadline")
        else:
            status = "pending"
            assess("question_recording_deadline", row, pending=True)
        if target in open_questions:
            waiting.append((row, int(age // 60), status))
    waiting.sort(key=lambda entry: entry[0]["_sequence"])
    violations.sort(key=lambda issue: (issue[1]["_sequence"], issue[0]))
    return counts, violations, waiting


def report(events, as_of, deadline_minutes, counts, violations, waiting):
    print("Events: %d; as of %s; question-log deadline: %d min" %
          (len(events), as_of.isoformat(), deadline_minutes))
    for rule in RULES:
        passed, failed, pending = (counts[rule][state] for state in ("passed", "failed", "pending"))
        decided = passed + failed
        applicable = decided + pending
        rate = "%.1f%% (%d/%d decided)" % (100 * passed / decided, passed, decided) if decided else (
            "N/A (pending)" if applicable else "N/A (해당 없음)")
        print("%s: applicable=%d passed=%d failed=%d pending=%d pass_rate=%s" %
              (rule, applicable, passed, failed, pending, rate))
    print("\nViolations: %d" % len(violations))
    for rule, row, reason in violations:
        version = " version=%r" % row["version"] if "version" in row else ""
        print("- %s: line %d %s target=%r%s: %s" %
              (rule, row["_line"], row["activity"], row["target_id"], version, reason))
    print("\nWaiting questions (oldest first): %d" % len(waiting))
    for row, minutes, status in waiting:
        when = row["timestamp"].isoformat(timespec="minutes" if row["_minute_precision"] else "seconds")
        print("- %r item=%r since=%s age=%d min question_log=%s (line %d)" %
              (row["target_id"], row["item_id"], when, minutes, status, row["_line"]))
    print("\nChecks cover recorded events only, not log completeness or actual authorization.")


def positive_minutes(value):
    try:
        minutes = int(value)
    except ValueError:
        minutes = 0
    if minutes <= 0:
        raise argparse.ArgumentTypeError("the deadline must be a positive integer (minutes)")
    return minutes


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--question-deadline-minutes", required=True, type=positive_minutes,
                        help="agreed deadline from question creation to entry in the human question log")
    parser.add_argument("--as-of", help="audit time in KST (+09:00), default: now")
    parser.add_argument("log", help="UTF-8 event JSONL file, or - for standard input")
    args = parser.parse_args(argv)
    try:
        as_of = parse_time(args.as_of) if args.as_of is not None else datetime.now(KST).replace(microsecond=0)
        content = (sys.stdin.buffer.read().decode("utf-8-sig") if args.log == "-" else
                   Path(args.log).read_text(encoding="utf-8-sig"))
        events = parse_events(content, as_of)
        counts, violations, waiting = audit(events, as_of, args.question_deadline_minutes)
    except TraceError as error:
        print("Invalid event log: %s" % error, file=sys.stderr)
        return 2
    except (OSError, UnicodeError):
        print("Cannot read the event log as UTF-8.", file=sys.stderr)
        return 2
    report(events, as_of, args.question_deadline_minutes, counts, violations, waiting)
    if not events:
        print("No events; coverage is not established.", file=sys.stderr)
        return 2
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
