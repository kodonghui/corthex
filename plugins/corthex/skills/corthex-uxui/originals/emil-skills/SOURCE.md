# Source: Emil Kowalski's skills (motion)

- Repository: https://github.com/emilkowalski/skills
- Commit: 82d613b20ae1ef6e8c1951232d8f8edabf784f95
- Taken: 2026-12-21
- License: MIT, Copyright (c) 2026 Emil Kowalski. `LICENSE` is the repository's file, unchanged.
- Files (unchanged, same paths): `skills/animate/{SKILL,RECIPES}.md`, `skills/review-animations/{SKILL,STANDARDS}.md`, `skills/animation-performance/SKILL.original.md`, `skills/interrupt-ui/SKILL.original.md`, `skills/choreograph/{SKILL,RECIPES}.md`, `skills/animation-vocabulary/SKILL.original.md`, `skills/gestures/SKILL.original.md`, `performance-cheatsheet.md`, `ui-cheatsheet.md`.
- Not taken: `emil-design-eng` (its rules repeat `animate` and `review-animations`), `apple-design` (iOS-first; overlaps `gestures`), Swift, Expo, mobile-native, Sonner, library picking, prototype, learn-taste, ui-research, improve/find/remove-animations. `break-ui` and `fix-layout-shift` are under `corthex-build/originals/emil-skills/`.

## Instructions in the original that do not apply here
- "Initial Response" blocks (reply with a fixed sentence when run alone): ignore.
- Links to skills not copied (`../pick-ui-library/`, `../emil-design-eng/`, `../prototype/`) and to aiforui.dev: ignore.
- React, Base UI (`data-starting-style`) and Motion (`motion/react`) code is one way to write it; for plain HTML use the CSS and Web Animations API forms.

## Where it differs from our rules, and who wins
- Reduced motion: the RECIPES CSS has no reduced-motion block (rendered and checked in round 5 G3). Ours wins: drop position and size, keep opacity and colour (`references/motion-values.md`). Add that block to every recipe you use.
- Toasts: `animate` allows Sonner's 400 ms `ease`; our cap is 300 ms for UI, up to 500 ms only for screen-sized panels with the reason written (`motion-values.md` §3). Ours wins on product screens.
- Durations, curves and the frequency gate match ours; where a project's design contract sets values, the contract wins.

## Lines to skip or read differently

The files are unchanged; when you read one, apply these.

- `skills/animate/SKILL.original.md` line 141: Bounce stays 0 by default and 0.1-0.2 only for dragged elements (motion-values.md), not 0.1-0.3 (line 141).
- `skills/animate/SKILL.original.md` line 120: Take curves from motion-values.md first; easing.dev and easings.co (line 120) are optional references.
- `skills/animate/SKILL.original.md` line 85: Height animation is allowed only for accordions at 200 ms (line 85, craft-principles 14); everything else animates transform and opacity.
- `skills/choreograph/SKILL.original.md` line 103: Ignore 'scale the bounce by size' (line 103, RECIPES line 218) on product screens; bounce stays 0 unless dragged.
- `skills/choreograph/SKILL.original.md` line 123: Attention loops (line 123) are for marketing or first-run only, never on work screens.
- `skills/choreograph/RECIPES.md` line 136: The resizing-container recipe (lines 135-153) animates height; use it only where the contract allows layout motion.
- `skills/choreograph/RECIPES.md` line 191: Blur in transitions (line 191) follows our transform-and-opacity rule.

`SKILL.md` is stored here as `SKILL.original.md`, with the same content, so that no host registers it as a separate skill.
