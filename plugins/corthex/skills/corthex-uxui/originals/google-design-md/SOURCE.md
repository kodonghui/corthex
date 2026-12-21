# Source

- Repository: https://github.com/google-labs-code/design.md
- Commit: `326ec860e51fce0241ce4d750df0fe880a374759`
- Copied on: 2026-12-21, unchanged (byte-identical, checked with cmp)
- Licence: Apache-2.0 (no copyright line in LICENSE; no NOTICE file)
- Files: docs/spec.md, examples/paws-and-paths/DESIGN.md

## Not for this harness

Install and run instructions for the @google/design.md CLI: lint only with a CLI the project installed and approved (SKILL.md step 4). The format is alpha and may change.

## When it disagrees with our rules

The project's approved design policy and tokens win over a DESIGN.md (SKILL.md step 2).

## Lines to skip or read differently

The files are unchanged; when you read one, apply these.

- `docs/spec.md` line 2: Ignore the generator comment on line 2 (bun run spec:gen); it belongs to the source repository.
- `docs/spec.md` line 303: The prose examples (lines 295-304, 327-332) name Space Grotesk and uppercase labels; they are format examples, not advice, and our AI-tell list applies.
- `docs/spec.md` line 519: Voice & Content examples (lines 514-519) are English conventions; Korean copy follows the project's own writing rules.
- `examples/paws-and-paths/DESIGN.md` line 202: In paws-and-paths/DESIGN.md the prose says rounded-lg is 12px (lines 202, 211) but the token is lg: 1rem = 16px (line 99); trust the tokens.
- `examples/paws-and-paths/DESIGN.md` line 94: The example's 12px label-sm (line 92-94) is below our 13 px floor for Korean text; never copy its values.
