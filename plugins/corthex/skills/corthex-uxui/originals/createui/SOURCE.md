# Source

- Code: `toast.tsx`, from the Create UI registry item https://createui.co/r/toast.json (fetched 2026-12-21 03:10 UTC; the file is the `content` of `registry/ui/toast.tsx`, unchanged).
- Licence: the free code library is MIT, Copyright (c) 2026 Create UI - Design and Code Library; `LICENSE` is copied from https://github.com/createui/createui-components at commit d147af1d5e518daaae5f379086258d3b46c313c9. Toast is listed there as a free component.
- Taken: 2026-12-21.

## What does not apply here

- Create UI's Pro components, Figma files, CLI, MCP server and agent skill are paid or separate products and are not included; do not fetch them.
- The file imports `class-variance-authority`, React 19 and the project's `cn` helper. Read it for behaviour (stacking, pause on hover and focus, swipe to dismiss, timing); add packages only through the project's approved dependencies.
- Where its timings differ from `references/components.md` (toast length by kind, one at a time, never an error that needs action), `components.md` wins.
