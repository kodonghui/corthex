"""Checks that every skill follows the Agent Skills format and stays portable."""

import unittest

from _common import (KEBAB, PLUGINS, SKILL_KEYS, load_json, local_links, read_text, skill_files, split_frontmatter,
                     staged_skill_files)

CORE_SKILLS = {
    "corthex", "corthex-discover", "corthex-define", "corthex-contract",
    "corthex-screen", "corthex-build", "corthex-present", "corthex-record", "corthex-uxui",
    "corthex-study", "corthex-diagram", "corthex-video",
}
MAX_DESCRIPTION = 1024
MAX_BODY_LINES = 500
CORE = PLUGINS / "corthex" / "skills"


class SkillFormatTest(unittest.TestCase):
    def test_core_skill_set(self):
        names = {path.parent.name for path in (PLUGINS / "corthex" / "skills").glob("*/SKILL.md")}
        self.assertEqual(names, CORE_SKILLS)

    def test_frontmatter(self):
        for path in skill_files() + staged_skill_files():
            plugin = path.parents[2]
            manifest = load_json(plugin / ".claude-plugin" / "plugin.json")
            with self.subTest(skill=path.parent.name, file=path.name):
                fields, body = split_frontmatter(read_text(path))
                self.assertLessEqual(set(fields), SKILL_KEYS)
                name = fields["name"]
                self.assertEqual(name, path.parent.name)
                self.assertRegex(name, KEBAB)
                self.assertLessEqual(len(name), 64)
                description = fields["description"]
                self.assertTrue(description.strip())
                self.assertLessEqual(len(description), MAX_DESCRIPTION)
                self.assertEqual(fields.get("license"), manifest["license"])
                if path.name == "SKILL.md":
                    self.assertEqual(fields["metadata"].get("version"), manifest["version"])
                else:
                    # A non-loaded staged skill may retain the baseline metadata
                    # from its own development until that release is activated.
                    staged_baseline = tuple(map(int, fields["metadata"]["version"].split(".")))
                    self.assertLessEqual(staged_baseline, tuple(map(int, manifest["version"].split("."))))
                self.assertEqual(fields["metadata"].get("author"), manifest["author"]["name"])
                self.assertLessEqual(len(body.splitlines()), MAX_BODY_LINES)

    def test_frontmatter_quotes_what_yaml_reads_differently(self):
        for value in ("a: b", "ends:", "a #b", "[a]", "- a", "*a", "1.0", "true", "null"):
            for line in ("description: %s\n", "metadata:\n  version: %s\n"):
                with self.subTest(value=value, line=line):
                    with self.assertRaises(ValueError):
                        split_frontmatter("---\n" + line % value + "---\n")
        fields, _ = split_frontmatter(
            '---\ndescription: "a: b"\nlicense: a:b, http://x.y\nmetadata:\n  version: "1.0"\n---\n'
        )
        self.assertEqual(fields["description"], "a: b")
        self.assertEqual(fields["license"], "a:b, http://x.y")
        self.assertEqual(fields["metadata"]["version"], "1.0")

    def test_a_staged_skill_waits_beside_its_skill_for_a_later_release(self):
        # The version change of that release makes it the skill's SKILL.md, with every version raised together.
        for path in staged_skill_files():
            manifest = load_json(path.parents[2] / ".claude-plugin" / "plugin.json")
            with self.subTest(skill=path.parent.name, file=path.name):
                self.assertTrue((path.parent / "SKILL.md").is_file())
                staged = [int(part) for part in path.stem[len("SKILL-"):].split(".")]
                self.assertGreater(staged, [int(part) for part in manifest["version"].split(".")])

    def test_names_are_unique(self):
        names = [path.parent.name for path in skill_files()]
        self.assertEqual(len(names), len(set(names)))

    def test_links_stay_inside_the_skill(self):
        for path in skill_files() + staged_skill_files():
            skill = path.parent
            references = sorted(skill.glob("references/*.md")) if path.name == "SKILL.md" else []
            for doc in [path] + references:
                for target in local_links(read_text(doc)):
                    with self.subTest(doc=str(doc.relative_to(PLUGINS)), target=target):
                        resolved = (doc.parent / target).resolve()
                        self.assertTrue(resolved.exists(), "broken link")
                        inside = resolved == skill.resolve() or skill.resolve() in resolved.parents
                        self.assertTrue(inside, "link leaves the skill")


class MethodRoutingTest(unittest.TestCase):
    def test_build_and_discovery_route_everyday_requests(self):
        build, _ = split_frontmatter(read_text(CORE / "corthex-build" / "SKILL.md"))
        for trigger in ("before investigating or fixing a bug", "고쳐줘, 안 돼, 왜 이래", "너무 느려",
                        "even when the cause looks obvious",
                        "splitting or re-planning development work (할 일 쪼개기, 작업 계획, WBS, TASK IDs)",
                        "changing tests or CI checks"):
            self.assertIn(trigger, build["description"])
        discover, body = split_frontmatter(read_text(CORE / "corthex-discover" / "SKILL.md"))
        for trigger in ("interviews with customers, staff or operators", "인터뷰 질문", "써 보게 했어",
                        "An interview or user-test request alone", "CTX and TERM IDs"):
            self.assertIn(trigger, discover["description"])
        for heading in ("Staff who know the work", "Talks with possible customers", "Watching people try it"):
            self.assertIn(heading, body)
            self.assertIn("## " + heading, read_text(CORE / "corthex-discover" / "references" / "interviews.md"))
        self.assertIn("references/interviews.md", local_links(body))

    def test_optional_methods_have_links_from_their_entry_skills(self):
        routes = (
            ("define", "brief.md", "brief-options.md", "If people pay for the product"),
            ("define", "brief.md", "brief-options.md", "If the first user needs other users"),
            ("define", "brief.md", "brief-options.md", "If the first release cannot solve every problem"),
            ("define", None, "flow-dropoff.md", "When people start a live sign-up, booking, order or payment flow"),
            ("build", "development.md", "outside-calls.md", "For a back end that calls a service it does not control"),
            ("build", "qa.md", "outside-calls.md", "outages of services the product calls"),
            ("build", "bug-fix.md", "slow-page.md",
             "When a page is slow, or its text or layout moves while it loads, follow [slow-page.md](slow-page.md)"),
            ("build", "bug-fix.md", "outside-calls.md",
             "When a service the product calls is slow or down, follow [outside-calls.md](outside-calls.md)"),
            ("present", None, "message.md", "For a product's one-line introduction or store text"),
            ("present", "presentation.md", "message.md", "the one thing they should remember"),
            ("present", "presentation.md", "message.md", "for the opening scene and the main action"),
            ("present", "presentation.md", "message.md", "Apply the retell check"),
        )
        for name, via, filename, condition in routes:
            with self.subTest(skill=name, via=via, condition=condition):
                skill = CORE / ("corthex-" + name)
                entry = read_text(skill / "SKILL.md")
                if via:
                    self.assertIn("references/" + via, local_links(entry))
                    opener = read_text(skill / "references" / via)
                    target = filename
                else:
                    opener, target = entry, "references/" + filename
                line = next((line for line in opener.splitlines() if condition in line), "")
                self.assertIn(target, local_links(line))
                self.assertTrue((skill / "references" / filename).is_file())


if __name__ == "__main__":
    unittest.main()
