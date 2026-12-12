# Lessons from the example engagement

Each row gives a fictional example and the rule it illustrates. The lint checks cover the marked rows.

| When (KST) | What happened | The user's words | Rule now |
| --- | --- | --- | --- |
| 9/10 | The last bot report was read out as the current state | — | Open the live artefact before any status answer, give its time, or say "as of the last report" (*lint: status*) |
| 9/10 | A finished appendix design was reported as not done | — | Same |
| 9/10 | A rollout order, weekly schedule and criteria the client never stated were on two slides | — | A plan, schedule, owner or criterion on a slide cites the client's words; ours go to the open-decisions slide as blanks (*lint: slide-spec*) |
| 9/9 22:5x | The problem slide opened with headcount and revenue | — | Problem statement in one plain sentence |
| 9/9 | One slide had two headings in the record | — | One heading per slide |
| 9/10 | A slide titled "real script" made the package look like two files | — | Show the real file tree; title "…패키지를 열어 보면" |
| 9/10 | Automatic reveal jumped in without easing | — | Easing and a highlight on every reveal |
| 9/10 | No in-slide motion at all on the user's computer, whose Windows animations were off: the deck showed every slide whole under `prefers-reduced-motion` | — | The build runs whatever the OS setting; under reduce-motion only movement is dropped; M switches automatic and manual (*lint: deck*) |
| 9/10 | The delivery mail mentioned a next-stage warranty | — | The delivery mail covers this stage only (*lint: delivery-mail*) |
| 9/10 | The recording bot paused after a re-login to ask about connectors that were already connected | — | Workers stop only for sign-in, payment, external sending, merging |
| 9/9 | The demo list was written wrongly in the record | — | Copy lists from the storyboard, not from memory |
| 9/9 | The opening video's snap sound missed the visual twice | — | Measure the audio peak and put the frame on it (v3 aligned to the peak at 4.70 s) |
| 9/9 | The working document became unreadable from the user's account; a voice session said it had opened | — | Keep Markdown exports in a drive folder; continue in a new document with the same tab numbers; say "not opened" when it did not open |
| 9/2 | The quote was settled at the last minute; a scheduled mail went at another time | — | Quote tab on day one; check the scheduled time after scheduling |
| 9/2 | Whether the reply had promised a number of demos was answered from memory, wrongly | — | Read the sent mail before saying what was promised |
| repeated | Short voice answers without an object ("그래", "아예 빼") | — | Offer the concrete wording first, then restate the action in one line before doing it |

## Patterns that repeated

- **Asserting without checking**: the scope of a published price explained wrongly on 9/2, then the status reports on 9/10. Same root.
- **Applying an instruction in the wrong place**: on 9/2 a per-task review section went to the wrong part of the mail; on 9/10 the client's "benefit of execution" was read as a schedule to invent.
- **Short voice answers**: "그거 넣어" could mean "put it on the slide" or "explain it"; ask once with the concrete wording.
