# Video checklist

Use the approved document and the actual edited file. Keep the three kinds of evidence separate: records of decisions and rights, numeric measurements, and inspection/full playback. An automated pass is not a human approval. Report "not measured" or "measured only" when appropriate.

## 1. Gates and production evidence

- Before generating assets, video or rendering anything, check that the scene document is in the project's configured records location (otherwise the profile's). First it contains the whole storyboard in one table (chapter number, title, intended content, duration); for a talk, each chapter links to its SCENE ID and the stage table keeps five columns. Then each chapter is written in this order: title → spoken sentence → screen, with the ordered cuts, what moves where and how, all numbers and their sources, and each cut's duration. Record the user's agreement to that exact revision. No asset generation, video generation or rendering before this agreement, even free or draft work. This first approval precedes gate A.
- Gate A: verify the approved shot list, style, budget ceiling, source types and exact files, providers and destinations authorized for transfer. Any code scene is explicitly approved, with its informational form the message (chart, information diagram, kinetic typography). Never use code pictorial imagery or an unapproved provider as a fallback when generation is unavailable; stop and report.
- Gate B: inspect and approve the selected stills and keyframes before motion generation. The same character/object identity, proportions, props, palette, light, geography and reserved copy areas agree across cuts. Compare source files and candidate clips, not just prompts. Inspect hands, faces, background warping, object continuity and actual product results. No unapproved logo, made-up quotation, metric or reconstructed UI. Save why candidates were rejected; the budget ceiling still applies.
- For all used material, review terms for the specific provider/account, proof of use rights and any depicted person's/voice actor's consent, the required disclosure/watermark/provenance handling, actual cost and the authorized transfer scope. Keep the evidence and selected file hashes in the manifest; keep credentials and signed URLs out of it and the report.
- After picture lock and before final narration or the final video, check the user's recorded agreement on every scene's line against its final picture, in the reviewed storyboard revision; no paid scratch narration was made before it. Compare the final voice files' words and lengths to those lines, and renew the agreement and audio when a line or screen changes.
- Gate C: after editing, captioning, mixing and correction, the person watches and listens to the entire edited video and approves that revision. Rehearse on the actual venue equipment where applicable. Repair all P0 findings and remeasure the actual file; require renewed applicable approval if the agreed plan or approved material changes.

## 2. Final render and playback

| Check | Pass | How |
| --- | --- | --- |
| Contact sheet | Each shot just after its start, in the middle and at the end, and the frames either side of each cut; compare with approved anchors | Every sheet of sampled frames, and exact cut-boundary frames at their timestamps; HyperFrames `snapshot --review` for its composition, with the pinned local CLI and all three environment settings in [compose.md](compose.md) |
| Identity and visual continuity | Consistent character, hands, props, space, lighting and style; no unintended morph, cut, flicker or camera move; actual recordings support the intended evidence | Compare selected stills and the full clips; step through defects at full size |
| Text, numbers, logos and captions | Exact sourced values, units and words; authorized logos; composed after generation; no broken Korean glyphs, split words, crop, overlap or font swap; legible against moving background | Compare overlays and UTF-8 source captions against the script, records and actual frames; read each caption, check font and contrast in the worst frame; see [korean-text.md](korean-text.md) |
| Natural, content-only copy | Titles, narration, captions and frames avoid translationese, rhetorical stock phrases and incidental production/fiction/data/operating notes; necessary sources/bases, exact quotations, captions and required disclosures remain | Read the script and frames against the writing and content-only rules; run the `corthex` skill's term check on Korean text |
| Text size and time on screen | Meets the approved viewing setup, reading time and Korean caption rate; the last message holds at least 2 s by default | Check the approved scene timings and actual cuts, also at intended display size (360 px if a phone version is intended) |
| Freezes | Any stretch of more than 3 s without change is an intended hold written in the scene document | media-check: `freeze`; inspect the whole clip |
| First frame | Not empty unless intended; selected poster communicates the message | media-check: `first-frame`; inspect the poster separately |
| Same t, same frame | With locked source files and pinned composition, the same time gives matching decoded frame hashes (or measured, explained device-specific tolerance) | Render composition twice, compare frames as in [compose.md](compose.md); do not regenerate model assets for this test |
| Sound and picture in sync | Effects peak with their cause or one frame after it; intelligible narration and accurate captions, clean audio cuts | Listen and step by frame; verify the actual words and the caption cue timing |
| Flashes | In no one second more than three general flashes, or more than three red flashes. Above that, the flashing area is at most 25% of a 10° field | media-check: `flash`, `flash-area`, `flash-extended`; see section 3 |
| Loudness | Within the target's tolerance with true peak under its limit | media-check: `loudness`, `true-peak` |
| File | Length, resolution, fps and frame count as intended; audio at 48 kHz and H.264 in `yuv420p` for the usual MP4 | media-check with `--expect-size`, `--expect-fps`, `--expect-duration`; `pix-fmt`, `sample-rate`; actual playback |
| Embedded on the web | Anything that plays on its own for more than 5 s can be paused; reduced motion gets a still or reduced version | By hand on the target host |
| Full playback and fallback | Every approved scene appears in order, final hold and handoff fit; all audio, picture and caption tracks work offline where required | The person asking watches and listens on the actual playback setup, plus earphones/speakers and any required fallback |

Sample a full file with FFmpeg into successive sheets (one frame every 0.5 s, twelve to a sheet). Inspect every resulting sheet, plus the full-resolution frames around all cuts and defects; regular sampling alone can miss a short glitch.

```sh
ffmpeg -i out.mp4 -vf "fps=2,scale=320:-1,tile=4x3" sheet-%03d.png
```

Write review notes instead of scores: `t=4.2s · where · problem → change · keep`. Sort them into P0 (breaks reading, safety or a promise), P1 (weakens the video) and P2 (polish). Fix every P0. In a fresh-eye review, have the reviewer watch the actual video all the way through and note what they understood and where they got stuck. Then use this checklist as described in "Reviewing against criteria" in the `corthex` skill's `references/writing.md`. Base the review on what the reviewer can see and hear. Leave out the maker's explanation.

## 3. Flashes in detail (WCAG 2.3.1)

- **One flash** is a pair of opposing changes in brightness (brighter, then darker). So a light that turns on and off three times a second (3 Hz) makes three flashes and passes; from 4 Hz it fails. EA IRIS also counts four transitions as two flashes.
- **General flash**: the relative luminance changes by 0.1 (10% of the maximum) or more, and the darker of the two states is below 0.8.
- **Red flash**: one state is saturated red (R ÷ (R + G + B) ≥ 0.8 in linear RGB), and the two colours are more than 0.2 apart in the CIE 1976 u′v′ chromaticity diagram. A red ↔ grey flicker of similar brightness counts too.
- **Area exception**: it passes when the area flashing together is at most 25% of any 10° field of view. In WCAG's reference viewing setup a 10° field is about 341×256 px on a 1024×768 screen; media-check approximates it with a 4:3 box one third of the frame's width. The actual field depends on viewing distance and display geometry; this estimate does not certify an area exception on the target device.
- **Extended flashing**: two or three flashes a second kept up for five seconds is reported as a warning even within the limit, as IRIS does. Tone it down when it is decoration.
- **Not measured**: media-check does not measure pattern flashing (stripes, checkerboards) or HDR video. For HDR, use a tool built on ITU-R BT.1702.
- **Analysis tools**: when a result touches the limit or passes by the area exception, check once more. [EA IRIS](https://github.com/electronicarts/IRIS) is free (BSD 3-clause); Harding FPA is paid. The W3C's Understanding document also names PEAT, which is reported to be no longer supported.
- **Fixes (common cause → change)**: a white frame on every beat → at most three a second, or a brightness difference under 10% / a flickering red warning screen → turn it on once and keep it / fast black-and-white cuts → a mid-brightness scene between the cuts / a full-screen strobe → only a small part of the screen.

Sources: [WCAG 2.2 general and red flash thresholds](https://www.w3.org/TR/WCAG22/#dfn-general-flash-and-red-flash-thresholds), [Understanding 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html), [ITU-R BT.1702](https://www.itu.int/rec/R-REC-BT.1702/) and [EA IRIS](https://github.com/electronicarts/IRIS).

## 4. Loudness

| Where it plays | media-check `--target` | Integrated loudness | True peak |
| --- | --- | --- | --- |
| Online and presentation video `[default]` | `online` | −14 LUFS ±1 | Below −1 dBTP (below −2 recommended when mastered louder than −14) |
| Social video (HyperFrames' guidance) | `social` | −16 to −14 LUFS | Below −1 dBTP |
| South Korean TV | `tv-kr` | −24 LKFS ±2 | Not judged |
| European broadcast (EBU R 128) | `ebu` | −23 LUFS ±0.5 (±1 for live) | −1 dBTP |
| US broadcast (ATSC A/85) | `atsc` | −24 LKFS ±2 | Not judged; follow the broadcaster's delivery rules |

Measure and match the mix as in [compose.md](compose.md) section 3. After matching, measure again and write the numbers down. Sources: [Spotify's normalization guidance](https://support.spotify.com/artists/article/loudness-normalization/), [EBU R 128](https://tech.ebu.ch/docs/r/r128-2014.pdf), the Korean digital TV loudness notice ([Korean law information center](https://www.law.go.kr)) and the ATSC A/85 recommended practice; the original guidance's TV and ATSC ±2 tolerances came from secondary sources and must be checked against the destination's current rule. See also [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html).

## 5. Running the script

### media-check.py (only measures the file)

It needs Python 3.8 or later and FFmpeg (`ffmpeg` and `ffprobe`), and uses the standard library only. It opens local files only, so a playlist that points elsewhere cannot reach the network, and it takes `ffmpeg` and `ffprobe` from the absolute folders on PATH, never from the current folder, unless you give their paths. Its JSON report identifies the tool as `corthex-video media-check`, including when it could not measure a file.

Resolve the installed script by absolute path from this skill's SKILL.md. Quote paths with single quotes (PowerShell: double a single quote inside a path, POSIX shells: write it as `'\''`). Put options before `--`, which ends option parsing for positional inputs. On Windows, use `py -3`.

```sh
python3 '<absolute skill directory>/scripts/media-check.py' -- 'out.mp4'
python3 '<absolute skill directory>/scripts/media-check.py' --target tv-kr -- 'out.mp4'
python3 '<absolute skill directory>/scripts/media-check.py' --expect-size 1920x1080 --expect-fps 30 --expect-duration 60 -- 'out.mp4'
python3 '<absolute skill directory>/scripts/media-check.py' --json -- 'out.mp4'
```

- **Options**: `--lufs`, `--lu-tol` and `--tp` (set the target yourself); `--grid` (cells across for counting flashes, 48 by default; 32 is faster for long videos); `--freeze` (seconds without change to report, 3 by default); `--no-video`, `--no-audio`; `--ffmpeg`, `--ffprobe` (paths).
- **Exit code**: 0 pass (there may be warnings), 1 fail, 2 could not measure.
- **Check names**: `loudness`, `true-peak`, `true-peak-loud`, `silent-track`, `silence`, `sample-rate`, `audio-streams`, `no-audio`, `flash`, `flash-area`, `flash-edge`, `flash-extended`, `first-frame`, `freeze`, `black`, `size`, `fps`, `duration`, `frames`, `pix-fmt`, `vfr`, `hdr`, `alpha`, `decode`.
- **Speed**: a 60 s video at 1920×1080 and 30 fps took about 5 s on a 4-core Linux machine.
- **Limits**: the flash count averages the frame down to a grid, so it is an approximation. Measure flashes on a web page from a screen recording of it.

## 6. Report template

```text
Deliverables: [actual video, poster, subtitle and editable source paths]
Approvals: [agreed scene document revision, gate A plan and scope, gate B selected assets, gate C playback; or pending]
Rights, cost and transfers: [approved file list, providers, source/consent and marking records, amount and ceiling]
Composition evidence: [inputs/hashes, actual engine/encoder/font versions and timing, frame comparison]
File checks: [tool, results, exit code and limits]
Real render review: [timecodes, caption/source comparisons, continuity, corrected shots]
Full playback and rehearsal: [who by role watched/listened, device, fallback tested, actual result; or not run]
Not measured: [pattern flashing, other devices, etc.; reason]
Measured only: [which numbers, no look/listen yet]
Review notes: t=4.2s · title · gone before it can be read → hold 0.8 s longer · keep the entrance (P0)
```

Record all evidence separately; sight, hearing and factual accuracy cannot be inferred from a clean numeric report. Keep this report in records, not on the audience-facing screen.
