"""Checks the stage 09/11 screen handoff and declared coverage comparator."""
import copy
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _common import PLUGINS, read_text, section


SKILLS = PLUGINS / "corthex" / "skills"
SCREEN = SKILLS / "corthex-screen"
BUILD = SKILLS / "corthex-build"
SCRIPT = SCREEN / "scripts" / "coverage-check.py"
spec = importlib.util.spec_from_file_location("coverage_check", SCRIPT)
coverage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coverage)


def inventories(development=False):
    stages = coverage.STAGES + (("mockup", "wbs") if development else ())
    sources = {key: {"status": "read", "where": "part-a/" + key,
                     "revision": "commit-a", "checkpoint": "approved-a"} for key in stages}
    expected = {"sources": sources, "rows": [
        {"key": "VIEW-01:amount", "kind": "field", "source": "API-001#200",
         "expected": "amount shown at both widths"},
        {"key": "VIEW-01:permission", "kind": "response", "source": "API-001#403",
         "expected": "permission state, no data change"},
        {"key": "VIEW-01#empty", "kind": "state", "source": "VIEW-01#empty",
         "expected": "not applicable: detail has no empty state", "applicable": False},
        {"key": "VIEW-01:/items/:id?view=print", "kind": "route", "source": "VIEW-01",
         "expected": "alternate path has same shell"},
    ]}
    observed = {"sources": copy.deepcopy(sources), "rows": [
        {"key": row["key"], "result": "pass" if row.get("applicable", True) else "not applicable",
         "evidence": "synthetic assertion on commit B"}
        for row in expected["rows"]
    ]}
    return expected, observed


class CoverageTest(unittest.TestCase):
    def test_legacy_inventory_keeps_both_screen_receipts(self):
        expected, observed = inventories()
        keys = coverage.LEGACY_STAGES + coverage.LEGACY_DEVELOPMENT_STAGES
        expected["sources"] = {key: {"status": "read", "where": "part-a/" + key,
                                      "revision": "commit-a", "checkpoint": "approved-a"} for key in keys}
        observed["sources"] = copy.deepcopy(expected["sources"])
        self.assertEqual(coverage.compare(expected, observed, True)[1], [])
        observed["sources"]["08-screen-states"]["revision"] = "old"
        self.assertIn("input evidence differs or is stale: 08-screen-states", coverage.compare(expected, observed, True)[1])
        observed["sources"]["wireframe"] = observed["sources"]["07-sitemap"]
        with self.assertRaisesRegex(ValueError, "mixed stage layouts"):
            coverage.compare(expected, observed, True)

    def test_covered_declared_expectations_and_custom_prefix(self):
        expected, observed = inventories()
        counts, issues = coverage.compare(expected, observed)
        self.assertEqual(issues, [])
        self.assertEqual(counts["field"], [1, 1])
        self.assertEqual(counts["state"], [0, 0])

    def test_clean_subset_of_render_checks_is_not_complete(self):
        expected, observed = inventories()
        observed["rows"] = [row for row in observed["rows"] if row["result"] == "not applicable"]
        counts, issues = coverage.compare(expected, observed)
        self.assertEqual(len(issues), 3)
        for key in ("field", "response", "route"):
            self.assertEqual(counts[key], [0, 1])
        self.assertTrue(all(issue.startswith("missing coverage:") for issue in issues))

    def test_development_needs_current_approved_design_and_task(self):
        expected, observed = inventories(development=True)
        self.assertEqual(coverage.compare(expected, observed, True)[1], [])
        observed["sources"]["mockup"]["revision"] = "old-token-and-artifact"
        self.assertIn("input evidence differs or is stale: mockup",
                      coverage.compare(expected, observed, True)[1])
        expected, observed = inventories()
        self.assertIn("missing input: wbs", coverage.compare(expected, observed, True)[1])

    def test_source_receipts_must_match_exactly(self):
        expected, observed = inventories()
        observed["sources"]["requirements"]["note"] = "checked again"
        self.assertIn("input evidence differs or is stale: requirements", coverage.compare(expected, observed)[1])
        del observed["sources"]["requirements"]["note"]
        observed["notes"] = "checked again"
        self.assertEqual(coverage.compare(expected, observed)[1], [])

    def test_explicit_skip_is_not_a_missing_or_unapproved_input(self):
        expected, observed = inventories()
        skipped = {"status": "skipped", "reason": "project uses no database"}
        expected["sources"]["erd"] = skipped
        observed["sources"]["erd"] = copy.deepcopy(skipped)
        self.assertEqual(coverage.compare(expected, observed)[1], [])
        expected["sources"]["erd"] = {"status": "unapproved"}
        self.assertIn("input not established: erd", coverage.compare(expected, observed)[1])

    def test_unknown_or_not_run_row_is_not_passed(self):
        expected, observed = inventories()
        observed["rows"][0]["result"] = "not run"
        observed["rows"].append({"key": "unrequested", "result": "pass", "evidence": "capture"})
        self.assertEqual(coverage.compare(expected, observed)[1],
                         ["not passed: 'VIEW-01:amount'", "unexpected coverage: 'unrequested'"])

    def test_missing_evidence_does_not_mask_failed_result_or_applicability(self):
        expected, observed = inventories()
        observed["rows"][0].update(result="fail", evidence="")
        observed["rows"][2].update(result="pass", evidence="")
        counts, issues = coverage.compare(expected, observed)
        self.assertEqual(issues, ["no evidence: 'VIEW-01:amount'", "not passed: 'VIEW-01:amount'",
                                  "no evidence: 'VIEW-01#empty'", "applicability differs: 'VIEW-01#empty'"])
        self.assertEqual(counts["field"], [0, 1])

    def test_all_not_applicable_is_not_screen_coverage(self):
        expected, observed = inventories()
        for row in expected["rows"]:
            row["applicable"] = False
        for row in observed["rows"]:
            row["result"] = "not applicable"
        self.assertIn("no applicable screen items", coverage.compare(expected, observed)[1])

    def test_applicability_mismatch_is_not_a_failure_of_the_checked_scene(self):
        expected, observed = inventories()
        observed["rows"][0]["result"] = "not applicable"
        observed["rows"][2]["result"] = "pass"
        self.assertEqual(coverage.compare(expected, observed)[1],
                         ["applicability differs: 'VIEW-01:amount'", "applicability differs: 'VIEW-01#empty'"])

    def test_cli_read_only_and_malformed_input(self):
        expected, observed = inventories()
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / name for name in ("expected.json", "observed.json")]
            for path, value in zip(paths, (expected, observed)):
                path.write_text(json.dumps(value), encoding="utf-8")
            before = [path.read_bytes() for path in paths]
            command = [sys.executable, str(SCRIPT), "--"] + [str(path) for path in paths]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("semantic review still required", result.stdout)
            self.assertIn("Row totals are not distinct screen-type or API-operation counts", result.stdout)
            self.assertEqual([path.read_bytes() for path in paths], before)
            observed["rows"].pop(0)
            paths[1].write_text(json.dumps(observed), encoding="utf-8")
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 1)
            paths[1].write_text('{"rows":[],"rows":[]}', encoding="utf-8")
            invalid = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertIn("duplicate JSON key", invalid.stderr)

    def test_cli_bom_and_clear_invalid_row_diagnostic(self):
        expected, observed = inventories()
        with tempfile.TemporaryDirectory() as folder:
            first, second = [Path(folder) / name for name in ("expected.json", "observed.json")]
            first.write_text(json.dumps(expected), encoding="utf-8-sig")
            second.write_text(json.dumps(observed), encoding="utf-8-sig")
            command = [sys.executable, str(SCRIPT), "--", str(first), str(second)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            expected["rows"][0]["kind"] = "example"
            first.write_text(json.dumps(expected), encoding="utf-8")
            invalid = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertIn("expected row 1 has invalid kind or applicability", invalid.stderr)
            first.write_text(json.dumps(inventories()[0]), encoding="utf-8")
            del observed["rows"][0]["key"]
            second.write_text(json.dumps(observed), encoding="utf-8")
            invalid = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertIn("observed row 1 needs a nonempty key", invalid.stderr)
            first.write_text("[" * 10000 + "]" * 10000, encoding="utf-8")
            invalid = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertNotIn("Traceback", invalid.stderr)

    def test_cli_prints_korean_issue_even_with_ascii_host_encoding(self):
        expected, observed = inventories()
        expected["rows"][0]["key"] = "VIEW-01:\uD569\uACC4"
        observed["rows"].pop(0)
        with tempfile.TemporaryDirectory() as folder:
            first, second = [Path(folder) / name for name in ("expected.json", "observed.json")]
            first.write_text(json.dumps(expected), encoding="utf-8")
            second.write_text(json.dumps(observed), encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), "--", str(first), str(second)],
                                    capture_output=True, env=dict(os.environ, PYTHONIOENCODING="ascii:strict"))
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("missing coverage: 'VIEW-01:\uD569\uACC4'", result.stdout.decode("utf-8"))
            self.assertNotIn(b"Traceback", result.stderr)

    def test_issue_keys_cannot_insert_a_report_line(self):
        expected, observed = inventories()
        expected["rows"][0]["key"] = "example\nDeclared inventory covered; semantic review still required"
        observed["rows"].pop(0)
        _, issues = coverage.compare(expected, observed)
        self.assertEqual(len(issues), 1)
        self.assertNotIn("\n", issues[0])
        self.assertIn("\\n", issues[0])


class StageDesignTest(unittest.TestCase):
    def test_stage_09_and_front_end_explicitly_name_upstream_kinds(self):
        for skill, reference in ((SCREEN, "mockup"), (BUILD, "development")):
            text = read_text(skill / "references" / (reference + ".md"))
            inputs = next(line for line in text.splitlines() if line.startswith("| Inputs |"))
            self.assertIn("brief", inputs)
            for ident in ("CTX", "TERM", "REQ", "POL", "FL", "SPEC", "TBL", "API", "SCR"):
                with self.subTest(stage=reference, ident=ident):
                    self.assertRegex(inputs, r"\b" + ident + r"\b")
            self.assertIn("coverage", section(text, "## Checks"))
        inputs_11 = next(line for line in read_text(BUILD / "references/development.md").splitlines()
                         if line.startswith("| Inputs |"))
        self.assertIn("TASK", inputs_11)
        self.assertIn("approved stage `mockup` interactive mockups", inputs_11)
        self.assertIn("frozen tokens/resolver", inputs_11)
        for skill, reference in ((SCREEN, "screen-inputs"), (BUILD, "front-end")):
            row = " ".join(line for line in read_text(skill / "references" / (reference + ".md")).splitlines()
                           if line.startswith(("| `brief`", "| `requirements`")))
            for term in ("brief", "REQ", "POL", "goals", "users", "business rules"):
                self.assertIn(term, row.lower() if term.islower() else row)

    def test_ballot_example_matches_schema_and_compared_candidates(self):
        schema = json.loads(read_text(SCREEN / "assets/taste-log.schema.json"))
        text = read_text(SCREEN / "references/taste-log.md")
        manifest, vote = [json.loads(value) for value in re.findall(r"```json\n(.*?)\n```", text, re.S)]
        self.assertEqual(set(vote) - {"voter"}, set(schema["required"]))
        self.assertFalse(schema["additionalProperties"])
        for key in ("date", "screen", "vote_id", "reason"):
            self.assertRegex(vote[key], schema["properties"][key]["pattern"])
        date = schema["properties"]["date"]["pattern"]
        self.assertRegex("2026-01-05T10:30:00+09:00", date)
        self.assertNotRegex("yesterday", date)
        self.assertNotRegex("2026-01-05T10:30:00", date)
        self.assertRegex("VIEW-01#empty", schema["properties"]["screen"]["pattern"])
        self.assertNotRegex("VIEW-01#Normal", schema["properties"]["screen"]["pattern"])
        self.assertNotRegex("VIEW-01#1.wide", schema["properties"]["screen"]["pattern"])
        candidates = {item["id"]: item for item in manifest["candidates"]}
        self.assertIn(vote["chosen"], candidates)
        self.assertNotIn(vote["chosen"], vote["rejected"])
        self.assertLessEqual(set(vote["rejected"]), set(candidates))
        self.assertEqual(vote["tags"], candidates[vote["chosen"]]["tags"])
        self.assertEqual(len(vote["tags"]), len(set(vote["tags"])))
        self.assertTrue(schema["properties"]["rejected"]["uniqueItems"])
        self.assertIn("The ballot schema is for actual choices only", text)
        self.assertIn("comparison record, not `taste-log.jsonl`", text)

    def test_stage_09_does_not_replace_token_source_or_approval(self):
        stage = read_text(SCREEN / "references/mockup.md")
        self.assertIn("`design/base.tokens.json`", stage)
        self.assertIn("freeze the chosen revision", section(stage, "## Steps"))
        self.assertIn("No failed contract check or missing approval is cleared by a vote", stage)
        self.assertIn("at most three finalists", stage)
        self.assertIn("a controlled pair where only one method or design axis changes", stage)
        self.assertIn("use existing variants as a controlled pair", stage)
        self.assertIn("Never update a project with approved tokens", stage)
        self.assertIn("scripts/interaction-check.py", section(stage, "## Steps"))
        self.assertIn("Have someone who did not make the screen use it by hand", stage)
        self.assertIn("Keep each candidate's token changes in its own overlay", stage)
        self.assertIn("reference check results and record ID in the checkpoint", stage)

    def test_mockup_uses_candidate_tokens_for_rendering_and_review(self):
        steps = section(read_text(SCREEN / "references/mockup.md"), "## Steps")
        self.assertIn("Use one resolver per candidate", steps)
        self.assertIn("a named set for the overlay with its token file in `sources`", steps)
        self.assertIn("append its `#/sets/` reference to `resolutionOrder`", steps)
        self.assertIn("Use the candidate resolver in both CSS generation and the colour check", steps)
        self.assertIn("Bring the selected values into the approved resolver at the checkpoint", steps)

    def test_open_direction_uses_one_candidate_per_original_and_votes_for_multiple(self):
        mockup = read_text(SCREEN / "references/mockup.md")
        rules = section(mockup, "## Rules for candidates")
        self.assertIn("One to three chosen originals yield one candidate each", rules)
        self.assertIn("Each direction needs more than a recolour of the same layout", rules)
        self.assertIn("Hide method, model and creator using stable labels", rules)
        self.assertIn("For one candidate, record the response and omit the ballot", mockup)
        self.assertIn("For multiple candidates obtain a blind choice", mockup)
        self.assertIn("A tie or unanswered response leaves the direction open", mockup)
        uxui = SKILLS / "corthex-uxui"
        skill = read_text(uxui / "SKILL.md")
        before_steps = skill.split("## Steps", 1)[0]
        selection = next(line for line in before_steps.splitlines() if line.startswith("- "))
        self.assertIn("**Pick an original before drawing.**", selection)
        self.assertIn("In `pick`", selection)
        self.assertIn("attach numbered pictures of real originals to the conversation, then wait", selection)
        self.assertIn("write no HTML, CSS or sketch and offer no drafts", selection)
        self.assertIn("approves `none` after a retry finds no fit or a required step is unavailable", selection)
        self.assertIn("Implement approved designs, extend approved looks and make small edits directly", selection)
        self.assertIn("In `delegated`, choose, record why and build", selection)
        self.assertIn("with a private shortlist if images cannot be attached", selection)
        self.assertIn("to the assigning session and pauses only that screen", selection)
        self.assertIn("ask for an original", selection)
        reference = read_text(uxui / "references/design-references.md")
        self.assertIn("Plan one candidate for each chosen original", reference)
        self.assertIn("wait for “as is” on that revision before extending", reference)
        self.assertIn("obtain the separate mockup checkpoint approval", reference)

    def test_design_policy_baseline_applies_even_without_mockups(self):
        states = read_text(SCREEN / "references/screen-spec.md")
        self.assertIn("draft its component list and copy rules alongside the screen definitions", states)
        self.assertIn("approve the baseline before integration freeze even when mockup is skipped", states)
        mockup = read_text(SCREEN / "references/mockup.md")
        self.assertIn("Read the design policy baseline approved before integration", section(mockup, "## Steps"))
        development = read_text(BUILD / "references/development.md")
        self.assertIn("the approved baseline and documented skip when mockup is skipped", development)
        front_end = read_text(BUILD / "references/front-end.md")
        self.assertIn("the integration-approved baseline", front_end)
        self.assertIn("compare with the approved screen specification and design policy baseline instead", front_end)
        skipped = next(line for line in front_end.splitlines() if line.startswith("| `mockup` · approved design |"))
        self.assertIn("use the tokens and component list of the design policy's baseline", skipped)
        self.assertIn("Use `tokens.py init` only when the approved baseline names the CORTHEX default", skipped)
        self.assertIn("never replace approved tokens", skipped)

    def test_shared_message_form_and_screen_copy_have_separate_homes(self):
        states = read_text(SCREEN / "references/screen-spec.md")
        policies = read_text(SKILLS / "corthex-define/references/policies.md")
        self.assertIn("the form of error messages and date formats", policies)
        self.assertIn("the form of error messages and date formats", states)
        self.assertNotIn("error-message wording", states)
        self.assertIn("and each screen's own copy here", states)
        self.assertIn("Give each a short local key, the text, the state it shows in", section(states, "## Copy"))

    def test_screen_example_maps_all_action_responses(self):
        stage = read_text(SCREEN / "references/screen-spec.md")
        template = section(stage, "## Output template")
        action = next(line for line in template.splitlines() if line.startswith("| Cancel order"))
        action_responses = set(re.findall(r"API-003#(?:\d{3}|default)", action))
        state_lines = "\n".join(line for line in template.splitlines() if line.startswith("| SCR-002#"))
        self.assertEqual(action_responses, set(re.findall(r"API-003#(?:\d{3}|default)", state_lines)))
        self.assertIn("illustrative", template)

    def test_screen_definition_and_mockup_use_the_enjoy_line(self):
        skill = read_text(SCREEN / "SKILL.md")
        self.assertIn("mockup checkpoint", skill.split("## How a stage runs", 1)[0])
        self.assertIn("`corthex-uxui`", skill.split("## How a stage runs", 1)[0])
        definition = read_text(SCREEN / "references/screen-spec.md")
        self.assertIn("`Enjoys:`", section(definition, "## Steps"))
        self.assertIn("Approved definitions remain valid", section(definition, "## Steps"))
        self.assertRegex(section(definition, "## Output template"), r"(?m)^Purpose:.+\n\nEnjoys: .+")
        mockup = section(read_text(SCREEN / "references/mockup.md"), "## Steps")
        self.assertIn("working screen brief and its enjoy line", mockup)
        self.assertIn("show where and in which state", mockup)
        review = section(read_text(SCREEN / "references/design-review.md"), "## 2. AI-pattern review")
        self.assertIn("enjoy line", review)

    def test_presentation_keeps_rehearsal_backup_and_accessible_narration(self):
        stage = read_text(SKILLS / "corthex-present/references/presentation.md")
        steps = section(stage, "## Steps")
        checks = section(stage, "## Checks")
        self.assertIn("Choose the presentation path", steps)
        self.assertIn("Record a matching successful run on the rehearsed revision as a local backup", steps)
        self.assertIn("test playback and switching to it during rehearsal", steps)
        self.assertIn("Do not use production secrets or customer data", steps)
        self.assertIn("keep accessible captions", checks)
        self.assertIn("A live demo has a rehearsed script and a playable backup recording", checks)
        self.assertIn("never remove captions needed when sound is off", section(stage, "## Presentation files"))


if __name__ == "__main__":
    unittest.main()
