"""Checks for the project convention starters shipped with corthex-build."""

import re
import unittest

from _common import PLUGINS, local_links, read_text, section, split_frontmatter

BUILD = PLUGINS / "corthex" / "skills" / "corthex-build"
ASSETS = BUILD / "assets" / "conventions"
REFERENCES = BUILD / "references"
SECTIONS = {
    "CONTRIBUTING": (
        ("Branches", "Commits", "Pull requests", "Issues", "Versions and releases",
         "Files and folders", "Code", "Tests and verification", "Secrets and personal data",
         "Decisions and records", "Project exceptions"),
        ("브랜치", "커밋", "PR", "이슈", "버전과 출시", "파일과 폴더", "코드", "테스트와 확인",
         "비밀값과 개인정보", "결정과 기록", "이 프로젝트에서 다르게 정한 것"),
    ),
    "AGENTS": (("Run", "Test"), ("실행", "테스트")),
    "pull_request_template": (
        ("Why", "What changed", "What was checked and the results", "Related issue"),
        ("왜 바꿨나", "바꾼 것", "확인한 것과 결과", "관련 이슈"),
    ),
    "bug_report": (
        ("Steps to reproduce", "Expected result", "Actual result", "Version"),
        ("재현 순서", "기대한 결과", "실제 결과", "버전"),
    ),
}
TYPES = "feat fix docs test refactor perf style build ci chore revert".split()


class ConventionTemplatesTest(unittest.TestCase):
    def test_localized_templates_have_matching_sections(self):
        for stem, headings in SECTIONS.items():
            for suffix, expected in zip((".md", ".ko.md"), headings):
                with self.subTest(template=stem + suffix):
                    content = read_text(ASSETS / (stem + suffix))
                    visible = re.sub(r"<!--.*?-->", "", content, flags=re.S)
                    self.assertEqual(re.findall(r"^## (.+)$", visible, re.M), list(expected))

    def test_commit_types_and_bug_severities(self):
        guide = section(read_text(REFERENCES / "bug-fix.md"), "## Status, severity and priority")
        bug_severities = re.findall(r"^\| (S[1-4]) [a-z]+ \|", guide, re.M)
        self.assertEqual(bug_severities, ["S1", "S2", "S3", "S4"])
        for suffix, security_term in ((".md", "security vulnerability"), (".ko.md", "보안 취약점")):
            with self.subTest(language=suffix):
                text = read_text(ASSETS / ("CONTRIBUTING" + suffix))
                self.assertEqual(re.findall(r"^\| `([a-z]+)` \|", text, re.M), TYPES)
                self.assertEqual(re.findall(r"^\| `(S[1-4])` \|", text, re.M), bug_severities)
                critical = next(line for line in text.splitlines() if line.startswith("| `S1` |"))
                self.assertIn(security_term, critical)

    def test_fill_slots_are_limited_to_the_three_guide_values(self):
        for path in sorted(ASSETS.iterdir()):
            if not path.is_file():
                continue
            with self.subTest(asset=path.name):
                text = read_text(path)
                expected = ["version", "review", "records"] if path.name.startswith("CONTRIBUTING.") else []
                self.assertEqual(re.findall(r"\{\{([a-z]+)\}\}", text), expected)
                self.assertEqual(text.count("{{"), len(expected))

    def test_convention_requests_can_find_the_guide_and_assets(self):
        fields, body = split_frontmatter(read_text(BUILD / "SKILL.md"))
        for phrase in ("컨벤션", "커밋 규칙", "브랜치 규칙"):
            self.assertIn(phrase, fields["description"])
        route = next(line for line in body.splitlines() if line.startswith("For convention requests,"))
        self.assertIn("references/conventions.md", local_links(route))
        links = local_links(read_text(REFERENCES / "conventions.md"))
        self.assertIn("conventions-stacks.md", links)
        for path in ASSETS.iterdir():
            if path.is_file():
                self.assertIn("../assets/conventions/" + path.name, links)

    def test_convention_setup_keeps_scope_and_checks_one_tool(self):
        steps = section(read_text(REFERENCES / "conventions.md"), "## Prepare the pull request")
        for instruction in (
            "Create and switch to a working branch before writing any files",
            "only the requested section in `CONTRIBUTING.md` and include the version comment",
            "the `AGENTS.md` and `CLAUDE.md` pointers for either scope",
            "Preserve the sections, their order, and the wording of the rules",
            "always keep **Secrets and personal data**, the severity table, and the **Project exceptions** table",
            "list each omitted line in the report",
            "one fresh session in the coding tool you are using, in read-only mode with external connectors and web tools disabled",
            "an example branch name, an example commit subject, and the file containing the rules",
            "Record every other tool as `Not checked`",
            "keep the committed branch and report the proposed PR body",
            "labels separately from the guide",
        ):
            with self.subTest(instruction=instruction):
                self.assertIn(instruction, steps)


if __name__ == "__main__":
    unittest.main()
