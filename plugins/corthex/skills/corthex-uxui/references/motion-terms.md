# UI motion terms and instructions

Write a motion instruction as **[which part, on which screen] + [motion name] + [time in milliseconds] + [curve values and order]**. Give the states and the result of interrupting it. Feeling words such as "smooth" or "natural" come out differently each time. The numbers for time, curves and springs are in [motion-values.md](motion-values.md); choose two or three curves by role and reuse them.

## Turning feeling words into candidates [proposal]

| Feeling word | Candidate A | Candidate B |
| --- | --- | --- |
| Smooth | Decelerating `cubic-bezier(0.23, 1, 0.32, 1)` over 200 ms | Within-screen translation on the ease-in-out curve over 250 ms |
| Snappy | Press feedback at 100 ms with no bounce | 160 ms deceleration from 0.97× to the resting size |
| Bouncy | Small overshoot once to 102% then rest | A spring at bounce 0.1–0.2 for a dragged sheet |
| Orderly | 40 ms stagger on a short list, input stays enabled | The same 200 ms response for all selected states |

## 1. Timing and feedback

Definitions of these and about 90 more terms (origin-aware, rubber-banding, shared element, view transition, perceptual duration, layout thrashing, jank): [animation-vocabulary](../originals/emil-skills/skills/animation-vocabulary/SKILL.original.md). Use its exact term in the instruction.

| Name | Instruct like this |
| --- | --- |
| Easing | "Entrance curve cubic-bezier(0.23, 1, 0.32, 1)" |
| Ease-out (decelerate) | "The menu decelerates over 200 ms" |
| Ease-in (accelerate) | "The dismissed panel accelerates away over 195 ms" |
| Ease-in-out | "The active indicator moves over 250 ms on the within-screen curve" |
| Linear | "A determinate progress bar moves with the reported value" |
| Overshoot | "The done indicator reaches 102% then settles, once" |
| Bounce | "Omit bounce for repeated press feedback" |
| Spring | "A sheet dragged to close uses a spring with bounce 0.2" |
| Stagger | "Four items 40 ms apart, in order of importance; keep input enabled" |
| Continuity | "When reopening a closing menu, reverse from its current position" |

## 2. Motion that serves the task

Four ideas from the principles of animation are often enough: easing, anticipation, follow through and overlap.

| Name | Instruct like this |
| --- | --- |
| Anticipation | "Press feedback before the opened menu appears" |
| Follow through | "Settle the secondary indicator without delaying the selected state" |
| Overlapping action | "The selection surface and check indicator settle together, neither blocks input" |
| Secondary action | "Show the spinner together with the busy state's actual label" |
| Alignment and continuity | "When a row arrives, shift the rows below it rather than covering them" |

Never squash names, numbers or prices. The exact copy remains readable. Avoid shaking, strong zoom and parallax on working screens; reduced motion drops changes of size and position. Flashes must follow [checklist.md](checklist.md).

## 3. UI transitions and implementation

| Transition | Use | Implementation |
| --- | --- | --- |
| Crossfade | Appearance/disappearance or changing content | Opacity on the old/new states, retaining layout |
| Slide or push | Panel, drawer or navigation | Translate from its origin; keep content reachable |
| Pop-in | Tooltip, menu, small popover | Start at 0.9–0.97× and zero opacity, with the correct transform origin. Open and close at different speeds: closing takes about 60% of opening (for example 250 ms in, 150 ms out) |
| Reorder | Moving an item within a list | Translate affected items and keep their identities |
| Drag and settle | A viewer, movable panel or swipe dismissal | Follow pointer, then settle from actual release velocity |
| Line or fill reveal | State feedback with a known value | Show the exact source value and make the final state available without motion |

Build from the recipe for that part in [animate/RECIPES.md](../originals/emil-skills/skills/animate/RECIPES.md); when several things enter together, [choreograph](../originals/emil-skills/skills/choreograph/SKILL.original.md); for anything dragged or swiped, [gestures](../originals/emil-skills/skills/gestures/SKILL.original.md). Values and the reduced-motion block come from [motion-values.md](motion-values.md), which wins where the recipes differ.
