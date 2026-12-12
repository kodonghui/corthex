"""Checkpoint ownership is read-only; alias lists never cancel valid delegation."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _common import PLUGINS
from test_hub import hub, CONTRACT


SCRIPT = PLUGINS / "corthex/skills/corthex/scripts/checkpoints.py"
spec = importlib.util.spec_from_file_location("checkpoint_owners", SCRIPT)
checkpoint_owners = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checkpoint_owners)


class CheckpointAliasTest(unittest.TestCase):
    def setting(self, stages):
        return {"checkpoints": {"user": stages, "delegate": {"role": "reviewer", "reach": "local role"},
                                "decision": "acme-shop DEC-001"}}

    def test_key_and_alias_tables_are_one_contract(self):
        self.assertEqual(checkpoint_owners.STAGE_KEYS, hub.STAGE_KEYS)
        self.assertEqual(checkpoint_owners.ALIASES, hub.STAGE_ALIASES)
        text = CONTRACT.read_text(encoding="utf8")
        for old, new in checkpoint_owners.ALIASES.items():
            self.assertIn("| `%s` | `%s` |" % (old, new), text)

    def test_new_only_old_only_and_mixed_lists(self):
        cases = [
            (["brief", "domain", "wireframe", "mockup", "qa"], ["brief", "domain", "wireframe", "mockup", "qa"]),
            (["01-domain", "02-prd", "07-sitemap", "08-screen-states", "09-mockup", "12-qa"],
             ["domain", "requirements", "wireframe", "mockup", "qa"]),
            (["brief", "01-domain", "wireframe", "08-screen-states", "09-mockup", "qa"],
             ["brief", "domain", "wireframe", "mockup", "qa"]),
        ]
        for supplied, expected in cases:
            with self.subTest(supplied=supplied):
                result = checkpoint_owners.owners(self.setting(supplied), {})
                self.assertEqual(result["reason"], "delegation configured")
                self.assertEqual(result["user"], expected)
                self.assertEqual(result["delegate"], [key for key in hub.STAGE_KEYS if key not in expected])
                self.assertIn("integration", result["delegate"])
                self.assertNotIn("qa", result["delegate"])

    def test_project_only_adds_and_qa_always_stays_with_user(self):
        result = checkpoint_owners.owners(self.setting(["02-prd"]), {"checkpoints": {"user": ["08-screen-states", "brief"]}})
        self.assertEqual(result["user"], ["brief", "requirements", "wireframe", "qa"])
        self.assertEqual(checkpoint_owners.owners(self.setting([]), {})["user"], ["qa"])

    def test_invalid_settings_keep_every_checkpoint_with_user(self):
        for profile, project in [(self.setting(["not-a-stage"]), {}),
                                 (self.setting([{}]), {}),
                                 (self.setting([]), {"checkpoints": {"user": ["not-a-stage"]}}),
                                 (self.setting([]), {"checkpoints": {"user": [], "delegate": "other"}}),
                                 ({"checkpoints": {"user": [], "delegate": {"role": "reviewer"}}}, {}),
                                 ({}, {})]:
            with self.subTest(profile=profile, project=project):
                result = checkpoint_owners.owners(profile, project)
                self.assertEqual(result["user"], list(hub.STAGE_KEYS))
                self.assertEqual(result["delegate"], [])

    def test_delegation_needs_a_record_reference(self):
        for value in ("approved", "DEC-001", "https://", "http://example.invalid:not-a-port",
                      "https://name@example.invalid/record", None, "approved\nacme-shop DEC-001"):
            with self.subTest(value=value):
                setting = self.setting([])
                setting["checkpoints"]["decision"] = value
                result = checkpoint_owners.owners(setting, {})
                self.assertEqual(result["reason"], "invalid profile checkpoints")
                self.assertEqual(result["user"], list(hub.STAGE_KEYS))
        for value in ("https://example.invalid/records/dec-001", "acme-shop DEC-001",
                      "Coordinator thread, under acme-shop DEC-012", "acme-shop DEC-WEB-003"):
            with self.subTest(value=value):
                setting = self.setting([])
                setting["checkpoints"]["decision"] = value
                self.assertEqual(checkpoint_owners.owners(setting, {})["reason"], "delegation configured")

    def test_cli_leaves_both_files_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile, project = Path(tmp) / "profile.json", Path(tmp) / "project.json"
            profile.write_text(json.dumps(self.setting(["01-domain", "brief", "08-screen-states"])), encoding="utf8")
            project.write_text('{"checkpoints":{"user":["09-mockup"]}}', encoding="utf8")
            before = (profile.read_bytes(), project.read_bytes())
            result = subprocess.run([sys.executable, str(SCRIPT), "--profile", str(profile), "--project", str(project)],
                                    capture_output=True, check=True)
            self.assertEqual(json.loads(result.stdout)["user"], ["brief", "domain", "wireframe", "mockup", "qa"])
            self.assertEqual((profile.read_bytes(), project.read_bytes()), before)
            self.assertNotIn(b"local role", result.stdout)
