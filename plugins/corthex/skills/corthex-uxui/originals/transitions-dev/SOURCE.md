# Source: transitions.dev Motion Agent scan engine

- Repository: https://github.com/Jakubantalik/transitions.dev, folder `agent/` (package `transitions-agent` 0.12.0)
- Commit: c9e195088f3d7018d29f859e0e6d1d7d8634355a
- Taken: 2026-12-21
- License: the repository's `LICENSE` (copied unchanged). Section 2 makes the `agent/` folder MIT, Copyright (c) 2026 Jakub Antalik / Transitions.dev. Section 1 (the transitions and skills collection) is NOT MIT and forbids republishing the collection; none of it is copied here.
- Files (unchanged): `agent/lib/{scan,walk,rules,components,catalog,css,report}.mjs`, `agent/lib/recipe-specs.json` (recipe names and timing numbers the rules compare against, no snippet code), `agent/package.json`.
- Not copied: `agent/bin/transitions-agent.mjs`, `agent/lib/fix.mjs`, `env.mjs`, `usage.mjs`, `describe.mjs`, `worker/`, `skill/`, `action/`.

## Running it here
Use our wrapper `../../scripts/motion-scan.mjs <folder> [--json] [--all]`. It imports only `lib/scan.mjs` (file reads, no network, no writes) and drops three rules that judge against transitions.dev's own catalogue (`off-scale`, `recipe-mismatch`, `recipe-available`; `--all` shows them).
Never run the original CLI: a plain `scan` copies a skill into `~/.claude/skills/` and appends a block to `~/.codex/AGENTS.md` (`maybeInstallSkill`, bin lines 88-117, called at line 530), may offer a browser sign-up, and `fix`/`signup` call `https://api.transitions.dev` (paid hosted fixes).

## Where it differs from our rules, and who wins
- Token scale and recipe timings (250 ms modal, 350 ms toast, curve `0.22, 1, 0.36, 1`) are theirs; ours are in `references/motion-values.md` and win. That is why the catalogue rules are dropped by default.
- `hardcoded-duration` asks for motion tokens; treat it as minor on prototypes and mockups.
