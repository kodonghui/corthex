# Source: hangul-wrap (Giting skills)

- Repository: https://github.com/hanmariyang/giting-skills, folder `plugins/hangul-wrap/`
- Commit: 8aa4d9dde2c15bdfa05f976fb66443bca393c1a6
- Taken: 2026-12-21
- License: MIT, Copyright (c) 2026 Giting (hanmariyang). `LICENSE` here is the repository's LICENSE file, unchanged.
- Files (unchanged, same paths as in the plugin): `README.md`, `skills/hangul-wrap/SKILL.original.md`, `scripts/wrapcheck.mjs`, `examples/before.html`, `examples/after.html`, `examples/textsize.html`, `examples/README.md`.

## Browser measurements

`wrapcheck.mjs` is a reference for the criteria to measure. The upstream
script starts Chromium with its sandbox disabled and allows pages to load
remote resources. Follow the CORTHEX checklist's browser text-size check on
the authorized local or staging copy.

## Instructions in the original that do not apply here
- The `giting:rules` block (ask one question, report what was not run) restates our own rules; where wording differs, the CORTHEX rules win.
- "Tool location" (resolve `scripts/` from the skill folder) is replaced by this folder's path.

## Where it differs from our rules, and who wins
- **Narrow boxes (table cells, badges, buttons, tags).** SKILL.md §2 says do not give them `keep-all`. Ours (`references/ui-terms.md`, Korean text) keeps `keep-all` and fixes the box, adding `overflow-wrap: anywhere` only where the box cannot grow. Ours wins: measured at 390 px (round5 D2 narrow-cell test), dropping `keep-all` split 15 words at 100% and 71 at 200% text, against 1 and 8 with ours. Ignore that row of the table; the rest of §2 (headings, body, code and URLs, the `:where()` default block) applies.
- page-check's `hangul-keepall` error on `examples/after.html` is expected for that reason.

`SKILL.md` is stored here as `SKILL.original.md`, with the same content, so that no host registers it as a separate skill.
