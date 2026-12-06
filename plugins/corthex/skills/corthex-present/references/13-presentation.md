# Stage 13 · Presentation

| Slot | This stage |
| --- | --- |
| Inputs | The records and decision log, test results, the working product or a demo recording, and the audience and time limit from the user |
| Outputs | `script.md`, by default `docs/13-presentation/script.md`, and a scene table: one SCENE per row with what is shown, the narration and the time |
| Human view | On a project on NEXUS, by default NEXUS's list of the scenes beside the slides; otherwise by default slides built from the scene table, or a video editor for a demo video, as set in `human`. See Slides below |
| Sync | Slides and video follow the scene table. Change the table first, then the slides |
| Human checkpoints | The script is approved, then one rehearsal at full length |
| Trace IDs | SCENE-001… |

## Steps

1. Ask for the audience, the time limit and the one thing they should remember.
2. Draft the story from the records: problem, users, what was built, evidence, what comes next.
3. Turn the story into scenes, each with one message, one thing on screen and a time.
4. Build the slides or the video from the scene table (see Slides below).
5. For a live demo, freeze a rehearsal script with exact actions, data, expected results and duration. Record a matching successful run on the rehearsed revision as a local backup; test playback and switching to it during rehearsal. Do not use production secrets or customer data. If a recording cannot be made, record the fallback and its untested risk.

## Checks

- The total time fits the limit.
- Every claim traces to a record, a test result or the demo.
- Each scene has one message.
- Every scene is in the slides, in the table's order.
- Narration and on-screen material complement one another rather than repeating the same full sentences; keep accessible captions, short labels, exact quotations and necessary technical text. See the [redundancy principle](https://doi.org/10.1017/CBO9781139547369.015).
- A live demo has a rehearsed script and a playable backup recording, or a named fallback and limitation.

## Slides

Build the slides from the scene table, never the other way round: each scene becomes one slide or more, in the table's order, with its ID and narration in the speaker notes where the tool has them.

- In Claude Code, where artifacts are available, `/slides <brief>` makes the deck as a Claude Slides artifact; give it the scene table as the brief. The deck downloads as PPTX or PDF. Claude Design makes decks too, with the same exports.
- In any other host, such as Codex, write the deck as Markdown for Marp, by default `docs/13-presentation/slides.md`, and convert it with `npx @marp-team/marp-cli@latest slides.md`, which writes HTML; add `--pdf` or `--pptx` for those. Marp needs Node.js 18 or later, and PDF and PPTX also need Chrome, Edge or Firefox. Its PPTX slides are images; `--pptx-editable` makes editable ones, but it is experimental and needs LibreOffice.
- When the scene table changes, change the slides after it.
- While a speaker explains a diagram, show the diagram and key terms, not a second copy of the narrated paragraph; never remove captions needed when sound is off.

## Output template

```markdown
| ID | Message | On screen | Narration | Time |
| --- | --- | --- | --- | --- |
| SCENE-001 | Ordering takes three taps | Demo of FL-001 | "..." | 0:40 |
```
