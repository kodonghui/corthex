---
name: corthex-ax-deck
description: Stage 7 of a CORTHEX AX engagement. Use when building the presentation a client's executive gives to their own staff about applying AI to their work - the problem statement, the audience-question ladder, the agenda, spoken lines for every slide, the per-slide spec, the interactive HTML deck with step reveals and demo videos, and its PowerPoint copy - and when checking the deck before it goes out.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.2.0"
---

# AX presentation deck

Stage 7 of `corthex-ax`. The deck is the client's own talk: a client executive presents it to their staff. It follows `corthex-present` for the story, SCENE table and rehearsal, and `corthex-uxui` for screens and their checks; this skill adds what an AX talk needs.

## Order of work

1. **Problem statement.** One plain sentence the presenter would say, agreed with the user before anything else. The first engagement's: "똑같은 일 몇 번씩 하지 말자" (let's stop doing the same work several times). No headcount or revenue as the opener.
2. **Audience-question ladder.** One row per slide: the question in the audience's head, this slide's answer, the question it leaves for the next ([references/story.md](references/story.md)).
3. **Agenda and slides 1–3.** Cover, opening, agenda: spoken lines, screen, motion. The user approves slides 1–3 before the rest is written; they set the standard for depth.
4. **Spoken lines for every slide**, then the screen spec for every slide in the nine fields of [assets/slide-spec.md](assets/slide-spec.md) ([references/slide-spec.md](references/slide-spec.md)). Every slide gets the same depth. Write spoken lines at about 300 Korean syllables a minute.
5. **Evidence column.** A slide that states a schedule, rollout, owners or criteria cites the client's words with date and place. Our proposals go to the open-decisions slide as blanks. Run `ax_lint.py slide-spec` from `corthex-ax`.
6. **Independent review** of the spec by a worker other than the author; answer with a reflection table. Later decisions by the user go into a section that overrides earlier ones, not into silent edits.
7. **Build** from [assets/deck-template.html](assets/deck-template.html), or [scripts/spec_to_deck.py](scripts/spec_to_deck.py) for a first skeleton from the spec (planned times as `data-time`, spoken lines in `.talk-script` apart from sources, silent and missing lines marked) ([references/deck-engineering.md](references/deck-engineering.md)).
8. **Check** with [scripts/deck_check.py](scripts/deck_check.py), `ax_lint.py deck`, and `corthex-uxui`'s page and interaction checks at 1920, 1536 and 1366 wide; look at every capture.
9. **Per-screen line check.** Hand the checked final captures, including the relevant beats and the spoken lines, to `corthex-ax-script-voice` for polishing, timing and the user's recorded agreement against the final screens. Complete that check before any narration audio; keep the fixed deck template. If a demo picture changes, check its affected lines again.
10. **PowerPoint copy** with [scripts/export_pptx.py](scripts/export_pptx.py) from the final-state captures and the agreed speaker notes, when the client asks for one.
11. Gate: the user approves slides 1–3, then the final screens with their polished lines before narration, then the whole deck.

```bash
python3 '<skill>/scripts/spec_to_deck.py' spec.md --out deck/index.html
python3 '<skill>/scripts/deck_check.py' deck/index.html --notes-required
python3 '<skill>/scripts/export_pptx.py' shots/ --notes-from-deck deck/index.html --out deck.pptx
```

## Motion and the screen-work rule

`corthex-uxui` and `corthex-present` say to support reduced motion. A presentation deck is a case of its own: in the first engagement the presenting computer had Windows animations off, the deck showed every slide whole, and the talk lost its build. The user's decision (12/10 03:11): the step-by-step build runs whatever the OS setting is; under the reduce-motion setting only movement (rising, scaling) is dropped, while fading, the blur clearing, order, glows and line drawing stay; the presenter switches automatic and manual reveal with M. This keeps the accessibility intent (no movement for those who ask) and the talk's structure. The deck template implements it, and `ax_lint.py deck` flags a deck whose build depends on the setting.

## Example

[examples/slides-01-04.md](examples/slides-01-04.md) has the first engagement's slides 1 to 4 (cover, opening, agenda, problem) as spoken lines and spec, and [examples/slide-mcp.md](examples/slide-mcp.md) its MCP slide, anonymized.

## Hand-off

- From stage 5: one pipeline figure per demo slide (left 45%) and per task for the appendix.
- From stage 6: the code excerpt for the package slide and each demo's node IDs.
- To `corthex-ax-script-voice`: the checked final screen captures, the spoken lines for polishing and timing, and the review sheet; get the user's agreement against those screens before any narration audio.
- From stage 8: the demo videos and the cue table with real seconds; the deck lights each pipeline node at its cue.
- To stage 9: the deck folder, the PowerPoint copy, the captures and the check report.
