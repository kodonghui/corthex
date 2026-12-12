# Deck engineering

The example engagement's deck: one `index.html` (34 slides with the appendix), inline SVG figures, no external scripts, Noto Sans KR from Google Fonts, a `video/` folder (an opening video and four demo recordings), presented from a browser.

## Stage and type

- A 1920×1080 stage; every size in container units (`cqw`) so the slide keeps its proportions on any screen.
- Margins 120 px left and right, 96 px top, 80 px bottom. One background colour; a photo only on the cover.
- Pretendard, Noto Sans KR as fallback; three weights (800, 400, 300). Sizes at 1920: 140 cover title, 96 big number, 56 slide title, 44 card title, 32 emphasis line, 28 and 24 body, 20 tables and nodes, 18 footer and chips. Nothing below 20 px on a slide except footer and chips: it is read from the back of a room.
- Code in JetBrains Mono or D2Coding at 20 to 22 px.

## Colour, one meaning each

| Colour | Value | Meaning |
| --- | --- | --- |
| navy | `#0B1626` | background |
| white | `#F5F7FA` | titles and body |
| sky | `#4FD1E8` | what AI does, the active step, key numbers |
| amber | `#F5A524` | where a person checks, just before anything leaves |
| grey | `#9AA8B8` | secondary text, inactive steps |
| blue | `#60A5FA` | code (node chips) |
| green | `#34D399` | MCP (node chips) |
| red | `#F87171` | verification failed, only in verification scenes |
| green check | `#22C55E` | verification passed |

Amber appears only where a person checks, so the audience learns that amber means a checkpoint. Node chips carry the word (code, AI, person, MCP), not colour alone.

## Step engine

What [assets/deck-template.html](../assets/deck-template.html) implements:

- An element with `data-step="n"` gets `.in` when the slide's step k ≥ n. Elements that must appear together share n.
- Reveal: opacity 0 → 1, rising from 24 px below while a 3 px blur clears, 0.7 s, `cubic-bezier(.2,.7,.2,1)`. Lines are drawn along their length (`pathLength="1"`, `stroke-dashoffset`, 0.7 s) and table rows appear one by one, 0.11 s apart, whether the step is the line or table itself or contains it.
- Highlight: a word marked `.glow` glows sky once when its step appears, whether it is the step or sits inside one (`.glow.person` glows amber for a person's checkpoint). Going back shows the glow's final state without replaying it.
- Automatic reveal by default: the first step 0.75 s after entering (the 0.6 s slide fade has settled), then one step a second, each after the previous one has landed.
- Keys: → ↓ PageDown Space Enter and a click go forward; ← ↑ PageUp Backspace go back; Home to the start; **M** automatic ↔ one step per press; **N** speaker notes. The keys are listed in the first slide's notes, not on screen.
- A press while steps are appearing completes the slide; the next press moves on. Going back lands on the previous slide fully built, without replaying it.
- Storage (`localStorage`, `sessionStorage`) only inside try/catch; the deck works without it.

The example engagement's deck also had these; add them when a deck needs them, and test each:

- Check marks, numbers and reference chips popping in with a scale.
- Two digits then Enter jump to that slide number; A opens the appendix; D opens the demo menu.

## Reduced motion

The build runs whatever the OS setting is. Under `prefers-reduced-motion: reduce`, CSS removes movement only (rising and scaling; in the first deck also the shaking question mark and a waving hand); fading, the blur clearing, order, glows, line drawing and the appendix figure's wipe stay. No script reads the setting. `ax_lint.py deck` flags a script that branches on it and a reduced-motion block that removes the steps.

Why this differs from `corthex-uxui`: a product screen should not move for someone who asked it not to, and still does not here: nothing travels. But a talk's build is its structure, and the presenter's computer is often set to reduce motion without the presenter knowing; in the example engagement it was, and every slide appeared whole. The presenter keeps control with M.

## Demo slides

- Top: problem line (grey) → proposal line (white, bold). Left 45%: the task's pipeline figure. Right 55%: the recording from the real app. The presenter's typed lines appear as speech bubbles over the video.
- Pipeline nodes light up at the recording's cue seconds (sky; amber for the person's node), from the cue table stage 8 fills in. The template does this from the video's `data-cues`; its automatic step clock does not follow the video, so a demo slide's own steps, if any, need that added.
- Before the recordings exist, the same place shows a chat re-creation built in HTML, without the words "mock-up" or "example"; the video replaces it when it arrives.
- The video appears at about 900×506 on a 1920 stage (0.47 scale), so chat text in it is about 7 to 9 px: put the key sentence in the speech bubble and the spoken line.
- The first deck's demo menu (D) set each demo to full, short or off and remembered the choice; the template has no menu.

## Checks

- `deck_check.py` (static): slides with labels; notes on every slide that is not marked silent, with missing lines reported; step numbers that are whole and without gaps; no production notes or model names on screen; no remote resources besides web fonts (by exact host); every local file it names (attributes, `srcset` by candidate, inline and `<style>` CSS in any `@import` form, and the local stylesheets the deck links, resolved from each stylesheet's folder) present inside the deck's folder. References a script builds at run time are left to the rendered checks.
- `ax_lint.py deck` from `corthex-ax`.
- `corthex-uxui`'s `page-check.js` and `interaction-check.py` at 1920, 1536 and 1366 wide, every slide at its final step: the first deck had 205 states with 0 overflow, clipping or overlap.
- Motion: frames under both OS settings for the cover, the problem slide, the MCP slide, the package slide, the end and one appendix figure; look at the contact sheets.
- Look at every capture yourself before saying the deck is done.

## PowerPoint copy

The example engagement's editable copy put text boxes, tables and videos over text-free slide backgrounds with `python-pptx` and fonts installed on the build machine. `export_pptx.py` is the standard-library fallback: one full-slide image per slide from the final-state captures, with the speaker notes matched one to one (a slide without notes must be marked `data-silent`, or `null` in a notes JSON). Say which one the client gets.
