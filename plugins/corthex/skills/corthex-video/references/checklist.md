# Video checklist

## 1. Production evidence

- Link the initial scene-document agreement and all applicable decisions under [workflow.md](workflow.md#when-to-ask). Identify pending, withdrawn and inapplicable decisions. Match the locked picture, lines and agreed timeline or footage edit list by revision and hash where required.
- Keep the [timeline](timeline.md), route checks and [manifest](manifest.example.json) with the delivery. Verify the final timeline, source versions, rights, disclosure, transfer scope and actual charges. Compare any final voice's words and lengths to the agreed lines.

## 2. Final render and playback

| Check | What to verify |
| --- | --- |
| First second | Play the opening at normal speed. Check that visible action or sound starts right away and the picture reads as active. |
| Shot and layer integrity | Run the final timeline check. Compare beginning, middle, event and end frames with the references. Inspect camera, contact, visible evidence, identity and motion. Then check every cut in the full edit. |
| Source at the cuts | Verify that picture and sound on both sides of each cut come from the agreed source IDs, versions and spans. Use presentation timestamps for variable frame rate. Check the actual edit's boundary frames and sound with their originals, even when both alternatives have the same duration. |
| Ending | The final file shows the result at the intended point and holds it long enough to read without sound. An overlay, fade or repeat seam leaves the evidence visible. Play across the last-to-first seam if the video loops. |
| Text, numbers, logos and captions | Check exact wording, unit and sources. Read the rendered glyphs in the worst frames, the reading time at the target distance and any player overlays at the target dimensions. [Korean text and captions](korean-text.md) |
| Audience-facing content | Use natural language. Keep sources, captions and required disclosures in place. Put incidental production and operating notes in records. Run the `corthex` term check for Korean copy. |
| Stable composition | Compare decoded frames at the same times with the same pinned input files and composition as described in [compose.md](compose.md#local-edit-and-picture-lock). |
| Sound and picture | Compare effects' actual onsets with their event cues plus intentional distance delay. Listen for unintelligible speech, missed or wrong audio, broken cuts or captions, and verify the destination's loudness. If sound is required, a missing audio track blocks delivery even if the numeric check reports pass. |
| Silent gaps | Check every gap longer than one second, including at the start and end. Compare each to the intentional pauses in the scene document. Fix unplanned gaps. Integrated loudness and true peak can pass while these gaps remain. |
| File and decode | Match dimensions, duration, frame rate and expected frame count to the timeline. Inspect `decode` and `frames` findings even on exit 0. Check frame presentation times against the agreed playback rate. Inspect decoded frames for blanks, freezes, flashes and flicker. Check the actual codec, required tracks and channel layout, audio rate, color and poster. |
| Web playback, where applicable | Test pause controls and the still or reduced-motion version at the target embed. Check platform UI for overlays that hide the shot's evidence, captions or ending. [WCAG pause guidance](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html) |
| Full playback and fallback | Play the complete encoded file at normal speed on the target screen and speakers, with all required audio and caption tracks. Test an offline or alternate fallback if required. Record exactly which MP4 hash the user watched and approved. |

For playback on small speakers, repeat the silence check with the bass filtered out. The 400 Hz cutoff approximates a small speaker, and the delivery check still requires listening on the actual device.

```sh
'<ffmpeg>' -i out.mp4 -vn -af 'highpass=f=400,highpass=f=400,silencedetect=noise=-50dB:d=1' -f null -
```

Inspect contact sheets as well as both sides of cuts and defects at full size. This example samples at two frames per second in a 4×3 grid. Sampling can miss a brief defect. [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html)

```sh
'<ffmpeg>' -i out.mp4 -vf "fps=2,scale=320:-1,tile=4x3" sheet-%03d.png
```

Write notes in the form `time · location · issue → fix · what to keep`. A P0 breaks a promise, safety or intelligibility. A P1 weakens the result and a P2 is polish. Fix all P0 issues, and run the affected checks and real-file playback after replacing anything. Use [the workflow](workflow.md#4-finishing) for final approval.

## 3. Flashes in detail (WCAG 2.3.1)

- **One flash** is a pair of opposing changes in brightness (brighter, then darker). Compare four or more flashes in one second with the area limit below. EA IRIS also counts four transitions as two flashes.
- **General flash**: the relative luminance changes by 0.1 (10% of the maximum) or more, and the darker of the two states is below 0.8.
- **Red flash**: one state is saturated red (R ÷ (R + G + B) ≥ 0.8 in linear RGB), and the two colours are more than 0.2 apart in the CIE 1976 u′v′ chromaticity diagram. A red ↔ grey flicker of similar brightness counts too.
- **Area exception**: it passes when the area flashing together is at most 25% of any 10° field of view. In WCAG's reference viewing setup a 10° field is about 341×256 px on a 1024×768 screen; media-check approximates it with a 4:3 box one third of the frame's width. The actual field depends on viewing distance and display geometry; this estimate does not certify an area exception on the target device.
- **Extended flashing**: two or three flashes a second kept up for five seconds is reported as a warning even within the limit, as IRIS does. Tone it down when it is decoration.
- **Not measured**: media-check does not measure pattern flashing (stripes, checkerboards) or HDR video. For HDR, use a tool built on ITU-R BT.1702.
- **Moving patterns**. For a bold pattern that moves quickly, run the brightness check with at least two `--grid` sizes. Record each grid size, brightness findings and timecodes. After a fix, repeat both checks on the composite and inspect the pattern across consecutive frames.
- **Analysis tools**: when a result touches the limit or passes by the area exception, check once more. The [EA IRIS](https://github.com/electronicarts/IRIS) documentation describes its analysis and viewing assumptions.
- **Fixes (common cause → change)**: a white frame on every beat → at most three a second, or a brightness difference under 10% / a flickering red warning screen → turn it on once and keep it / fast black-and-white cuts → a mid-brightness scene between the cuts / a full-screen strobe → only a small part of the screen.

Sources: [WCAG 2.2 general and red flash thresholds](https://www.w3.org/TR/WCAG22/#dfn-general-flash-and-red-flash-thresholds), [Understanding 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html), [ITU-R BT.1702](https://www.itu.int/rec/R-REC-BT.1702/) and [EA IRIS](https://github.com/electronicarts/IRIS).

## 4. Loudness

Use the actual destination's delivery requirement. Integrated loudness uses LUFS or LKFS, and true peak is measured in dBTP. These checks are for the file supplied to the tool. Measure the final encoded mix again after conversion. [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en)

| Where it plays | media-check `--target` | Integrated loudness | True peak and other limits |
| --- | --- | --- | --- |
| Online and presentation video | `online` | Warns below −26 LUFS using this tool's broadcast ranges. Use the venue's specification if there is one | Warns above −1 dBTP using this tool's broadcast limits. Example local mixing start at −16 LUFS, ≤ −1.5 dBTP, then listen and set the actual limit for the venue. [AES internet audio guidance](https://aes.org/wp-content/uploads/2026/10/20210924_TD1008_v3.13.pdf) |
| Social video | `social` | Warns below −26 LUFS using this tool's broadcast ranges. Fixed upload targets were not found in the cited public guidance | Warns above −1 dBTP using this tool's broadcast limits. Check actual target playback. A platform's playback normalization is distinct from its upload specs. [YouTube encoding](https://support.google.com/youtube/answer/1722171) · [Meta audio playback](https://engineering.fb.com/2023/04/11/video-engineering/high-quality-audio-xhe-aac-codec-meta/) · [TikTok In-Feed specs](https://ads.tiktok.com/resources/help/article/tiktok-auction-in-feed-ads) |
| Korean digital TV | `tv-kr` | −24 LKFS ±2 dB operational tolerance | Confirm the receiver's peak and operating requirements. [Korean digital TV loudness notice](https://www.law.go.kr/행정규칙/디지털%20텔레비전%20방송프로그램%20음량%20등에%20관한%20기준) |
| EBU broadcast and short-form | `ebu` | −23 LUFS with ±0.2 LU measurement tolerance. If the destination accepts a wider live tolerance such as ±1 LU, pass that tolerance explicitly | −1 dBTP for linear audio. For short-form material up to 120 s, the checker applies the R 128 s1 short-term maximum of −18 LUFS with +0.2 LU measurement tolerance when a complete 3 s window is available. Check any separate codec constraints. [R 128](https://tech.ebu.ch/files/live/sites/tech/files/shared/r/r128v5_0.pdf) · [R 128 s1](https://tech.ebu.ch/files/live/sites/tech/files/shared/r/r128s1.pdf) |
| US TV interchange without loudness metadata or separate agreement | `atsc` | −24 LKFS with approximately ±2 dB measurement variation | Aim for at most −2 dBTP. Annex M lists about 0.5 dB measurement variation for true peak. [ATSC A/85 Annex M](https://www.atsc.org/wp-content/uploads/2026/07/A85-2026-07-Annex-M.pdf) |

Use `--lufs`, `--lu-tol` and `--tp` when the destination specifies different values. Use `--target none` to measure without preset limits. Reports include the chosen target. Inspect a silent mix rather than passing it as successful speech. [Mix and measure](compose.md#sound)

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

- **Options**. `--lufs`, `--lu-tol` and `--tp` set the loudness limits. `--silence-min` warns about gaps longer than the given seconds (default 1). `--silence-db` sets the highest level counted as silence (default −50 dB). `--grid` sets cells across for flash checks (default 48). `--freeze` sets seconds without change to report (default 3). `--no-video` and `--no-audio` skip measurements. `--ffmpeg` and `--ffprobe` take executable paths.
- **Exit code**: 0 pass (there may be warnings), 1 fail, 2 could not measure.
- **Check names**: `loudness`, `true-peak`, `short-term-loudness`, `silent-track`, `silence`, `sample-rate`, `audio-streams`, `no-audio`, `flash`, `flash-area`, `flash-edge`, `flash-extended`, `first-frame`, `freeze`, `black`, `size`, `fps`, `duration`, `frames`, `pix-fmt`, `vfr`, `hdr`, `alpha`, `decode`.
- **Limits**: the flash count averages the frame down to a grid, so it is an approximation. Measure flashes on a web page from a screen recording of it.

## 6. Review record

When sharing a rough cut or a final file, include the first line of its agreed scene document with the video.

```text
Purpose and destination: [first line of the agreed scene document]
Deliverables and hashes: [MP4, poster, caption and editable sources]
Agreements: [video and storyboard revision, first agreement, other applicable decisions, locked picture and agreed timeline hash, full playback approval of the exact MP4 hash]
Rights and charges: [manifest, permissions, disclosure, estimated and actual charges and remaining ceiling]
Timeline and file checks: [commands, statuses, limits, results and defects]
Decoded frame and sound review: [presentation times, ending, source boundaries, timecodes and fixes]
Playback on the target screen and speakers: [reviewer role, device, fallback and result]
Checks or device playback not performed: [scope and reason]
```
