"""All SVG generators reject linked destinations and leave no extra files."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from _common import PLUGINS

SKILL = PLUGINS / "corthex" / "skills" / "corthex-diagram"
EXAMPLES = (
    ("concept-figure.py", "hnsw-search.json", ("--frame", "1")),
    ("form-figure.py", "layers-runtime.json", ()),
    ("stepped-figure.py", "request-path.json", ("--step", "1")),
)
SVG = "{http://www.w3.org/2000/svg}"


def run(script, spec, *args):
    return subprocess.run([sys.executable, str(SKILL / "scripts" / script),
                           *map(str, args), "--", str(SKILL / "assets" / spec)],
                          capture_output=True, timeout=60)


class OutputTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        # On macOS the system temp path may itself have a symbolic alias.
        self.base = Path(self.temp.name).resolve()

    def link(self, path, target, directory=False):
        try:
            path.symlink_to(target, target_is_directory=directory)
        except (NotImplementedError, OSError):
            self.skipTest("This runner cannot create symbolic links")

    def assert_refused(self, result):
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn(b"symbolic link", result.stdout + result.stderr)

    def test_single_output_refuses_symbolic_and_dangling_links(self):
        for script, spec, selectors in EXAMPLES:
            for existing in (True, False):
                with self.subTest(script=script, existing=existing):
                    with tempfile.TemporaryDirectory(dir=self.base) as folder:
                        base = Path(folder)
                        target = base / "original.txt"
                        if existing:
                            target.write_bytes(b"original content")
                        output = base / "figure.svg"
                        self.link(output, target)
                        before = set(base.iterdir())
                        self.assert_refused(run(script, spec, *selectors, "-o", output))
                        self.assertTrue(output.is_symlink())
                        self.assertEqual(set(base.iterdir()), before)
                        if existing:
                            self.assertEqual(target.read_bytes(), b"original content")
                        else:
                            self.assertFalse(target.exists())

    def test_output_parent_must_not_be_a_symbolic_link(self):
        for script, spec, selectors in EXAMPLES:
            with self.subTest(script=script):
                with tempfile.TemporaryDirectory(dir=self.base) as folder:
                    base = Path(folder)
                    actual = base / "actual"
                    actual.mkdir()
                    linked = base / "linked"
                    self.link(linked, actual, directory=True)
                    self.assert_refused(run(script, spec, *selectors, "-o", linked / "figure.svg"))
                    self.assertTrue(linked.is_symlink())
                    self.assertEqual(list(actual.iterdir()), [])

    def test_series_checks_base_and_numbered_names_before_writing(self):
        for script, spec, selectors in EXAMPLES:
            if not selectors:
                continue
            for name in ("figure.svg", "figure-2.svg"):
                with self.subTest(script=script, name=name):
                    with tempfile.TemporaryDirectory(dir=self.base) as folder:
                        base = Path(folder)
                        original = base / "original.txt"
                        original.write_bytes(b"original content")
                        output = base / name
                        self.link(output, original)
                        self.assert_refused(run(script, spec, "-o", base / "figure.svg"))
                        self.assertEqual(original.read_bytes(), b"original content")
                        self.assertTrue(output.is_symlink())
                        self.assertEqual(set(base.iterdir()), {original, output})

    def test_regular_output_is_replaced_with_only_the_requested_svg(self):
        for script, spec, selectors in EXAMPLES:
            with self.subTest(script=script):
                with tempfile.TemporaryDirectory(dir=self.base) as folder:
                    base = Path(folder)
                    output = base / "figure.svg"
                    output.write_text("previous drawing", encoding="utf-8")
                    result = run(script, spec, *selectors, "-o", output)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(ET.parse(output).getroot().tag, SVG + "svg")
                    self.assertEqual(set(base.iterdir()), {output})

    def test_failed_replace_leaves_no_temporary_sibling(self):
        for script, spec, selectors in EXAMPLES:
            with self.subTest(script=script):
                with tempfile.TemporaryDirectory(dir=self.base) as folder:
                    base = Path(folder)
                    output = base / "figure.svg"
                    output.mkdir()
                    result = run(script, spec, *selectors, "-o", output)
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertEqual(set(base.iterdir()), {output})
                    self.assertEqual(list(output.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
