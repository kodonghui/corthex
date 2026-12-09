# Exact copy and Korean captions

Text is an editable layer, not a visual-generation prompt. Prepare the approved strings and their sources (including all digits, units, product names and marks) before making the picture. Reserve quiet space in the style sheet and keyframes. Use only approved assets and numbers; do not invent customer quotations, UI results or decorative metric values. Existing legible text in an actual recording stays part of its evidence; never generate a replacement UI. A recorded or generated background with unintended garbled writing is a shot defect, not a place to paste over provenance marks.

## Why compose the text

In the [Korean Text Render Bench](https://github.com/hankimis/korean-text-render-bench/blob/main/README.md) (2026-05-29), a small published experiment of nine earlier image models and 14 short Korean poster prompts, some models matched all test strings, others substituted syllables, doubled digits or generated non-Hangul. That is not a benchmark of current models or video. [JAMO-Gold's technical note](https://huggingface.co/datasets/Nasser4963/jamo-gold/blob/main/docs/TECHNICAL_NOTE.md) reports invalid drawn syllables that OCR nevertheless maps to valid characters. Even a good OCR transcription of one still does not prove its glyphs, the wording across video frames or continuity. Both sources were checked 2026-12-08; they are limited self-published experiments, not independent guarantees.

## Type and timed text

- Use actual licensed local fonts, e.g. [Pretendard](https://github.com/orioncactus/pretendard) or [Noto CJK](https://github.com/notofonts/noto-cjk) (SIL OFL; keep the applicable license if distributing files). Load and verify the actual font, weights and fallback glyphs, including Korean jamo, Latin, digits, punctuation and signs. Use UTF-8, NFC where appropriate and exact source strings. A title's animation affects scale/position, never its language, facts or logos. Do not stretch the text.
- Break at semantic phrases; keep names, numbers and units together. In HTML use `word-break: keep-all` and `overflow-wrap: break-word` on Korean text (not mixed Chinese/Japanese); fix overfull boxes or shorten copy with approval. For a fixed-size picture, set line breaks intentionally. ASS/FFmpeg subtitle rendering has no CSS rule: use real fonts and breaks there. See [W3C Korean Layout Requirements](https://www.w3.org/TR/klreq/) (checked 2026-12-08).
- Keep the independent editable title/number/logo layer and the narration captions separate. Captions must include the dialogue and relevant sound for understanding. If the talk is silent, the audience should still understand the message. Review Korean pronunciation of names, numbers, abbreviations, punctuation and timing against the agreed script. Corrections to ordinary copy only change the overlay/caption, not already selected frames.

Starting sizes at 1920×1080 `[proposal]`, scaled to the viewer's output and tested at the actual distance:

| Item | Start with | Check |
| --- | --- | --- |
| Main headline | 64–96 px; one idea | Readable after projection and downscaling |
| Ordinary key copy and numbers | 40–64 px; source and unit clear | At actual frame size, not just editor preview |
| Korean captions | 48–64 px, suitable weight, at most 2 lines | Good glyphs, reading time, no overlap with visual evidence |
| Contrast and margins | 4.5:1 ordinary text, at least 3:1 large text; 5% from edges, start with 10% for critical text at an uncertain venue | Worst background frame, including both sides of cuts; more margin when output has overlays or overscan |

[Netflix Korean Timed Text](https://partnerhelp.netflixstudios.com/hc/en-us/articles/216001127-Korean-Timed-Text-Style-Guide) section I specifies 16 characters per line (Latin, whitespace and punctuation count as half), maximum 2 lines, 12 chars/s for adult subtitles and 9 for children. Section II's SDH guidance permits 14/11 in that context. Use the stricter 12/9 as CORTHEX's starting cap for Korean presentations, not a universal legal standard. Hold a key Korean sentence for its character count ÷ 10 seconds plus 0.5 s; allow at least 2 s for the final line. Change cuts or copy with approval rather than speeding text or making it illegible. The [WCAG contrast](https://www.w3.org/WAI/WCAG22/#contrast-minimum) and [EBU R95 safe margins](https://tech.ebu.ch/publications/r095) are useful starting references, not substitutes for the venue rehearsal (sources checked 2026-12-08).

## Deliver captions and validate the real picture

- Supply UTF-8 SRT and, for a browser, [WebVTT](https://www.w3.org/TR/webvtt1/) as appropriate; use ASS for precise styles and positioned subtitles if the approved tool supports libass. Include a burned-in version when a playback device cannot display a separate subtitle track. Keep the editable caption source, language and source script alongside the MP4.
- Example of local burned-in captions from a prepared, licensed font folder and authored ASS file (requires a verified FFmpeg build with libass; see [compose.md](compose.md)). This changes the output file, not the source; use the project's approved paths and avoid overwrites.

```sh
ffmpeg -i edited-with-audio.mp4 -vf "subtitles=caption.ass:fontsdir=assets/fonts" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -ar 48000 \
  -movflags +faststart presentation.mp4
```

- Compare every string and source first, then inspect rendered frames at start/middle/end and both sides of every cut. OCR can help but cannot pass the glyph check by itself. Look for missing characters, fallback glyphs, malformed jamo, wrong units, poor contrast, bad line breaks or captions cut off by the frame. Watch and listen to the full edit, checking the words, timing and pronunciation with the user. [checklist.md](checklist.md) has the full-video gates.
