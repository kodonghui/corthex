# Source

- Repository: https://github.com/hanmariyang/giting-skills
- Commit: `8aa4d9dde2c15bdfa05f976fb66443bca393c1a6`
- Copied on: 2026-12-21, unchanged (byte-identical, checked with cmp)
- Licence: MIT, Copyright (c) 2026 Giting (hanmariyang)
- Files: plugins/design-brief/scripts/slop_check.mjs, plugins/design-brief/scripts/site_tokens.mjs, plugins/landing-menu/menu.json, plugins/landing-menu/skills/landing-menu/SKILL.original.md

## Not for this harness

landing-menu SKILL.md links to components/ and demos/ that are not shipped. `site_tokens.mjs` is a reference for which design tokens to collect. For an authorized local or staging copy, use the browser route in the CORTHEX checklist to gather those measurements. `slop_check.mjs` reads saved HTML and linked local CSS. Pass the approved HTML file first, before any flag, and use the printed report to distinguish findings from a failed check.

## When it disagrees with our rules

This skill and the project contract win. slop_check passing is not a design pass.

## Lines to skip or read differently

The files are unchanged; when you read one, apply these.

- `plugins/landing-menu/skills/landing-menu/SKILL.original.md` line 20: design-brief (lines 3, 20, 46, 63) means the project's design contract here; the design-brief skill is not shipped.
- `plugins/landing-menu/skills/landing-menu/SKILL.original.md` line 42: Do not stop to confirm the rewritten request (line 42); state it in one line and proceed, per the user's rules.
- `plugins/landing-menu/skills/landing-menu/SKILL.original.md` line 97: Line 97 is stale: menu.json (0.4.1) already holds all seven courses and 31 items.
- `plugins/landing-menu/menu.json` line 156: Section-head (line 156) puts an eyebrow label by default; apply the eyebrow rule in craft-principles.md (only when the brief asks).
- `plugins/landing-menu/menu.json` line 40: hero-device (line 40) recommends a device frame while Hallmark workbench forbids browser chrome; the project contract decides, otherwise show the capture unframed.
- `plugins/landing-menu/menu.json` line 151: Footer small text (line 151) still meets our 13 px floor.

`SKILL.md` is stored here as `SKILL.original.md`, with the same content, so that no host registers it as a separate skill.
