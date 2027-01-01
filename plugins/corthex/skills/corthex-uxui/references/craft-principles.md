# Craft principles

Short rules for how a screen looks and moves, restated from the design and motion references behind this skill and checked against their public sources (section 7). Read this file in step 2, build with it in step 4 and look against it in step 5.

- The user, their design contract and the chosen original come first. Use the visual exploration in Direction when there is no original to adapt. Where a value here differs from [motion-values.md](motion-values.md), [ui-terms.md](ui-terms.md) or [checklist.md](checklist.md), the choice recorded in [sources.md](sources.md) stands.
- Each row gives what to do, a value or an example, and the source. `[proposal]` marks a rule of thumb that no source states.
- ◆ marks a principle that recurred across, or stood out in, a comparison of eleven mockup methods on one brief, kept outside this repository. It is one comparison without repeats: an observation, not a measurement.

## 1. Direction

Without an original, try one idea from each of five places: the product's material world, emotion, audience, the obvious answer turned around and an unfamiliar format. Narrow these before drawing directions.

| # | Principle | Value or example | Source |
| --- | --- | --- | --- |
| 1 | Take the visual idea from the product's own material world ◆ | List 8–12 real objects, places and documents of the product's world, pick one, and let it give one signature element: a shape, a texture or a layout rule. Write it in one sentence before choosing colours. Example: a library app drawn from due-date stamps and spine labels | [taste-skill 2.6](https://github.com/Leonxlnx/taste-skill/blob/bada7b7/skills/taste-skill/SKILL.md) (colour from material or light); [impeccable craft floor](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md) (surfaces from the subject's world); [design-references.md](design-references.md#no-suitable-original) |
| 2 | Light or dark comes from the scene of use | One sentence: who looks, where, under what light. "Dashboard, so dark" is a habit, not a reason | [impeccable craft floor](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md) (`skill-reflex-theme-by-habit`) |
| 3 | Set three dials before building and write them in the report | Design variance, motion intensity and visual density, each 1–10. The dial version of taste-skill defaulted to 8 / 6 / 4 for public pages; for widgets, dashboards and control boards start at 3 / 2 / 8 `[proposal]`. Above density 7, numbers sit in plain layout instead of generic card boxes; above motion 3, honour reduced motion; lower a dial you cannot deliver | [taste-skill v2 experimental](https://github.com/Leonxlnx/taste-skill/blob/b9ca2fd/skills/taste-skill-v2-experimental/SKILL.md); the current 2.6 replaced the dials with direction drawn from the brief |
| 4 | One idea leads each screen | One subject, number or typographic idea dominates; the rest steps back. A public opening makes its offer and next step clear within three seconds; a work screen passes the label test ([interaction.md](interaction.md) section 9) | [taste-skill 2.6](https://github.com/Leonxlnx/taste-skill/blob/bada7b7/skills/taste-skill/SKILL.md) |

## 2. Colour and state

| # | Principle | Value or example | Source |
| --- | --- | --- | --- |
| 5 | One accent, spent where it means something ◆ | Neutrals plus one accent on the primary action, the selection and the one value that matters. Status colours (error, warning, success, information) are a separate set and never decorate | [design-references.md](design-references.md#adapt-and-check) |
| 6 | Never colour alone ◆ | Each state or category colour comes with a shape, an icon or a word: people or series get ● ■ ▲ ◆ markers and names; an error border comes with its message. Check the palette under a colour-vision simulation | [WCAG 2.2, 1.4.1 Use of Color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) |
| 7 | What was not checked never looks safe ◆ | "Not checked", "no data", "could not load" and "unknown" each get their own neutral look and words, apart from success. No green "OK" for an absence of findings; show the source and time of the data, such as "as of 14:05" `[proposal]` | ◆; in the default base, the `support-caution-undefined` token ([components.md](components.md) section 3) |
| 8 | Secondary text on a coloured surface is tinted, not grey | Tint it from the surface hue or the foreground, and keep 4.5:1 (large text 3:1) | [impeccable craft floor](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md) (Contrast) |

## 3. Type, space and content

| # | Principle | Value or example | Source |
| --- | --- | --- | --- |
| 9 | One spacing scale and one type scale | Gaps from one step scale (in the default base, Carbon `spacing-01` to `spacing-13`); tight inside a group, generous between groups, more space above a heading than below it. Three to five text sizes on one screen `[proposal]` | [impeccable craft floor](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md) (Spacing, Type) |
| 10 | Korean line breaks by role, measured before and after | Headings `keep-all` with `text-wrap: balance`; body `keep-all` with `text-wrap: pretty`; code and URLs `overflow-wrap: anywhere`. Measure at a phone width and a desktop width and report split words and overflow before and after, aiming at 0 and 0. In narrow cells this skill keeps `keep-all` and fixes the box or the copy ([sources.md](sources.md) section 2); hangul-wrap leaves it off there | [giting-skills hangul-wrap](https://github.com/hanmariyang/giting-skills/blob/8aa4d9d/plugins/hangul-wrap/skills/hangul-wrap/SKILL.md) |
| 11 | Draw every state at its worst ◆ | For each state: the longest real name, the largest count, an empty value, a zero and a failed load, in real copy of real length in the screen's language. No lorem ipsum, and no English samples for a Korean screen | [impeccable README](https://github.com/pbakaus/impeccable/blob/46fe6de/README.md) (`harden`: errors, i18n, overflow, edge cases); [ui-terms.md](ui-terms.md) "Loading without a jump" |
| 12 | Nothing invented | No made-up numbers, logos, testimonials, features or results; an illustrative value is labelled as one | [taste-skill 2.6](https://github.com/Leonxlnx/taste-skill/blob/bada7b7/skills/taste-skill/SKILL.md); [impeccable craft floor](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md) (material honesty) |

## 4. Motion

| # | Principle | Value or example | Source |
| --- | --- | --- | --- |
| 13 | Decide by how often it is seen | More than 100 times a day: no motion; tens of times: near-imperceptible or none; now and then (dialogs, drawers, toasts): standard; rarely (a first success): delight is allowed. Keyboard shortcuts and a command palette, used that often, never animate | [animate skill](https://github.com/emilkowalski/skills/blob/82d613b/skills/animate/SKILL.md); [motion-values.md](motion-values.md) section 1 |
| 14 | Use measured values, not guessed ones | Press `scale(0.97)` over 160 ms; tooltip 125 ms; dropdown 200 ms; dialog 250 ms from `scale(0.96)` and opacity 0, its backdrop fading with it; accordion 200 ms; a drawer or sheet 500 ms on `cubic-bezier(0.32, 0.72, 0, 1)`, only when it is screen-sized and with the reason written down ([motion-values.md](motion-values.md) section 3); UI ease-out `cubic-bezier(0.23, 1, 0.32, 1)`. Never start from `scale(0)`. Its toast recipe runs 400 ms; this skill's 300 ms cap for anything smaller than a screen-sized panel stands ([motion-values.md](motion-values.md) section 3) | [animate skill recipes](https://github.com/emilkowalski/skills/blob/82d613b/skills/animate/RECIPES.md) |
| 15 | Pick the transition by the scene | A placeholder that becomes content: skeleton, then a crossfade. Invalid input: a short shake (6 px each way with a 4 px overshoot, segments of 80 and 60 ms, 280 ms in all) with the error border and text; the text stays until the value changes, where transitions.dev clears it after 3 s ([sources.md](sources.md) section 2). A live dashboard number: a quiet change, not a pop. Done: a drawn check. A moving highlight among a few options: sliding tabs. A collapsible group: accordion. When two fit, take the lighter one, such as a dropdown over a dialog. transitions.dev reveals content over 400 ms; this skill's 300 ms cap stands | [transitions.dev transitions-dev skill](https://github.com/Jakubantalik/transitions.dev/blob/cb28b01/skills/transitions-dev/SKILL.md) (decision rules, tokens) |
| 16 | One authored moment, not motion everywhere | No identical fade on every section, no entrance effects on dashboards and work tools, no endless loop on a card that only informs. Keep every reduced-motion guard | [impeccable craft floor](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md) (Motion); [transitions.dev skill](https://github.com/Jakubantalik/transitions.dev/blob/cb28b01/skills/transitions-dev/SKILL.md) |

## 5. Review

| # | Principle | Value or example | Source |
| --- | --- | --- | --- |
| 17 | Look at the render, then critique by heuristics | Capture the real render at the narrowest and widest width and look at it yourself. Score the ten usability heuristics 0–4 each (most real interfaces land between 20 and 32 of 40), and list each finding with P0–P3, place, what is wrong and the fix. The score critiques one screen; it never ranks mockup candidates (`corthex-screen`'s design review) | [impeccable critique](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/critique.md) |
| 18 | Fix the biggest finding, capture again, compare | When there are findings, fix at least the most severe one, capture the same width and state again, and put before and after side by side; rerun the checks it touches. A reviewer who did not build it gets a last look | [impeccable craft floor](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md) (Verify); [Hallmark README](https://github.com/Nutlope/hallmark/blob/04977e1/README.md) (fresh-context reviewer); [Skills README](https://github.com/MengTo/Skills/blob/edf092b/README.md) (compare frames and fix what still looks wrong) |
| 19 | A detector helps; it does not judge | Run only an installed and approved detector, without network access. Use [Impeccable `detect` 4.13.16 by default](tools.md#default-ai-pattern-detector). Record the version or write "detector not run" with the reason. A detector that finds nothing does not pass a screen by itself: the Look check, with its blind comparison where there are candidates, still decides. Latin abbreviations in Korean text can be misread as all-caps | [impeccable README](https://github.com/pbakaus/impeccable/blob/46fe6de/README.md); [Hallmark README](https://github.com/Nutlope/hallmark/blob/04977e1/README.md); [giting-skills design-brief](https://github.com/hanmariyang/giting-skills/blob/8aa4d9d/plugins/design-brief/skills/design-brief/SKILL.md) |
| 20 | Measure first, and know what a score cannot see | Lighthouse's accessibility score is a weighted average of automated pass/fail audits, so it sees neither keyboard order nor screen-reader flow; walk those by hand | [web-quality-skills README](https://github.com/addyosmani/web-quality-skills/blob/afa8da9/README.md) (measurement first); [Lighthouse accessibility score](https://developer.chrome.com/docs/lighthouse/accessibility/scoring) |

## 6. AI tells

Patterns that make a screen read as machine-made. When one appears, remove it or write why this product needs it; one that the brief asked for is not a tell. `corthex-screen`'s design review (layer 2) uses this same list.

1. Interchangeable cards: same-size boxes of icon, heading and text as the page's structure; cards inside cards. ([impeccable](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md))
2. The hero-metric template, a big number with a small label, a row of supporting figures and an accent, when the numbers answer no question on the screen; sparklines, progress rings and soft-shadowed boxes standing in for content. ([impeccable](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md))
3. A small label above every heading, tracked capitals or monospace labels as costume, and 01 / 02 / 03 section numbers that carry no order. ([impeccable](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md), [taste-skill 2.6](https://github.com/Leonxlnx/taste-skill/blob/bada7b7/skills/taste-skill/SKILL.md), [Hallmark](https://github.com/Nutlope/hallmark/blob/04977e1/README.md))
4. Gradient text, a purple-to-blue gradient (#667eea to #764ba2 is the commonest pair), glass, blur and glow as decoration, one coloured word in a headline. ([impeccable](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md), [giting-skills](https://github.com/hanmariyang/giting-skills/blob/8aa4d9d/plugins/design-brief/skills/design-brief/SKILL.md), [Hallmark](https://github.com/Nutlope/hallmark/blob/04977e1/README.md))
5. A coloured bar down one side of a card. ([impeccable](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md))
6. A framework's default palette as the accent (such as #4F46E5 or #2563EB), Inter or Space Grotesk as the safe face, cream with a serif and a terracotta accent. ([giting-skills](https://github.com/hanmariyang/giting-skills/blob/8aa4d9d/plugins/design-brief/skills/design-brief/SKILL.md))
7. Emoji or Unicode glyphs as icons; a sparkle or purple as the sign of AI. ([impeccable](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md); [ui-terms.md](ui-terms.md) "Icons and marks")
8. Invented numbers, logos, testimonials and claims. (principle 12)
9. Mixed gaps and type sizes, the same large radius on everything, everything centred. ([giting-skills](https://github.com/hanmariyang/giting-skills/blob/8aa4d9d/plugins/design-brief/skills/design-brief/SKILL.md), [impeccable](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md))
10. Motion without a reason: the same fade on every section, endless loops on informational cards, an animated keyboard shortcut. (principles 13 and 16)
11. A dialog by reflex, for a task that needs neither an interruption nor protected focus. ([impeccable](https://github.com/pbakaus/impeccable/blob/46fe6de/skill/reference/craft-floor.md))
12. Grey text on a coloured surface. (principle 8)
13. "Nothing found" shown in green, as if it meant "safe". (principle 7)

## 7. Sources

All read on 2026-12-19 (UTC) at the commits given. The lines above restate them; no code, prompt text or picture was copied. Recheck the current version before installing anything ([tools.md](tools.md)).

| Source | Commit or version | What was read | License |
| --- | --- | --- | --- |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | `bada7b7` (2.6); `b9ca2fd` for the dial version | `skills/taste-skill/SKILL.md`, `CHANGELOG.md`; the v2 experimental skill at `b9ca2fd` | MIT |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `46fe6de` (4.13.16) | `README.md`, `skill/reference/craft-floor.md`, `skill/reference/critique.md` | Apache-2.0 |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | `82d613b` | `skills/animate/SKILL.md`, `skills/animate/RECIPES.md` | MIT |
| [Jakubantalik/transitions.dev](https://github.com/Jakubantalik/transitions.dev) | `cb28b01` | `skills/transitions-dev/SKILL.md` and its error-shake and skeleton references, `LICENSE` | Its own license: free in personal and commercial projects, no redistribution as a competing library; tooling MIT |
| [hanmariyang/giting-skills](https://github.com/hanmariyang/giting-skills) | `8aa4d9d` | `hangul-wrap` and `design-brief` skills | MIT |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | `04977e1` (2.0.0) | `README.md` | MIT |
| [MengTo/Skills](https://github.com/MengTo/Skills) | `edf092b` | `README.md`; its 3D, game and film skills are outside screen work | MIT |
| [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) | `afa8da9` | `README.md` | MIT |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | `b37b8de` | The component list used in [components.md](components.md) | MIT |
| [WCAG 2.2 Understanding 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html), [Lighthouse accessibility score](https://developer.chrome.com/docs/lighthouse/accessibility/scoring) | Pages as read | The criterion; how the score is computed | W3C and Google documents |
