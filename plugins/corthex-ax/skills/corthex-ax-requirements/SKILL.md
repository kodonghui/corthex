---
name: corthex-ax-requirements
description: Stage 4 of a CORTHEX AX engagement. Use when turning a client meeting recording or transcript into notes, extracting the numbers, dates and promises with their line numbers, and keeping the client requirement table that every later slide cites, including correcting our own misstatements in the right mail.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.2.0"
---

# AX meeting and requirements

Stage 4 of `corthex-ax`. Minutes and decisions follow `corthex-record`; this skill adds the client requirement table and the transcript check.

## Steps

1. Record the meeting with the client's consent and transcribe it (the example engagement used Tiro). Keep the transcript file with line numbers.
2. Run [scripts/transcript_quotes.py](scripts/transcript_quotes.py) on it. It lists candidate lines with a number, a date, an amount or a promise ("하겠", "보내겠", "다섯 장", "will", "by Friday") with their line numbers. The patterns miss some ways of saying these, so read the transcript too. Review the list with the user; each kept line goes into the notes with its line number.
3. Write the notes tab from the transcript ([references/requirements.md](references/requirements.md)): decisions, numbers and promises with line numbers; what the client asked to see; what we said that was wrong.
4. Add or update rows in the client requirement table ([assets/client-requirements.md](assets/client-requirements.md)) from the meeting, mails and chat. Quote the client's words; keep our reading in its own column.
5. Correct our own misstatements in the next mail where they belong, not in a mail of another stage.
6. Gate: the user approves the table.

```bash
python3 '<skill>/scripts/transcript_quotes.py' transcript.txt > quotes.md
python3 '<skill>/scripts/transcript_quotes.py' transcript.txt --speaker '고객' --json
```

## Hand-off

To stage 5 and stage 7: the requirement table. A slide claim without a row in it is our proposal, and `corthex-ax`'s rule 2 sends it to the open-decisions slide.
