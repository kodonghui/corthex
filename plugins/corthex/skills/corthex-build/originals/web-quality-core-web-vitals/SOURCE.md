# Source
- Repository: https://github.com/addyosmani/web-quality-skills
- Commit: afa8da942115f2961fdbfa80807ea0b232ff6c00
- Imported: 2026-12-21, unchanged
- Files: skills/core-web-vitals/SKILL.original.md, skills/core-web-vitals/references/LCP.md, INP.md, CLS.md (kept at SKILL.md and references/ here); LICENSE (MIT, Copyright (c) 2026 Addy Osmani)
- Open when: a QA or release gate checks a web screen's loading speed, input delay or layout shift, or a page feels slow.
- Not for us: framework quick fixes apply only when the product uses that framework. Measurement tools named in the text (PageSpeed Insights, CrUX, web-vitals library) are options; record which one ran, as corthex-build/references/qa.md says ("Every performance result names its percentile, its load and where it ran").
- When it disagrees with our rules: the user's rules, then the project's design contract, then corthex-build, then this file. Its threshold numbers (Good/Needs improvement/Poor) are Google's published values; recheck them against web.dev before quoting them as current.

## Lines to skip or read differently

The files are unchanged; when you read one, apply these.

- `SKILL.original.md` line 131: Do not treat the Speculation Rules checklist item (line 131) as required; line 114 says start conservatively and measure.
- `SKILL.original.md` line 16: Links to ../performance/ (lines 16, 178, 228) are not shipped; use corthex-build/references/qa.md for measurement records.
- `SKILL.original.md` line 170: Chrome DevTools MCP (line 170) is optional; record a trace with whatever approved tool is available.
- `SKILL.original.md` line 111: Speculation eagerness timings (lines 107-112) change with Chrome releases; recheck before quoting.

`SKILL.md` is stored here as `SKILL.original.md`, with the same content, so that no host registers it as a separate skill.
