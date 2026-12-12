---
name: corthex-ax-intake
description: Stages 1 to 3 of a CORTHEX AX engagement. Use when reading a client's AX request and attachments, discussing each requested task with the user, writing the quote, or drafting the reply mail in the client's original thread, including answers to scope, completion-criteria and payment questions.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.2.1"
---

# AX intake, discussion, quote and reply

Stages 1 to 3 of `corthex-ax`. Apply its rules and the `corthex` principles. Write in the profile's language; the templates' labels are English and translate as the examples show.

## Stage 1: intake

1. Open the mail body and every attachment; count PDF pages and slides so nothing is skipped. Follow [references/intake.md](references/intake.md).
2. Find where the requests came from and link them.
3. Research the company from public sources, cite them, and write the "as we understood it" paragraph.
4. Create the record places of `corthex-ax` section 5 and the quote tab ([assets/intake-checklist.md](assets/intake-checklist.md)).

## Stage 2: task discussion

1. One request at a time, in the user's voice session if they use one: source text, current way of working, discussion, reply wording, questions ([assets/task-discussion.md](assets/task-discussion.md); [references/task-discussion.md](references/task-discussion.md)).
2. Record each decision as it is made with the user's words and the time (`corthex-record`).
3. Before asking about a short answer without an object, offer the concrete wording and restate the action in one line.
4. Gate: the user says the wording of each reply item is right.

## Stage 3: quote and reply

1. Build the quote with [scripts/quote_calc.py](scripts/quote_calc.py) from a JSON of items ([references/estimate.md](references/estimate.md)). Show the reference price first, then the offer. State what is not included.
2. Draft the reply in the client's original thread with [assets/reply-mail.md](assets/reply-mail.md) and [references/reply-mail.md](references/reply-mail.md). Questions go last, numbered, so the answers come back together.
3. Before saying what an earlier mail promised, open the sent mail.
4. The user sends or schedules. After scheduling, check the scheduled time in the mail app.
5. Gate: the user approves the quote and the reply.

```bash
python3 '<skill>/scripts/quote_calc.py' items.json            # Markdown table
python3 '<skill>/scripts/quote_calc.py' items.json --json     # numbers for a tab
```

## Hand-off

To stage 4 (`corthex-ax-requirements`): the reply as sent, the numbered questions and the per-task wording. The scope and completion criteria in the reply bound what the deck may promise.
