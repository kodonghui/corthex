# Source

- Repository: https://github.com/nexu-io/open-design
- Commit: `7f5c0c0d96313388847a0a3aa66a87b7fb6b020d`
- Copied on: 2026-12-21, unchanged (byte-identical, checked with cmp)
- Licence: Apache-2.0 (no NOTICE file in the repository)
- Files: craft/state-coverage.md, craft/form-validation.md, craft/typography.md

## Not for this harness

Its front-matter wiring (od.craft.requires) and references to the Open Design app.

## When it disagrees with our rules

This skill's interaction.md and checklist.md win where they set a value; the project contract wins over both.

## craft/typography.md

- Copied on 2026-12-21 from the same commit, unchanged (checked with cmp). The file says it is adapted from referodesign/refero_skill (MIT).
- Open it for Chinese or Japanese text, ALL CAPS Latin labels and font pairing; Korean sizes, leading and tracking come from `../montage/`.

### Where typography.md differs from our rules, and who wins
- CJK leading: body 1.7–1.8 and display 1.3–1.4. For Korean, the Montage table (`../montage/`) wins: body 1.5, long reading 1.625, headings 1.29–1.375; it is a Korean product's shipped scale. Open Design's values stay for Chinese and Japanese.
- "Negative tracking on CJK is a mistake": true for Chinese and Japanese; Korean in Pretendard follows Montage.
- Caption 11–12 px: our 13 px floor wins for Korean.
- ALL CAPS tracking 0.06–0.1em, 2 typefaces at most, 65ch line length: applies.

## Lines to skip or read differently

The files are unchanged; when you read one, apply these.

- `craft/form-validation.md` line 27: accessibility-baseline.md (lines 27, 105, 142, 180) is not shipped; our checklist.md Forms row covers that baseline.
- `craft/form-validation.md` line 184: The MM/DD/YYYY example (line 184) is American; Korean screens use the project's date format.
- `craft/form-validation.md` line 57: Baymard and WebAIM figures (lines 57, 109-117, 146) were not rechecked; cite the primary source before quoting them.
- `craft/state-coverage.md` line 113: Line 113 contradicts form-validation.md lines 138-141; on submit move focus without role="alert" on the focused target (form-validation wins).
- `craft/state-coverage.md` line 98: Loading thresholds (lines 96-103) differ from checklist.md (about 150 ms); our value wins unless the project contract sets one.
- `craft/state-coverage.md` line 55: First-use empty illustrations (line 55) are optional; draw one only when the project contract asks.
- `craft/state-coverage.md` line 87: Retry backoff (line 87) lists three waits for two retries; read it as waits of 2 s then 4 s, capped at 8 s.
