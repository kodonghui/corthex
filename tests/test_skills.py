"""Checks that every skill follows the Agent Skills format and stays portable."""

import unittest

from _common import (KEBAB, PLUGINS, SKILL_KEYS, load_json, local_links, read_text, section, skill_files,
                     split_frontmatter, staged_skill_files)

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
            ("define", None, "brief-options.md", "For how many sales or first users a product needs"),
            ("define", None, "flow-dropoff.md", "When people start a live sign-up, booking, order or payment flow"),
            ("build", "development.md", "outside-calls.md", "For a back end that calls a service it does not control"),
            ("build", "qa.md", "outside-calls.md", "outages of services the product calls"),
            ("build", "bug-fix.md", "slow-page.md",
             "When a page is slow, or its text or layout moves while it loads, follow [slow-page.md](slow-page.md)"),
            ("build", "bug-fix.md", "outside-calls.md",
             "Then use [outside-calls.md](outside-calls.md) to reproduce it and for the lasting fix."),
            ("build", "bug-fix.md", "outside-calls.md",
             "For other service slowdowns or outages, start with [outside-calls.md](outside-calls.md)"),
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

    def test_bug_fix_routes_work_outside_a_project_and_restores_outages_first(self):
        build = CORE / "corthex-build"
        entry = section(read_text(build / "SKILL.md"), "## Fixing a bug")
        self.assertIn("[references/bug-fix.md](references/bug-fix.md). Take its short path when all conditions hold.", entry)
        project = section(read_text(CORE / "corthex" / "SKILL.md"), "## 2. Find the project")
        config_lookup = "`.corthex/project.json` from the current directory up to the repository root"
        self.assertIn("Look for " + config_lookup, project)
        self.assertIn("named under `repos`", project)
        guide = read_text(build / "references" / "bug-fix.md")
        short = next(line for line in guide.splitlines() if line.startswith("**Short path.**"))
        for rule in ("including repositories listed under `repos`",
                     f"When there is no {config_lookup}, the repository belongs to no registered project, "
                     "and the user has not asked for CORTHEX stages,",
                     "reproduce the problem as step 2 says", "add a failing regression test where the repository has tests",
                     "fix the code and report what you checked and what you could not",
                     "Skip the BUG file, the stage of the cause and the document comparison.",
                     "Finish the fix before offering to register a project.",
                     "In a [production incident](#production-incidents), restore the service first, "
                     "without the records that section asks for."):
            with self.subTest(rule=rule):
                self.assertIn(rule, short)
        steps = section(guide, "## Steps")
        reproduce = next(line for line in steps.splitlines() if line.startswith("2. **Reproduce.**"))
        self.assertIn("When an outage or slowdown of a service the product calls meets the threshold in "
                      "[Production incidents](#production-incidents), follow that section first. Then use "
                      "[outside-calls.md](outside-calls.md) to reproduce it and for the lasting fix.", reproduce)

    def test_flow_dropoff_stops_before_changing_production(self):
        flow = read_text(CORE / "corthex-define" / "references" / "flow-dropoff.md")
        count = next(line for line in flow.splitlines() if line.startswith("1. **Count people.**"))
        self.assertIn("walk the flow by hand in the meantime as step 2 says", count)
        walk = next(line for line in flow.splitlines() if line.startswith("2. **Try the flow.**"))
        self.assertIn("on a development or staging copy with a test account", walk)
        self.assertIn("On production, walk only the steps that change nothing and stop before creating an account, "
                      "an order or a payment.", walk)

    def test_public_product_copy_requires_consent(self):
        message = read_text(CORE / "corthex-present" / "references" / "message.md")
        scene = next(line for line in message.splitlines() if line.startswith("4. "))
        self.assertIn("Describe the person by role unless they agreed to be named.", scene)
        self.assertIn("Get their consent before using their name, words or story in anything public, "
                      "and have a replacement if they refuse.", scene)
        self.assertIn("Use genuine reviews with permission", message)

    def test_retell_checks_the_next_action(self):
        message = read_text(CORE / "corthex-present" / "references" / "message.md")
        retell = next(line for line in message.splitlines() if line.startswith("6. **Retell check.**"))
        self.assertIn("describe the product, name its users and say what step they would take next", retell)

    def test_customer_talks_and_observations_require_participant_consent(self):
        interviews = read_text(CORE / "corthex-discover" / "references" / "interviews.md")
        talks = section(interviews, "## Talks with possible customers")
        observation = section(interviews, "## Watching people try it")
        self.assertIn("Tell each participant what you record and who will see it, and get their yes first.", talks)
        self.assertIn("Before a session, tell each participant what you record and who will see it, and get their yes.",
                      observation)
        self.assertIn("For existing notes, ask whether participants agreed, leave out the notes of anyone who did not, "
                      "and remove names.", observation)
        role_and_number = "Write a role and a number, such as buyer 1, instead of names."
        self.assertIn(role_and_number, talks)
        self.assertIn(role_and_number, observation)


if __name__ == "__main__":
    unittest.main()
