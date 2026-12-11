"""Stage migration is a read-only preview and one reversible repository transaction."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from types import SimpleNamespace

from _common import PLUGINS
from test_hub import hub


CORE = PLUGINS / "corthex/skills/corthex/scripts"
HUB = PLUGINS / "corthex-nexus/skills/corthex-hub/scripts"
SPEC = importlib.util.spec_from_file_location("stage_migration", CORE / "stage_migration.py")
migration = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(migration)


class TableTest(unittest.TestCase):
    def test_portable_copies_and_stage_tables_agree(self):
        self.assertEqual((CORE / "stage_migration.py").read_bytes(), (HUB / "stage_migration.py").read_bytes())
        self.assertEqual({key: value[0] for key, value in migration.OLD.items()}, hub.STAGE_ALIASES)
        self.assertEqual({row[0]: row[2] for row in hub.LEGACY_STAGES},
                         {key: value[1] for key, value in migration.OLD.items()})
        self.assertEqual(migration.NEW, set(hub.STAGE_KEYS))


@unittest.skipUnless(shutil.which("git"), "requires Git")
class MigrationTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / "library"
        self.home = self.base / "home"
        self.root.mkdir()
        self.home.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.git("remote", "add", "origin", "https://github.com/example/library.git")
        self.name = "library"
        self.project = {"name": self.name, "cycle": "feature", "parts": ["reader", "staff"],
                        "checkpoints": {"user": ["01-domain", "07-sitemap"]},
                        "stages": {"02-prd": {"source": "docs/02-prd/requirements.md",
                                              "brief": "docs/02-prd/brief.md"},
                                   "07-sitemap": {"source": "docs/07-sitemap/sitemap.yaml", "truth": "source"},
                                   "08-screen-states": {"source": "docs/08-screens/", "truth": "source"},
                                   "09-mockup": {"skip": True, "note": "Approved equivalent design."}}}
        self.write_json(migration.SETTINGS, self.project)
        self.write("docs/02-prd/requirements.md", b"# Requirements\n")
        self.write("docs/02-prd/brief.md", b"# Brief\n")
        self.write("docs/02-prd/policies.md", b"# Policies\n")
        self.write("docs/01-domain/domain.md", b"# Domain\n")
        self.write("docs/03-user-flow/loan.md", b"# Flow\n\n[Screen](../08-screens/loan.md#state)\n")
        self.write("docs/07-sitemap/sitemap.yaml", b"screens: []\n")
        self.write("docs/08-screens/loan.md", b"# State\n\n[Flow](../03-user-flow/loan.md)\n")
        self.write("docs/08-screens/loan.ko.md", "# 상태\n".encode("utf8"))
        self.write("docs/12-qa/test-plan.md", b"# TC-001 Loan acceptance\n")
        self.write("docs/12-qa/notes.md", b"# TC-999 Unselected QA note\n")
        self.write("README.md", b"[Screen](docs/08-screens/loan.md)\n[Folder](docs/08-screens/)\n")
        for part in self.project["parts"]:
            stages = {key: self.entry(key) for key in migration.OLD}
            stages["09-mockup"]["state"] = "skipped"
            stages["09-mockup"]["checkpoints"] = []
            if part == "staff":
                stages["08-screen-states"]["state"] = "in_progress"
                stages["08-screen-states"]["checkpoints"] = []
            self.write_json(".corthex/stages/" + part + ".json",
                            {"format": 1, "project": self.name, "part": part, "stages": stages})
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root)] + list(args), stderr=subprocess.STDOUT)

    def commit(self):
        # Do not include private migration backups.
        paths = [str(p.relative_to(self.root)) for p in self.root.rglob("*") if p.is_file()
                 and ".git" not in p.relative_to(self.root).parts and not p.name.endswith(".bak")]
        self.git("add", "-A", "--", *paths)
        self.git("commit", "-qm", "fixture")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")

    def write(self, rel, raw):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def write_json(self, rel, data):
        # Deliberately different whitespace and ordering from the migrator.
        self.write(rel, json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf8"))

    def read_json(self, rel):
        return json.loads((self.root / rel).read_bytes())

    def entry(self, key):
        return {"state": "done", "next": "loan: continue", "updated": "2026-01-02T12:00:00+00:00",
                "checkpoints": [{"approved": "loan: approved\nExact words " + key,
                                 "by": "reviewer", "date": "2026-01-02",
                                 "where": "https://example.invalid/review/1",
                                 "commit": "a" * 40}],
                "extra": {"retained": True}}

    def bytes(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*")
                if p.is_file() and ".git" not in p.relative_to(self.root).parts and not p.name.endswith(".bak")}

    def cli(self, *flags, core=False, expected=0):
        command = ([str(CORE / "settings.py"), "migrate-stages"] if core else
                   [str(HUB / "hub.py"), "--home", str(self.home), "migrate-records"])
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        run = subprocess.run([sys.executable] + command + [self.name, "--path", str(self.root)] + list(flags),
                             env=env, capture_output=True, text=True)
        self.assertEqual(run.returncode, expected, run.stdout + run.stderr)
        return json.loads(run.stdout)

    def status_cli(self, *flags, expected=0):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        run = subprocess.run([sys.executable, str(HUB / "hub.py"), "--home", str(self.home),
                              "status", self.name, "wireframe", "--part", "reader", "--repository"] + list(flags),
                             cwd=self.root, env=env, capture_output=True, text=True)
        self.assertEqual(run.returncode, expected, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def test_preview_apply_snapshot_rollback_and_repeat(self):
        original = self.bytes()
        index = (self.root / ".git/index").read_bytes()
        exclude = (self.root / ".git/info/exclude").read_bytes()
        profile = self.home / ".corthex/profile.json"
        profile.parent.mkdir()
        profile.write_bytes(b'{"checkpoints":{"user":["07-sitemap"]}}')
        preview = self.cli(core=True)
        self.assertEqual(preview, self.cli())
        self.assertEqual(preview["blockers"], [])
        self.assertEqual(self.bytes(), original)
        self.assertEqual((self.root / ".git/index").read_bytes(), index)
        self.assertEqual((self.root / ".git/info/exclude").read_bytes(), exclude)
        self.assertFalse(list(self.root.glob(".corthex/*.bak")))
        self.assertIn("wireframe", " ".join(preview["questions"]))
        self.assertIn("integration", " ".join(preview["questions"]))
        self.assertNotIn("Exact words", json.dumps(preview))
        applied = self.cli("--apply")
        self.assertEqual(applied["state"], "applied")
        backup_path = ".corthex/" + applied["backup"]
        self.assertEqual(self.git("check-ignore", backup_path).strip().decode(), backup_path)
        self.assertIn(b"/.corthex/project.json.*.bak", (self.root / ".git/info/exclude").read_bytes())
        self.assertEqual(self.cli("--apply", expected=1)["state"], "refused")
        settings = self.read_json(migration.SETTINGS)
        self.assertEqual(settings["cycle"], "feature")
        self.assertEqual(settings["checkpoints"], self.project["checkpoints"])
        self.assertEqual(settings["stages"]["brief"], {"source": "docs/02-prd/brief.md"})
        self.assertEqual(settings["stages"]["requirements"]["policies"], "docs/02-prd/policies.md")
        self.assertEqual(settings["stages"]["wireframe"]["screens"], "docs/08-screens/")
        self.assertEqual(settings["stages"]["domain"]["source"], "docs/01-domain/")
        self.assertTrue(settings["stages"]["qa"]["legacy_default"])
        self.assertTrue(settings["stages"]["mockup"]["skip"])
        for part, state in (("reader", "done"), ("staff", "in_progress")):
            rel = ".corthex/stages/" + part + ".json"
            stages = self.read_json(rel)["stages"]
            for key in ("brief", "integration", "service-flow"):
                self.assertNotIn(key, stages)
            self.assertFalse(set(stages) & set(migration.OLD))
            self.assertEqual(stages["wireframe"]["state"], state)
            old = json.loads(original[rel])["stages"]
            for cp in stages["wireframe"]["checkpoints"]:
                evidence = dict(cp)
                key = evidence.pop("legacy")
                self.assertEqual(evidence, old[key]["checkpoints"][0])
        self.commit()
        self.assertEqual(self.cli("--apply", core=True)["state"], "unchanged")
        project, _ = hub.open_project(self.root)
        snapshot = hub.make_snapshot(project, home=self.home)
        self.assertEqual(snapshot["schema"], "corthex-hub/0.4")
        self.assertEqual(set(snapshot["stages"]), set(hub.STAGE_KEYS))
        self.assertEqual(snapshot["stages"]["wireframe"]["parts"]["reader"]["state"], "done")
        self.assertFalse([c for c in snapshot["checks"] if c["rule"] == "records-invalid"])
        self.assertFalse([c for c in snapshot["checks"] if c["rule"] in ("unknown-ref", "source-missing")])
        ids = {item["id"] for item in snapshot["items"]}
        self.assertIn("TC-001", ids)
        self.assertNotIn("TC-999", ids)
        self.assertEqual(self.cli("--rollback", applied["backup"], core=True)["state"], "restored")
        self.assertEqual(self.bytes(), original)
        self.assertEqual(self.cli("--rollback", applied["backup"])["state"], "already restored")
        self.assertEqual(profile.read_bytes(), b'{"checkpoints":{"user":["07-sitemap"]}}')

    def test_file_moves_and_all_link_fixes_are_previewed_and_reversible(self):
        original = self.bytes()
        flags = ("--move", "docs/08-screens", "docs/screens")
        preview = self.cli(*flags)
        self.assertEqual(preview["blockers"], [])
        self.assertIn("docs/08-screens/loan.ko.md", preview["git_mv"])
        self.assertIn("README.md", preview["files"])
        self.assertTrue(any(row.get("old_target") == "docs/08-screens/loan.md" for row in preview["changes"]))
        backup = self.cli(*flags, "--apply")["backup"]
        self.assertTrue((self.root / "docs/screens/loan.ko.md").exists())
        self.assertIn(b"docs/screens/loan.md", (self.root / "README.md").read_bytes())
        self.assertIn(b"docs/screens/", (self.root / "README.md").read_bytes())
        self.assertEqual(self.read_json(migration.SETTINGS)["stages"]["wireframe"]["screens"], "docs/screens/")
        self.assertEqual(self.cli("--rollback", backup)["state"], "restored")
        self.assertEqual(self.bytes(), original)
        self.assertEqual(migration.status(self.root), set())

    def test_dirty_collisions_conflicts_and_broken_links_block_apply(self):
        self.write("untracked.txt", b"work in progress")
        self.assertIn("uncommitted", self.cli(expected=1)["error"])
        (self.root / "untracked.txt").unlink()
        self.write("docs/screens/loan.md", b"collision")
        self.write("README.md", b"[Broken](missing.md)\n")
        self.project["stages"]["08-screen-states"]["truth"] = "human"
        self.write_json(migration.SETTINGS, self.project)
        self.commit()
        preview = self.cli("--move", "docs/08-screens", "docs/screens")
        self.assertTrue(any("collision" in row for row in preview["blockers"]))
        self.assertTrue(any("Pre-existing broken local link" in row for row in preview["warnings"]))
        self.assertTrue(any("conflicting truth" in row for row in preview["questions"]))
        original = self.bytes()
        self.assertEqual(self.cli("--apply", expected=1)["state"], "refused")
        self.assertEqual(self.bytes(), original)

    def test_preexisting_missing_links_and_sources_are_warnings_and_roundtrip(self):
        self.write("README.md", b"[Old missing](docs/previous.md)\n")
        self.write("docs/legacy.md", b"\xff\xfe\x00")
        self.project["stages"]["01-domain"] = {"source": "docs/01-domain/missing.md"}
        self.project["stages"]["13-presentation"] = {"source": "../outside.md"}
        self.write_json(migration.SETTINGS, self.project)
        self.commit()
        original = self.bytes()
        preview = self.cli()
        self.assertEqual(preview["blockers"], [])
        warnings = preview["warnings"]
        self.assertTrue(any("Pre-existing broken local link" in row for row in warnings))
        self.assertTrue(any("non-UTF-8" in row for row in warnings))
        self.assertIn("domain.source: pre-existing local target is missing.", warnings)
        self.assertIn("presentation.source: pre-existing not a plain repository path.", warnings)
        self.assertEqual(self.bytes(), original)
        applied = self.cli("--apply")
        self.assertEqual(applied["warnings"], warnings)
        self.assertEqual(applied["state"], "applied")
        self.assertEqual(self.cli("--rollback", applied["backup"])["state"], "restored")
        self.assertEqual(self.bytes(), original)

    def test_newly_broken_folder_link_and_source_block_moves(self):
        self.write("docs/loans/a.md", b"# A\n")
        self.write("docs/loans/b.md", b"# B\n")
        self.write("README.md", b"[Folder](docs/loans/)\n")
        self.project["stages"]["01-domain"] = {"source": "docs/loans/"}
        self.write_json(migration.SETTINGS, self.project)
        self.commit()
        flags = ("--move", "docs/loans/a.md", "docs/other/a.md", "--move", "docs/loans/b.md", "docs/more/b.md")
        preview = self.cli(*flags)
        self.assertIn("domain.source: after move, local target is missing.", preview["blockers"])
        self.assertTrue(any("Broken local link after move" in row for row in preview["blockers"]))
        self.assertEqual(preview["warnings"], [])
        original = self.bytes()
        self.assertEqual(self.cli(*flags, "--apply", expected=1)["state"], "refused")
        self.assertEqual(self.bytes(), original)

    def test_wireframe_prefers_screen_view_and_non_skipped_scope(self):
        left = self.project["stages"]["07-sitemap"]
        right = self.project["stages"]["08-screen-states"]
        left.update(human="diagram", link="https://example.invalid/map", note="map scope", skip=True)
        right.update(human="notion", link="https://example.invalid/screens", note="screen scope", skip=False)
        self.write_json(migration.SETTINGS, self.project)
        self.commit()
        preview = self.cli()
        self.assertEqual(preview["blockers"], [])
        chosen = {row["field"]: row["chosen_from"] for row in preview["changes"] if "chosen_from" in row}
        for field in ("human", "link", "note"):
            self.assertEqual(chosen[field], "08-screen-states")
        self.assertEqual(chosen["skip"], ["08-screen-states"])
        backup = self.cli("--apply")["backup"]
        merged = self.read_json(migration.SETTINGS)["stages"]["wireframe"]
        for field in ("human", "link", "note", "skip"):
            self.assertEqual(merged[field], right[field])
        self.assertEqual(merged["legacy"], {"07-sitemap": left, "08-screen-states": right})
        self.cli("--rollback", backup)
        # Missing screen-view fields fall back to the sitemap; a skip on
        # the screen side must not hide the non-skipped sitemap scope.
        for field in ("human", "link", "note"):
            right.pop(field)
        right["skip"], left["skip"] = True, False
        self.write_json(migration.SETTINGS, self.project)
        self.commit()
        preview = self.cli()
        self.assertEqual(preview["blockers"], [])
        chosen = {row["field"]: row["chosen_from"] for row in preview["changes"] if "chosen_from" in row}
        self.assertEqual(chosen["human"], "07-sitemap")
        self.assertEqual(chosen["skip"], ["07-sitemap"])
        backup = self.cli("--apply")["backup"]
        merged = self.read_json(migration.SETTINGS)["stages"]["wireframe"]
        self.assertEqual(merged["human"], left["human"])
        self.assertEqual(merged["link"], left["link"])
        self.assertFalse(merged["skip"])
        self.cli("--rollback", backup)

    def test_wireframe_explicit_precedence_reports_skipped_and_mixed_view_choices(self):
        left = self.project["stages"]["07-sitemap"]
        right = self.project["stages"]["08-screen-states"]
        left.update(human="diagram", link="https://example.invalid/map", skip=False)
        right.update(human="notion", note="old screen scope skipped", skip=True)
        self.write_json(migration.SETTINGS, self.project)
        self.commit()
        preview = self.cli()
        self.assertEqual(preview["blockers"], [])
        self.assertTrue(any("different legacy settings" in warn for warn in preview["warnings"]))
        self.assertTrue(any("skipped legacy scope" in warn for warn in preview["warnings"]))
        backup = self.cli("--apply")["backup"]
        actual = self.read_json(migration.SETTINGS)["stages"]["wireframe"]
        self.assertEqual(actual["human"], right["human"])
        self.assertEqual(actual["link"], left["link"])
        self.assertEqual(actual["note"], right["note"])
        self.assertFalse(actual["skip"])
        self.assertEqual(actual["legacy"], {"07-sitemap": left, "08-screen-states": right})
        self.cli("--rollback", backup)

    def test_absent_screen_setting_is_reported_as_default_not_explicit_skip(self):
        self.project["stages"].pop("07-sitemap")
        self.git("rm", "docs/07-sitemap/sitemap.yaml")
        self.project["stages"]["08-screen-states"]["skip"] = True
        self.write_json(migration.SETTINGS, self.project)
        self.commit()
        preview = self.cli()
        skip = next(row for row in preview["changes"] if row.get("field") == "skip")
        self.assertFalse(skip["value"])
        self.assertEqual(skip["chosen_from"], [])
        self.assertEqual(skip["default_from"], ["07-sitemap"])
        self.assertEqual(preview["blockers"], [])
        backup = self.cli("--apply")["backup"]
        self.assertFalse(self.read_json(migration.SETTINGS)["stages"]["wireframe"]["skip"])
        self.cli("--rollback", backup)

    def test_unreadable_document_warns_on_move_without_preventing_roundtrip(self):
        self.write("docs/legacy.md", b"\xff[Plan](08-screens/loan.md)\n")
        self.commit()
        original = self.bytes()
        flags = ("--move", "docs/08-screens", "docs/screens")
        preview = self.cli(*flags)
        self.assertEqual(preview["blockers"], [])
        self.assertTrue(any("non-UTF-8" in warn for warn in preview["warnings"]))
        self.assertTrue(any("manual link review" in warn for warn in preview["warnings"]))
        backup = self.cli(*flags, "--apply")["backup"]
        self.cli("--rollback", backup)
        self.assertEqual(self.bytes(), original)

    def test_explicit_source_move_keeps_translations_and_checks_real_links(self):
        self.write("docs/08-screens/room plan.md", b"# Plan\n")
        self.write("README.md", b"[Plan](<docs/08-screens/room plan.md>)\n"
                   b"`[Example](not-a-link.md)`\n"
                   b"<!-- [Old](not-a-link.md)\n[Also old](not-a-link.md) -->\n"
                   b"\n    [Indented example](not-a-link.md)\n"
                   b"\n- List\n    [Nested](docs/08-screens/loan.md)\n"
                   b"[External](https://example.invalid/not-local)\n")
        self.commit()
        single = self.cli("--move", "docs/08-screens/loan.md", "docs/08-screens/renew.md")
        self.assertTrue(any("Translation and original" in row for row in single["blockers"]))
        flags = ("--move", "docs/08-screens", "docs/screens")
        self.assertEqual(self.cli(*flags)["blockers"], [])
        backup = self.cli(*flags, "--apply")["backup"]
        self.assertIn(b"docs/screens/room%20plan.md", (self.root / "README.md").read_bytes())
        self.cli("--rollback", backup)

    def test_global_record_one_old_screen_approval_never_marks_done(self):
        self.project.pop("parts")
        self.project["cycle"] = "project"
        self.write_json(migration.SETTINGS, self.project)
        for file in (self.root / ".corthex/stages").glob("*.json"):
            self.git("rm", str(file.relative_to(self.root)))
        rel = ".corthex/stages.json"
        self.write_json(rel, {"format": 1, "project": self.name,
                             "stages": {"07-sitemap": self.entry("07-sitemap")}})
        self.commit()
        preview = self.cli()
        self.assertTrue(any("unequal" in row for row in preview["questions"]))
        backup = self.cli("--apply")["backup"]
        record = self.read_json(rel)["stages"]["wireframe"]
        self.assertEqual(record["state"], "not_started")
        self.assertEqual(len(record["checkpoints"]), 1)
        self.cli("--rollback", backup)

    def test_device_only_status_blocks_migration_and_is_not_written(self):
        for file in (self.root / ".corthex/stages").glob("*.json"):
            self.git("rm", str(file.relative_to(self.root)))
        self.commit()
        status = self.home / ".corthex/hub/status/library.json"
        status.parent.mkdir(parents=True)
        raw = b'{"project":"library","stages":{"07-sitemap":{"state":"done"}}}'
        status.write_bytes(raw)
        self.assertTrue(any("device-only" in row for row in self.cli()["blockers"]))
        self.assertEqual(self.cli("--apply", expected=1)["state"], "refused")
        self.assertEqual(status.read_bytes(), raw)
        self.project["stages"] = {"wireframe": {}}
        self.write_json(migration.SETTINGS, self.project)
        self.commit()
        self.assertTrue(any("device-only" in row for row in self.cli()["blockers"]))
        self.assertEqual(self.cli("--apply", expected=1)["state"], "refused")

    def test_wrong_feature_pass_is_not_a_wireframe_pass(self):
        rel = ".corthex/stages/reader.json"
        data = self.read_json(rel)
        data["stages"]["08-screen-states"]["checkpoints"][0]["approved"] = "return: passed"
        self.write_json(rel, data)
        self.commit()
        backup = self.cli("--apply")["backup"]
        self.assertEqual(self.read_json(rel)["stages"]["wireframe"]["state"], "in_progress")
        item = self.read_json(rel)["stages"]["wireframe"]
        self.assertTrue(item["legacy_scope_unconfirmed"])
        forced = self.read_json(rel)
        forced["stages"]["wireframe"]["state"] = "done"
        checks = []
        parsed = hub.companion("snapshot02").read_record(
            json.dumps(forced), self.name, "reader", rel, checks, SimpleNamespace(**vars(hub)), hub.STAGE_KEYS)
        self.assertEqual(parsed["wireframe"]["state"], "in_progress")
        self.assertTrue(any(c["rule"] == "records-invalid" for c in checks))
        self.assertIn("wireframe pass", self.status_cli("--state", "done", expected=1))
        self.status_cli("--state", "in_progress", "--next", "loan: review remaining scope")
        self.assertEqual(self.read_json(rel)["stages"]["wireframe"]["legacy"], item["legacy"])
        self.assertEqual(self.read_json(rel)["stages"]["wireframe"]["checkpoints"], item["checkpoints"])
        self.assertTrue(self.read_json(rel)["stages"]["wireframe"]["legacy_scope_unconfirmed"])
        self.assertIn("wireframe pass", self.status_cli("--state", "done", expected=1))
        self.status_cli("--state", "done", "--checkpoint", "loan: combined wireframe reviewed",
                        "--by", "reviewer", "--date", "2026-01-03")
        new = self.read_json(rel)["stages"]["wireframe"]
        self.assertEqual(new["state"], "done")
        self.assertEqual(new["legacy"], item["legacy"])
        self.assertNotIn("legacy", new["checkpoints"][-1])
        self.assertTrue((self.root / ".corthex" / backup).is_file())

    def test_skipped_and_not_started_do_not_invent_progress(self):
        rel = ".corthex/stages/reader.json"
        data = self.read_json(rel)
        for stage, state in (("07-sitemap", "skipped"), ("08-screen-states", "not_started")):
            data["stages"][stage].update(state=state, checkpoints=[])
        self.write_json(rel, data)
        self.commit()
        backup = self.cli("--apply")["backup"]
        self.assertEqual(self.read_json(rel)["stages"]["wireframe"]["state"], "not_started")
        self.cli("--rollback", backup)

    def test_failed_write_restores_bytes_index_and_removes_incomplete_backup(self):
        original = self.bytes()
        exclude = (self.root / ".git/info/exclude").read_bytes()
        args = SimpleNamespace(project=self.name, move=[("docs/08-screens", "docs/screens")],
                               hub_pin=None, hub_checkout=None)
        changes, moves, _, blockers, _, _, _ = migration.plan(self.root, args, self.home)
        self.assertEqual(blockers, [])
        archive = migration.payload(self.root, changes, moves, self.name)
        real = migration.atomic
        calls = []

        def fail_once(*args):
            calls.append(1)
            if len(calls) == 2:
                raise OSError("fixture failure")
            return real(*args)

        with mock.patch.object(migration, "atomic", side_effect=fail_once):
            with self.assertRaisesRegex(ValueError, "original files and index restored"):
                migration.apply(self.root, changes, moves, archive)
        self.assertEqual(self.bytes(), original)
        self.assertEqual(migration.status(self.root), set())
        self.assertFalse(list(self.root.glob(".corthex/*.bak")))
        self.assertEqual((self.root / ".git/info/exclude").read_bytes(), exclude)

    def test_partial_archive_recovers_an_interrupted_write(self):
        original = self.bytes()
        args = SimpleNamespace(project=self.name, move=[], hub_pin=None, hub_checkout=None)
        changes, moves, _, _, _, _, _ = migration.plan(self.root, args, self.home)
        archive = migration.payload(self.root, changes, moves, self.name)
        backup = "project.json.20260102T123456123456Z.bak"
        self.write_json(".corthex/" + backup, archive)
        # Simulate a process interruption after writing just the settings.
        self.write(migration.SETTINGS, changes[migration.SETTINGS])
        self.assertEqual(self.cli("--rollback", backup)["state"], "restored")
        self.assertEqual(self.bytes(), original)
        self.assertEqual(migration.status(self.root), set())

    def test_pin_required_and_checked_offline(self):
        workflow = ".github/workflows/corthex-nexus-push.yml"
        self.write(workflow, ("ref: not-the-pin\n  ref: " + "a" * 40 + "\n"
                              "run: hub/plugins/corthex-nexus/skills/corthex-hub/scripts/hub.py push\n").encode())
        self.commit()
        preview = self.cli()
        self.assertTrue(any("compatible hub commit" in row for row in preview["blockers"]))
        self.assertEqual(self.cli("--apply", "--hub-pin", "b" * 40, expected=1)["state"], "refused")
        # A local fixture commit is sufficient to inspect the schema, without a network call.
        harness = self.base / "harness"
        harness.mkdir()
        subprocess.check_call(["git", "init", "-q", str(harness)])
        script = harness / "plugins/corthex-nexus/skills/corthex-hub/scripts/hub.py"
        script.parent.mkdir(parents=True)
        script.write_bytes(b'SCHEMA = "corthex-hub/0.4"\n')
        subprocess.check_call(["git", "-C", str(harness), "add", "."])
        subprocess.check_call(["git", "-C", str(harness), "-c", "user.name=Fixture",
                               "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture"])
        pin = subprocess.check_output(["git", "-C", str(harness), "rev-parse", "HEAD"]).decode().strip()
        flags = ("--hub-pin", pin, "--hub-checkout", str(harness))
        self.assertEqual(self.cli(*flags)["blockers"], [])
        original = self.bytes()
        backup = self.cli(*flags, "--apply")["backup"]
        self.assertIn(pin.encode(), (self.root / workflow).read_bytes())
        self.cli("--rollback", backup)
        self.assertEqual(self.bytes(), original)
        # Already-compatible pin is valid, and needs no workflow rewrite.
        self.write(workflow, (self.root / workflow).read_bytes().replace(b"a" * 40, pin.encode()))
        self.commit()
        preview = self.cli(*flags)
        self.assertEqual(preview["blockers"], [])
        self.assertNotIn(workflow, preview["files"])
        self.assertTrue(any(row.get("unchanged") for row in preview["changes"] if row.get("file") == workflow))
        backup = self.cli(*flags, "--apply")["backup"]
        self.cli("--rollback", backup)

    def test_rollback_refuses_unrelated_edits(self):
        backup = self.cli("--apply")["backup"]
        self.write("README.md", b"other work")
        self.assertIn("unrelated", self.cli("--rollback", backup, expected=1)["error"])
        self.assertEqual((self.root / "README.md").read_bytes(), b"other work")

    def test_rollback_does_not_discard_an_unrelated_staged_version(self):
        backup = self.cli("--apply")["backup"]
        migrated = (self.root / migration.SETTINGS).read_bytes()
        self.write(migration.SETTINGS, b"other staged version")
        self.git("add", migration.SETTINGS)
        self.write(migration.SETTINGS, migrated)
        self.assertIn("unexpected staged", self.cli("--rollback", backup, expected=1)["error"])
        self.assertEqual(self.git("show", ":" + migration.SETTINGS), b"other staged version")

    def test_malformed_backup_is_a_clean_refusal_not_a_traceback(self):
        name = "project.json.20260102T123456123456Z.bak"
        self.write_json(".corthex/" + name, {"format": 1, "project": self.name,
                                              "head": self.git("rev-parse", "HEAD").decode().strip(),
                                              "before": {migration.SETTINGS: {"mode": 420}},
                                              "after": {migration.SETTINGS: None}, "moves": {}})
        self.assertIn("uncommitted", self.cli(expected=1)["error"])
        self.assertIn("invalid backup", self.cli("--rollback", name, expected=1)["error"])
