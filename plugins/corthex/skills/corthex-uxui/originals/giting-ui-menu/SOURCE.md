# Source: ui-menu (Giting skills)

- Repository: https://github.com/hanmariyang/giting-skills, folder `plugins/ui-menu/`
- Commit: 8aa4d9dde2c15bdfa05f976fb66443bca393c1a6
- Taken: 2026-12-21
- License: MIT, Copyright (c) 2026 Giting (hanmariyang). `LICENSE` is the repository's file, unchanged.
- Files (unchanged): `menu.json` (132 items, 396 Korean aliases, 53 `vs` lines, 8 recipes), `skills/ui-menu/SKILL.original.md`.

## Use
Search `menu.json` by alias when someone describes a part in their own words; answer with the Korean and English name, the `vs` line when two parts are close, and the item's `ask` sentence. For web effects (scroll, pointer, loading) add seconds, distance and what moves, as the skill says.

## Instructions in the original that do not apply here
- "Implementation" (§3) reads `components/<id>.html`. Those 132 files are not copied (low visual quality, 271 KB); only the eight recipe files are present, added by bundle D3 under `plugins/ui-menu/components/rcp-*.html` (that path differs from this folder's flat layout; align when the bundles are merged). Build parts from `references/components.md` and the project's tokens.
- The `giting:rules` block restates our rules; ours win where they differ.

## Where it differs from our rules
- Motion values in `ask` sentences (for example "0.6 s, 18 px") are starting points; `references/motion-values.md` caps UI motion at 300 ms and wins for product screens.

`SKILL.md` is stored here as `SKILL.original.md`, with the same content, so that no host registers it as a separate skill.
