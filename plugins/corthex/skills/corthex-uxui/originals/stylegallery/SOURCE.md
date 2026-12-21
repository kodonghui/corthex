# Source

- Repository: https://github.com/changeroa/StyleGallery
- Commit: d83337239afc1af80270eeee40afc290f2c2544b (2026-12-20)
- Taken: 2026-12-21
- Files (unchanged, original paths): `scripts/audit-slop.mjs`, `scripts/audit-browser.mjs`, `expression/anti-patterns.md`, `expression/anti-patterns.json`, `expression/directions/korean-service.md`, `design-engineering/loading-and-feedback.md`, `design-engineering/component-contract.md`, `design-engineering/state-management/patterns/draft-and-baseline.md`, `platform-guides/adaptive-navigation.md`, `platform-guides/hig-universal-principles.md`, `LICENSE`, `LICENSE-DOCS`, `NOTICE`.

## Licence and attribution

- Code (`scripts/*.mjs`, `anti-patterns.json`): MIT License, Copyright (c) 2026 IYEN, see `LICENSE`.
- Markdown documents: Creative Commons Attribution 4.0 International (CC BY 4.0), Copyright (c) 2026 IYEN, see `LICENSE-DOCS` and https://creativecommons.org/licenses/by/4.0/. Title of each work: the file name above; author: IYEN; source: the repository link above.
- Changes: none. The files are copied byte for byte. CORTHEX's own restatements (in `references/ai-tells.md` and `references/checklist.md`) are marked there as adapted from StyleGallery.
- Material that StyleGallery itself adapted keeps its original rights (see `NOTICE`). The Pretendard and Black Han Sans fonts named in `korean-service.md` are under the SIL Open Font License; no font file is copied.

## What does not apply here

- Use these files as references through the browser route in CORTHEX’s checklist. They are Playwright modules, and `audit-browser.mjs` can start a loopback HTTP server. Its offline stage blocks external browser requests. Other stages can allow them. Showcase checks (favicon, demo actions and hash links) apply to the upstream showcase.
- References in these files to other StyleGallery documents, its CLI, MCP server, `bun` scripts and catalog are not shipped; skip them.
- Where these files differ from CORTHEX (Korean line breaks, motion lengths, the reduced-motion rule, the 13 px Korean floor), CORTHEX's files win: the person asking, then the project's design contract, then `references/*.md`, then this original.
