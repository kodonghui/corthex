#!/usr/bin/env python3
"""Check saved Notion page and row-query evidence without contacting Notion."""

import argparse
import json
import re
import sys
from collections import Counter
from html import unescape
from pathlib import Path


SECTIONS = ("Questions", "Decisions", "Rules", "Discrepancies", "Checks")
BODY = re.compile(r"^<content>\n(.*?)\n</content>\n</page>\s*\Z", re.MULTILINE | re.DOTALL)
ATTRIBUTE = re.compile(r' ([a-z][a-z0-9-]*)="([^"<>\n]*)"')
DATABASE = re.compile(r"<database((?:" + ATTRIBUTE.pattern + r")+)>[^<]*</database>(?=\n|$)")
NESTED_BLOCK = re.compile(r"^(?:#{1,6}\s|[>+*\-]\s|`{3,}|~{3,}|!\[|\||\d+[.)]\s|<)")
INLINE_STYLE = re.compile(r"</?(?:span|b|i|s|u)\b[^<>]*>")
TITLED_LINK = re.compile(r"^\[[^\]\n]+\]\(")
NOTION_MENTION = re.compile(r"^<mention(?:-page|-database)?(\s[^<>]*)>")
LEADING_TRACE_ID = re.compile(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[0-9]{1,6}(?![A-Za-z0-9_-])")
EMPTY_BLOCK = re.compile(r"<(?:p|empty-block)\s*/>")


def check_outline(text, translations, keys):
    if not isinstance(translations, dict) or translations.keys() - set(SECTIONS):
        raise ValueError("outline_headings must map review sections to their translated labels")
    labels = [translations.get(name, name) for name in SECTIONS]
    if any(not isinstance(label, str) or not label.strip() or "\n" in label for label in labels):
        raise ValueError("outline headings must be nonempty single lines")
    if len(set(labels)) != len(labels):
        raise ValueError("outline headings must be distinct")

    seen = set()
    for number, raw in enumerate(text.strip("\n").splitlines(), 1):
        line = raw.rstrip()
        if not line or EMPTY_BLOCK.fullmatch(line):
            continue
        if line.startswith("## ") and line[3:] in labels and line[3:] not in seen:
            seen.add(line[3:])
            continue
        if seen and line.startswith("- "):
            bullet = INLINE_STYLE.sub("", line[2:]).strip()
            mention = NOTION_MENTION.match(bullet)
            if TITLED_LINK.match(bullet) or (mention and dict(ATTRIBUTE.findall(mention[1])).get("url")):
                continue
            first_word = re.split(r"\s+", bullet, maxsplit=1)[0].strip("`*_[]():,.;~\"'“”‘’")
            trace_id = LEADING_TRACE_ID.match(first_word)
            key = trace_id[0] if trace_id else first_word
            if (bullet and not NESTED_BLOCK.match(bullet)
                    and first_word not in keys and key not in keys):
                continue
        raise ValueError("keep only review headings and short review bullets below the database (line {})".format(number))


def check_page(page, database_url, data_source_url):
    if not isinstance(page, dict) or not isinstance(page.get("metadata"), dict):
        raise ValueError("page must be the Notion fetch JSON payload")
    metadata = page["metadata"]
    if metadata.get("type") != "page" or not isinstance(page.get("text"), str):
        raise ValueError("page fetch must contain the saved page body")
    for fields in (page, metadata):
        if any(fields.get(key) for key in ("truncated", "unknown_block_count", "unknown_block_ids")):
            raise ValueError("page fetch is incomplete")
    body = BODY.search(page["text"].replace("\r\n", "\n"))
    if not body:
        raise ValueError("page fetch has no complete content block")
    content = body[1].lstrip("\n")
    database = DATABASE.match(content)
    if not database:
        raise ValueError("the stage database is missing or is not the first block")
    attributes = {key: unescape(value) for key, value in ATTRIBUTE.findall(database[1])}
    if (attributes.get("inline") != "true" or attributes.get("url") != unescape(database_url)
            or attributes.get("data-source-url") != unescape(data_source_url)):
        raise ValueError("the first block must be the intended inline database and data source")
    return content[database.end():]


def check_rows(pages, key_property):
    if not isinstance(pages, list) or not pages:
        raise ValueError("row_pages must contain every page of the row query")
    rows = []
    cursors = set()
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or not isinstance(page.get("results"), list):
            raise ValueError("each row page must contain a results list")
        has_more = index < len(pages) - 1
        if page.get("has_more") is not has_more:
            raise ValueError("row pagination is incomplete or out of order")
        cursor = page.get("next_cursor")
        if has_more:
            if not isinstance(cursor, str) or not cursor or cursor in cursors:
                raise ValueError("each continued row page needs a distinct cursor")
            cursors.add(cursor)
        elif cursor is not None:
            raise ValueError("the final row page must have no next cursor")
        for row in page["results"]:
            key = row.get(key_property) if isinstance(row, dict) else None
            if not isinstance(key, str) or not key.strip():
                raise ValueError("each row must have a nonempty key property")
            rows.append(row)
    return rows


def check_collection(evidence):
    if not isinstance(evidence, dict):
        raise ValueError("evidence must be a JSON object")
    for field in ("database_url", "data_source_url", "key_property"):
        if not isinstance(evidence.get(field), str) or not evidence[field].strip():
            raise ValueError(field + " must be a nonempty string")
    expected = evidence.get("expected_keys")
    if not isinstance(expected, list) or any(not isinstance(key, str) or not key.strip() for key in expected):
        raise ValueError("expected_keys must contain the source item's nonempty keys")
    expected_set = set(expected)
    if len(expected_set) != len(expected):
        raise ValueError("source item keys must be unique")

    outline = check_page(evidence.get("page"), evidence["database_url"], evidence["data_source_url"])
    rows = check_rows(evidence.get("row_pages"), evidence["key_property"])
    counts = Counter(row[evidence["key_property"]] for row in rows)
    if len(rows) != len(expected) or counts.keys() != expected_set:
        missing = sorted(expected_set - counts.keys())
        unexpected = sorted(counts.keys() - expected_set)
        duplicate = sorted(key for key, count in counts.items() if count > 1)
        raise ValueError(
            "row keys differ from the source ({} rows, {} expected). "
            "Sample of missing keys {}, unexpected keys {}, repeated keys {}.".format(
                len(rows), len(expected), missing[:5], unexpected[:5], duplicate[:5]
            )
        )
    check_outline(outline, evidence.get("outline_headings", {}), expected_set)
    return rows


def check_goal_trace(evidence, metrics):
    trace = evidence["goal_trace"]
    if not isinstance(trace, dict) or not isinstance(trace.get("links"), dict):
        raise ValueError("goal_trace must include goals evidence and expected goal links")
    relation = trace.get("relation_property")
    if not isinstance(relation, str) or not relation.strip():
        raise ValueError("goal_trace must name the metric's goal relation property")
    goals = trace.get("goals")
    goal_rows = check_collection(goals)
    if any(evidence[field] == goals[field] for field in ("database_url", "data_source_url")):
        raise ValueError("goals and metrics must have separate databases and data sources")
    urls = {}
    for row in goal_rows:
        url = row.get("url")
        if not isinstance(url, str) or not url.strip():
            raise ValueError("each goal row needs its query result URL")
        urls[row[goals["key_property"]]] = url
    if len(set(urls.values())) != len(urls):
        raise ValueError("each goal must have a distinct row URL")

    key = evidence["key_property"]
    links = trace["links"]
    if links.keys() != {row[key] for row in metrics}:
        raise ValueError("give expected goal links for every metric ID")
    for row in metrics:
        targets = links[row[key]]
        if (not isinstance(targets, list) or not targets
                or any(not isinstance(target, str) or target not in urls for target in targets)):
            raise ValueError("each metric must name one or more defined goal IDs")
        try:
            value = row.get(relation)
            actual = json.loads(value) if isinstance(value, str) else value
        except ValueError:
            actual = None
        if not isinstance(actual, list) or not all(isinstance(url, str) for url in actual):
            raise ValueError("metric {} has no readable goal relation".format(row[key]))
        intended = {urls[target] for target in targets}
        if set(actual) != intended or len(actual) != len(intended):
            raise ValueError("metric {} links to different goals from the source".format(row[key]))


def check(evidence):
    rows = check_collection(evidence)
    if "goal_trace" in evidence:
        check_goal_trace(evidence, rows)
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", help="JSON file, or - for standard input")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read() if args.evidence == "-" else Path(args.evidence).read_bytes()
        evidence = json.loads(raw.decode("utf-8-sig"))
        count = check(evidence)
    except (OSError, ValueError) as error:
        print("Notion check failed: {}".format(error), file=sys.stderr)
        return 1
    message = "Notion check passed: inline database first, {0}/{0} rows match, review outline has the required structure.".format(count)
    if "goal_trace" in evidence:
        message += " The goals database passed the same checks and metric relations match."
    print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
