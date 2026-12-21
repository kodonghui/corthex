# Motion values

These lengths and curves are for UI, such as buttons, menus and modals. When the product has a design contract (any of the four parts listed at the top of [the skill](../SKILL.md): stage `mockup` tokens, stage `wireframe` screen definitions, an approved design policy or an approved `DESIGN.md`), its values come first. `[default]` marks a value this skill chose where sources disagree (the table of choices in [sources.md](sources.md)).

## 1. Decide whether it moves at all (UI)

Decide by how often people see it, as in [animate](../originals/emil-skills/skills/animate/SKILL.original.md) step 1: more than 100 times a day or started from the keyboard, no motion; dozens of times, cut it down; now and then, standard; rarely, delight is allowed. Name the reason (step 2) or remove it.

- Dashboards and work tools get no entrance effects, only motion that answers what the user does.
- Never carry information by motion alone, and never make people wait for a motion to finish.

## 2. Curves, as values rather than names

"ease-out" has different values in different tools. Write `cubic-bezier` values in requests and in code.

**This skill's UI curves** `[default]`

| Where | Value |
| --- | --- |
| Appearing and disappearing (most UI responses); when unsure, this one | `cubic-bezier(0.23, 1, 0.32, 1)` |
| Moving within the screen | `cubic-bezier(0.77, 0, 0.175, 1)` |
| Drawers and sheets (an iOS feel) | `cubic-bezier(0.32, 0.72, 0, 1)` |
| Hover and colour changes | `ease`, which is `cubic-bezier(0.25, 0.1, 0.25, 1)` |
| Things that keep going (progress bars, tickers) | `linear` |
| Only exits that leave the screen completely | `cubic-bezier(0.3, 0, 0.8, 0.15)` (M3 emphasized accelerate) |

- An accelerating curve (ease-in) looks sluggish in its first moment, so it is not for UI responses such as a press or an opening. Use it only for exits that leave the screen completely. Make the way out shorter than the way in (MUI's defaults, from the first Material guidelines: 225 ms in, 195 ms out).

**Same name, different values (for comparison)**

| Name | Value |
| --- | --- |
| CSS `ease-out`, `ease-in`, `ease-in-out` | (0, 0, 0.58, 1), (0.42, 0, 1, 1), (0.42, 0, 0.58, 1) |
| M3 emphasized decelerate, emphasized accelerate | (0.05, 0.7, 0.1, 1), (0.3, 0, 0.8, 0.15) |
| M3 standard, standard decelerate, standard accelerate | (0.2, 0, 0, 1), (0, 0, 0, 1), (0.3, 0, 1, 1) |
| M3 legacy (the first Material curves): standard, decelerate, accelerate | (0.4, 0, 0.2, 1), (0, 0, 0.2, 1), (0.4, 0, 1, 1) |
| GSAP | Names such as `power2.out` and `back.out(1.7)`. To match a value, give `CustomEase` a path such as `M0,0 C0.23,1 0.32,1 1,1` |

- For an entrance that "comes in strong and settles long", use M3 emphasized decelerate (0.05, 0.7, 0.1, 1). M3's curve named plain "emphasized" is drawn from two cubic segments; where a tool takes a single `cubic-bezier`, such as M3's web tokens, it is written as (0.2, 0, 0, 1), the same as standard. Do not pick a curve by its name.

## 3. Lengths (UI)

| Element | Length `[default]` | Material 3 duration tokens (for comparison) |
| --- | --- | --- |
| Press feedback | 100–160 ms | Short: 50, 100, 150, 200 |
| Tooltips, small popovers | 125–200 ms | |
| Dropdowns, select lists | 150–250 ms | Medium: 250, 300, 350, 400 |
| Modals, drawers, page transitions | 200–300 ms; up to 500 ms with the reason written down | Long: 450, 500, 550, 600 |
| Promotional and first-screen staging | Longer is allowed | Extra long: 700, 800, 900, 1000 |

- The cap is 300 ms. Only screen-sized panels (modals, drawers, pages) go up to 500 ms, with the reason written down.
- Closing is faster than opening: about 60% of the opening time (250 ms in, 150 ms out for a menu or modal; a tooltip comes in at 125–150 ms and leaves in about 50 ms). What the person controls is slow (hold to delete, 2 s `linear`), what the system answers is fast (200 ms back on release).
- Delay only the first tooltip; the next ones appear at once.
- Groups that enter together: one entrance per container, uneven gaps of 30–80 ms in order of importance, exits together and shorter; rules and code in [choreograph](../originals/emil-skills/skills/choreograph/SKILL.original.md). Never block input while it runs.

## 4. Springs

Motion computed from physics instead of a fixed time. It suits motion that can change direction midway, such as dragging.

- Start from `{ type: "spring", duration: 0.5, bounce: 0 }`.
- Bounce `[default]`: 0, 0.1–0.2 only for motion that follows the user, such as dragging.
- The conversion: for a bounce above 0, **damping ratio = 1 − bounce** (a damping ratio of 1 means no bounce; the smaller it is, the more it bounces). For a bounce of 0 or below, damping ratio = 1 ÷ (1 + bounce), so a negative bounce approaches more slowly without bouncing. Flutter's `SpringDescription.withDurationAndBounce` uses this formula; SwiftUI and Motion offer the same duration and bounce controls.
- Turning a duration into stiffness differs between tools (Motion alone computes `duration` and `visualDuration` differently). Do not convert by hand; use the tool's own parameters.

## 5. Starting shapes and implementation (UI)

- Start from the recipe: [animate/RECIPES.md](../originals/emil-skills/skills/animate/RECIPES.md) has the button, popover, tooltip, modal, drawer, toast, accordion, stagger, hold-to-confirm, tab and crossfade code with their origins, start scales and curves. Never `scale(0)`; popovers grow from their trigger, modals from the centre; hover only inside `@media (hover: hover) and (pointer: fine)`.
- For invalid input, the field border and inline error remain until the value changes. Update the message after revalidation. A brief shake can draw attention when motion is allowed, and uses the UI cap in section 3.
- Drag and swipe: [gestures](../originals/emil-skills/skills/gestures/SKILL.original.md) (track 1:1 while the finger is down, release by distance or velocity, no transition while dragging, `touch-action` on the drag axis).
- Nothing pops in or out: what appears has an entrance and stays in the page until its exit has finished.
- Move only what changed: a number rolls only its changed digits, and the text after it moves by the measured difference.
- Settle a control's size before its label changes: the label, busy and done states share one box sized for the largest, so the button does not jump.
- Move what the change affects too: a new row pushes the rows below it down, and a surface that resizes never stretches its text.
- An open popover, menu or sheet keeps the edge it opened from fixed while its list changes; reserve the height of its longest list. Measure a popup before showing it, so it opens at its final size instead of correcting itself midway.
- Only `transform` and `opacity` move, never `transition: all`. When motion stutters: [animation-performance](../originals/emil-skills/skills/animation-performance/SKILL.original.md) (16.7 ms frame budget, three property tiers, `drop-shadow` instead of animated `box-shadow`, no parent CSS variable driving children). When it must survive being interrupted: test it with [interrupt-ui](../originals/emil-skills/skills/interrupt-ui/SKILL.original.md) at 30% and 70%.
- Reduced motion (`prefers-reduced-motion: reduce`): reduce the motion, do not remove it. Drop changes of position and size, and keep the changes of opacity and colour that help understanding. Replace a live background drawn on a canvas with one still frame, and pause it when the tab is hidden. A looping demo shows its poster frame instead.

```css
.sheet { transition: transform 300ms cubic-bezier(0.32, 0.72, 0, 1), opacity 200ms cubic-bezier(0.23, 1, 0.32, 1); }
@media (prefers-reduced-motion: reduce) {
  /* The position changes at once; only the opacity fades */
  .sheet { transition: opacity 200ms cubic-bezier(0.23, 1, 0.32, 1); }
}
```
