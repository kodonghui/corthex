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

| Name | What it is | Instruct like this |
| --- | --- | --- |
| Easing | Curve by which speed changes over time | "Entrance curve cubic-bezier(0.23, 1, 0.32, 1)" |
| Ease-out (decelerate) | Starts fast, slows to a stop; for entrances and responses | "The menu decelerates over 200 ms" |
| Ease-in (accelerate) | Starts slow, speeds up; only for exits leaving the screen | "The dismissed panel accelerates away over 195 ms" |
| Ease-in-out | Starts and ends slowly; moving within the screen | "The active indicator moves over 250 ms on the within-screen curve" |
| Linear | Constant speed | "A determinate progress bar moves with the reported value" |
| Overshoot | Goes slightly past target then settles | "The done indicator reaches 102% then settles, once" |
| Bounce | Quickly decreasing successive rebounds | "Omit bounce for repeated press feedback" |
| Spring | Physics-computed movement, useful when interrupted | "A sheet dragged to close uses a spring with bounce 0.2" |
| Stagger | Several items start slightly apart | "Four items 40 ms apart, in order of importance; keep input enabled" |
| Continuity | Motion keeps state and position when direction changes | "When reopening a closing menu, reverse from its current position" |

## 2. Motion that serves the task

Four ideas from the principles of animation are often enough: easing, anticipation, follow through and overlap.

| Name | What it is | Instruct like this |
| --- | --- | --- |
| Anticipation | A small change ahead of a main action | "Press feedback before the opened menu appears" |
| Follow through | A secondary part settles after the main action | "Settle the secondary indicator without delaying the selected state" |
| Overlapping action | Related changes start or stop at slightly different times | "The selection surface and check indicator settle together, neither blocks input" |
| Secondary action | A smaller change that explains the main one | "Show the spinner together with the busy state's actual label" |
| Alignment and continuity | Related UI elements move with the change, without stretched copy | "When a row arrives, shift the rows below it rather than covering them" |

Never squash names, numbers or prices. The exact copy remains readable. Avoid shaking, strong zoom and parallax on working screens; reduced motion drops changes of size and position. Flashes must follow [checklist.md](checklist.md).

## 3. UI transitions and implementation

| Transition | Use | Implementation |
| --- | --- | --- |
| Crossfade | Appearance/disappearance or changing content | Opacity on the old/new states, retaining layout |
| Slide or push | Panel, drawer or navigation | Translate from its origin; keep content reachable |
| Pop-in | Tooltip, menu, small popover | Start at 0.9–0.97× and zero opacity, with the correct transform origin |
| Reorder | Moving an item within a list | Translate affected items and keep their identities |
| Drag and settle | A viewer, movable panel or swipe dismissal | Follow pointer, then settle from actual release velocity |
| Line or fill reveal | State feedback with a known value | Show the exact source value and make the final state available without motion |

Choose the simplest property names in CSS, or a Web Animations API/spring implementation for interrupted motion. Animate `transform` and `opacity`; no `transition: all`, no waiting for an animation before accepting input. Match durations and curve values from [motion-values.md](motion-values.md). Under reduced motion retain the meaningful immediate state, with an opacity or colour change if useful.
