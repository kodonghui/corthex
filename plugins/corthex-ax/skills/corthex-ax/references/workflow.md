# AX engagement workflow

The stage map comes from the first engagement: 2026-12-01 to 2026-12-14, a regional office of an IT infrastructure company (about a dozen people in three teams, mostly financial-sector clients), 12 requested tasks, a 30-minute internal presentation given by the client's executive with 5 minutes of questions. Times below are what happened, as examples, not targets.

## 0. Before anything

Create the record places on day one:

- a client row and a project row in the records hub the profile names;
- one retrospective row per phase, kept updated rather than duplicated;
- a working document with numbered tabs. The first engagement's tabs, in order of creation: 1 discussion source, 2 conclusions and detail, 3 quote discussion, 4 reply draft, then 8 form analysis, 10 basic task design, 11 meeting notes, 13 client requirements and how to express them, 14 client feedback, 15 presentation storyboard and per-slide spec, 16 handover and open decisions, 99 agent design study, and a work log.
- Tab names carry their number and keep it when they are copied to another document. When the working document became unreadable from the user's account mid-project (2026-12-09 21:35), the work continued in a new document with the same numbers, and Markdown exports of the tabs in a shared drive folder were the bridge.

## 1. Intake

- Read the mail body and every attachment: PDF pages, presentation slides, spreadsheets. Find where the requests came from; in the first engagement the 12 tasks came from a presentation the client had given months earlier.
- Research the company from public sources and write an "as we understood it" paragraph for the reply to confirm.
- Output feeds stage 2. Gate: none.

## 2. Task discussion

- Voice session, one request at a time: source text, current way of working, discussion, reply wording, questions for the client. Record each item live.
- Collect the common design while going: one shared schema for structured output, caching, human approval before anything leaves the company, scheduled jobs.
- Gate: the user says each reply item's wording is right.

## 3. Quote and reply

- Quote tab on day one; log working hours from the start. Reply in the original thread, drafted by the assistant, sent or scheduled by the user, who then checks the scheduled time.
- Expect a scope question. On day two the client had read the stage-1 price as covering stage 2 too; the third reply answered with prices for all stages, completion criteria in EARS form and split payment.

## 4. Meeting and requirements

- Record and transcribe the meeting; write notes from the transcript, citing its line numbers for numbers and promises.
- Keep the client requirement table current: date, channel, the client's words, what we will do, where it lands in the deck, status. Every later slide cites it.
- Correct our own misstatements in the next mail where they belong. In the first engagement a warranty period was misstated at the meeting and corrected later; it did not belong in the stage-1 delivery mail.

## 5. Task design

Four columns and one pipeline figure per task, drawn with `corthex-diagram`. Delegate with the whole working document as context; independent review.

## 6. Demo packages

One demo skill per business flow, on virtual data, with templates, calculation and verify scripts and regression tests.

## 7. Presentation

Problem statement, then the client's agenda, then spoken lines, then per-slide spec, then the deck's screens. Slides 1–3 are built with the user to fix the standard; the rest is delegated with that standard attached. After checking the screens, polish the lines and get the user's agreement on them against the final screens in `corthex-ax-script-voice`. Make narration last, only from that agreed revision, then check and agree the whole deck.

## 8. Demo recording

Scripted demos are recorded by a worker in the real desktop app on a separate Windows machine; the user films the voice demo on their own computer. For a demo voice-over, lock the edited picture and check the lines against its real cues with the user before making narration; check the final composed version too.

## 9. Delivery and retrospective

A list of what was promised against what exists, an archive with a manifest, an upload checked by hash, the delivery mail draft, the user's drive tidied, the retrospective. Update this package from the retrospective.

## Hand-offs between stages

| From | To | What passes |
| --- | --- | --- |
| 2 Task discussion | 3 Reply | per-request reply wording and numbered questions |
| 4 Requirements | 5, 7 | the requirement table; a slide claim without a row there is a proposal |
| 5 Task design | 6 Demo packages | the flows to demonstrate, inputs, outputs and approval points |
| 5 Task design | 7 Deck | pipeline figures for the demo slides and the appendix |
| 6 Demo packages | 8 Recording | the skill archives, the expected-values table, the input sentences |
| 7 Deck spec | 8 Recording | the scenes each demo slide needs, with cue points |
| 7 Deck and 8 edited recording | script and voice | checked final screen captures or edited picture, lines and real cues; get the user's recorded line agreement before audio, then make narration last |
| 8 Recording | 7 Deck | QA'd MP4s and the cue table |
| all | 9 Delivery | the promised list from the quote, the replies and the meeting |

## Who does what

| Work | User | Coordinator | Workers |
| --- | --- | --- | --- |
| Decisions, client contact, sending | decides, sends | drafts | — |
| Discussion and records | talks | writes | — |
| Slides 1–3 | decides | specifies and builds | — |
| Slides 4–end, deck HTML | reviews in groups of 4–5 slides | hands off, checks | spec writer, then reviewer, then deck builder |
| Task designs | reviews | hands off, checks | spec writer, then reviewer |
| Demo skill packages | — | specifies | builds and rehearses |
| Server recording | signs in | hands off, checks | recorder, then reviewer for video QA |
| Voice demo | films | prepares the script | seeds data, builds the skill, rehearses |
| Drive tidy-up, archive | approves the list | hands off | drive keeper |
| Narration | agrees final screens and lines, then picks the voice and accepts playback | records the agreement and makes narration last | — |

## The first engagement in time

| When (KST) | What |
| --- | --- |
| 12/1–12/2 | 12 requests discussed, quote, three replies, an 11-slide sample deck |
| 12/4 14:00 | meeting at the client; transcribed, notes written on 12/6 |
| 12/3–12/8 | demo skills built (sales quote and purchase order, kickoff notice and delivery confirmation, inspection report) on a virtual bank client, 22 dummy templates and 1,071 rows |
| 12/7 | mid-point deck delivered |
| 12/8 | client feedback by mail and chat: merge decks, cover, agenda, opening video, a security-safe technical slide, three benefits as the agenda |
| 12/9 21:32–22:45 | opening video: sound decided, one scene generated, the user's final cut |
| 12/9 22:58 | per-slide spec format fixed ("앞으로 계속 그렇게 자세하게 적어") |
| 12/9 23:05–23:27 | three delegations started within 22 minutes: server recording setup, task designs ④–⑫, slides 4–end spec then deck |
| 12/10 00:52 | 34-slide deck published (188 captures, 0 console errors, 0 overflow, 0 banned phrases) |
| 12/10 01:02 | recording environment passed its independent re-verification |
| 12/10 02:09–02:36 | voice demo prepared: 25 seed mails, a weekly-report skill, a script, two rehearsals |
| 12/10 02:56 | three demo videos passed final QA (3,869 frames decoded) |
| 12/10 03:13 | the user: "어 전반적으로 좀 마음에 든다." |
