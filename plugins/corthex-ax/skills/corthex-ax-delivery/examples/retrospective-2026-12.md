# Retrospective: the first AX engagement (December 2026), shortened

The full record is the user's own retrospective row. Here the client is "the client", its executive "the client executive", and the user "the user"; the user's quoted words are kept where they decided or corrected something.

## Ⅰ. Conclusion

### 1. Results (12/10 03:18)

| Deliverable | State |
| --- | --- |
| Interactive HTML deck | 34 slides (20 + appendix); late changes from the user's voice decisions being applied |
| Opening video | done, 42.2 s, final edit by the user |
| Demo videos for the quote-to-order, kickoff-and-delivery and inspection flows | done, recorded in the real desktop app on a server Windows machine; 44.3 s, 40.3 s, 44.4 s; passed an independent review on the third round |
| Voice demo (the weekly report by talking) | filmed by the user on their own computer; being edited |
| Task designs ④–⑫ and the inspection report | done: four columns, 13 pipeline figures; 43 review findings, 40 applied, 3 partly |
| Mail to the client executive | draft in the original thread; folder name and link left blank |
| Archive and upload | in progress; the list is reported before upload |
| The user's drive | tidied: 31 items moved, none deleted |
| PowerPoint copy, narration | remaining; narration last |

### 2. The way of working

- The problem statement first ("why change"), then the agenda, then spoken lines per slide, then the screen spec per slide, then the build.
- The user talks by voice; the chat side writes decisions into the working document as they are made.
- Once slides 1–3 set the standard, the rest went to workers in parallel: spec and deck, task designs, recording machine. Opus for design, a different model at maximum effort for review.
- Demos in the real app on virtual data; the user sends everything that leaves.

### 3. What went well

- Spoken lines first, and the same depth on every slide: after "앞으로 계속 그렇게 자세하게 적어" (22:58) every slide had the same fields; workers got slides 1–3 as the sample.
- The story followed the client's own words: the client executive's chat of 12/8 named three gains (technical, executing, discussing), which became the agenda.
- Parallel delegation: three workers started between 23:08 and 23:27, each with the working document's tabs exported as Markdown.
- Independent review found real problems: 62 findings on the deck spec (52 applied), 43 on the task designs (40), 14 on the voice-demo package (all), and frame-level masking defects in the videos.
- The real app: skills and connectors ran on virtual data and saved real spreadsheets and documents.
- Risky tools were blocked: send, reply, forward and delete in mail; share and trash in the drive. Demo mail moved only within the user's own mailbox.

### 4. What fell short

- **Reporting without looking.** Asked "어디까지 됐니?" (00:57), the coordinator repeated the last report; the user asked whether it had just checked, and said to go and look. At 03:04 finished appendix designs were reported as not done.
- **Plans the client never stated.** A rollout slide (first month, one person per team, weekly schedule) and three discussion items were our reading of "the executing gain", presented as if decided. The user caught it at 01:14: the slide was deleted and the discussion slide cut to one blank.
- **Motion.** Steps appeared abruptly without easing (01:36), then not at all on the user's computer, because the deck followed the OS reduce-motion setting (03:11).
- **A title that misled.** "The real script" made the package look like one skill and a check; it became "opening the quote package" with the file tree.
- **The next stage in the delivery mail.** A warranty paragraph went into the stage-1 mail; the user: "메일에 그냥 그런 얘기 적지 마" (03:10).
- **A worker stopped for nothing.** After the user signed in again, the recording worker stopped to "confirm the new account's connection", which was already connected.

### 5. What to change (each became a rule)

| Change | Where now |
| --- | --- |
| Open the live thing before reporting; otherwise say "as of the last report" | `corthex-ax` rule 1; `ax_lint.py status` |
| A source column per slide; proposals go to the open-decisions slide | rule 2; `ax_lint.py slide-spec` |
| The build runs whatever the OS setting; only movement drops under reduce-motion; M switches | rule 7; the deck template; `ax_lint.py deck` |
| The delivery mail covers this stage only | rule 8; `ax_lint.py delivery-mail` |
| Briefs name the only stops: sign-in, payment, external sending, merging | rule 10; the brief template |
| Package the workflow from the start | this plugin |

## Ⅱ. Timeline highlights (12/9–12/10)

| Time | Work |
| --- | --- |
| 12/9 22:58 | the per-slide spec format fixed |
| 23:05–23:27 | recording machine, task designs, spec and deck delegated |
| 12/10 00:41 | spec draft (1,888 lines) |
| 00:52 | deck published: 34 slides, 188 captures at three widths |
| 01:02 | recording machine done and re-checked |
| 01:08–01:22 | MCP slide added; rollout slide deleted; package slide rebuilt |
| 02:09–02:36 | 25 demo mails within the user's mailbox; two rehearsals of the voice demo |
| 02:56 | the three demo videos pass the third review |
| 03:11–03:13 | motion fixed to run whatever the OS setting; "어 전반적으로 좀 마음에 든다." |
| 03:18 | this retrospective and the workflow package requested |
