# Source

- Repository: https://github.com/milind-soni/OpenMausBot
- Commit: `a227aaf37b518e173c0a81a146ed89b6ae01c901`
- Copied on: 2026-12-21, unchanged (byte-identical, checked with cmp)
- Licence: Apache-2.0, NOTICE: Copyright 2026 Milind Soni and OpenMausBot contributors. enterprise/ is under a separate licence and is not copied. The names OpenMausBot, MausBot and the mascot are trademarks; the licence grants no trademark rights
- Files: DESIGN.md, LICENSE, NOTICE

## Not for this harness

Its pnpm check scripts and file paths (src/...), PR checklist steps that refer to its repository. It is an example of a filled contract, not a rule set for our projects.

## When it disagrees with our rules

Never copy its values or name into a product; the project's own contract always wins.

## Lines to skip or read differently

The files are unchanged; when you read one, apply these.

- `DESIGN.md` line 72: Lines 72-74 and 333 (no permission asks, no confirm dialogs, Full access by default) are OpenMausBot product policy; never apply them to our products or to agent behaviour.
- `DESIGN.md` line 147: Its 11-12 px text sizes (lines 143-147) are below our 13 px floor for Korean.
- `DESIGN.md` line 160: Do not rely on a title attribute for truncated text (line 160); interaction.md wins.
- `DESIGN.md` line 361: Press feedback is scale(0.97) over 160 ms in our motion-values.md, not 98% over 50 ms (line 361).
- `DESIGN.md` line 412: Loading thresholds differ (line 412: 300 ms / 1 s); use checklist.md (about 150 ms) unless the project contract sets one.
- `DESIGN.md` line 370: Reduced motion here removes every transition (lines 369-372); ours keeps opacity and colour (motion-values.md).
