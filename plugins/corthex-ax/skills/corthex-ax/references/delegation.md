# Delegation and independent review

## When

Delegate after the user and the coordinator have fixed the standard: the problem statement, the agenda, the spec and HTML of slides 1–3, and the colours. Before that, workers produce generic slides.

## How

- Start each new piece of work as a new task in the orchestration tool (in Orca, `start_task` with the agent, model and effort), not as a follow-up in an old chat. Follow-ups to the same work go to the same chat; quick questions go to the bot's home chat.
- Models in the example engagement: specs, task designs and recording by Claude Opus (`high` for specs and designs, `medium` for GUI recording); independent review by a separate Codex worker on `gpt-6.2-sol` with effort `max`; the deck HTML by a GPT worker from the reviewed spec. Research workers ran on one named model only; when it hit its limit, they stopped instead of substituting.
- Run independent work in parallel. In the example engagement, server recording setup (23:05), task designs ④–⑫ (23:12) and slides 4–end spec then deck (23:27) started within 22 minutes of each other.
- Begin each brief with the `corthex` worker rules line, as the `corthex` skill says.

## What every brief contains

Use [the brief template](../assets/orca-task.md).

1. The goal in one or two sentences, and who will use the result.
2. Context files. Export the working-document tabs as Markdown into one shared folder and list them by number and title; attach the standard samples (slides 1–3 spec and HTML) and the client requirement table.
3. Output: exact files, where they go, the format. Keep an artifact link stable across versions.
4. Review: an independent worker on a different model; a reflection table with applied, partly applied or not applied and a reason for each.
5. Limits: virtual data only; no external sending; the user signs in; stop for sign-in, payment, external sending, merging or the user's recorded final-line agreement before narration; continue independent work while the coordinator obtains that agreement; never delete, move to trash only after approval.
6. Report: the receipt (engine, model, effort), what was checked and what was not, links.
7. Deadline with time zone.

## After handing off

- Confirm that the worker started on the requested model (its receipt), not only that the message was delivered.
- When the user asks for status, read the latest reply and open the artefact before answering; never pass on an old report as current.
- Reply chat IDs can come back ambiguous; keep the original message ID and find replies by thread.
- Pass the user's corrections to the same chat, quoting the user's words and time.

## Review results in the example engagement

| Work | Findings | Applied | Partly | Not applied |
| --- | --- | --- | --- | --- |
| Slides 4–end spec | 62 | 52 | — | 10, with reasons |
| Task designs ④–⑫ and the inspection report | 43 | 40 | 3 | 0 |
| Voice demo package | High 5, Medium 6, Low 3 | all | — | — |
| Demo videos | v1 fail (model name visible 3 frames, a public legal name, cue mismatch); v2 fail (171 frames, a watermark stroke); v3 pass | — | — | — |

The reviewer caught things the author's own checks had passed, three rounds in a row for the videos. Plan for at least one revision round.
