# Scene document and production workflow

## 1. Story

Start at the project's records location (`records.location`), otherwise the profile's configured records location (`records.hub` where set). Follow `corthex-record`. If neither is set, ask where the document belongs. Reuse an agreed presentation handoff only when it contains the complete document below and the user's personal agreement to the same revision and scope. Keep the presentation's five-column SCENE table and its IDs intact.

1. Use the first line of the scene document to say why the video is being made and where it will be used. Say if it is a test or practice video. If the request omits either purpose or destination, label the proposed answer as an assumption and confirm it in the same agreement as the rest of the document. Write the message in one sentence. Identify the audience, deliverables, aspect ratio, duration, deadline, and whether the video uses speech, music, effects or silence. Read existing media and records to locate evidence and estimate the work.
2. Follow that line with the **whole storyboard**, one table covering the entire running time. Link each chapter of a presentation video to its matching approved SCENE ID. Then write each chapter in this order **title → spoken sentence → screen**. For a silent work, write the sentence the image must communicate. For the screen, give the cut sequence, what moves where and how, each cut's duration, evidence or source, and any numbers/units with titled sources.
3. Give the opening expectation, the event that changes it, the last state, the shot and visible evidence of that state, and how long viewers can see it. Include the route per shot or layer, look references or a description of the look to match, expected time, and time, cost and disk ceilings. List any proposed outbound files, providers and destinations. Give claims awaiting evidence a visible status in the document and resolve them before accepting those shots. For existing-footage edits, include the selected original IDs, versions and use spans in the edit list for agreement.
4. Have the user agree to an immutable revision of the complete scene document. Do not make assets, generate video or render anything before that agreement, including a box-scene preview. A delegated stage checkpoint alone does not substitute.

| Chapter (SCENE ID for a talk) | Title | Intended content | Duration |
| --- | --- | --- | --- |
| 1 | The unlit lamp | A marble has to reach a switch | 2 s |
| 2 | Contact | The marble rolls onto the plate and the light turns on | 5 s |
| 3 | The lit wall | The marble rests on the plate and the wall remains lit | 3 s |

Example, chapter 3. **Title** The lit wall. **Spoken sentence** “It stays lit when the marble stops.” **Screen** A held wide shot for the last 3 s, with the marble resting on the right and the illuminated wall visible behind it. No numeric claim. The shot gives the answer before any logo or end card. The same 10 s can be one unbroken shot with three story beats. The durations are choices for this example.

The result must answer the opening promise in the picture. A logo, end card or line that introduces the presenter cannot establish the result by itself. For a loop, let the result register on the first play, then check the last-to-first picture and sound across repeats. [Blender Studio previs and layout](https://studio.blender.org/training/ice-cream-parlour-previs-and-layout/) · [Continuity editing and event segmentation](https://pmc.ncbi.nlm.nih.gov/articles/PMC3208769/)

## 2. Rough cut

Build [the timeline](timeline.md) after agreement. Assemble a playable, low-resolution cut of the entire piece from blockouts, stills, draft graphics and actual recordings as appropriate. Read the proposed lines aloud or estimate their timing without paid scratch narration. Put temporary sound cues in place to test rhythm. [Share the rough cut](checklist.md#6-review-record) and continue when it passes.

Record product evidence early if access is available. A placeholder can mark a missing source, but a claim or an ending depending on that source cannot pass until its evidence is present. Apply the [capture checks](route-capture.md). Play the cut muted at normal speed and name the ending frame or range and what proves the result. Look for readable poses, motivated cuts and a long enough hold at the destination's scale. If possible, show a narrative rough cut muted to a fresh reviewer without briefing them. Record what outcome they identify and where, or record that the test was not run. This is an optional diagnostic.

Replace uncertain look or cost assumptions with a short finish-quality test after agreement. Record representative time, peak memory and disk, then update the estimate before committing to the run. Keep hands-on time, machine elapsed time, approval wait, credits and cash separate. Count shared editing, encoding and playback once. Continue only within the agreed limits. [Blender Studio workflow](https://studio.blender.org/tools/pipeline/workflow) · [Disney editorial and sound](https://disneyanimation.com/process/editorial--sound/)

## 3. Production

Finish the most uncertain shot the ending depends on. Replace rough sources in place and recheck adjacent cuts and the ending in the whole edit. Check exact events on the responsible layer and in the composite. Check ordered events within their windows. Recheck stale input or cache versions before passing production. For hybrid shots, require the used layers and the composite to be final. Add the actual words, numbers, logos and captions and lock the cut order, lengths and retimes. Use [composition](compose.md) for the exact overlays and the checked preview.

For a video with edited or newly recorded speech, or any presentation video, place the final capture for each scene beside its lines. Use the user's personal agreement to the locked picture revision and those lines before final narration or final video rendering. For a presentation, send the captures and lines at picture lock to `corthex-present` and get back the recorded personal agreement for the same video and storyboard revision. Do this even if the lines stayed the same or a presentation video has no speech. Save the approved timeline or agreed footage edit list as an immutable copy. Link its hash to the agreement record and manifest, as described in [the comparison procedure](timeline.md#compare-against-agreement). [Disney editorial and sound](https://disneyanimation.com/process/editorial--sound/)

## 4. Finishing

Before final recording and again before final rendering, compare to the agreed timeline or edit list with `timeline-check.py --against` when applicable. Agree on changed scenes again and remake affected audio as needed. Make the final voice from the agreed lines where narration is needed and compare its words and length. Finish [sound, color and encoding](compose.md) and apply any required [disclosure](rights-and-cost.md#disclosure). Run the [delivery checklist](checklist.md) on the actual encoded file and play it from beginning to end on the target setup. Recheck the ending in that file. With no blocking defects (P0), the file is awaiting review. [Share it for review](checklist.md#6-review-record). The user must watch and listen through the entire final file and approve that file for the work to be complete. Replacing the file requires a new playback check and approval.

## When to ask

| Point | What the user decides |
| --- | --- |
| Scene document, always | Story, ending, routes, look, time and cost limits |
| Locked picture and lines, for speech or a presentation | The reviewed picture and the lines to record or hand over |
| Final file, always | Whether to use the file after full playback |
| Before a new look | A character or brand look outside the agreed style, including a new reference image when that choice is needed for paid motion |
| Before crossing an agreed ceiling | Whether to reduce scope or increase the time, cost or disk limit |

Reuse exact existing permission. Ask separately for purchase, account creation, external transfer or publication. Use [the transfer and cost checks](rights-and-cost.md) at execution. Keep conditionally omitted reviews marked not applicable with a reason. Record outstanding or withdrawn decisions as such.

## Render agreement

Use `corthex-record` and `corthex/references/stage-contract-events.md`. Before each video render (including previews), read the latest agreement or withdrawal record for the same video ID (`target_id`) and immutable storyboard `version`. Require `storyboard_agreed` from the user. If missing or withdrawn, stop and obtain agreement. Record `render_started` with that same pair only at actual render start. Use a new version and obtain agreement if the storyboard changes.

For each batch, verify the agreed source hashes and free space on the output volume. Apply the agreement check and record `render_started` immediately before drawing the first new frame in that batch. Include the frame range and render settings in the event evidence.

Record initial agreement and any required picture-and-lines agreement separately as `storyboard_agreed`. Tie the latter to the exact reviewed picture revision and lines in the evidence. Check that scope separately before final narration or final rendering even when the storyboard version stayed the same. Record withdrawal as `storyboard_agreement_withdrawn`. Preserve the user's words, place and decision time in the authorized record and link it from the [manifest](manifest.example.json). The common trace audit checks event order for the video and storyboard version. The live check still compares the scope of the picture-and-lines agreement.

## Retries and stopping

| Work | Stop or escalate when |
| --- | --- |
| Story | Stop revising when it has a result, visible evidence and a hold. If still weak after three revisions, show two alternative endings. |
| Rough cut | Stop revising when the result can be identified in a frame or range. After three passes without that result, share the cut and name the blocker. |
| Look test | Stop when light, materials, contact and framing match the agreed look. If two successive tries bring no improvement, stop and show the difference. |
| Production | Stop on a passing shot. After two failures for the same reason, change the diagnostic. Pause before crossing a ceiling. |
| Finishing | With no P0, hand off for final review. If a P0 can only be fixed by changing the agreement, obtain agreement to the change first. |

Keep accepted work and isolate a blocked layer when the other work is independent. When a proposed fix changes an agreed result, scope, look, route or delivery format, return to the affected decision. Use [the timeline](timeline.md) to find every affected shot.
