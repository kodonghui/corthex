"""The accepted CLI fixture permits exactly the reviewed release changes."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import hub_cli_fixture as fixture

ROOT = Path(__file__).resolve().parents[1]


class RuntimeVersionPinTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.scripts = self.root / fixture.PREFIX
        self.scripts.mkdir(parents=True)
        for name in fixture.RUNTIME + tuple(fixture.ADDED_RUNTIME):
            shutil.copyfile(ROOT / fixture.PREFIX / name, self.scripts / name)

    def test_actual_version_hashes_are_retained_with_the_old_protocol_anchor(self):
        _, rows = fixture.verify_runtime(self.root)
        changed = {row['file'] for row in rows if row['reviewedNormalization']}
        self.assertEqual(changed, {'hub.py', 'transport.py', 'snapshot02.py', 'commands.py', 'outbox.py', 'records.py', 'domain.py', 'erd.py', 'sitemap.py'})
        manifest = json.loads((ROOT / 'plugins/corthex-nexus/plugin.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['version'], '0.12.0')
        self.assertIn('VERSION = "0.12.0"', (self.scripts / 'hub.py').read_text(encoding='utf-8'))
        self.assertIn('version="0.12.0", timeout=30', (self.scripts / 'transport.py').read_text(encoding='utf-8'))

    def test_new_snapshot_negotiation_remains_pinned(self):
        path = self.scripts / 'snapshot04.py'
        path.write_text(path.read_text(encoding='utf-8').replace('NEW not in formats', 'False', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_a_wire_schema_change_is_still_refused(self):
        path = self.scripts / 'hub.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('SCHEMA = "corthex-hub/0.4"', source)
        path.write_text(source.replace('SCHEMA = "corthex-hub/0.4"', 'SCHEMA = "corthex-hub/9.9"', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_another_domain_picture_change_is_still_refused(self):
        path = self.scripts / 'domain.py'
        path.write_text(path.read_text(encoding='utf-8').replace('"board-rule-missing"', '"unexpected-rule"', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_an_unreviewed_version_field_is_still_refused(self):
        path = self.scripts / 'transport.py'
        path.write_text(path.read_text(encoding='utf-8').replace('version="0.12.0"', 'version="0.12.1"', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_an_unreviewed_spec_api_check_is_still_refused(self):
        path = self.scripts / 'hub.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('"spec-api-mismatch"', source)
        path.write_text(source.replace('"spec-api-mismatch"', '"spec-api-mismatches"', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_an_unreviewed_server_prefix_is_still_refused(self):
        path = self.scripts / 'hub.py'
        source = path.read_text(encoding='utf-8')
        source = source.replace('("internal_api", "IAPI")', '("internal_api", "OTHER")', 1)
        path.write_text(source, encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_another_ask_before_change_is_still_refused(self):
        path = self.scripts / 'snapshot02.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('if not kept(x)]', source)
        path.write_text(source.replace('in (" ", "(")', 'in (" ", "(", "-")', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_another_comment_change_is_still_refused(self):
        path = self.scripts / 'commands.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('ASKS = ("answer", "recommended", "checkpoint")', source)
        path.write_text(source.replace('"checkpoint")', '"checkpoint", "maybe")', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_another_checkpoint_link_change_is_still_refused(self):
        # NEXUS v3: status builds v3's stage address, offline, only for a server recorded as v3.
        path = self.scripts / 'records.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('("/p/" + place if v3 else', source)
        path.write_text(source.replace('("/p/" + place if v3 else', '("/p/" + place + "#" + checkpoint if v3 else', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_another_source_path_change_is_still_refused(self):
        # NEXUS v3: propose sends source_path only with source_text, after its local checks.
        path = self.scripts / 'commands.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('SOURCE_PATH_CHARS = 300\n', source)
        path.write_text(source.replace('SOURCE_PATH_CHARS = 300\n', 'SOURCE_PATH_CHARS = 3000\n', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_another_format_change_is_still_refused(self):
        # 0.6.0 sends 0.3 only to a server that lists it; any other change to that choice is not reviewed.
        path = self.scripts / 'commands.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('offered=offered, negotiate=True, first=first', source)
        path.write_text(source.replace('offered=offered, negotiate=True, first=first', 'schema=h.SCHEMA', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_an_unreviewed_feature_check_change_is_still_refused(self):
        path = self.scripts / 'hub.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('("planned", "deferred", "removed")', source)
        path.write_text(source.replace('("planned", "deferred", "removed")', '("planned", "in_progress")', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_an_unreviewed_policy_check_change_is_still_refused(self):
        path = self.scripts / 'hub.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('"policy-unused", "warn"', source)
        path.write_text(source.replace('"policy-unused", "warn"', '"policy-unused", "info"', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)

    def test_an_unreviewed_goal_prefix_is_still_refused(self):
        path = self.scripts / 'hub.py'
        source = path.read_text(encoding='utf-8')
        self.assertIn('("goal", "GOAL")', source)
        path.write_text(source.replace('("goal", "GOAL")', '("goal", "TARGET")', 1), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'runtime differs'):
            fixture.verify_runtime(self.root)
