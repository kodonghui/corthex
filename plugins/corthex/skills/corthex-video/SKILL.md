---
name: corthex-video
description: "Use when producing a video or MP4, such as a presentation opener, product introduction, explainer, timed demo or an edit of recorded footage: shot planning, character and image assets, image-to-video generation, editing, captions, sound and final playback checks. Not for deciding the overall presentation and its message (corthex-present), designing web/app screens or UI motion (corthex-uxui), or diagrams in documents (corthex-diagram)."
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.25.1"
---

# Video

Make the picture first, make it move, then edit and compose it with exact information and sound. The video is a deliverable, not another CORTHEX stage. The scene imagery and the deterministic composition are different jobs.

## Input and ownership

- For a CORTHEX presentation, take the approved script and five-column SCENE table from `corthex-present`, with the audience, messages, duration, aspect ratio, playback environment and authorized real recordings. If the approved script or table is missing, use `corthex-present` first. Keep each SCENE ID and its meaning, and keep the separate shot list linked to it. Do not change the approved presentation, its path, engine or evidence without its owner's approval.
- For standalone video, settle the one-sentence message, audience, length, aspect ratio and playback environment in a brief. Decide on narration, music or silence once for the whole video. Choose the source of each shot, deadline, output and fallback. Use the project's actual claims and the user's approved design, not a reference video's features, copy or characters.

## Required production rules

1. **Write the scene document first.** Before making a video or a timed moving presentation screen delivered as video/MP4 (including a deck's timed video fallback), put the entire storyboard in one table: chapter number, title, intended content and duration. For a presentation, link each chapter to its approved SCENE ID without changing the five-column SCENE table. Then write each chapter in this order: title → spoken sentence → screen. Describe the video cuts in order, what moves, where and how, each cut's duration, and any number and its source. Write the document at the project records location (else the profile's records location); if neither is set, ask where it belongs. Have the user agree to this document and record the agreed revision before generating assets, video or rendering anything. An earlier presentation document agreement counts when the user personally agreed to the same revision and scope; a delegated stage checkpoint alone does not substitute. This is the first approval, **before gate A**. A presenter-controlled HTML deck's interactive screens and UI transitions stay with `corthex-present` and `corthex-uxui` under their document/approval rules, not video gates A–C. See [workflow.md](references/workflow.md).
2. **Plan and approve before spending.** After the agreed scene document, three further human approvals are required — (A) the shot list, style direction, budget ceiling and exact list of files allowed to leave the device, including approved providers and destinations; (B) the asset and keyframe candidates selected before motion generation; (C) the person watches and listens to the entire edited video and approves it. Use prior approvals only if they cover this scope and recorded revision. Make generation calls (free or paid) only after gate A, within the approved budget and transfer scope. Account creation, purchase or new subscription belongs to the user; follow their profile's `ask_before` and do not pay or sign up for them.
3. **Scene imagery comes from generated imagery, filmed footage or actual screen recordings.** Make character, style, background and keyframe assets first; animate the approved assets with image-to-video. Do not draw characters, backgrounds or pictorial scenes with code shapes (HTML, SVG, canvas or similar). The only code-scene exception is when the form itself is the message: a data chart, information diagram or kinetic typography. Name it as a code scene in the brief, give its source and obtain explicit approval at gate A. The exception never covers drawing the actual product or inventing scene imagery.
4. **Stop if generation is unavailable.** If a key, account, payment, quota, safety policy, service outage or another prerequisite blocks the chosen generation model, stop the affected production path. Do not fall back to code-drawn imagery, an unapproved provider, an unapproved transfer or a workaround to safety or regional restrictions. Report the cause, when it can resume if known, and alternatives: editing authorized stills or actual recordings, another provider subject to approval, or waiting. Resume only on the approved choice.
5. **Exact information is composed after generation.** Add text, numbers, logos and captions as separate overlays in the composition stage, not by asking a generation model to draw them into the picture. Render Korean with an actual font. Use only sourced values and authorized logos; preserve exact wording, units and meaning. Keep production-only notes in the record or speaker notes, not the audience-facing picture; retain necessary evidence, captions and legally required disclosures.
6. **Product evidence is real.** Show an actual screen recording of the approved working product; get screen design or screen-walk help from `corthex-uxui` if needed. Do not redraw the product's UI, data, results or client reviews in a generated image, a faux UI or a code scene. Record the revision, actions and expected result. Use non-sensitive test material and redact or omit private data before any approved external transfer.
7. **Make choices, not just generations.** Start with 2–4 asset candidates per shot, then 2 motion candidates and 1 controlled correction within the approved budget. Stop and replan, within the same approved scope or after renewed approval, if the limit is reached. Review continuity and meaning across cuts; regenerate or edit only the failed shots. Do not reroll accepted scenes to fix a word.
8. **Reproducibility is in the composition.** Do not expect the generative model to reproduce pixels from the same prompt or seed. Save selected files and lock their hashes, the shot order, trims, fonts, copy, sound and engine versions in a manifest. Check "same t, same frame" only for the composition using these fixed inputs. See [compose.md](references/compose.md).
9. **Choose a current and authorized provider.** The dated table in [providers.md](references/providers.md) is a snapshot, not an availability guarantee. Recheck official documentation, model ID, limits, region, terms, price and the specific account's entitlement before production. The starting route, as checked on 2026-12-08, is Nano Banana 2.1 or GPT Image 2.6 for assets and the paid Gemini API `gemini-omni-1.2-flash` for first/last-frame motion; Kling 4.0, Seedance 2.5 and Runway Gen-4.5 are alternatives to evaluate. Do not start a call solely because a tool is named here.
10. **API or website:** use a documented API for approved batch production. Where a tool's feature is available only in its web UI (such as Flow's project editor), use the user's approved browser/automation route (such as Aside where configured), only if the service permits that use. Otherwise the user operates it and provides the file. Never bypass sign-in, access, regional, moderation or automation restrictions. Do not presume a host or credentials are available. No global installs or access changes.
11. **Secrets stay in the host secret store or environment variables.** Do not read or print key values, put them in the manifest, prompt, logs or report, or retain authorization headers or signed temporary URLs. Keep only non-secret task IDs, approved asset paths/hashes, model settings and the relevant cost and rights records. Do not upload source files or logs unless that transfer was authorized.

## Deliver and verify

Use [checklist.md](references/checklist.md) on the actual final file; its read-only [media-check.py](scripts/media-check.py) needs Python 3.8+ and the user's FFmpeg/ffprobe. Its numeric checks do not judge character consistency, exact glyphs, consent, meaning or the whole viewing experience. Report missing measurements as not measured and defects as P0–P2 notes, not a self-awarded score. Fix every P0. Rehearse offline on the target playback setup; `corthex-present` retains responsibility for the whole talk and its rehearsal.

Hand over the approved shot list, selected source stills and clips (with rights and hashes), editable composition, MP4, captions (burned-in copy when needed and SRT/WebVTT source), poster frame and approved audio/stems, manifest, cost and review record, and a playable fallback if required. Do not claim a file was generated, rendered or watched unless it was.

## References (read by task)

| Task | Read |
| --- | --- |
| Start, sequence, approvals, stage inputs/outputs and a 24-second opening example | [workflow.md](references/workflow.md) |
| Character and style assets, camera, shot list and image-to-video prompts | [shots-and-prompts.md](references/shots-and-prompts.md) |
| Select image, video and voice models, including API and browser routes | [providers.md](references/providers.md) |
| Rights, consent, provenance, commercial use, charges and approved ceiling | [rights-and-cost.md](references/rights-and-cost.md) |
| Korean typography, exact copy, caption formats and reading time | [korean-text.md](references/korean-text.md) |
| Edit approved media, compose overlays/audio, pin engines and reproduce rendering | [compose.md](references/compose.md) |
| Inspect candidates, full playback, file properties, flashes, captions and sound | [checklist.md](references/checklist.md) |
| Record a shot, references, choices, hashes, rights, budget and approvals | [manifest.example.json](references/manifest.example.json) |
