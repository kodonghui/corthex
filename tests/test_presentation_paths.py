"""Keep stage 13's routes and the external-tool decision boundaries visible."""

import datetime
import unittest

from _common import PLUGINS, load_json, read_text, section

SKILLS = PLUGINS / "corthex" / "skills"
PRESENT = SKILLS / "corthex-present" / "references" / "presentation.md"
UXUI = SKILLS / "corthex-uxui" / "references"
VIDEO = SKILLS / "corthex-video" / "references"
DECK_TOOLS = PRESENT.parent / "deck-tools.md"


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
        self.assertIn("presentation files from the scene table after agreement", contract)
        example = load_json(SKILLS / "corthex" / "assets" / "project.example.json")
        self.assertEqual(example["stages"]["presentation"]["human"], "presentation-files")
        self.assertIn("An existing `human: slides` entry may reflect approval of the former default even without a separate decision or note", text)
        self.assertIn("ask its owner before replacing slides or switching to `presentation-files`", text)
        self.assertIn("This protection holds even on NEXUS", text)
        self.assertIn("Do not rewrite the settings until approved", text)
        stability = "Record the reason before any change; if the script and scene document have already been approved, ask their checkpoint owner before changing the path or engine, wherever it was recorded"
        self.assertIn(stability, text)
        self.assertIn(stability, read_text(PRESENT.parent.parent / "SKILL.md"))
        for path in (PRESENT, PRESENT.parent.parent / "SKILL.md"):
            self.assertIn("repeat the rehearsal if it already happened", read_text(path))
        uxui = read_text(UXUI.parent / "SKILL.md")
        self.assertIn("approved interactive HTML deck screens", uxui)
        self.assertIn("obtain its checkpoint approval before making assets or building or rendering the deck", uxui)
        self.assertIn("Not for video or MP4 — use corthex-video", uxui)
        self.assertIn("`corthex-uxui` after script approval for deck screen craft and checks", text)
        steps = section(text, "## Steps")
        self.assertLess(steps.index("wait for recorded agreement before generating any asset"),
                        steps.index("After scene document approval, build the picture"))
        self.assertIn("the cover and one content slide, at actual size with the same agreed copy", steps)
        self.assertIn("record the owner's choice and revision before building the rest", steps)
        self.assertIn("Hand the approved inputs to `corthex-video`", text)

    def test_tool_tables_record_license_cost_transfer_and_date(self):
        tables = ((UXUI / "tools.md", "## 1. Screen (UI) parts"),
                  (DECK_TOOLS, "## Presentation tools"))
        for path, heading in tables:
            with self.subTest(path=path, section=heading):
                # Only the first contiguous table after this heading, not a
                # second table with different columns under a subheading.
                lines = section(read_text(path), heading).splitlines()
                start = next(i for i, line in enumerate(lines) if line.startswith("|"))
                end = next((i for i in range(start, len(lines)) if not lines[i].startswith("|")), len(lines))
                table = rows("\n".join(lines[start:end]))
                columns = table[0]
                fields = [columns.index(name) for name in
                          ("License and cost", "Data leaving the device", "Checked (UTC)")]
                self.assertTrue(table[2:])
                for row in table[2:]:
                    self.assertEqual(len(row), len(columns))
                    self.assertTrue(all(row[index] for index in fields))
                    datetime.date.fromisoformat(row[fields[-1]])

    def test_conditional_and_separate_tools(self):
        edit = section(read_text(VIDEO / "compose.md"), "## Local edit and picture lock")
        self.assertIn("Use an existing local editor, Blender or FFmpeg", edit)
        self.assertIn("Resolve the exact approved executable", edit)
        self.assertIn("Ask before introducing a tool, transfer or cost that needs permission", edit)
        stage = read_text(PRESENT)
        self.assertIn("may render only the first slide", stage)
        self.assertIn('"$tool_dir/node_modules/.bin/marp" "$source" -o "$output"', stage)

    def test_optional_deck_commands_use_the_pinned_local_cli(self):
        tools = read_text(DECK_TOOLS)
        for variable in ("HYPERFRAMES_NO_TELEMETRY=1",
                         "HYPERFRAMES_NO_UPDATE_CHECK=1", "HYPERFRAMES_SKIP_SKILLS=1"):
            self.assertIn(variable, tools)
        self.assertIn("outside the project", tools)
        self.assertIn("archive integrity", tools)
        self.assertIn("npm --prefix \"$tool_dir\" --registry=https://registry.npmjs.org/ --strict-ssl=true --userconfig=\"$tool_dir/user.npmrc\" --globalconfig=\"$tool_dir/global.npmrc\" install --ignore-scripts --save-exact hyperframes@<exact-version>", tools)
        for path in (DECK_TOOLS, VIDEO / "compose.md", VIDEO / "checklist.md", PRESENT):
            with self.subTest(file=path):
                self.assertNotIn("npx hyperframes ", read_text(path))
        self.assertIn('"$tool_dir/node_modules/.bin/hyperframes" <subcommand>', tools)
        self.assertIn("for setup and every CLI invocation", tools)
        self.assertIn("before handling project material", tools)
        self.assertIn("Do not run an unpinned npx command", tools)
        self.assertIn("without explicit authorization", tools)
        self.assertIn("npm --prefix \"$tool_dir\" --registry=https://registry.npmjs.org/ --strict-ssl=true --userconfig=\"$tool_dir/user.npmrc\" --globalconfig=\"$tool_dir/global.npmrc\" install --ignore-scripts --save-exact @marp-team/marp-cli@<exact-version>", read_text(PRESENT))
        for path in (PRESENT, UXUI / "tools.md", DECK_TOOLS, VIDEO / "compose.md", VIDEO / "checklist.md"):
            for old in ("npm --prefix .external-tools/npm", "npm install --save-dev", "npx --no-install", "npx skills@", "in `package.json`"):
                self.assertNotIn(old, read_text(path))
        video = read_text(VIDEO / "compose.md")
        for command in ("npm ", "npx ", "node_modules", "HYPERFRAMES_NO_TELEMETRY"):
            self.assertNotIn(command, video)
        self.assertIn("from an absolute path or an absolute folder on PATH", video)

    def test_scene_patterns_are_a_reference_not_a_prompt_install(self):
        compose = section(read_text(VIDEO / "compose.md"), "## Local edit and picture lock")
        self.assertIn("Treat visual references as examples of techniques", compose)
        self.assertIn("Use original material and avoid copying an existing video or installing a prompt bundle", compose)
        self.assertIn("Agreed 3D or motion graphics may illustrate the story", read_text(PRESENT))


if __name__ == "__main__":
    unittest.main()
