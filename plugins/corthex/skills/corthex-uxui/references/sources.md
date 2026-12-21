# Sources and choices

Primary sources and the choices for screen design and UI motion. Values that change over time were checked on 2026-10-25, with later dates given where relevant. Recheck the source and exact version before use.

## 1. Primary sources

| What | Source |
| --- | --- |
| Accessibility criteria | [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and its [Understanding documents](https://www.w3.org/WAI/WCAG22/Understanding/): target size 2.5.8 and 2.5.5, contrast 1.4.3 and 1.4.11, reflow 1.4.10, text spacing 1.4.12, content on hover or focus 1.4.13, line spacing 1.4.8, pause 2.2.2, focus 2.4.7 and 2.4.11, forms 3.3.1–3.3.3 and 3.3.8 |
| Flashes | [General and red flash thresholds](https://www.w3.org/TR/WCAG22/#dfn-general-flash-and-red-flash-thresholds), [Understanding 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html), [ITU-R BT.1702](https://www.itu.int/rec/R-REC-BT.1702/) for HDR, [EA IRIS](https://github.com/electronicarts/IRIS) (BSD 3-clause; counts four transitions as two flashes and reports extended flashing) |
| Korean layout | [Requirements for Hangul Text Layout and Typography](https://www.w3.org/TR/klreq/) (the 160% line spacing example) |
| What a screen does when used: scrolling, side panels, zoom and pan, cut text, preview frames, one shell, newcomers | Listed in [interaction.md](interaction.md) section 11, read on 2026-11-29, with what could not be confirmed |
| Target size on platforms | [Apple HIG: Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility) (44×44 pt), [Android accessibility help](https://support.google.com/accessibility/android/answer/7101858) (48×48 dp, 8 dp apart) |
| Curves and durations | Material 3 motion tokens as published in [Material Web](https://github.com/material-components/material-web/blob/main/tokens/versions/v0_192/_md-sys-motion.scss) and in Flutter's [motion.dart](https://github.com/flutter/flutter/blob/master/packages/flutter/lib/src/material/motion.dart); MUI's [transitions](https://mui.com/material-ui/customization/transitions/) (225 ms in, 195 ms out) |
| Springs | Flutter's [`SpringDescription.withDurationAndBounce`](https://github.com/flutter/flutter/blob/master/packages/flutter/lib/src/physics/spring_simulation.dart): damping ratio 1 − bounce for a bounce above 0, 1 ÷ (1 + bounce) otherwise |
| Continuity, alignment by eye, icons and marks, fresh-eye review | [Stageshow](https://github.com/benjitaylor/skills/tree/main/stageshow)'s `references/craft.md`, `references/motion.md` and `references/review.md` (commit 8020574, read on 2026-11-03), a skill for promotional product demos; only rules that hold for real screens were taken |
| Loading without a jump | [Skullet](https://skullet.lochie.me)'s documentation and [code](https://github.com/lochie/skullet) (version 0.0.3, read on 2026-11-03), a library that draws skeletons by measuring the components they stand for; only its principles were taken |
| Craft principles and baseline parts | The design and motion skills, component library and pages listed in [craft-principles.md](craft-principles.md) section 4, the `originals/*/SOURCE.md` files and [components.md](components.md) section 6, read at the commits given on 2026-12-19 and 2026-12-21 |
| The project rules file, AI product parts and detectors | [Google DESIGN.md](https://github.com/google-labs-code/design.md) at `326ec86` with its CLI 0.5.0, [beautifului.dev](https://www.beautifului.dev), [Impeccable](https://github.com/pbakaus/impeccable) at `46fe6de` (4.13.16), [Hallmark](https://github.com/Nutlope/hallmark) at `04977e1` (2.0.0), [taste-skill](https://github.com/Leonxlnx/taste-skill) at `bada7b7`, [HotGaze](https://github.com/suryakosaraju/hotgaze) at `a018fac` (0.1.1) and the learn-taste skill of [emilkowalski/skills](https://github.com/emilkowalski/skills) at `82d613b`, all read on 2026-12-19. The DESIGN.md CLI, Impeccable and HotGaze were installed in a scratch folder and run, and Hallmark's `sloplint` ran from a clone there; taste-skill was used as skill text and learn-taste only read; beautifului.dev's approval card code was copied from its site, not installed (section 3) |

### Screen tool terms (checked 2026-12-06 UTC)

[shadcn/ui license](https://github.com/shadcn-ui/ui/blob/main/LICENSE.md) and [CLI](https://ui.shadcn.com/docs/cli): MIT code with no local fee; registries and external assets may make requests. See [tools.md](tools.md) for the local setup boundary.

## 2. Where sources disagree, and this skill's choice

Most of these are `[default]`: when the person asking sets a value, theirs wins.

| What | Choice | Where |
| --- | --- | --- |
| Several dictionaries of motion names | Merged into one | motion-terms.md |
| The accelerating curve (ease-in) | Only for exits that leave the screen completely | motion-values.md section 2 |
| Lengths (UI) | UI up to 300 ms (modals, drawers and pages up to 500 ms with a reason) | motion-values.md section 3 |
| Spring bounce | 0 by default, 0.1–0.2 only for motion that follows the user, such as dragging | motion-values.md section 4 |
| Target size | 24 px floor; aim for 44 pt and 48 dp | checklist.md section 1 |
| The unit of large text | WCAG's points: 24 px, or 18.7 px bold | checklist.md section 1 |
| keep-all in narrow boxes (giting-skills' `hangul-wrap` leaves it off in narrow cells) | Keep it, and fix the box or the copy | ui-terms.md section 1 |
| Widths to check | The project's widths first; otherwise 390, 768 and 1440, plus 320 for reflow (1280 when many users are on laptops). Stage `wireframe`'s 360 and 1280 are its example of a project's narrowest and widest widths | checklist.md section 1 |
| One curve name, different values | Write `cubic-bezier` values | motion-values.md section 2 |
| Squash on text | 0% on names, numbers and prices; up to 3% on decorative text | motion-terms.md section 2 |
| M3's "emphasized" curve | Pick by value, not by name | motion-values.md section 2 |
| The same word under different headings | Name and values instead of headings | motion-terms.md |
| Toasts and reveals at 400 ms (the animate toast recipe and transitions.dev's reveal) | UI up to 300 ms still holds | [Motion lengths](motion-values.md#3-lengths-ui) |
| How long a toast stays: KRDS gives 2–3 s for information and 3–4 s for caution; [ui-terms.md](ui-terms.md) shows "Saved" with "Undo" for 4 s | KRDS's lengths for a toast without an action; at least 4 s with an action, paused while hovered or focused | components.md section 4, Toast |
| An error message that clears itself after a hold (transitions.dev's error shake: 3 s) | The message stays until the value changes, so it cannot be missed | [Starting shapes and implementation](motion-values.md#5-starting-shapes-and-implementation-ui) |
| The swap from skeleton to content under reduced motion (instant / a fade) | A short crossfade stays, like other changes of opacity; Skullet makes it instant | ui-terms.md section 5 |

## 3. What to check again, and limits

- Tools change often; verify current versions and published terms before installing or using a tool. Licenses are summaries, not legal advice.
- Some official pages (Apple and Android) were checked through search results quoting them rather than opened directly.
- The original page-check screen tests ran in Chromium through Playwright for Node and Python, at 320, 390, 768 and 1440 px on a page with known faults and on a clean page. Check the actual screen and supported browsers rather than relying on earlier test results.
- Stageshow was read at commit 8020574, and on 2026-12-19 its capture script, at commit `299140f` of the same repository, was run on its own playground example to time it; only screen craft principles were used. No tool review or license grants permission to install its code or assets.
- On 2026-12-19 one dashboard with an approval card was made six ways, once each, by the same model: under this skill before and after its craft principles, and under Hallmark, Impeccable, taste-skill, and a Google DESIGN.md with beautifului.dev's approval card. The captures were ranked by one reviewer of the same model family with the names hidden. The taste-skill version ranked first, the version after the craft principles second and the Hallmark version last, although Hallmark's detector found nothing in it. The DESIGN.md version, built on beautifului.dev's approval card, ranked fourth: the reviewer found its reason strip behind the card uncommon and little machine-made, and marked its states down because "expired" had the colour and icon of "waiting". page-check reported reduced-motion resets of 0.01 ms as "transition: all" on every element, 143 and 158 times; durations of 10 ms or less, a threshold chosen to fit the usual resets of 0.01ms and 0.01s, no longer count as motion, except an animation driven by scrolling, whatever its duration, and one that keeps repeating at that speed for more than 0.1 s in all, which still count as motion. Read the ranking as one observation, not a benchmark: runs, reviewers and widths were too few to separate the middle places.
- Skullet is not listed in [tools.md](tools.md). In 0.0.3, shape snapshots in local storage replace only Latin letters and digits with filler, so Korean text and attributes such as `title` and `href` are stored as they are. This was read in its code (`snapshot.ts`), not run in a browser. Recheck the current behaviour.
