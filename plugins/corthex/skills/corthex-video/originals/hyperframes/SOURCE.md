# Source
- Repository: https://github.com/heygen-com/hyperframes
- Commit: 376368798e44b683e5ea34934f7b90e9f6ce1291
- Imported: 2026-12-21, unchanged
- Files: skills/hyperframes/references/motion.md, spec.md, review.md, story.md, sound.md (kept under references/); LICENSE (Apache-2.0). The repository has no NOTICE file at this commit.
- Open when: corthex-video composes overlays, titles, transitions or sound for a film (motion.md, sound.md); writes the scene document and its numbers (spec.md, story.md); reviews a cut before delivery (review.md).
- Ignore in our harness: every `npx hyperframes ...` command, `/media-use`, HeyGen catalog music and voices, `data-*` attributes, Studio, `SKILL.md` work-loop references and `types/*.md` links — HyperFrames is not our composition engine. Use the measurement in corthex-video/references/checklist.md and scripts/media-check.py instead. "If your host supports a sub-agent" in review.md: use one only when the user asked for workers.
- Keep: the numbers (move 0.3–0.6 s, exits 40–50% shorter, overlap 30–50%, stagger values, holds 0.5 s + 0.3 s a word, title size 4–9% of height, beat formula, transition table), SPEC template and BANNED list, P0/P1/P2 note format, effect table and levels (−1 dBTP, −16 to −14 LUFS).
- When it disagrees with our rules: the user's rules, then the project's design contract, then corthex-video, then this file. Our rule 3 (scene imagery comes from generated imagery, filmed footage or real recordings; no pictorial scenes drawn in code) wins over story.md ideas such as "a mascot or a cursor carries…" or "a 3D world" built in HTML.
