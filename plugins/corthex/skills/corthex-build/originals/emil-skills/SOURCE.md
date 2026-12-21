# Source: Emil Kowalski's skills (QA hunts)

- Repository: https://github.com/emilkowalski/skills
- Commit: 82d613b20ae1ef6e8c1951232d8f8edabf784f95
- Taken: 2026-12-21
- License: MIT, Copyright (c) 2026 Emil Kowalski. `LICENSE` is the repository's file, unchanged.
- Files (unchanged): `skills/break-ui/{SKILL,CATALOG}.md` (worst-case data), `skills/fix-layout-shift/{SKILL,CATALOG}.md` (layout shift hunt).

## Instructions in the original that do not apply here
- "Initial Response" blocks: ignore.
- fix-layout-shift Phase 2 says to run `npm i -D playwright-core` and `npx playwright-core install ffmpeg` in the project. Do not install from this skill: use the project's approved test runtime, or ask before adding a dependency. Its sign-in step (the user signs in, only `storageState` is saved) matches our credential rule; keep `auth.json` out of Git.
- break-ui's dev-only "Demo data / Worst case" toggle goes in the product repository behind a dev flag, never in a shipped build.

## Where it differs from our rules, and who wins
- break-ui says a badge that wraps gets `white-space: nowrap; flex-shrink: 0`. For Korean badges our rule wins: keep `keep-all`, let the row wrap, and use `nowrap` only on short chunks (`references/ui-terms.md` in corthex-uxui).
- Widths: break-ui checks 320 px and the widest layout; fix-layout-shift checks 390 and 1440. Our QA widths (320, 390, 768, 1440) include both.

`SKILL.md` is stored here as `SKILL.original.md`, with the same content, so that no host registers it as a separate skill.
