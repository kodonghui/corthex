# Per-slide spec

## Fields

Every slide has the same nine fields, in this order (the first engagement's Korean labels in brackets):

1. **Spoken lines** (가. 대사): the audience question, the full lines the presenter says, the persuasion path (question → evidence → "at our company"), and the evidence for the notes. A slide with nothing said, such as a video that plays with its own sound, says so with `대사: 없음` (or `lines: none`), so that `spec_to_deck.py` marks it silent instead of missing; the planned time goes in the heading, as in `### 2장 · 오프닝 영상 (약 42초)`.
2. **Frame** (나. 화면 틀): the regions of the 1920×1080 stage and what sits in each.
3. **Text placement** (다. 글자 배치): every word on the screen with its size in px at 1920.
4. **Colour and type** (라. 색·글꼴): only colours from the deck's colour table, each with its one meaning.
5. **Motion** (마. 움직임): the steps 0…n, what appears at each, and the PowerPoint still.
6. **Not on this slide** (바. 넣지 않는 것).
7. **To decide** (사. 정할 것): each with a recommendation.
8. **Alternatives** (아. 화면 대안): two or three, the recommended one first, with why.
9. **HTML** (자. HTML 구현): symbols, step attributes, the CSS for its motion.

Screen text is in note form; spoken lines are the presenter's sentences. Notes carry sources, production history and operating hints; the screen never does.

## Evidence

- Every slide's spoken-lines field ends with an evidence line: `근거:` or `Source:` followed by the client's channel and date (meeting transcript of 12/4, mail of 12/6, chat of 12/8) or the working-document tab.
- Our proposals say so: `근거: 우리 제안` (our proposal). A slide whose content is our proposal for schedule, owners or criteria moves to the open-decisions slide as a blank.
- `ax_lint.py slide-spec` flags plan words (rollout, week, first month, owners, criteria, schedule) on a slide without a client source.

## Screen-text checklist

The first engagement's list, checked on every slide:

- No quotation marks around the client's words; the problem line is the presenter's own sentence.
- No line numbers, source rows, "at the 12/4 meeting", "hackathon", "fictional story", "fake data", "example screen", "mock-up", "click the dot": production and operating notes go to the speaker notes.
- No headline numbers for shock (a headcount or a revenue figure as a title); headcount appears only inside the cost formula.
- No model names (the user's decision of 12/7 21:33).
- No real client or staff names on demo slides; the demo customer and its people are virtual.
- The field's standard terms (MCP, skill, checkpoint, connector, verification), each with a one-line plain explanation where it first appears.
- Every number with its basis: "assumption", "price list as of {date}". No invented number shown as a measurement.

## Overrides

When the user changes decisions after the spec was reviewed, add a section at the end ("Ⅷ. 12/10 changes") that states what overrides what, with the user's words and time, and a summary box at the top saying the later section wins. Do not edit the earlier sections silently; the reviewers' trace depends on them.
