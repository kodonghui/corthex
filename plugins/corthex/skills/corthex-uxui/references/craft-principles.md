# Craft principles

What this skill adds on top of the originals it carries. Read it in step 2 of every design task, build with it in step 4 and look against it in step 5.

- The person asking, the project's design contract and the personal references in the profile come first; these principles and the originals fill what they leave open. Where an original says otherwise than this file, this file wins; where this file says otherwise than motion-values.md, ui-terms.md or checklist.md, the choice in sources.md stands.
- The originals are copied unchanged under `originals/`. Each folder's `SOURCE.md` lists the parts of it that do not apply here (commands, scripts, sub-agents, file names of its own tool).
- `[proposal]` marks a rule of thumb no source states. ◆ marks a principle that recurred in the comparison of eleven mockup methods kept outside this repository: one comparison, an observation, not a measurement.

## 1. What to open, and when

| When | Open | Words |
| --- | --- | --- |
| Every design task, step 2 | This file, [ai-tells.md](ai-tells.md) sections 1–6, [craft-floor.md](../originals/impeccable/skill/reference/craft-floor.md) | ~3,650 |
| A screen with Korean text | [ui-terms.md](ui-terms.md) "Which section to open" and section 1 | ~1,100 |
| A new visual direction is needed | [direction.md](direction.md) | ~1,400 |
| The screen is a dashboard, console, admin, settings or tool | [mode-operate.md](../originals/impeccable/skill/reference/mode-operate.md), [operate.md](../originals/impeccable/skill/reference/operate.md) | ~1,500 |
| The screen shows a product window, phone screen, chart or device | [taste-skill craft.md](../originals/taste-skill/skills/taste-skill/references/craft.md) "Product views", "Devices", "Data pictures", and [mockups.md](../originals/taste-skill/skills/taste-skill/references/mockups.md) | ~1,400 of 3,700 |
| A public page or landing page: AI tells measured on public pages | [ai-tells.md](ai-tells.md) section 7 | ~520 |
| A public page or landing page: choosing its shape | [Hallmark macrostructures.md](../originals/hallmark/skills/hallmark/references/macrostructures.md), then the one shape file you draw | ~2,600 |
| A landing page: choosing and ordering sections | Look up the industry's section order and the section names in giting's [menu.json](../originals/giting-skills/plugins/landing-menu/menu.json); read its [guide](../originals/giting-skills/plugins/landing-menu/skills/landing-menu/SKILL.original.md) only when writing a prompt for another tool | rows only |
| Drawing loading, empty, error and long-wait states | [Open Design state-coverage.md](../originals/open-design/craft/state-coverage.md) | ~1,200 |
| A form with validation | [Open Design form-validation.md](../originals/open-design/craft/form-validation.md) | ~2,500 |
| A screen people act on: forms, steps, sign-up, checkout, pricing, lists | [ux-principles.md](ux-principles.md) section 1 (a single form: principles 3, 5 and 7), and the one row of section 3 for the screen | ~1,500 (form ~500) |
| Control states, rhythm in a row, non-text contrast | [Astryx design rules](../originals/astryx/docs/design/) (system-states, user-states, control-rhythm, motion, non-text-contrast) | 520–2,000 each |
| Proposing or revising a `DESIGN.md` | [Google DESIGN.md spec](../originals/google-design-md/docs/spec.md) and its [example](../originals/google-design-md/examples/paws-and-paths/DESIGN.md); a filled contract for an agent product: [OpenMausBot DESIGN.md](../originals/openmausbot/DESIGN.md) (its structure and level of detail; never its rule against permission asks and confirmations) | 3,800 / 4,900 |
| Turning an approved `DESIGN.md` into a React + shadcn/ui theme and its system page | [shadcn design-system.md](../originals/shadcn/skills/shadcn/design-system.md), [design-system-page.md](../originals/shadcn/skills/shadcn/design-system-page.md) | 2,800 / 1,900 |
| Improving an existing screen | [ibelick improve-ui](../originals/ibelick-skills/skills/improve-ui/SKILL.original.md) | ~1,300 |
| A full anti-slop pass on a finished screen | [MengTo no-ai-design-slop](../originals/mengto-skills/agent-skills/ui/no-ai-design-slop/SKILL.original.md) with ai-tells.md | ~1,100 |
| The person asks for a scored critique | [critique-rubric.md](../originals/impeccable/skill/reference/critique-rubric.md) | ~3,100 |

## 2. Principles this skill adds

| # | Principle | Value or example | Source |
| --- | --- | --- | --- |
| 1 | One idea leads each screen | One subject, number or typographic idea dominates. A public opening makes its offer and next step clear within three seconds; a work screen passes the label test ([interaction.md](interaction.md) section 9) | [taste-skill 2.6](https://github.com/Leonxlnx/taste-skill/blob/bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb/skills/taste-skill/SKILL.md), "Public opening" |
| 2 | One accent, spent where it means something ◆ | Neutrals plus one accent on the primary action, the selection and the one value that matters; a second neutral for sidebars and toolbars. Status colours are a separate set and never decorate | [operate.md](../originals/impeccable/skill/reference/operate.md), Color; [Hallmark flow.md](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/references/flow.md), "App screens" |
| 3 | Never colour alone ◆ | Each state or category colour comes with a shape, icon or word (● ■ ▲ ◆ markers and names for series); an error border comes with its message. Check under a colour-vision simulation | [WCAG 2.2, 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) |
| 4 | What was not checked never looks safe ◆ | "Not checked", "no data", "could not load", "unknown" each get their own neutral look and words, apart from success; show the source and time of the data ("as of 14:05") `[proposal]` | ◆; `support-caution-undefined` ([components.md](components.md) section 3) |
| 5 | One spacing scale, one type scale | Gaps from one step scale (default base: Carbon `spacing-01`–`spacing-13`). Work screens: one family, fixed rem sizes, ratio 1.125–1.2. Three to five sizes on a screen `[proposal]` | [craft-floor.md](../originals/impeccable/skill/reference/craft-floor.md); [operate.md](../originals/impeccable/skill/reference/operate.md), Typography |
| 6 | Work-screen shell | A new shell is a top bar; a side rail only past about seven destinations, folding to a menu under 60 rem. Controls 32–40 px with a 44 px hit area. Tables before cards. Filters, tabs and pages live in the URL; a destructive action is undone or confirmed | [Hallmark flow.md](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/references/flow.md), "App screens" |
| 7 | Every data region has four states | Loading (a skeleton in the shape of what comes, no layout jump), empty (what belongs here and the one action that fills it), error (what broke, what to do), full. Long waits per state-coverage.md: nothing under 300 ms, a progress bar with cancel past 10 s | Hallmark flow.md; [Open Design state-coverage.md](../originals/open-design/craft/state-coverage.md) |
| 8 | Korean line breaks by role, measured before and after | Headings `keep-all` + `text-wrap: balance`; body `keep-all` + `text-wrap: pretty`; code and URLs `overflow-wrap: anywhere`. Report split words and overflow at a phone and a desktop width, aiming at 0 and 0 (a narrow box that cannot grow: [ui-terms.md](ui-terms.md) "Korean text") | giting hangul-wrap; [sources.md](sources.md) section 2 |
| 9 | Draw every state at its worst ◆ | The longest real name, the largest count, an empty value, a zero and a failed load, in real copy of real length in the screen's language. No lorem ipsum, no English samples on a Korean screen | Impeccable `harden`; [OpenMausBot DESIGN.md](../originals/openmausbot/DESIGN.md) section 12 (60-character names, 2,000-row tables) |
| 10 | Decide motion by how often it is seen | Over 100 times a day: none; tens of times: near-imperceptible or none; now and then: standard; rarely: delight allowed. Values in [motion-values.md](motion-values.md) | [animate skill](../originals/emil-skills/skills/animate/SKILL.original.md) |
| 11 | One authored moment, not motion everywhere | No entrance effects on work tools; keep every reduced-motion guard | [craft-floor.md](../originals/impeccable/skill/reference/craft-floor.md) and [operate.md](../originals/impeccable/skill/reference/operate.md), Motion |

## 3. Review

| # | Principle | Value or example | Source |
| --- | --- | --- | --- |
| 12 | Look at the render, then critique by heuristics | Capture the narrowest and widest width and look yourself. When a scored critique is asked for, score the ten heuristics 0–4 with critique-rubric.md (most real interfaces land between 20 and 32 of 40) and list findings with P0–P3, place, what is wrong and the fix. The score critiques one screen; it never ranks mockup candidates | [Impeccable critique-rubric.md](../originals/impeccable/skill/reference/critique-rubric.md) |
| 13 | A finding on an existing screen needs three things | The binding rule it breaks (the design contract, quoted), proof that the value reaches the render, and one correction that the evidence decides. "Prefer" and "generally" are not rules. Hierarchy and density need a render or user evidence, never source alone | [ibelick improve-ui](../originals/ibelick-skills/skills/improve-ui/SKILL.original.md) sections 3–4 |
| 14 | Fix the biggest finding, capture again, compare | Fix at least the most severe finding, capture the same width and state again, put before and after side by side, rerun the checks it touches. A reviewer who did not build it gets a last look | [craft-floor.md](../originals/impeccable/skill/reference/craft-floor.md), Verify |
| 15 | A detector helps; it does not judge | Run only an installed and approved detector, without network access: [Impeccable `detect` 4.13.16](tools.md#default-ai-pattern-detector); without it, giting [slop_check.mjs](../originals/giting-skills/plugins/design-brief/scripts/slop_check.mjs) (no dependencies, no network). Check order: [checklist.md](checklist.md) "Order in the Check step". Record name and version, or "detector not run" with the reason. A detector that finds nothing does not pass a screen by itself | [Impeccable detector and giting design-brief](tools.md#default-ai-pattern-detector) |
| 16 | Know what a score cannot see | Lighthouse accessibility is a weighted average of automated audits; it sees neither keyboard order nor screen-reader flow, so walk those by hand | [Lighthouse accessibility scoring](https://developer.chrome.com/docs/lighthouse/accessibility/scoring) |

## 4. Sources

Read on 2026-12-21 at the commits in each original's `SOURCE.md`. Rows restate them; the originals themselves sit unchanged under `originals/`. Not copied: WCAG and Lighthouse pages, Hallmark flow.md and gates.md (restated in rows 6, 7 and ai-tells.md). UX principles with their sources: [ux-principles.md](ux-principles.md).
