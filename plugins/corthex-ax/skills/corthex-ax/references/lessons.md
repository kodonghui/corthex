# Lessons from the first engagement

Each row is a record from the retrospective of 2026-12-10, with the user's words where they were spoken. "Rule now" is what this package does about it; `ax_lint.py` checks the rows marked *lint*.

| When (KST) | What happened | The user's words | Rule now |
| --- | --- | --- | --- |
| 12/10 00:57 | The last bot report was read out as the current state | "그러니까 지금 방금 확인한 거야?" "네가 직접 가서 봐." | Open the live artefact before any status answer, give its time, or say "as of the last report" (*lint: status*) |
| 12/10 03:04 | A finished appendix design was reported as not done | "제대로 알아봐." | Same |
| 12/10 01:14–01:18 | A rollout order, weekly schedule and criteria the client never stated were on two slides | "도입 순서를 말씀하신 적 없으면 이거 이 장 자체를 빼고" | A plan, schedule, owner or criterion on a slide cites the client's words; ours go to the open-decisions slide as blanks (*lint: slide-spec*) |
| 12/9 22:5x | The problem slide opened with headcount and revenue | "문제 의식이라는 좋은 말이 있단다." | Problem statement in one plain sentence |
| 12/9 | One slide had two headings in the record | — | One heading per slide |
| 12/10 01:20 | A slide titled "real script" made the package look like two files | "그냥 파일 시스템 트리를 여기다가 그려주면 안 되나?" | Show the real file tree; title "…패키지를 열어 보면" |
| 12/10 01:36 | Automatic reveal jumped in without easing | "무슨 효과가 아니라 그냥 벅벅벅 이렇게 뜨네?" | Easing and a highlight on every reveal |
| 12/10 03:11–03:13 | No in-slide motion at all on the user's computer, whose Windows animations were off: the deck showed every slide whole under `prefers-reduced-motion` | "내 컴퓨터 환경이랑 상관없이 그냥 그 되게 해 주라" | The build runs whatever the OS setting; under reduce-motion only movement is dropped; M switches automatic and manual (*lint: deck*) |
| 12/10 03:10 | The delivery mail mentioned a next-stage warranty | "메일에 그냥 그런 얘기 적지 마." | The delivery mail covers this stage only (*lint: delivery-mail*) |
| 12/10 00:59 | The recording bot paused after a re-login to ask about connectors that were already connected | "뭔 개소리야?" | Workers stop only for sign-in, payment, external sending, merging |
| 12/9 22:46 | The demo list was written wrongly in the record | — | Copy lists from the storyboard, not from memory |
| 12/9 22:12–22:16 | The opening video's snap sound missed the visual twice | — | Measure the audio peak and put the frame on it (v3 aligned to the peak at 4.70 s) |
| 12/9 21:35 | The working document became unreadable from the user's account; a voice session said it had opened | — | Keep Markdown exports in a drive folder; continue in a new document with the same tab numbers; say "not opened" when it did not open |
| 12/2 | The quote was settled at the last minute; a scheduled mail went at another time | — | Quote tab on day one; check the scheduled time after scheduling |
| 12/2 | Whether the reply had promised a number of demos was answered from memory, wrongly | — | Read the sent mail before saying what was promised |
| repeated | Short voice answers without an object ("그래", "아예 빼") | — | Offer the concrete wording first, then restate the action in one line before doing it |

## Patterns that repeated

- **Asserting without checking**: the scope of a published price explained wrongly on 12/2, then the status reports on 12/10. Same root.
- **Applying an instruction in the wrong place**: on 12/2 a per-task review section went to the wrong part of the mail; on 12/10 the client's "benefit of execution" was read as a schedule to invent.
- **Short voice answers**: "그거 넣어" could mean "put it on the slide" or "explain it"; ask once with the concrete wording.
