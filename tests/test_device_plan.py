"""The mobile QA dispatcher preserves rows and excludes old verdicts."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _common import PLUGINS

SKILLS = PLUGINS / "corthex" / "skills"

SCRIPT = SKILLS / "corthex-build" / "scripts" / "split-tc.py"
SPEC = importlib.util.spec_from_file_location("split_tc", SCRIPT)
split_tc = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(split_tc)


def row(number):
    return {
        "id": "TC-%03d" % number, "case": "Open item",
        "steps": "Open the item", "expected": "Visible",
        "setup": "Seed isolated test data", "status": "fail",
        "bugs": "A known bug", "run evidence": "Old result",
    }


class DevicePlanTest(unittest.TestCase):
    def test_round_robin_exactly_once_without_old_results(self):
        cases = [row(n) for n in range(1, 6)]
        devices = ["emulator-5554", "emulator-5556"]
        result = split_tc.split_cases(cases, devices)
        self.assertEqual([entry["device"] for entry in result], devices)
        self.assertEqual([[r["id"] for r in e["cases"]] for e in result],
                         [["TC-001", "TC-003", "TC-005"], ["TC-002", "TC-004"]])
        for assignment in result:
            for case in assignment["cases"]:
                original = next(r for r in cases if r["id"] == case["id"])
                self.assertEqual(case, {k: original[k] for k in
                                        ("id", "case", "steps", "expected", "setup")})

    def test_idle_devices_do_not_get_workers(self):
        self.assertEqual(len(split_tc.split_cases([row(1)], ["one", "two"])), 1)

    def test_same_simulator_uuid_in_different_case_is_not_two_devices(self):
        simulator = "ABCD1234-ABCD-1234-ABCD-123456789ABC"
        with self.assertRaises(ValueError):
            split_tc.split_cases([row(1), row(2)], [simulator, simulator.lower()])

    def test_custom_trace_prefixes_and_digit_counts_are_preserved(self):
        cases = [dict(row(1), id="QA-01"), dict(row(2), id="AUTH2-0002")]
        plan = split_tc.split_cases(cases, ["one", "two"])
        self.assertEqual([e["cases"][0]["id"] for e in plan], ["QA-01", "AUTH2-0002"])

    def test_area_prefixed_tc_ids_are_preserved_and_distinct(self):
        ids = ["TC-API-001", "TC-API-002", "TC-API-2-001", "TC-UI-001"]
        result = split_tc.split_cases([dict(row(i), id=ident) for i, ident in enumerate(ids)], ["one", "two"])
        self.assertEqual([[r["id"] for r in e["cases"]] for e in result], [ids[::2], ids[1::2]])

    def test_invalid_inputs_do_not_create_assignments(self):
        for cases, devices in [
            ([], ["one"]), ([row(1)], []), ([row(1)], ["one", "one"]),
            ([row(1)], ["--option"]), ([row(1), row(1)], ["one"]),
            ([{"id": "TC-001"}], ["one"]), ([dict(row(1), expected=" ")], ["one"]),
            ([dict(row(1), setup=42)], ["one"]), ([dict(row(1), id="TC-١")], ["one"]),
            ([dict(row(1), id="../TC-001")], ["one"]),
            ([dict(row(1), id="TC--API-001")], ["one"]),
            ([dict(row(1), id="TC-API-1234567")], ["one"]),
            ([dict(row(1), id="TC-api-001")], ["one"]),
        ]:
            with self.subTest(cases=cases, devices=devices):
                with self.assertRaises(ValueError):
                    split_tc.split_cases(cases, devices)

    def test_cli_reads_only_and_does_not_echo_invalid_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.json"
            original = json.dumps([row(1), row(2)])
            path.write_text(original, encoding="utf-8")
            command = [sys.executable, str(SCRIPT), str(path), "--device", "sim-1"]
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(len(json.loads(completed.stdout)[0]["cases"]), 2)
            self.assertEqual(path.read_text(encoding="utf-8"), original)
            path.write_text(original, encoding="utf-8-sig")
            with_bom = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(with_bom.returncode, 0, with_bom.stderr)
            self.assertEqual(json.loads(with_bom.stdout), json.loads(completed.stdout))
            path.write_text('[{"id":"private","id":"duplicate"}]', encoding="utf-8")
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 2)
            self.assertEqual(completed.stdout, "")
            self.assertNotIn("private", completed.stderr)
            self.assertEqual(list(Path(folder).iterdir()), [path])

    def test_pathologically_deep_json_is_a_clean_rejection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.json"
            path.write_text("[" * 10000 + "]" * 10000, encoding="utf-8")
            command = [sys.executable, str(SCRIPT), str(path), "--device", "sim-1"]
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 2)
            self.assertEqual(completed.stdout, "")
            self.assertNotIn("Traceback", completed.stderr)
