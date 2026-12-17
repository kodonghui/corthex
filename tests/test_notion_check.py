"""Exercise the offline Notion check with examples of the MCP's read responses."""

import json
import re
import runpy
import subprocess
import sys
import unittest

from _common import PLUGINS, read_text

SKILL = PLUGINS / "corthex" / "skills" / "corthex"
SCRIPT = SKILL / "scripts/notion-check.py"
GUIDE = SKILL / "references/notion-database.md"
CHECK = runpy.run_path(str(SCRIPT))["check"]


def example():
    return json.loads(re.search(r"```json\n(.*?)\n```", read_text(GUIDE), re.DOTALL)[1])


def metric_example():
    goal = example()
    goal_url = "https://example.com/goal-row"
    goal_source = goal["data_source_url"]
    goal["page"]["text"] = goal["page"]["text"].replace("stage-items", "goals").replace(goal_source, goal_source[:-1] + "2")
    goal["database_url"] = goal["database_url"].replace("stage-items", "goals")
    goal["data_source_url"] = goal_source[:-1] + "2"
    goal["expected_keys"] = ["GOAL-001"]
    goal["row_pages"][0]["results"] = [{"userDefined:ID": "GOAL-001", "url": goal_url}]
    metric = example()
    metric["expected_keys"] = ["METRIC-001"]
    metric["row_pages"][0]["results"] = [{"userDefined:ID": "METRIC-001", "Goal": json.dumps([goal_url])}]
    metric["goal_trace"] = {
        "goals": goal, "relation_property": "Goal", "links": {"METRIC-001": ["GOAL-001"]},
    }
    return metric


def api_example(language="en"):
    if language == "en":
        names = ("Parent", "Tags", "Method", "Path", "Contract status")
        sync, asynchronous, server, job = (
            "Synchronous API", "Asynchronous request", "Server-to-server API", "Background job (JOB)",
        )
    else:
        names = ("상위 항목", "태그", "방식", "경로", "계약 상태")
        sync, asynchronous, server, job = "동기 API", "비동기 요청", "서버 간 API", "비동기 작업(JOB)"
    properties = dict(zip(("parent", "tags", "method", "path", "status"), names))
    source = {
        "API-510": ("api", [sync], "POST", "/recordings/approve", "Reviewed", None),
        "API-511": ("api", [asynchronous], "POST", "/exports", "Reviewed", None),
        "API-512": ("api", [asynchronous], "POST", "/exports/retry", "Draft", None),
        "IAPI-710": ("internal_api", [asynchronous, server], "POST", "/exports/index", "Reviewed", None),
        "JOB-610": ("job", [job], "", "", "", None),
        "JOB-611": ("job", [job], "", "", "", "API-511"),
        "JOB-612": ("job", [job], "", "", "", "JOB-611"),
        "JOB-613": ("job", [job], "", "", "", "JOB-612"),
        "JOB-614": ("job", [job], "", "", "", None),
        "JOB-615": ("job", [job], "", "", "", None),
    }
    active = {
        ident: dict(zip(("kind", "tags", "method", "path", "status", "parent"), values))
        for ident, values in source.items()
    }
    evidence = example()
    retained = ["API-599"]
    evidence["expected_keys"] = list(active) + retained
    evidence["api_trace"] = {
        "language": language, "properties": properties, "active": active, "retained": retained,
    }
    urls = {ident: "https://example.com/notion/" + ident for ident in evidence["expected_keys"]}
    rows = {}
    for ident, values in active.items():
        parent = values["parent"]
        row = {
            "url": urls[ident], "userDefined:ID": ident,
            names[0]: [urls[parent]] if parent else [],
            names[1]: ["Team review", *reversed(values["tags"])],
            names[2]: values["method"], names[3]: values["path"], names[4]: values["status"],
        }
        if language == "ko":
            row[names[0]] = json.dumps(row[names[0]])
            row[names[1]] = json.dumps(row[names[1]], ensure_ascii=False)
        rows[ident] = row
    for ident, starters in (
        ("JOB-610", "schedule: 0 * * * *"), ("JOB-611", "API-512, API-511"),
        ("JOB-614", "API-510"), ("JOB-615", "IAPI-710"),
    ):
        rows[ident]["Callers and triggers"] = starters
    rows["JOB-613"][names[4]] = None
    rows["API-599"] = {"url": urls["API-599"], "userDefined:ID": "API-599"}
    results = list(reversed(list(rows.values())))
    evidence["row_pages"] = [
        {"results": results[:4], "has_more": True, "next_cursor": "next"},
        {"results": results[4:], "has_more": False, "next_cursor": None},
    ]
    return evidence, rows, active


class NotionCheckTest(unittest.TestCase):
    def test_usage_example_runs_as_documented(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "-"], input=json.dumps(example()).encode("utf-8"),
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertIn(b"1/1 rows match", result.stdout)

    def test_outline_can_be_empty_or_use_translated_revision_bullets(self):
        evidence = example()
        page = evidence["page"]
        page["text"] = page["text"].replace(
            "## Checks\n\n- Export verified in QA.",
            '<p />\n\n## 점검  \n\n- <b>변경</b> <span color="blue">내보내기 재시험 통과</span>',
        )
        evidence["outline_headings"] = {"Checks": "점검"}
        self.assertEqual(CHECK(evidence), 1)
        page["text"] = page["text"].split("\n\n<p />")[0] + "\n</content>\n</page>"
        self.assertEqual(CHECK(evidence), 1)

    def test_no_database_or_prose_before_database_fails(self):
        for first in ("An introduction.\n\n", "## Checks\n\n- Export verified.\n\n"):
            evidence = example()
            page = evidence["page"]
            with self.subTest(first=first):
                page["text"] = page["text"].replace("<content>\n", "<content>\n" + first)
                with self.assertRaisesRegex(ValueError, "first block"):
                    CHECK(evidence)
        evidence = example()
        page = evidence["page"]
        page["text"] = re.sub(r"<database .*?</database>\n\n", "", page["text"], flags=re.DOTALL)
        with self.assertRaisesRegex(ValueError, "missing"):
            CHECK(evidence)

    def test_first_database_must_be_inline_and_match_both_ids(self):
        for detail in ("inline", "database_url", "data_source_url"):
            with self.subTest(detail=detail):
                evidence = example()
                if detail == "inline":
                    evidence["page"]["text"] = evidence["page"]["text"].replace('inline="true"', 'inline="false"')
                else:
                    evidence[detail] += "-different"
                with self.assertRaisesRegex(ValueError, "intended inline database"):
                    CHECK(evidence)

    def test_database_tag_accepts_raw_and_escaped_url_parameters(self):
        for separator in ("&", "&amp;"):
            with self.subTest(separator=separator):
                evidence = example()
                url = evidence["database_url"]
                evidence["database_url"] += "?v=1&p=2"
                page = evidence["page"]
                page["text"] = page["text"].replace(url, url + "?v=1" + separator + "p=2")
                self.assertEqual(CHECK(evidence), 1)

    def test_rejects_omitted_page_content(self):
        for marker in ({"truncated": True}, {"unknown_block_count": 1}, {"unknown_block_ids": ["example"]}):
            with self.subTest(marker=marker):
                evidence = example()
                evidence["page"].update(marker)
                with self.assertRaisesRegex(ValueError, "fetch is incomplete"):
                    CHECK(evidence)

    def test_paginated_keys_match_in_any_order(self):
        evidence = example()
        evidence["expected_keys"].append("SPEC-002")
        evidence["row_pages"].insert(0, {
            "results": [{"userDefined:ID": "SPEC-002"}], "has_more": True, "next_cursor": "next",
        })
        self.assertEqual(CHECK(evidence), 2)
        evidence["row_pages"].pop()
        with self.assertRaisesRegex(ValueError, "pagination"):
            CHECK(evidence)

    def test_mismatched_missing_or_duplicate_keys_fail(self):
        for rows in ([], [{"userDefined:ID": "SPEC-002"}], [{}, {}], [{"userDefined:ID": ""}]):
            with self.subTest(rows=rows):
                evidence = example()
                evidence["row_pages"][0]["results"] = rows
                with self.assertRaisesRegex(ValueError, "row key|key property"):
                    CHECK(evidence)
        evidence = example()
        evidence["expected_keys"].append("SPEC-002")
        evidence["row_pages"][0]["results"] *= 2
        with self.assertRaisesRegex(ValueError, "2 rows, 2 expected"):
            CHECK(evidence)
        with self.assertRaisesRegex(ValueError, r"missing keys \['SPEC-002'\].*repeated keys \['SPEC-001'\]"):
            CHECK(evidence)

    def test_confirmed_empty_stage_passes(self):
        evidence = example()
        evidence["expected_keys"] = []
        evidence["row_pages"][0]["results"] = []
        self.assertEqual(CHECK(evidence), 0)

    def test_goal_trace_compares_saved_relation_with_expected_goal_ids(self):
        evidence = metric_example()
        self.assertEqual(CHECK(evidence), 1)
        row = evidence["row_pages"][0]["results"][0]
        row["Goal"] = ["https://example.com/other-row"]
        with self.assertRaisesRegex(ValueError, "METRIC-001 links to different goals"):
            CHECK(evidence)
        row.pop("Goal")
        with self.assertRaisesRegex(ValueError, "no readable goal relation"):
            CHECK(evidence)
        evidence["goal_trace"]["links"]["METRIC-001"] = ["GOAL-002"]
        with self.assertRaisesRegex(ValueError, "defined goal IDs"):
            CHECK(evidence)

    def test_goal_trace_rejects_a_combined_database(self):
        evidence = metric_example()
        # A combined result can present the correct individual keys in two filtered queries.
        evidence["goal_trace"]["goals"].update(
            database_url=evidence["database_url"], data_source_url=evidence["data_source_url"], page=evidence["page"],
        )
        with self.assertRaisesRegex(ValueError, "separate databases"):
            CHECK(evidence)

    def test_api_trace_checks_one_paginated_database_with_retained_rows(self):
        for language in ("en", "ko"):
            with self.subTest(language=language):
                evidence, _, _ = api_example(language)
                self.assertEqual(CHECK(evidence), 11)
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), "-"], input=json.dumps(evidence).encode("utf-8"),
                    capture_output=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr.decode())
                self.assertIn(b"method, path, contract status and parents", result.stdout)
                self.assertIn(b"Retained rows were checked for keys and URLs.", result.stdout)

    def test_api_trace_rejects_bad_tags_or_http_fields(self):
        for ident, field, value in (
            ("API-511", "Tags", []), ("API-511", "Tags", ["Synchronous API"]),
            ("API-511", "Tags", ["Asynchronous request", "Asynchronous request"]),
            ("API-511", "Tags", ["Asynchronous request", "동기 API"]),
            ("IAPI-710", "Tags", ["Asynchronous request"]), ("JOB-613", "Tags", ["Synchronous API"]),
            ("JOB-613", "Tags", "[3]"), ("JOB-613", "Method", "GET"), ("JOB-613", "Path", "/export"),
            ("JOB-613", "Contract status", "Done"), ("API-511", "Path", "/other"),
            ("API-511", "Contract status", "Done"), ("API-511", "Method", "GET"),
        ):
            with self.subTest(ident=ident, field=field, value=value):
                evidence, rows, _ = api_example()
                rows[ident][field] = value
                with self.assertRaisesRegex(ValueError, f"{ident} .*{field}"):
                    CHECK(evidence)
        for ident, field in (("API-511", "Path"), ("JOB-613", "Method"), ("JOB-613", "Tags"),
                             ("JOB-613", "Parent"), ("JOB-613", "url")):
            with self.subTest(ident=ident, missing=field):
                evidence, rows, _ = api_example()
                del rows[ident][field]
                with self.assertRaisesRegex(ValueError, f"{ident} .*{field if field != 'url' else 'URL'}"):
                    CHECK(evidence)

    def test_api_trace_rejects_wrong_missing_or_unreadable_parent(self):
        for parents in ([], ["API-512"], ["API-511", "API-512"], ["API-599"], ["JOB-611"],
                        ["JOB-999"], ["not-a-url"]):
            with self.subTest(parents=parents):
                evidence, rows, _ = api_example()
                rows["JOB-611"]["Parent"] = ["https://example.com/notion/" + parent for parent in parents]
                with self.assertRaisesRegex(ValueError, "JOB-611 Parent"):
                    CHECK(evidence)
        for value in (None, "not json", {}, [1], "[" * 2000 + "]" * 2000):
            with self.subTest(value=value):
                evidence, rows, _ = api_example()
                rows["JOB-611"]["Parent"] = value
                with self.assertRaisesRegex(ValueError, "JOB-611 Parent"):
                    CHECK(evidence)

    def test_api_trace_rejects_invalid_parent_even_if_declared(self):
        for ident, parent, message in (
            ("JOB-611", "JOB-613", "Parent has a cycle"),
            ("JOB-611", "API-510", "Parent needs an asynchronous client API or a job"),
            ("JOB-611", "IAPI-710", "Parent needs an asynchronous client API or a job"),
            ("API-510", "API-511", "API-510 Parent needs"),
            ("IAPI-710", "API-511", "IAPI-710 Parent needs"),
        ):
            with self.subTest(ident=ident, parent=parent):
                evidence, rows, active = api_example()
                active[ident]["parent"] = parent
                rows[ident]["Parent"] = [rows[parent]["url"]]
                with self.assertRaisesRegex(ValueError, message):
                    CHECK(evidence)

    def test_api_trace_requires_distinct_urls_and_complete_expected_roles(self):
        for invalid in ("https://example.com/notion/JOB-612", "file:///report", "https://[", ""):
            with self.subTest(url=invalid):
                evidence, rows, _ = api_example()
                rows["JOB-611"]["url"] = invalid
                with self.assertRaisesRegex(ValueError, r"JOB-61[12] .*URL"):
                    CHECK(evidence)
        mutations = (
            ("active", {"JOB-611": {}}), ("retained", []), ("retained", ["JOB-613", "API-599"]),
            ("retained", ["API-599", "API-599"]), ("language", []), ("properties", {}),
        )
        for field, value in mutations:
            with self.subTest(field=field, value=value):
                evidence, _, _ = api_example()
                evidence["api_trace"][field] = value
                with self.assertRaises(ValueError):
                    CHECK(evidence)
        evidence, _, active = api_example()
        active["IAPI-710"]["tags"] = ["Asynchronous request"]
        with self.assertRaisesRegex(ValueError, "IAPI-710 .*kind"):
            CHECK(evidence)

    def test_rejects_details_below_database_even_with_allowed_outline(self):
        cases = (
            "The full test procedure follows.",
            "## SPEC-001 Export",
            "### Example",
            "| ID | Details |",
            "- SPEC-001 Export every entry",
            "- [SPEC-001] Export every entry",
            "- SPEC-001, export every entry",
            "- <b>SPEC-001</b> Export every entry",
            "- SPEC-001은 보류",
            '- "SPEC-001" Export every entry',
            "- ~~SPEC-001~~ Export every entry",
            "- ## Detailed export procedure",
            "  - A nested detail",
            "- <toggle>Old item details</toggle>",
            '- <mention-page data-url="https://example.com/export">Export</mention-page>',
            "## Checks\n\n- Duplicate heading.",
        )
        for block in cases:
            with self.subTest(block=block):
                evidence = example()
                page = evidence["page"]
                page["text"] = page["text"].replace("\n</content>", "\n\n" + block + "\n</content>")
                with self.assertRaisesRegex(ValueError, "review headings"):
                    CHECK(evidence)

    def test_outline_allows_subjects_shaped_like_ids(self):
        evidence = example()
        page = evidence["page"]
        page["text"] = page["text"].replace(
            "- Export verified in QA.",
            "- UTF-8 is required for exports.\n- GPT-4 is in scope for the next test.",
        )
        self.assertEqual(CHECK(evidence), 1)

    def test_review_outline_allows_titled_links_and_mentions(self):
        links = (
            "[SPEC-001 Export](https://example.com/export)",
            '<mention url="https://example.com/export">SPEC-001 Export</mention>',
            '<mention-page url="https://example.com/export">SPEC-001 Export</mention-page>',
            '<b><mention-database url="https://example.com/export" /></b>',
        )
        for link in links:
            with self.subTest(link=link):
                evidence = example()
                page = evidence["page"]
                page["text"] = page["text"].replace("- Export verified in QA.", "- " + link + " verified in QA.")
                self.assertEqual(CHECK(evidence), 1)


if __name__ == "__main__":
    unittest.main()
