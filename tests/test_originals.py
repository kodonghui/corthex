"""Keep the bundled sources intact and reachable from the harness."""

import hashlib
import unittest
from pathlib import Path
from urllib.parse import unquote

from _common import PLUGINS, local_links, read_text

PLUGIN = PLUGINS / "corthex"
SKILLS = PLUGIN / "skills"


class OriginalsTest(unittest.TestCase):
    def test_attribution_and_skill_registration(self):
        for originals in SKILLS.glob("*/originals"):
            for bundle in sorted(path for path in originals.iterdir() if path.is_dir()):
                with self.subTest(bundle=bundle.relative_to(PLUGIN)):
                    self.assertTrue((bundle / "LICENSE").is_file())
                    self.assertTrue((bundle / "SOURCE.md").is_file())
            self.assertEqual([path for path in originals.rglob("*") if path.name == "SKILL.md"], [])

    def test_upstream_bytes(self):
        expected = {}
        for entry in read_text(PLUGIN / "originals.sha256").splitlines():
            digest, name = entry.split("  ", 1)
            self.assertNotIn(name, expected)
            expected[name] = digest

        actual = {
            path.relative_to(PLUGIN).as_posix(): path
            for path in SKILLS.glob("*/originals/**/*")
            # SOURCE.md is CORTHEX's metadata. Shipped upstream notices are hashed.
            if path.is_file() and path.name != "SOURCE.md"
        }
        self.assertTrue(expected)
        self.assertEqual(expected.keys(), actual.keys())
        for name, path in sorted(actual.items()):
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected[name])

    def test_harness_links_to_originals_resolve(self):
        for doc in sorted(SKILLS.rglob("*.md")):
            if "originals" in doc.relative_to(SKILLS).parts:
                continue  # Upstream examples can link to files outside the selected excerpt.
            for target in local_links(read_text(doc)):
                path = Path(unquote(target))
                if "originals" not in path.parts:
                    continue
                with self.subTest(doc=doc.relative_to(PLUGIN), target=target):
                    resolved = (doc.parent / path).resolve()
                    originals = (SKILLS / doc.relative_to(SKILLS).parts[0] / "originals").resolve()
                    self.assertTrue(resolved == originals or originals in resolved.parents)
                    self.assertTrue(resolved.exists(), "broken link")
