# Source: shadcn/ui

- Repository: https://github.com/shadcn-ui/ui
- Commit: b37b8de86abf8da35698ac8a0249118959330ed6 (2026-12-18)
- Taken: 2026-12-21. License: MIT, Copyright (c) 2023 shadcn (upstream `LICENSE.md`, copied unchanged as `LICENSE`).
- Files (unchanged, original paths): 16 parts in `apps/v4/registry/new-york-v4/ui/` (card, badge, table, empty, skeleton, spinner, progress, alert, sonner, dialog, alert-dialog, tabs, toggle-group, input-group, item, chart); `skills/shadcn/design-system.md`, `design-system-page.md`, `rules/{chat,styling,composition,forms}.md`, `assets/showcase/*`, `scripts/showcase-coverage.mjs`.
- The parts import `@/lib/utils` (`cn`), `radix-ui`, `lucide-react`, `sonner`, `recharts` and `class-variance-authority`, as a shadcn project has them. They are code to copy into a React + Tailwind 4 project, not to run here.
- Not for us: every instruction to run `npx shadcn`, call the shadcn MCP server or install packages. Add a part only through the project's approved dependencies (`references/tools.md`).
- When they disagree: the user's rules, then the project's design contract, then `corthex-uxui`, then these files.
- `showcase-coverage.mjs` reads local files only (node:fs, node:path); no network. Run from this folder on 2026-12-21: `0/16 components shown` (exit 1), as expected with no showcase pages.

## Lines to skip or read differently

The files are unchanged; when you read one, apply these.

- `skills/shadcn/design-system.md` line 49: rules/ui-sdk.md (line 49) is not shipped; ignore UI SDK steps.
- `skills/shadcn/design-system.md` line 220: Ignore the npm install line and its fonts (lines 219-233): install only approved dependencies, and Inter is on our AI-tell list.
- `skills/shadcn/design-system.md` line 382: Verify at our widths (390, 768, 1440, plus 320; checklist.md), not 375 and 1280 (line 382).
- `skills/shadcn/design-system.md` line 251: Uppercase utilities (lines 251-256) do not apply to Korean text.
- `skills/shadcn/design-system-page.md` line 37: Do not print "Themed from DESIGN.md" in the page header (line 37): the user's rule keeps production notes off screens.
- `skills/shadcn/design-system-page.md` line 46: Conversation components (line 46, 123) exist only in the shadcn registry; rules/chat.md is shipped but the components are not.
