"""Regression checks for the corthex-ax delivery and demo-package scripts.

Each test reproduces a case from the independent review of corthex-ax 0.1.0:
archive names and layout, upload comparison, exclusions, frontmatter quoting,
CSV output, test-only material and the virtual-data privacy check.
"""

import base64
import contextlib
import csv
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PLUGINS, read_text, split_frontmatter  # noqa: E402

SKILLS = PLUGINS / "corthex-ax" / "skills"


def load(skill, script):
    path = SKILLS / skill / "scripts" / (script + ".py")
    spec = importlib.util.spec_from_file_location("axdp_%s_%s" % (skill.replace("-", "_"), script), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = load("corthex-ax-delivery", "build_delivery_zip")
VERIFY = load("corthex-ax-delivery", "verify_upload")
NEW = load("corthex-ax-demo-package", "new_demo_skill")
PACK = load("corthex-ax-demo-package", "package_skill")
SEED = load("corthex-ax-demo-package", "seed_virtual_data")


def can_symlink(folder):
    try:
        os.symlink(str(folder / "missing-target"), str(folder / "probe-link"))
    except (OSError, NotImplementedError, AttributeError):
        return False
    os.remove(str(folder / "probe-link"))
    return True


def quiet(function, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = function(*args)
    return code, out.getvalue() + err.getvalue()


class Temp(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="ax-dp-"))
        self.addCleanup(shutil.rmtree, str(self.dir), True)

    def write(self, relative, content="x"):
        path = self.dir / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def spec(self, data, name="d.json"):
        return self.write(name, json.dumps(data, ensure_ascii=False))


class DeliveryArchiveTest(Temp):
    def names(self, result):
        with zipfile.ZipFile(result["zip"]) as archive:
            return sorted(archive.namelist())

    def test_two_paths_keep_the_deck_layout(self):
        # Finding 5: deck/index.html plus deck/video must keep video/ so the deck finds its recording.
        self.write("deck/index.html", '<video src="video/demo.mp4"></video>')
        self.write("deck/video/demo.mp4", b"\x00\x01")
        spec = self.spec({"name": "sample", "items": [
            {"promised": "HTML deck", "folder": "01_deck", "paths": ["deck/index.html", "deck/video"]}]})
        result, missing = BUILD.build(spec, self.dir / "out")
        self.assertEqual(missing, [])
        self.assertEqual(self.names(result), ["sample/01_deck/index.html", "sample/01_deck/video/demo.mp4", "sample/MANIFEST.sha256"])

    def test_every_listed_path_is_required(self):
        self.write("deck/index.html", "<html>")
        spec = self.spec({"name": "sample", "items": [
            {"promised": "HTML deck", "folder": "01_deck", "paths": ["deck/index.html", "deck/video"]}]})
        result, missing = BUILD.build(spec, self.dir / "out")
        self.assertIsNone(result)
        self.assertEqual(missing, ["HTML deck: deck/video"])
        self.assertFalse((self.dir / "out").exists())

    def test_a_raw_folder_at_the_top_of_a_source_is_excluded(self):
        # Finding 26: "*/raw/*" must also cover raw/ directly inside the selected folder.
        self.write("deck/index.html", "<html>")
        self.write("deck/raw/old.txt", "raw take")
        self.write("deck/video/raw/take2.mp4", b"\x00")
        spec = self.spec({"name": "sample", "exclude": ["*/raw/*"], "items": [
            {"promised": "HTML deck", "folder": "01_deck", "paths": ["deck"]}]})
        result, _ = BUILD.build(spec, self.dir / "out")
        self.assertEqual(self.names(result), ["sample/01_deck/index.html", "sample/MANIFEST.sha256"])

    def test_names_must_be_portable(self):
        # Finding 4: drive-qualified, reserved and backslash names are refused.
        self.write("a.txt")
        for name in ("C:evil", "CON", "nul.txt", "a\\b", "..", "x."):
            with self.subTest(name=name):
                spec = self.spec({"name": name, "items": [{"promised": "A", "folder": "01", "paths": ["a.txt"]}]})
                with self.assertRaises(BUILD.DeliveryError):
                    BUILD.build(spec, self.dir / ("out-%d" % len(name)))
        for folder in ("../up", "C:/x", "/abs", "a\\b", "01/../02", "AUX"):
            with self.subTest(folder=folder):
                spec = self.spec({"name": "ok", "items": [{"promised": "A", "folder": folder, "paths": ["a.txt"]}]})
                with self.assertRaises(BUILD.DeliveryError):
                    BUILD.build(spec, self.dir / "out-folder")

    def test_an_existing_zip_is_never_replaced(self):
        self.write("a.txt")
        spec = self.spec({"name": "ok", "items": [{"promised": "A", "folder": "01", "paths": ["a.txt"]}]})
        (self.dir / "out").mkdir()
        (self.dir / "out" / "ok.zip").write_bytes(b"keep")
        with self.assertRaises(BUILD.DeliveryError):
            BUILD.build(spec, self.dir / "out")
        self.assertEqual((self.dir / "out" / "ok.zip").read_bytes(), b"keep")

    def test_linked_inputs_are_refused(self):
        if not can_symlink(self.dir):
            self.skipTest("this system does not let the test make links")
        outside = self.write("outside/secret.txt", "private")
        self.write("deck/index.html", "<html>")
        os.symlink(str(outside), str(self.dir / "deck" / "linked.txt"))
        spec = self.spec({"name": "ok", "items": [{"promised": "A", "folder": "01", "paths": ["deck"]}]})
        with self.assertRaises(BUILD.DeliveryError):
            BUILD.build(spec, self.dir / "out")

    def test_korean_messages_survive_a_non_utf8_console(self):
        # Finding 25: a Windows-like redirected console encoding must not crash the report.
        spec = self.spec({"name": "ok", "items": [{"promised": "발표 덱", "folder": "01", "paths": ["없는파일.pptx"]}]})
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        script = SKILLS / "corthex-ax-delivery" / "scripts" / "build_delivery_zip.py"
        run = subprocess.run([sys.executable, str(script), str(spec), "--out", str(self.dir / "out")],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=60)
        self.assertEqual(run.returncode, 1, run.stderr.decode("utf-8", "replace"))
        self.assertIn("발표 덱: 없는파일.pptx", run.stdout.decode("utf-8"))


class VerifyUploadTest(Temp):
    def folder(self, root, files):
        for relative, content in files.items():
            self.write("%s/%s" % (root, relative), content)
        return self.dir / root

    def test_extra_files_fail_the_check(self):
        # Finding 6: an extra downloaded file is listed and the command exits 1.
        expected = self.folder("exp", {"a.txt": "a"})
        downloaded = self.folder("down", {"a.txt": "a", "b.txt": "b"})
        code, output = quiet(VERIFY.main, [str(expected), str(downloaded)])
        self.assertEqual(code, 1)
        self.assertIn("extra: b.txt", output)

    def test_nested_manifests_are_compared(self):
        expected = self.folder("exp", {"01/a.txt": "a", "02/MANIFEST.sha256": "one"})
        downloaded = self.folder("down", {"01/a.txt": "a", "02/MANIFEST.sha256": "two"})
        self.assertEqual(VERIFY.compare(expected, downloaded)["different"], ["02/MANIFEST.sha256"])

    def test_a_renamed_top_folder_is_a_difference(self):
        expected = self.folder("exp", {"old-name/file.txt": "same"})
        downloaded = self.folder("down", {"new-name/file.txt": "same"})
        result = VERIFY.compare(expected, downloaded)
        self.assertEqual((result["matching"], result["missing"], result["extra"]),
                         ([], ["old-name/file.txt"], ["new-name/file.txt"]))

    def test_one_unpacking_wrapper_is_set_aside(self):
        expected = self.folder("exp", {"01/a.txt": "a"})
        downloaded = self.folder("down", {"archive/01/a.txt": "a", "archive/MANIFEST.sha256": "bookkeeping"})
        result = VERIFY.compare(expected, downloaded)
        self.assertEqual((result["matching"], result["extra"]), (["01/a.txt"], []))

    def test_duplicate_zip_entries_are_named(self):
        archive_path = self.dir / "dup.zip"
        with zipfile.ZipFile(str(archive_path), "w") as archive:
            archive.writestr("a.txt", "one")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")  # zipfile warns about the duplicate name on purpose
                archive.writestr("a.txt", "two")
        expected = self.folder("exp", {"a.txt": "two"})
        result = VERIFY.compare(expected, archive_path)
        self.assertEqual(result["duplicates"], ["a.txt"])
        self.assertTrue(VERIFY.failed(result))


class DemoSkillFrontmatterTest(Temp):
    def test_a_description_with_a_colon_stays_valid_yaml(self):
        # Finding 12: "Read data: build a quote" must not break the frontmatter.
        root = NEW.create("read-quote", "견적", 'Read data: build a "quote" #1', self.dir / "skills")
        split_frontmatter(read_text(root / "SKILL.md"))  # the repository's YAML-subset reader accepts it
        self.assertEqual(PACK.frontmatter(read_text(root / "SKILL.md"))["description"], 'Read data: build a "quote" #1')
        self.assertEqual(PACK.check_skill(root, 200), "read-quote")

    def test_folded_and_unquoted_values_are_refused(self):
        root = self.dir / "folded"
        root.mkdir()
        (root / "SKILL.md").write_text("---\nname: folded\ndescription: >\n  " + "x" * 205 + "\n---\n# t\n", encoding="utf-8")
        with self.assertRaises(PACK.PackageError):
            PACK.check_skill(root, 200)
        (root / "SKILL.md").write_text("---\nname: folded\ndescription: Read data: build a quote\n---\n# t\n", encoding="utf-8")
        with self.assertRaises(PACK.PackageError):
            PACK.check_skill(root, 200)

    def test_the_limit_counts_the_interpreted_value(self):
        root = self.dir / "quoted"
        root.mkdir()
        (root / "SKILL.md").write_text("---\nname: quoted\ndescription: 'it''s " + "y" * 196 + "'\n---\n# t\n", encoding="utf-8")
        self.assertEqual(PACK.check_skill(root, 201), "quoted")
        with self.assertRaises(PACK.PackageError):
            PACK.check_skill(root, 200)


class PackageExclusionTest(Temp):
    def test_test_only_material_never_reaches_the_zip(self):
        # Finding 27: markers in folder names and expected-results files are left out.
        root = NEW.create("demo-one", "t", "d", self.dir / "skills")
        (root / "reference_for_test_only").mkdir()
        (root / "reference_for_test_only" / "answers.txt").write_text("42", encoding="utf-8")
        (root / "EXPECTED_RESULTS.md").write_text("answers", encoding="utf-8")
        (root / "config" / "expected-results-v2.md").write_text("answers", encoding="utf-8")
        (root / "Tests").mkdir()
        (root / "Tests" / "run.py").write_text("pass\n", encoding="utf-8")
        result = PACK.package(root, self.dir / "zips")
        with zipfile.ZipFile(result["zip"]) as archive:
            names = archive.namelist()
        self.assertFalse([n for n in names if "test" in n.lower() or "expected" in n.lower()], names)
        self.assertIn("demo-one/SKILL.md", names)

    def test_a_linked_file_stops_packaging(self):
        if not can_symlink(self.dir):
            self.skipTest("this system does not let the test make links")
        root = NEW.create("demo-two", "t", "d", self.dir / "skills")
        outside = self.write("private.txt", "private")
        os.symlink(str(outside), str(root / "config" / "linked.txt"))
        with self.assertRaises(PACK.PackageError):
            PACK.package(root, self.dir / "zips")


CASE = {"case_id": "SB-01", "customer": "새봄은행", "customer_slug": "saebom", "supplier": "한빛IT솔루션",
        "margin_percent": 20, "people": [{"role": "구매 담당", "side": "customer", "role_slug": "purchase"}],
        "items": [{"id": 1, "name": "Service\nadditional detail, \"quoted\"", "qty": 2, "unit_price": 1000}]}


class VirtualDataTest(Temp):
    def test_csv_round_trips_multi_line_names_and_numeric_ids(self):
        # Finding 13: a line break in a name stays one record; an integer id is fine.
        files = SEED.build(CASE, seed=1)
        for path in ("공용/items_public.csv", "원가_영업전용/items.csv"):
            rows = list(csv.reader(io.StringIO(files[path], newline="")))
            with self.subTest(path=path):
                self.assertEqual(len(rows), 2)
                self.assertEqual(rows[1][:2], ["1", CASE["items"][0]["name"]])

    def test_bad_numbers_are_user_errors(self):
        # Finding 8: NaN, infinity and non-numbers are refused with SeedError.
        for value in ("NaN", "Infinity", "-1", "abc", None, True):
            with self.subTest(value=value):
                case = dict(CASE, items=[{"id": "A", "qty": 1, "unit_price": value}])
                with self.assertRaises(SEED.SeedError):
                    SEED.build(case)
        with self.assertRaises(SEED.SeedError):
            SEED.build(dict(CASE, items=[{"id": "A", "unit_price": 1}, {"id": "A", "unit_price": 2}]))

    def test_generated_data_passes_its_own_check(self):
        SEED.write(SEED.build(CASE, seed=1), self.dir / "data")
        self.assertEqual(SEED.check(self.dir / "data"), [])

    def test_unreadable_and_unknown_files_are_findings(self):
        # Finding 28: an interrupted download is not silently clean.
        self.write("data/interrupted.xlsx", "not a zip at all")
        self.write("data/photo.bin", b"\x00\x01")
        self.write("data/latin.txt", b"caf\xe9")
        rules = sorted((f["file"], f["rule"]) for f in SEED.check(self.dir / "data"))
        self.assertEqual(rules, [("interrupted.xlsx", "unreadable"), ("latin.txt", "unreadable"), ("photo.bin", "unreadable")])

    def test_encoded_mail_and_split_office_runs_are_read(self):
        body = base64.b64encode("담당: someone@example.org".encode("utf-8")).decode("ascii")
        self.write("data/mail.eml", "From: a@demo.invalid\nTo: b@demo.invalid\nSubject: s\n"
                   "MIME-Version: 1.0\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: base64\n\n" + body + "\n")
        docx = self.dir / "data" / "memo.docx"
        with zipfile.ZipFile(str(docx), "w") as archive:
            archive.writestr("word/document.xml",
                             '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
                             '<w:p><w:r><w:t>연락처 010-98</w:t></w:r><w:r><w:t>76-5432</w:t></w:r></w:p></w:body></w:document>')
        found = sorted((f["file"], f["rule"]) for f in SEED.check(self.dir / "data"))
        self.assertEqual(found, [("mail.eml", "address"), ("memo.docx", "phone")])

    def test_phone_formats(self):
        lines = ["010.1234.5678", "010 1234 5678", "01012345678", "(02) 123-4567", "+82-10-1234-5678", "+82 2 123 4567"]
        self.write("data/phones.txt", "\n".join(lines + ["010-0000-1001", "합계 109200000", "2026-12-07"]))
        found = [f["line"] for f in SEED.check(self.dir / "data") if f["rule"] == "phone"]
        self.assertEqual(found, [1, 2, 3, 4, 5, 6])

    def test_findings_never_repeat_the_matched_text(self):
        # Finding 29: the report names rule, file and line only.
        self.write("data/note.txt", "someone@example.org 02-123-4567 Realname")
        deny = self.write("deny.txt", "Realname\n")
        code, output = quiet(SEED.main, ["--check", str(self.dir / "data"), "--deny-list", str(deny)])
        self.assertEqual(code, 1)
        for secret in ("someone@example.org", "02-123-4567", "Realname"):
            self.assertNotIn(secret, output)
        code, output = quiet(SEED.main, ["--check", str(self.dir / "data"), "--deny-list", str(deny), "--json"])
        for secret in ("someone@example.org", "02-123-4567", "Realname"):
            self.assertNotIn(secret, output)
        self.write("data/Realname-memo.txt", "clean")
        names = {f["file"] for f in SEED.check(self.dir / "data", ["Realname"])}
        self.assertFalse([n for n in names if "Realname" in n], names)



if __name__ == "__main__":
    unittest.main()
