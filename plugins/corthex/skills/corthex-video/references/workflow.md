# Production workflow

Use a shot to communicate a change, not to fill time. A scene is one story unit; a shot is one continuous view; a cut is the edit between shots. A generated keyframe here is a supplied still, not a promise that the model will reproduce pixels. Treat a real product recording as evidence, not as an illustration to regenerate.

## First approval: the scene document, before gate A

Start in the project's chosen records location (`records.location` in its project settings, otherwise the profile's `records.hub` or configured records location). Use the `corthex-record` conventions; do not impose a project name, document name or a particular storage service. If neither location is set, ask once. Write in this order:

1. **Whole storyboard first:** one table, covering the entire run, with chapter number, title, intended content and duration. For a presentation, put the matching approved SCENE ID with the chapter number; keep the existing five-column stage table intact. Total the duration.
2. **Each chapter:** title → spoken sentence → screen. Write the actual sentence to be delivered (the line to communicate even if the video is silent). Describe what appears, where on screen, at the moment that line is delivered, and all numbers/units with titled sources or state that no number is needed. Keep production notes in this document, not in the picture.
3. **A video chapter's screen:** specify the cut sequence, what moves where and how (subject, camera and overlay are distinct), each cut's duration and associated moment of the spoken line. Tie cut times to the chapter's duration, with no unexplained gap. Mark the source kind for each cut: generated imagery, recorded footage, actual screen recording or proposed code scene.
4. **Agreement:** have the user review the whole document and agree to its recorded revision. Do not generate any asset, video or render anything before that agreement, even a draft or a free generation/render. This is a distinct first approval before gate A (production plan and spend). Reuse an agreed handoff only when it already contains these fields and the user's own recorded agreement to that revision; a delegated stage checkpoint alone does not substitute; if content changes, get the new document agreed.

Document template (planning and records only):

| Chapter (SCENE ID for a talk) | Title | Intended content | Duration |
| --- | --- | --- | --- |
| 1 (SCENE-001) | [title] | [one message and the source that makes it credible] | [seconds] |

For each entry: **Title**, then **Spoken sentence**, then **Screen** (placement, source/numbers, ordered cuts with movement and duration). Plan these in text/table first; no generated storyboard stills or rendered animatic at this point.

## 0–8: what moves the work forward

| Step | Inputs and action | Output | Pass condition | Failure and correction |
| --- | --- | --- | --- | --- |
| 0. Brief | Audience, venue, deadline, one message, available evidence and approved materials | Duration, aspect ratio, playback/fps/colour space, sound, path, fallback and provisional budget | The path fits the event and the facts can be sourced | Starting in portrait for a wide venue; choosing an unavailable engine. Set the format first |
| 1. Story | For a talk, approved script and SCENE table; for standalone work, its brief and narration | Scene document: whole storyboard table, then title, spoken sentence, screen and ordered cut detail for each chapter; sourced numbers and duration | The user agrees to the document's recorded revision (first approval); no generation or rendering before agreement | Feature list instead of a story; unsupported claims or too much text. Cut or source them |
| 2. Art direction | Rights-cleared references, existing product/brand material; describe a few possible directions before any generation call (free or paid) | Style rules, character/object identities, proposed backgrounds and shot types | A direction can be repeated across shots without imitating another work | Every shot uses a new look; no room for captions; no rights. Clarify the design |
| 3. Storyboard and assets | Shot list, style, requested providers, exact files/destinations and cost ceiling. Obtain gate A, then generate allowed stills or select filmed/recorded media | Character sheet, background plates, selected first/end keyframes and a contact sheet; gate B | Person approves the assets; faces, props, space and caption areas agree across shots | Bad pose/lighting or incompatible anchors. Fix stills rather than wasting motion calls |
| 4. Animatic | Approved board, scratch narration timed from the agreed lines or read aloud, not the final voice, and music timing | Still-based rough timeline, shot trims, reads and beats | Entire message and presenter handoff fit the duration; enough time to read | Video is made before knowing its length; text rushes. Adjust the timing before motion |
| 5. Motion | Gate B's selected assets, shot-specific actions and authorized generation capability, or real footage/recording | Candidate clips, selection and rejection notes, provider/task/cost history | Subject, camera intent, physics, end state and continuity pass on playback | Face/hand/prop drift, unplanned cuts, flicker, morphs. Change one variable, split shot or stop at budget ceiling; unavailable generation stops the path |
| 6. Edit | Selected clips, timeline, actual recordings, scratch narration and approved sound | Rough cut with exact IN/OUT, grade, colour space, sound stems, transitions | Cut boundaries, eyelines, pacing, visual continuity, evidence and sound agree; lock the picture, then return the lines to `corthex-present` for the per-screen line check (for a standalone video, check with the user here) | Random transitions, drift, time jumps, different colour or frame rates. Fix the edit or the one bad shot |
| 7. Compose | Sourced copy, actual data/marks, captions, locked clips and final narration made from the lines agreed after picture lock (when there is narration), with approved sound | Exact overlays, subtitle files, final mix and reproducible master | The user's recorded agreement to the locked picture and its lines predates final narration and the final video; text/glyphs/units match their source; captions, clear audio, timing and rights pass | Generated text, late fonts, missing letter, unclear number, hard-to-read caption. Change the overlay, not the approved scene |
| 8. Verify and deliver | Actual output, manifest, approval records and target playback environment | Final MP4, poster, captions, editable sources, review report and fallback | Automated file checks plus human watch/listen of the full master (gate C) and a rehearsal on the actual playback setup | A still is not a review; codec, playback or sound not tested. Report limits, fix and recheck before approval |

Only after the scene document agreement, gate A approves the intent, the shots (including any narrowly scoped code scene), the budget and the file/provider/destination list before making production assets or requesting any external generation (free or paid). Gate B approves the actual images and keyframes, before image-to-video. Gate C requires the full edited playback, not merely a contact sheet or numeric score. If the message, approved path, engine, rights, cost ceiling or data transfer changes, obtain applicable approval first. Do not automatically substitute code imagery or another provider when generation is blocked. A plan may proceed with an already authorized recording or stills only if that path is the approved choice.

At picture lock, include the exact on-screen copy, values and other visual overlays in the checked preview, not only the raw plates. Place each scene's capture and line together, review them with the user through the per-screen line check, and record the agreed storyboard revision as `storyboard_agreed` for the video ID. In standalone work, perform the same review here; do not start a separate presentation stage. Even if the lines are unchanged, record agreement on the locked picture and the lines. Make the final narration only from that revision, then check words and duration before final composition. Do not generate paid scratch narration before this agreement: estimate from the agreed text or read it aloud. Fit the final narration by holding the checked picture at its agreed cues when needed, then verify the timing and full playback. If a line or screen changes later, renew the agreement and remake that scene's audio. This check leaves the first approval and gates A–C intact; previews after the first approval still follow the storyboard render record rule.

## Candidate and timing plan

- The number of attempts is a budget, not a quality metric: start with 2–4 still candidates, two motion candidates plus one targeted correction per shot. Choose using the approved style and message, ideally comparing at the same size without the model names first. Keep rejections and spend. Fix the failed shot only. A safety rejection is not a reason to try another provider; report the block.
- In an opener, put the problem or curiosity in the first 2–4 s and make the direction clear by about 6 s. One short sentence or idea per scene; use the venue's reading time. A 4–8 s generated shot with 0.5–1 s handles can supply a 2–4 s edited cut; demonstrations may need 4–10 s or longer. Avoid speed changes that make actions unnatural or hide a defect. These are starting points, not requirements to cut on every beat.
- Let a returning motif or change in scale carry the story. Vary the wide, medium and close views; keep the line of action and eyeline. One main action and one meaningful camera move are usually enough. Avoid a slow zoom on every shot, a cross dissolve at every boundary, arbitrary neon/glow/particles, decorative gauges, giant empty gradient panels, moving text while people read, and scene layouts that would fit any product unchanged.
- If a diagram, chart or kinetic typography really is the message, it can be an explicitly approved code scene. Generate an approved diagram with `corthex-diagram` in the stage theme. For that case only, examples of useful information patterns include a step-by-step reveal, a sourced comparison at the same scale, or a single sourced number. Use the pattern, not an imported prompt or copied video. Most scenes still start from images/footage, not graphical placeholders.

## Example: a 24-second opener

This is a planning example; replace the message and the real evidence with the approved project sources. The generated subjects do not impersonate actual customers. Do not put the planning labels, IDs or production explanations on screen. The production plan uses 6 seconds of source for a 4-second cut, with a real screen recording in the evidence shot. First write the document in the records location, for agreement:

| Chapter (SCENE ID for a talk) | Title | Intended content | Duration |
| --- | --- | --- | --- |
| 1 (SCENE-001) | Searching | Show the problem | 8 s |
| 2 (SCENE-002) | A place for the work | Show the change | 4 s |
| 3 (SCENE-003) | A result | Demonstrate the approved actual result | 8 s |
| 4 (SCENE-004) | Resolution | Return to the visual motif and hand off to the presenter | 4 s |

**Chapter 1** — Title: Searching. Spoken sentence: [approved problem sentence]. Screen: desk/person in the wide view for 4 s, then the hand reaches among objects for 4 s as the line is heard; no numeric claim.

**Chapter 2** — Title: A place for the work. Spoken sentence: [approved solution sentence]. Screen: the same room and character in an organized setting, camera tracks sideways for 4 s; compose the sourced solution name later.

**Chapter 3** — Title: A result. Spoken sentence: [approved evidence sentence and exact value, with the titled test record]. Screen: the approved real recording shows the action and result for 4 s, then the character reacts for 4 s; overlay the recorded value/unit, not a predicted one.

**Chapter 4** — Title: Resolution. Spoken sentence: [approved closing sentence]. Screen: return to the original motif for 4 s, with the authorized logo and exact title composed later; hold the last message at least 2 s.

Total: 24 s. Replace the placeholders with real approved copy and evidence, then obtain agreement; do not generate an animatic or storyboard stills until the scene document agreement, and do not generate assets until gate A. The following shot list expands that plan:

| Scene / shot | Edit time / source length | Picture and action | Camera / cut | Information and audio |
| --- | --- | --- | --- | --- |
| SCENE-001/01 | 00:00–00:04 / 6s | Wide view of a person pausing at a desk with scattered work materials; approved character and room | Gentle push-in | Environment sound; a sourced short hook, if needed |
| SCENE-001/02 | 00:04–00:08 / 6s | Same person's hand searches for an object, same position and light | Detail cut, locked camera | Narration; no legible invented text on props |
| SCENE-002/01 | 00:08–00:12 / 6s | Same location, an organized working arrangement, two approved anchor stills | One lateral track, match movement | Music turns; later overlay of the approved solution name |
| SCENE-003/01 | 00:12–00:16 / recorded with handles | Real product action and result from the rehearsed revision | Cut, crop only where the real action stays clear | Sourced actual result and unit; click/narration |
| SCENE-003/02 | 00:16–00:20 / 6s | Original character uses the result; preserve identity and eyeline | Reverse to the person, same spatial axis | Sound bridges the cut; no invented customer quotation |
| SCENE-004/01 | 00:20–00:24 / 6s | Visual motif returns resolved; clean area for the ending | Calm view, hold final message at least 2 seconds | Approved logo/title, music ends, presenter handoff |

Keep the presentation's `ID | Message | On screen | Narration | Time` columns and SCENE IDs untouched. Shot suffixes and durations live in the separate shot table, not a new stage or ID family. If a shot reveals a problem with the approved presentation, return to its owner rather than silently rewriting the scene or inventing evidence.

## Evidence for this approach

- [Veo generation best practices](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/best-practice) and [Runway Image-to-Video Prompting Guide](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide) recommend a high-quality input image and concrete motion direction (checked 2026-12-08).
- [How Google used generative media at I/O 2025](https://blog.google/innovation-and-ai/products/generative-ai-io-keynote-2025/) documents visual planning with image assets before video generation and shot changes after review. [Studio Dave's conference opener](https://www.studiodave.co.uk/work/conference-opener) documents still/storyboard approval before motion, multiple attempts and separate sound. [Cascale opening film production](https://pixeldustdesigns.co.uk/work/cascale/) separates generated footage from built motif, type and grade (checked 2026-12-08). These are makers' own reports, evidence for their process, not a ranking of engines or a guarantee of quality or cost.
