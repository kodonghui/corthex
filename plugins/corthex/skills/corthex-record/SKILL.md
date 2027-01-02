---
name: corthex-record
description: CORTHEX records at any stage. Use when turning meeting notes, a recording transcript or a chat thread into minutes and a decision log (DEC IDs), when recording a decision with the user's exact words and where they said them, when writing a progress record after a unit of work or a handoff when work moves to another session, agent or person, when writing a retrospective after a contest, a demo, a release or an incident, or when finding what was decided earlier and what replaced it.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.52.0"
---

# Records

After release, compare the product brief's measured outcome metrics with their targets in a progress record or retrospective; they are not release-gate verdicts.

Records let a later session, or another person, pick up the work without asking again. Write them where the project says (`records` in `.corthex/project.json`), or else where the profile says (`records` in `~/.corthex/profile.json`). If neither says, ask once and suggest a `docs/records/` folder in the repository. When choosing a decision log, use [its location rules](references/decisions.md) to preserve any existing log.

When recording or summarizing the conversation before a product brief, follow the `corthex` skill's starting conversation reference for the transcript, summary, reference mockups and what the user's words decide.

| Record | Use | Format |
| --- | --- | --- |
| Minutes | After a meeting or a call | [references/minutes.md](references/minutes.md) |
| Decision | When the user decides something | [references/decisions.md](references/decisions.md) |
| Progress | After a unit of work, or when blocked | [references/progress.md](references/progress.md) |
| Handoff | When work moves to another session, agent, account or person, and before a planned compaction | [references/progress.md](references/progress.md#handoff) |
| Retrospective | After a contest, a demo, a release or an incident, when the user wants one | [references/retrospective.md](references/retrospective.md) |

## Event fields

Keep the existing records. For stage boundaries, questions, decisions, approvals, checks, progress and handoffs, append the actual events as they occur by [references/events.md](references/events.md). The bot or worker fills these fields from the evidence; do not add to the user's recording burden. Do not wait for a progress summary to record a prerequisite such as an approval.

## Rules

1. A decision needs the decider's own words, where and when they were said, and what it replaces. An AI recommendation, a read receipt or an edit timestamp is not a decision.
2. Keep the original. Summaries point to the transcript, the thread or the file they came from.
3. Update the existing record for the same work instead of starting a new one. Promote a record as new only when its content changed, not for formatting or moves.
4. When a decision replaces an earlier one, mark the earlier one as replaced and link both ways.
5. Never copy secrets, credentials or private personal material into a record.
6. Do not repeat a report that has nothing new.
7. Write in the field's standard terms, as the `corthex` skill's principle 9 says, and run its `scripts/term-check.py`, by the absolute path in that skill's folder and with every path in single quotes, on a Korean record, handoff or prompt before it goes out. Later sessions copy a record's wording.
8. When a record explains a flow, a structure or a change, generate a checked board-theme image with `corthex-diagram` and keep the JSON with the record.
9. In record prose, summaries, reports, handoffs and titles that serve as names, describe the work, decision or question before giving any trace ID or item, issue or pull request number. Link evidence by document or page title, as in "Confirm the application deadline ([Application guide](https://example.com/application))." Before sending, check that a reader can understand the result or decision even if they skip the IDs. Put any ID the reader needs in parentheses after the description or inside the titled link. Keep exact IDs in trace fields and agent-to-agent details. Preserve the title format of stage-source templates, including headings that start with an ID.

10. Write titles, section names, summaries and answers in natural language, not translationese or an AI stock voice. In Korean, avoid English-style titles ("~의 답", "~의 빈틈", "~에게 드리는", "~하는 것", "왜 ~인가"), overused "~적" and "~를 통해", rhetorical parallelism, exaggerated exclamations and "단순히 ~가 아니라 ~입니다". Use short topic nouns that practitioners use (문제의식, 시장, 경쟁 서비스, 해결 방법, 진행 상황, 질문). Before sending, read against this list as well as the term check in rule 7. Preserve the user's exact decision quotes, actual source titles and required trace IDs.
11. When a record carries a revised stage result, follow the `corthex` skill's `references/writing.md` section on marking revised stage results. Mark changes where they appear in the document and its Notion rows, and verify the marks before reporting.

## Records in Notion

Use one records database per project, one row per record: minutes, decisions, progress, retrospectives, research and reading copies. Its properties are title, kind, stage, status (draft, under discussion, confirmed or replaced), related IDs, source (the repository path), last changed and what changed.

On every row creation or update, set any existing last changed date property to the time of the write, as a datetime with an explicit UTC offset (for example, `2026-01-05T14:20:00+09:00`). Use the profile's or project's time zone, or the user's stated time zone if neither specifies one; ask once if unknown, never assume the host's time zone. With the Notion MCP, set that property's `is_datetime` flag to 1, never a date alone. Apply the same rule to item and stage databases that have such a date property; leave the automatic `Last edited time` to Notion and do not add a custom property just for this rule.

Items followed across several records, such as decisions (DEC) and action items, have their own databases: one row per item, related to the records they came from. For a page created to present one of these databases or any stage result, follow the `corthex` skill's `references/notion-database.md`. Create the inline database first, keep it as the first body block, and write one row per item. Keep only the review outline below it and run the Notion check before reporting the write. When a stage result is stored in a records row, the result database comes first inside that row. Ordinary minutes, progress and study records continue to use their own row formats.

Create a record page only as a row of one of these databases. A table inside an ordinary record becomes an inline database in its place; narrative text stays in the row's body. Use the shared default columns for a new records view and preserve the visible columns in an existing view. Where rows have IDs, use ID order in new views and omit any extra number column.

Write readable names in narrative and in human-facing title and summary fields. If the title is the ID property, keep its exact ID there and use readable names in the body or what-changed field. Use titled Markdown links in the body and in text properties where the writer converts them to clickable links. When writing through the Notion API, use linked rich text (`text.link.url`) in text properties. If the writer only stores the Markdown as literal text, write the source title in the text property and link it in the row body. If the project schema has an evidence URL field, put the URL there. Keep the repository path in the source field. Keep IDs in the related IDs field and in any dedicated trace fields. Use the existing schema.

Read the schema before writing. Find and reuse the existing row by its trace fields or source, even if its title follows an older format; mark rows replaced or removed instead of deleting them. The project's `records.location`, or the profile's `records.hub`, points to the records database. Apply the [decision log location rules](references/decisions.md) before using the profile fallback for decisions.

## Finding past decisions

Search the decision log by DEC ID, by the IDs a decision touches (such as `REQ-012`), and by date. Report the latest decision that is still in force, and say which earlier ones it replaced.

## Work in NEXUS

On a project on the user's NEXUS server, NEXUS is where the user reads every stage, talks about its items and passes its checkpoints: follow [references/nexus-work.md](references/nexus-work.md). With a configured NEXUS server and unknown project status, ask once to put it there. At a session's start ask the hub whether the session can send, and say once, in one line, what is missing for a project that is expected on a NEXUS server. Read the to-do at startup, once daily where work starts or ends, and afresh before each checkpoint request or merge and each turn while a request waits. Prioritize explicit user work. Use claims and verify PR and checkpoint outcomes. Merge a stage's draft of documents and push it before its checkpoint request, and give the stage's NEXUS address whenever you show its work. Continue local work when the hub or token is unavailable. The NEXUS workflow's four local rules hold in every session, also in one without the hub.
