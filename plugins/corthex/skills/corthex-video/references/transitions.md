# Joining shots: which transition, and where the full method is

Source: Film Director transitions (Apache-2.0, memoryoffish/film-director-skill-plugin, commit 9b03472, in Chinese at [../originals/film-director/transitions/](../originals/film-director/transitions/)) and HyperFrames motion.md (Apache-2.0, heygen-com/hyperframes, commit 3763687, at [../originals/hyperframes/references/motion.md](../originals/hyperframes/references/motion.md)). This page is our English summary and selector; the numbers below are copied from those files. Open the one original file for the join you chose.

## 1. Decide joins in the scene document, not in the edit

Choose the join of every seam when writing the scene document's shot list. Generation must shoot what the join needs (the occluder covering the frame for a few seconds, the last seconds kept for an extension). One method carries the film, two or three others accent key points, and the opening and ending mirror each other. No two neighbouring seams use the same accent; at most three accent kinds. Most seams inside one scene are hard cuts.

## 2. Generated clip to generated clip (Film Director)

| Situation | Join | Open |
| --- | --- | --- |
| One person passes through several places, one-take feel | Occlusion: a large, dark, smooth, defocused object crosses close to the lens and covers the whole frame; cut on a fully covered frame | `occlusion.md` |
| Same place, continuous action longer than one generation | Extension: feed the last ~3 s of A as reference video; cut where the model's replay still matches A, ending A early if needed | `extension.md` |
| Before any chaining | Pick the tail frame: everything B needs is in frame, the face is still (compare end, −0.05, −0.4, −0.8 s), no cut mid-sentence; extract raw frames, not screenshots | `tail-frame.md` |
| Very different places (ground ↔ sky) | Bridge: generate the camera journey separately with the first frame only; hide each call boundary in a full-frame cloud or fog | `bridge.md` |
| A photo, painting or screen becomes real; memory in/out | Media change (push in + extension); glow flash that never reaches pure white, longer when returning from bright to dark | `optical.md` |
| Full-frame same colour, or same shape, on both sides | Colour match (hard cut, no grading or scaling); graphic match (scale A up, never B down) | `match-cut.md` |
| Walk into a dark passage, come out somewhere new | Doorway: end on a closed door in dim light; compensate brightness in the edit | `doorway.md` |
| Rush through a tunnel to a new place | Zoom through: radial blur across the cut, A scaled more than B so the exit matches | `zoom-through.md` |
| Use rarely | Whip pan (artificial horizontal blur 6 frames each side, peak ~1/5 of frame width, B settles in ~1 s); extremes (A ~3 s then hard cut, audio cross-fade ~0.05 s) | `whip-pan.md`, `extremes.md` |

After generation, check every seam with the file's "生成后检查" list (post-generation check) and inspect both sides frame by frame: automatic checks miss full-frame and same-colour dissolves. A failed seam is regenerated only within the approved budget and attempt limit.

## 3. Composed overlays and screen recordings (HyperFrames)

For transitions built in the composition (UI recordings, titles, cards), use the measured table "Transitions with a cause" in `motion.md`: 3–5 kinds per film, each caused by something on screen; at most a third of seams between beats are hard cuts; worlds never crossfade. Examples: iris from the click `clip-path: circle()` 0.15 s; dip cut darkening ~40% for 3 frames; whip smear 0.13–0.3 s; colour flood ~0.4 s `power2.inOut`. Cut at the fastest frame of a move, with matching direction and speed on both sides.
