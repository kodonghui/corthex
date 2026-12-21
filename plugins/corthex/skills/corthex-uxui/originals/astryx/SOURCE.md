# Source

- Repository: https://github.com/meta/astryx
- Commit: `b90ba0c7f7d1db7ab3c9a5c30dff2cc530631a8d`
- Copied on: 2026-12-21, unchanged (byte-identical, checked with cmp)
- Licence: MIT, Copyright (c) 2026 Meta Platforms, Inc.
- Files: docs/design/system-states.md, user-states.md, control-rhythm.md, motion.md, non-text-contrast.md

## Not for this harness

References to Astryx components, StyleX tokens (--color-overlay-pressed etc.) and its CLI: map them to the project's own tokens.

## When it disagrees with our rules

motion.md durations give way to this skill's motion-values.md; the project contract wins over both.

## Lines to skip or read differently

The files are unchanged; when you read one, apply these.

- `docs/design/control-rhythm.md` line 97: control-rhythm.md gives intent only (no values, line 97); take control heights and targets from components.md and the project tokens.
- `docs/design/motion.md` line 35: motion.md DR3 lets a theme overshoot on entrances (lines 35-37); our default bounce is 0 except for dragged elements (motion-values.md), which wins.
- `docs/design/motion.md` line 44: Skip motion.md lines 44-51, 107-125 and 160-171: they list Astryx components, internal specs and test files.
- `docs/design/motion.md` line 84: Use the hover entry delay and exit guard (lines 84-105) with the delay values in motion-values.md; Astryx gives no numbers.
- `docs/design/user-states.md` line 56: user-states.md is bound to Astryx tokens and eight Astryx components; use only DR2, DR3 and DEC-2 (lines 59-66, 145-152) as principles.
