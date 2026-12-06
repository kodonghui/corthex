"""Keep stage 13's routes and the external-tool decision boundaries visible."""

import datetime
import unittest

from _common import PLUGINS, load_json, read_text, section

SKILLS = PLUGINS / "corthex" / "skills"
PRESENT = SKILLS / "corthex-present" / "references" / "13-presentation.md"
UXUI = SKILLS / "corthex-uxui" / "references"


def rows(text):
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in text.splitlines() if line.startswith("|")]


class PresentationPathsTest(unittest.TestCase):
    def test_paths_have_selection_criteria_and_outputs(self):
        text = read_text(PRESENT)
        paths = rows(section(text, "## Presentation files"))
        self.assertEqual(paths[0], ["Path", "Choose when", "Build and hand over"])
        self.assertEqual([row[0] for row in paths[2:]],
                         ["Marp slides (default)", "Interactive HTML presentation", "Video"])
        for row in paths[2:]:
            self.assertEqual(len(row), 3)
            self.assertTrue(all(row))
        self.assertIn("same scene table", text)
        self.assertIn("the three paths are deliverables within that view", text)
        self.assertIn("before switching away from it", text)
        contract = read_text(SKILLS / "corthex" / "references" / "stage-contract.md")
        self.assertIn("Presentation files from the scene table", contract)
        example = load_json(SKILLS / "corthex" / "assets" / "project.example.json")
        self.assertEqual(example["stages"]["13-presentation"]["human"], "presentation-files")
        self.assertIn("`human: slides` entry with no recorded decision, note or current user instruction", text)
        self.assertIn("If the user or team fixed the slide view, keep it", text)

    def test_tool_tables_record_license_cost_transfer_and_date(self):
        text = read_text(UXUI / "tools.md")
        for heading in ("## 2. Video engines", "## 3. Screen (UI) parts",
                        "## 7. Presentation tools", "## 8. Not adopted"):
            with self.subTest(section=heading):
                table = rows(section(text, heading))
                columns = table[0]
                fields = [columns.index(name) for name in
                          ("License and cost", "Data leaving the device", "Checked (UTC)")]
                self.assertTrue(table[2:])
                for row in table[2:]:
                    self.assertEqual(len(row), len(columns))
                    self.assertTrue(all(row[index] for index in fields))
                    datetime.date.fromisoformat(row[fields[-1]])

    def test_conditional_and_separate_tools(self):
        text = read_text(UXUI / "tools.md")
        engines = section(text, "## 2. Video engines")
        for rule in ("up to 3 employees", "4 or more personnel", "only the finished MP4",
                     "mandatory server-side telemetry", "HYPERFRAMES_NO_TELEMETRY=1",
                     "AGPL-3.0", "separate folder", "§13", "Do not vendor"):
            with self.subTest(rule=rule):
                self.assertIn(rule, engines)
        stage = read_text(PRESENT)
        self.assertIn("separately installed tool", stage)
        self.assertIn("may render only the first slide", stage)
        self.assertIn("npx --no-install marp docs/13-presentation/slides.md", stage)

    def test_video_commands_use_the_pinned_local_cli(self):
        tools = read_text(UXUI / "tools.md")
        for variable in ("HYPERFRAMES_NO_TELEMETRY=1",
                         "HYPERFRAMES_NO_UPDATE_CHECK=1", "HYPERFRAMES_SKIP_SKILLS=1"):
            self.assertIn(variable, tools)
        for file in ("tools.md", "video.md", "sources.md", "checklist.md"):
            with self.subTest(file=file):
                self.assertNotIn("npx hyperframes ", read_text(UXUI / file))
        self.assertIn("npx --no-install hyperframes lint", read_text(UXUI / "video.md"))
        self.assertIn("before any command", read_text(UXUI / "video.md"))
        self.assertIn("pinned local CLI and all three environment settings",
                      read_text(UXUI / "checklist.md"))

    def test_scene_patterns_are_a_reference_not_a_prompt_install(self):
        video = read_text(UXUI / "video.md")
        story = section(video, "## 4. Message, story and the scene table")
        self.assertIn("Additional scene patterns", story)
        self.assertIn("not an imported prompt or copied video", story)
        self.assertIn("awesome-opus5-5-videos", read_text(UXUI / "sources.md"))
        self.assertIn("do not install, paste prompts", read_text(UXUI / "tools.md"))


if __name__ == "__main__":
    unittest.main()
