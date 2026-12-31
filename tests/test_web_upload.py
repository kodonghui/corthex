"""Exercise the web ZIP command with disposable Git-tracked plugin fixtures."""

import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

from _common import ROOT


GIT = shutil.which("git")
SCRIPT = ROOT / "scripts/web-upload.py"
CODEX_MANIFEST = ".codex-plugin/plugin.json"
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
HOOK_NOTE = "Web uploads omit hooks, so hook-driven automation runs only in Claude Code and Codex."


@unittest.skipUnless(GIT, "Git is required")
class WebUploadTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.repo = self.base / "repo"
        self.plugin = self.repo / "example-plugin"
        self.plugin.mkdir(parents=True)
        self.git("init", "-q")
        self.source = {
            "name": "example-plugin",
            "version": "1.2.3",
            "description": "Example plugin.",
            "interface": {"displayName": "Example"},
            "extensions": {"com.example": {"setting": "keep"}},
            "hooks": "./hooks/hooks.json",
            "mcpServers": {"example": {"command": "example"}},
        }
        self.write(CODEX_MANIFEST, json.dumps(self.source).encode("utf-8"))

    def git(self, *args, stdin=None):
        return subprocess.run([GIT, "-C", str(self.repo), *args], input=stdin,
                              capture_output=True, check=True, timeout=15).stdout

    def write(self, name, data):
        path = self.plugin / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def upload(self, output, *, success=True, env=None):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.plugin), "-o", str(output)],
                                cwd=self.repo, env=env, capture_output=True, text=True, timeout=20)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_codex_manifest_and_tracked_payload(self):
        included = ["skills/example/SKILL.md", "assets/icon.txt", "context/start.md",
                    "scripts/run.py", "LICENSE", "NOTICE"]
        excluded = ["hooks/hooks.json", ".mcp.json", "README.md", "tests/test_example.py"]
        for name in included + excluded:
            self.write(name, name.encode("utf-8"))
        self.git("add", "--", "example-plugin")
        self.write("scripts/untracked.txt", b"omit")

        output = self.base / "example.zip"
        self.upload(output)
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.namelist(), sorted(included + ["plugin.json"]))
            manifest = json.loads(archive.read("plugin.json"))
            self.assertEqual(manifest["$schema"], SCHEMA)
            for key in ("name", "version"):
                self.assertEqual(manifest[key], self.source[key])
            for key in ("hooks", "mcpServers", "interface"):
                self.assertNotIn(key, manifest)
            self.assertEqual(manifest["extensions"], {
                "com.openai": {"interface": self.source["interface"]},
                "com.example": self.source["extensions"]["com.example"],
            })
            self.assertEqual(manifest["description"], "Example plugin. " + HOOK_NOTE)
            for name in included:
                self.assertEqual(archive.read(name), name.encode("utf-8"))
        self.assertFalse((self.plugin / "plugin.json").exists())
        self.assertEqual(json.loads((self.plugin / CODEX_MANIFEST).read_bytes()), self.source)

    def test_default_hooks_get_the_note_without_a_manifest_declaration(self):
        self.source.pop("hooks")
        self.write(CODEX_MANIFEST, json.dumps(self.source).encode("utf-8"))
        self.write("hooks/hooks.json", b"{}")
        self.git("add", "--", "example-plugin")
        output = self.base / "example.zip"
        self.upload(output)
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.namelist(), ["plugin.json"])
            self.assertEqual(json.loads(archive.read("plugin.json"))["description"],
                             "Example plugin. " + HOOK_NOTE)

    def test_root_manifest_is_copied_byte_for_byte(self):
        original = b'{ "name": "portable-example", "version": "4.5.6" }\r\n'
        self.write("plugin.json", original)
        self.git("add", "--", "example-plugin")
        output = self.base / "portable.zip"
        self.upload(output)
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.namelist(), ["plugin.json"])
            self.assertEqual(archive.read("plugin.json"), original)

    def test_untracked_root_manifest_cannot_override_tracked_codex_manifest(self):
        self.git("add", "--", "example-plugin")
        self.write("plugin.json", b'{"name":"stale-example","version":"0.0.1"}')
        output = self.base / "example.zip"
        self.upload(output)
        with zipfile.ZipFile(output) as archive:
            manifest = json.loads(archive.read("plugin.json"))
            self.assertEqual(manifest["name"], self.source["name"])
            self.assertEqual(manifest["version"], self.source["version"])

    def test_rejects_plugin_with_no_tracked_manifest(self):
        self.write("plugin.json", b'{"name":"untracked-example","version":"0.0.1"}')
        output = self.base / "example.zip"
        result = self.upload(output, success=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No tracked plugin manifest", result.stderr)
        self.assertFalse(output.exists())

    def test_untracked_default_hooks_do_not_change_archive(self):
        self.source.pop("hooks")
        self.write(CODEX_MANIFEST, json.dumps(self.source).encode("utf-8"))
        self.git("add", "--", "example-plugin")
        first = self.base / "one.zip"
        second = self.base / "two.zip"
        self.upload(first)
        self.write("hooks/hooks.json", b"{}")
        self.upload(second)
        self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_ignores_inherited_git_repository_overrides(self):
        self.write("skills/example/SKILL.md", b"# Example")
        self.git("add", "--", "example-plugin")
        env = dict(os.environ, GIT_DIR=str(self.base / "missing.git"), GIT_WORK_TREE=str(self.base))
        output = self.base / "example.zip"
        self.upload(output, env=env)
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.namelist(), ["plugin.json", "skills/example/SKILL.md"])

    @unittest.skipIf(os.name == "nt", "POSIX permission bits")
    def test_uses_umask_for_new_output_and_preserves_existing_permissions(self):
        self.git("add", "--", "example-plugin")
        output = self.base / "example.zip"
        previous = os.umask(0o027)
        try:
            self.upload(output)
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o640)
            output.chmod(0o664)
            self.upload(output)
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o664)
        finally:
            os.umask(previous)

    def test_archives_match_even_if_source_mtime_and_mode_change(self):
        source = self.write("scripts/example.py", b"# example\n")
        self.git("add", "--", "example-plugin")
        first = self.base / "one.zip"
        second = self.base / "two.zip"
        self.upload(first)
        os.utime(source, (1000000000, 1000000000))
        source.chmod(0o700)
        self.upload(second)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        with zipfile.ZipFile(second) as archive:
            for entry in archive.infolist():
                self.assertEqual(entry.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(entry.create_system, 3)
                self.assertEqual(entry.external_attr >> 16, 0o100644)

    def test_rejects_tracked_symlink_even_when_checkout_uses_a_plain_file(self):
        self.write("skills/link.md", b"target.md")
        self.git("add", "--", "example-plugin")
        blob = self.git("hash-object", "-w", "--stdin", stdin=b"target.md").decode().strip()
        self.git("update-index", "--cacheinfo", f"120000,{blob},example-plugin/skills/link.md")
        output = self.base / "example.zip"
        result = self.upload(output, success=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Symbolic link", result.stderr)
        self.assertFalse(output.exists())

    def test_rejects_worktree_symlink_without_replacing_existing_archive(self):
        file = self.write("assets/file.txt", b"fixture asset")
        self.git("add", "--", "example-plugin")
        target = self.base / "target.txt"
        target.write_bytes(b"outside the plugin")
        file.unlink()
        try:
            file.symlink_to(target)
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"Cannot create a symlink: {type(error).__name__}")

        output = self.base / "example.zip"
        output.write_bytes(b"existing archive")
        result = self.upload(output, success=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Symbolic link", result.stderr)
        self.assertEqual(output.read_bytes(), b"existing archive")
