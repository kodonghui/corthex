# AI tells

The one list of patterns that make a screen read as machine-made. Read it in step 2 and look against it in step 5; `corthex-screen`'s design review (layer 2) uses the same list. It replaces section 6 of the earlier craft-principles.md.

## How to use it

A tell is **a choice made by reflex rather than for the product**, not a colour, font, gradient, card or animation as such (MengTo, [no-ai-design-slop](../originals/mengto-skills/agent-skills/ui/no-ai-design-slop/SKILL.original.md), MIT). One that the brief or the approved design contract asks for is not a tell. Never guess whether AI made a screen; judge the visible result.

For each suspect element, run the **removal test**: name it precisely (the names below), say what job it does, remove it in your head; if meaning, state, action, hierarchy and character survive and clarity improves, delete it; if deletion loses something real, make the smallest correction inside the existing system; add a replacement only when the screen needs one. Report what you removed and why, never an "AI score".

Do not use this list to forbid directions in advance ([direction.md](direction.md), "add options, not bans"). Where a row gives a number, measure it on the render.

## 1. Looks that models fall into when the brief leaves the look free

| Name | How to tell | Source |
| --- | --- | --- |
| Cream editorial | Cream ground (near #F4F1EA; OKLCH L ≥ 90, hue 55–105) + high-contrast serif display + terracotta or clay accent (near #D97757; hue 15–55) | Anthropic frontend-design; Hallmark gate 65 |
| Neon on near-black | #0B0B0B / #111 ground with one neon green or vermilion accent and glowing edges; GitHub dark (#0D1117) with cyan and purple glow | Anthropic frontend-design; Huashu design-styles |
| Broadsheet | Hairline rules, radius 0, italic display serif, small tracked mono labels | Anthropic frontend-design; Impeccable new-work calibration |
| Neobrutalist default | Flat saturated ink, black boxes, hard offset shadow (`4px 4px 0`), heavy condensed display | Impeccable new-work calibration; craft-floor |
| SaaS card kit | One radius on everything, `rgba(0,0,0,.1)` shadow, icon-heading-text tiles | Anthropic frontend-design |
| Framework default palette | Tailwind indigo/violet as accent: #6366F1, #4F46E5, #4338CA, #3730A3, #8B5CF6, #7C3AED, #A855F7, also #2563EB, #059669, #10B981, #EC4899 | Open Design anti-ai-slop P0; giting design-brief; Hallmark gate 74 |
| Purple-to-blue gradient | #667EEA → #764BA2, purple-to-pink, cyan-on-dark, gradient text | giting design-brief; Hallmark gate 2a |
| Safe face | Inter, Roboto, Space Grotesk or a system face as the display voice; on public pages also Fraunces, Playfair, Instrument Sans, DM Sans, Plus Jakarta Sans chosen without a reason | Hallmark gate 1; Impeccable new-work `skill-typo-reflex-faces` |

Self-check: if someone could guess the look from the category alone, or from the category plus what was avoided, rework it.

## 2. Page and section scaffolds

| Name | How to tell | Source |
| --- | --- | --- |
| Card grid as structure | Three or more same-size icon + heading + text tiles; a card inside a card (always wrong) | Impeccable craft-floor; Hallmark gates 3, 4 |
| Hero metric | Big number, small label, a row of supporting figures and an accent, answering no question on the screen; a bare figure as the only headline | Impeccable craft-floor; Hallmark 46b |
| Eyebrow | Short inert label above a heading, in any geometry (stacked, pill, ordinal, `TRUSTED BY`) | Impeccable (ban); Hallmark 54 |
| Section numbers | 01 / 02 / 03 that carry no order; `01 / 4` counters on tiles | Impeccable; Hallmark 66 |
| Template page | Hero → three features → pricing → FAQ → CTA → footer, unchanged; four-column link footer by reflex | Open Design P1; Hallmark 8, 42 |
| Same gap everywhere | Every section separated the same way; on public pages gaps under 120 px at 1440 | Hallmark 9, 59 |
| Crowded head | Space above a heading under 0.75 × the space below it | Hallmark 71 |
| Echo | One fact printed in four or more sections; a section's last line restating its heading | Hallmark 69 |
| Modal by reflex | A dialog for a task that needs neither interruption nor protected focus | Impeccable craft-floor |

## 3. Surface and type habits

| Name | How to tell | Source |
| --- | --- | --- |
| Side stripe | A coloured bar down one side of a rounded box, any state | Impeccable (ban); Open Design P0 |
| Glass and glow | Blur, glass, aurora blobs, zero-offset coloured halo as decoration | Impeccable; Hallmark 29 |
| Ghost card | 1 px border and a wide soft shadow on the same edge | Impeccable codex section |
| Accented word | One word in a heading set apart by colour, weight or italics | Hallmark 38i, 38iii |
| Tracked caps label | Text ≤ 15 px in capitals or letter-spaced past 0.03 em (table heads, chips, nav) | Hallmark 67 |
| Mono costume | Monospace on labels, captions or meta that are not code, figures or measurements | Impeccable; Hallmark 64 |
| Template punctuation | `A · B · C` meta strings, `Learn more →`, decorative status dots, `WORD — fragment` labels | Anthropic frontend-design; Hallmark 63 |
| Glyph icons | Emoji or Unicode glyphs as icons; a sparkle or purple as the sign of AI | Impeccable; Open Design P0 |
| Pure absolutes | `#000` / `#fff` and zero-chroma neutrals next to an anchor hue | Hallmark 7a, 22 |
| Accent everywhere | Accent past about 5% of a viewport, or more than twice on a screen without a reason | Hallmark 23; Open Design P1 |
| Grey on colour | Secondary text in neutral grey on a coloured surface | Impeccable craft-floor |
| Decorative background | Stripes or two-axis grids with no map, blueprint or canvas under them | Impeccable codex section |

## 4. Work screens (dashboards, consoles, admin)

The commonest set on operations screens.

| Name | How to tell |
| --- | --- |
| Generic shell | Dark sidebar with coloured pills and a left bar on the active item; search, bell and avatar on every screen whatever the task |
| KPI quartet | Four KPI cards with an icon in a circle; a green delta pill and a sparkline on every KPI |
| Default charts | Gradient-filled area under a curve; a legend for one series; a thick donut with the total in the middle |
| Default table | Capitalised header with zebra stripes; checkbox, avatar, chip and "more" on every row; numbers left-aligned in proportional figures |
| Stacked surfaces | Large radius + 1 px border + large shadow at once |
| Fake data | Placeholder names, round totals |
| Emptied screen | A screen stripped of tells is still a default when the space is left empty: fill it with the largest block that answers the screen's question, with real data |

## 5. Content and copy

| Name | How to tell | Source |
| --- | --- | --- |
| Invented proof | Made-up numbers, logos, testimonials, customers, features or results; a form that prints success with no request behind it (in a mockup, a success state is allowed when the report says that nothing is sent) | Impeccable; Hallmark 46a, 70 |
| Placeholder content | John Doe, Acme, Nexus; 99.99%, 1234567; lorem ipsum; English samples on a Korean screen | taste-skill v1; Hallmark 19 |
| Hype words | Seamless, elevate, empower, unlock, next-generation, world-class | Hallmark 19 |
| Korean translationese | English-style titles (~의 답, ~의 빈틈, 왜 ~인가), overused ~적 and ~를 통해, 단순히 ~가 아니라 ~입니다 | this skill, SKILL.md step 4 |
| Meta notes on the screen | Production background, "fictional data", "click a dot to …" on a human-facing screen | this skill, SKILL.md step 4 |

## 6. Motion

| Name | How to tell | Source |
| --- | --- | --- |
| Motion everywhere | The same fade on every section; endless loops on informational cards; entrance effects on a work tool | Impeccable craft-floor; operate.md |
| Animated shortcut | A keyboard shortcut or command palette that animates | [animate skill](../originals/emil-skills/skills/animate/SKILL.original.md) |
| Status shown as safe | "Nothing found" or "not checked" in green | this skill, craft-principles 4 |

## 7. Measured on public pages

Read this section for a public, landing or marketing page; skip it on work screens. Rows added from two later sources; only what sections 1–6 lack. The StyleGallery thresholds were calibrated on landing and brand pages: on a work screen, read the frame and gradient rows as questions, not defects. The Contra figures are the share of model pages against designers' pages in its benchmark.

| Name | How to tell | Source |
| --- | --- | --- |
| Gradient as filler | Gradient paint over more than 17% of the page, or a heading alone on a gradient screen with under 8% pictures and under 10% text | StyleGallery `slop.gradient-area-excess`, `slop.headline-only-gradient-screen` |
| Gradient text habit | Two or more elements with text clipped to a gradient | StyleGallery `slop.gradient-text-everywhere` |
| Soft shadow pile | More than one element that does not float carries a shadow with 24 px or more blur | StyleGallery `slop.soft-shadow-excess` |
| Oversized display | The largest type over 5.5 times the body size, or more than 8.2% of the characters at display size; models often go past 4 times the body | StyleGallery `slop.oversized-display`; Contra |
| Dead call to action | A button or link to `#`, `#top` or `javascript:`, or a click that changes and announces nothing | StyleGallery `slop.dishonest-cta` |
| Inert controls | A link or button whose look does not change on hover or keyboard focus; link and button transitions outside 100–320 ms | StyleGallery `slop.static-interactive`, `slop.sluggish-state-change` |
| Lopsided frame | One gutter more than 16 px wider than the other on most frames; all text and pictures of a screen in one half; more than 600 px with nothing between two pieces of content | StyleGallery `slop.frame-*` |
| No title up front | No `h1` on the first screen; two or more sections of 200+ characters with no heading | StyleGallery `slop.frame-missing-h1`, `slop.frame-untitled-section` |
| Blocked first paint | A preloader, a full-screen overlay or an invisible first heading 4.5 s after load | StyleGallery `slop.blocked-first-paint` |
| Generic copy | Remove the product name: the copy no longer says what it does, for whom, or what is different | StyleGallery `slop.generic-copy` |
| Arrow habit | An arrow glyph (→, ↗) on every link and button (one model family put it on 81–96% of pages, others 46%) | Contra |
| Slogan headings | Short parallel slogans as headings ("Less noise. More signal."): 55% of one model's pages, 4% elsewhere | Contra |
| Spec-sheet costume | Sections dressed as a datasheet or spec table when the content is not specifications | Contra |
| Tilted cards | Cards turned a few degrees as decoration | Contra |
| Everything centred | Every heading centred (44% of one model's pages, 1% elsewhere) | Contra |

## Sources and licences

MengTo/Skills `b94a46d` (MIT, Copyright (c) 2026 Meng To); pbakaus/impeccable `ba1ff6f` (Apache-2.0, NOTICE.md); Nutlope/hallmark `04977e1` (MIT, Hallmark contributors), `skills/hallmark/references/gates.md`; anthropics/skills `c82f95b` `skills/frontend-design/SKILL.md` (Apache-2.0); nexu-io/open-design `7f5c0c0` `craft/anti-ai-slop.md` (Apache-2.0); hanmariyang/giting-skills `8aa4d9d` design-brief (MIT, Copyright (c) 2026 Giting); alchaincyf/huashu-design `43dc901` (MIT); Leonxlnx/taste-skill-classics `5e08c93` taste-skill-v1 (MIT). Restated, not copied; gate numbers let a reader find the original row. Read on 2026-12-21.

Section 7: StyleGallery `expression/anti-patterns.md` (changeroa/StyleGallery `d833372`, documentation under CC BY 4.0, Copyright (c) 2026 IYEN, https://creativecommons.org/licenses/by/4.0/; restated and shortened here, the original is unchanged in [originals/stylegallery](../originals/stylegallery/expression/anti-patterns.md)). Contra Labs, [Frontier Design Benchmark](https://contralabs.com/research/frontier-design-benchmark), read 2026-12-21: no licence to copy, so names and figures are restated.
