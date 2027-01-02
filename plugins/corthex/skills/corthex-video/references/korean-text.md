# Korean text and captions

Use the [exact overlay layers](compose.md#exact-overlays) for titles, values, labels and captions. Reserve quiet space in the scene and inspect it over motion.

## Set type

- Use a real licensed local font such as [Pretendard](https://github.com/orioncactus/pretendard) or [Noto CJK](https://github.com/notofonts/noto-cjk). Keep the applicable license when distributing font files. Use UTF-8 and the exact source strings. Verify the loaded font and weight. Check that each character in the agreed string that should draw ink has a nonempty rendered glyph mask.
- If a glyph is missing, first look for a font in the same family that renders it. If a glyph needs to be assembled, draw it on a separate mask layer. Merge masks by taking the brighter coverage value at each pixel. Compare pixels around the repaired glyph and its neighbors with their separately rendered masks.
- Break at semantic phrases and keep names and numbers with their units. In Korean HTML overlays `word-break: keep-all` and `overflow-wrap: break-word` are useful settings. For ASS and fixed pictures, compose breaks deliberately with the actual font. Check contrast and fit over the worst frame and on the delivery device. [W3C Korean Layout Requirements](https://www.w3.org/TR/klreq/) · [WCAG text contrast](https://www.w3.org/TR/WCAG22/#contrast-minimum) · [EBU 16:9 safe areas](https://tech.ebu.ch/publications/r095)
- Read captions in real time. As a reference for Korean timed text, Netflix specifies up to 16 characters per line, two lines, and adult/child limits of 12/9 characters per second for ordinary subtitles. Apply the actual destination's rules and allow enough time to read the whole sentence and see the result. Captions include speech and sounds necessary for understanding. [Netflix Korean Timed Text](https://partnerhelp.netflixstudios.com/hc/en-us/articles/216001127-Korean-Timed-Text-Style-Guide)

## Deliver and verify

- Deliver UTF-8 SRT or [WebVTT](https://www.w3.org/TR/webvtt1/) as appropriate. Keep the editable cue source and make a burned-in copy when the target player needs it. Use FFmpeg with libass for authored ASS when that option is already available. Check the encoded glyphs and caption timing on the final device. [FFmpeg subtitles filter](https://ffmpeg.org/ffmpeg-filters.html#subtitles)
- Compare the strings with their approved sources. Inspect start, middle, end and both sides of cuts with captions on. Look for missing jamo, split words, incorrect signs and font substitution at actual size. Enlarge the decoded frame and read the entire phrase, including both neighbors of any repaired glyph. OCR can help but cannot pass the glyph check by itself. Read the voice and caption words, units, timing and Korean pronunciation together. [Korean Text Render Bench](https://github.com/hankimis/korean-text-render-bench) · [Delivery checklist](checklist.md)
