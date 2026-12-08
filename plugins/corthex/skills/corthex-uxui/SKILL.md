---
name: corthex-uxui
description: Craft for screens, motion and video. Use when making or reworking a web or app screen, a landing page, a dashboard or a mockup, when setting the timing and curves of UI motion such as a button, menu or modal, when making a motion graphic or explainer video built as HTML and rendered to MP4, when making an interactive HTML presentation deck (after stage 13 scene-document approval in a CORTHEX project), or when deciding what each slide should draw. Also use when deciding or checking how a screen answers the wheel, a drag and the keyboard, such as scrolling, side panels, zoom and pan of diagrams, preview frames and cut text. Turns vague design words into named parts and numbers, and measures line breaks (including Korean), contrast, target size, interaction, flashes and loudness before showing the result. Not for code unrelated to screens or for diagrams inside a document.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.23.2"
---

# Screens, motion and video

Turn feeling words, such as "clean" or "make it pop", into the **names and numbers** of parts and motions, build from them, and **measure** before you show anything. The skill works on its own. Inside a CORTHEX project it serves the screen stages (08 screen states, 09 mockup) and the presentation (13).

- The project's own design contract comes first: its design tokens (stage 09, by default `design/base.tokens.json` over IBM Carbon's tokens with the CORTHEX layer, from the `corthex-screen` skill), its screen definitions (stage 08) or a `DESIGN.md`. Their values win over the numbers in this skill.
- `[default]` marks a value this skill chose where sources disagree ([sources.md](references/sources.md)). `[proposal]` marks a rule of thumb with no source behind it; treat it as a starting point. When the person asking sets a value, use theirs.
- A small edit, such as one colour or one gap, does not go through every step below. Use the terms and checks it needs.

## When to use

| Use it | Do not use it |
| --- | --- |
| Making or reworking web or app screens, dashboards, landing pages and mockups | Code unrelated to screens: servers, data, builds |
| Setting the time and curve of UI motion: buttons, menus, modals | Diagrams inside a document, such as Mermaid; use `corthex-diagram` |
| Making a motion graphic, an explainer or a product video in code | Cutting filmed footage |
| Making an interactive HTML presentation or deciding what each slide should draw | |
| Requests that come as "something like this", a reference link or capture, or vague design words | |

## Steps: purpose, references, name it, build, check

### 1. Purpose

- For a CORTHEX project presentation, follow stage 13 in `corthex-present`: use its script and complete scene document and obtain its checkpoint approval before making assets or building or rendering the deck or video. This skill adds craft and checks, not a replacement for the stage.

- Write it in one sentence. A screen: "[who] looks at this screen [where] to [do what]". A video: "This video tells [whom] [what]".
- What to build comes from the request and the project's documents: requirements, user flows, screen definitions. Agree on the content of each screen or slide before building its visual treatment, reusing approved content rather than asking for it again. Never add a feature, a screen or copy because a reference has it.
- Ask what you do not know in one go. For a screen: the devices, the widths to check, the real copy and data. For a video: where it is shown (the aspect ratio), its length, its sound and the deadline. Without an answer, go on with the defaults below and say in the report which defaults you used.

### 2. Choose references: [design-references.md](references/design-references.md)

- References decide **how** to make something, never **what**. Take structural principles only, such as grouping, order, proportions and motion timing or curves. Never copy their colours, exact layout, captures, copy, logos or numbers.
- Settle the likeness first: 30, 50, 70 or 85%. Ask when the request does not say; without an answer, 50% `[default]`. "Not too different" starts at 70%.
- Ask for colours and fonts as values. Naming only what to avoid, such as "not a dark background", moves the result to the next most common answer.
- When a new visual direction is needed, consider one idea along each of five paths: the product's material world, emotion, audience, the common answer turned around, and an unfamiliar format. Outside stage 09, offer two or three genuinely distinct directions for the user to choose from before building the full design; do not reopen an approved direction. For a video or moving deck, describe directions in text in the review document; draw or render candidates only after its agreement. For CORTHEX stage 09 keep its multi-method blind comparison and token freeze. When a colour or font is what anyone would guess from the field's name alone, write why this product needs it.

### 3. Name it

Rewrite the request in the form below and build from that sentence. When the direction is open, show the sentence to the person first.

- Screen: **[which screen, where] + [part name] + [content] + [numbers and states]**. See [ui-terms.md](references/ui-terms.md).
- Motion: **[on what] + [motion name] + [time in seconds, and in frames at the video's fps] + [curve values and order]**. See [motion-terms.md](references/motion-terms.md), with the numbers in [motion-values.md](references/motion-values.md).
- Video or moving deck: first write the entire storyboard overview table (section number, title, content, duration); then each section's title, one-line narration, screen detail. For video sections include the cut order, what moves where and how, duration, transition/sound and number sources. Use the project-designated document/records location. See [video.md](references/video.md). In a CORTHEX project, use the same stage 13 document and keep its SCENE IDs; do not make a parallel plan. Stop for the owner's agreement before any asset generation, moving-screen build or render (even a preview).
- Write curves as `cubic-bezier` values, not names. "ease-out" is a different curve in different tools.
- Turn a feeling word into alternatives made of names and numbers, and compare them (the tables at the top of ui-terms.md and motion-terms.md); in stage 09 use its candidate procedure.

### 4. Build

- Screens: name each region's surface kind (picture viewer, side panel, document, list, dialog, preview frame) and give it that kind's behaviours from [interaction.md](references/interaction.md): what the wheel, Ctrl + wheel, a drag and Escape do, what scrolls, and what stays in place.
- Screens: give each control its eight states (default, hover, pressed, focus, disabled, loading, selected and error), and give the screen its empty, loading and error states, with any others its screen definition lists. A loading state keeps the loaded layout, so nothing moves when the data arrives. For Korean text, set `word-break: keep-all` and `overflow-wrap: break-word`.
- UI motion: cut or shorten what people see dozens of times a day. Animate only `transform` and `opacity`. Under `prefers-reduced-motion`, drop changes of position and size and keep changes of opacity and colour.
- Video: build each scene in HTML so that **the same time t always gives the same frame**. Use no clock time, network, random numbers without a seed or motion outside the timeline. Engines and version pinning are in [tools.md](references/tools.md).
- Write natural screen and slide copy, not translationese or stock AI prose. In Korean, replace English-style titles ("~의 답", "~의 빈틈", "~에게 드리는", "~하는 것", "왜 ~인가") with short practitioner nouns (문제의식, 시장, 경쟁 서비스, 해결 방법, 진행 상황, 질문). Do not overuse "~적" or "~를 통해"; avoid rhetorical parallelism, exaggerated exclamations and "단순히 ~가 아니라 ~입니다". Check the rendered copy against this list and run the `corthex` skill's term check on Korean text before showing it. Preserve verbatim quotations, actual source titles and required trace IDs.
- Keep human-facing screens, slides, mockups and video frames content-only. Do not add production background, incidental fictional-story or data disclaimers, or operating instructions such as "click a dot to change the explanation"; put needed notes in speaker notes or the record instead. Keep necessary evidence and sources, and state the source or basis of illustrative values alongside the relevant content, such as in a chart caption or assumption label. Never make up reviews or customers, present invented numbers as real, imitate a real service's logo, or copy someone else's cards or prompt text. Keep meaningful control labels, accessible text and task-specific help required by the product.

### 5. Check: [checklist.md](references/checklist.md)

Measure on a real render before showing anything. Always measure these five where they apply, and pick the rest from checklist.md.

| Check | Pass | How |
| --- | --- | --- |
| Line breaks | No word split at a line end, no overflow, no sideways scrolling of the page; Korean blocks have keep-all. At the project's widths, else 320, 390, 768 and 1440 `[default]` | `scripts/page-check.js` |
| Interaction | A layer keeps the wheel at its end; a side panel pushes the content or has a scrim; its close control stays in reach; a picture zooms with Ctrl + wheel and moves with a drag; a preview frame is readable; cut text leads to the whole text; every route wears the same shell | `scripts/interaction-check.py` with a plan, then a walk by hand by someone who did not build the screen |
| Flashes | No more than three flashes in any one second, general and red flashes counted apart. Above that, check the flashing area with an analysis tool | `scripts/media-check.py`, then look once more |
| Contrast | Text 4.5:1; large text (18 pt ≈ 24 px, or 14 pt ≈ 18.7 px bold) 3:1; control borders, states and essential graphics 3:1 against their neighbours | page-check for text; borders and text over images by hand |
| Loudness | Online and presentation video −14 LUFS ±1 with the true peak below −1 dBTP; broadcast by its own rule | `scripts/media-check.py` |

- Read rendered copy by hand against the natural-language and content-only rules in Build and the checklist, including each slide or scene.
- Write "not measured" for what you could not measure, never "passed". If you measured the numbers but did not look or listen, write "measured only".
- The report gives what you made, the references you used, the defaults you used, the results of the checks as numbers, and what you did not measure. The template is in checklist.md.

## Defaults (chosen where sources disagree)

| What | Default |
| --- | --- |
| Widths to check | The widths the project supports come first. Otherwise 390, 768 and 1440, plus 320 for reflow; add 1280 when many users are on laptops |
| Length of UI motion | Up to 300 ms. Only modals, drawers and page transitions go up to 500 ms, with the reason written down |
| Accelerating curve (ease-in) in UI | Only for exits that leave the screen completely |
| Spring bounce | 0.1–0.2 in product UI; 0.3–0.4 only for one moment of emphasis in a video |
| Target size | 24 px is the floor; aim for 44 pt on iOS and 48 dp on Android |
| Side panel | From 840 px wide it stands beside the content, which shrinks; under that it is a modal over a scrim |
| The wheel over a diagram or board | Ctrl or ⌘ + wheel zooms it, and never the page with it. The wheel alone moves it when it fills its panel or the window, and is left to the page when the picture sits in a page that scrolls |
| Text too long for its box | The box grows or the text wraps; when it is cut, a press or focus leads to the whole text, and a `title` is never the only way |
| Sound of a video | Understandable without sound, with captions; the sound is chosen once for the whole video. Music the person gave you, or music with a clear license, comes first; sound synthesised in code only after a person has listened and approved |
| Video review | P0–P2 notes instead of scores, and every P0 fixed. The two human gates stay: the scene table is approved, and a person watches and listens after the render |
| Aspect ratio and fps | Talks and YouTube 16:9 (1920×1080), short vertical video 9:16 (1080×1920). One fps per video: 30, or 60 for fast motion |
| Scene length | One script sentence per scene (3–6 s). In the hook and in short videos, change the picture every 2–4 s |
| Likeness to a reference | Ask first; without an answer, 50% |

## References (read only what you need)

| Task at hand | Read |
| --- | --- |
| Choosing references, the likeness, colours as values, diagrams for slides | [design-references.md](references/design-references.md) |
| Names and instructions for layout, spacing, type, parts and states; Korean text; loading without a jump; icons | [ui-terms.md](references/ui-terms.md) |
| Names and instructions for motion, camera and transitions; turning them into HTML | [motion-terms.md](references/motion-terms.md) |
| Time, curves and springs of UI motion, and its continuity; speed, frames and beats of video | [motion-values.md](references/motion-values.md) |
| The video brief, gates, scene table, same t same frame, sound, output, slides | [video.md](references/video.md) |
| Video and presentation engines, libraries, optional promotional demo skill, version pins, licenses, fees, data leaving the device and tools not adopted | [tools.md](references/tools.md) |
| What each kind of surface does when used, scrolling, zoom and pan, cut text, one shell, mockups to press, the hand walk, the label test | [interaction.md](references/interaction.md) |
| Every check, and how to run the three scripts | [checklist.md](references/checklist.md) |
| Sources, where they disagree, and why each default was chosen | [sources.md](references/sources.md) |

Two scripts only read. `scripts/page-check.js` runs inside the page under test and changes nothing on it. `scripts/media-check.py` needs Python 3.8 or later and FFmpeg, and changes no file. `scripts/interaction-check.py` uses the page: it needs Python 3.8 or later and a Chromium browser, clicks and scrolls what its plan names, and is run on a local or staging copy, never on production.
