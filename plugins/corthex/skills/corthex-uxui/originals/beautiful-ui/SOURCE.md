# Source: Beautiful UI

- Site: https://www.beautifului.dev, shadcn-format registry at https://www.beautifului.dev/r/registry.json. No repository or version; deployment `dpl_4E54qFujNX6k6wMseVbSeMS9Yd5e`, fetched 2026-12-20 18:0x UTC (2026-12-21 KST).
- License: MIT, Copyright (c) 2026 Shane Levine (`LICENSE`, the text of https://www.beautifului.dev/license).
- Files (the `files[].content` of each registry item, written to the item's own `path`, unchanged): `app/beautifui/foundation.css`; `components/atoms/{Button,Shimmer,ToolLogo}.tsx`; `components/primitives/{ApprovalCard,ApprovalExpired,AgentAsk,ThinkingState,StreamingText,TaskRowsPlan,TaskRows,ToolChips,LoadingState,GlideMenu}.tsx`; `registry.json` (the index of all 37 items).
- Left out: the other 18 primitives and 5 atoms (fetch them from `/r/<name>.json` when a screen needs one).
- Still needed to build: `@/lib/utils` (`cn`, as in shadcn/ui), npm `class-variance-authority`, Tailwind CSS 4 and npm `shadow-plugin` (imported by `foundation.css` but not listed in the registry). Icons in other items use `@central-icons-react`, a paid icon set outside the MIT grant; none of the files kept here import it.
- Each component's header comment holds its storyboard (timings in ms). The sample content (ice-cream flavours and so on) is the author's; replace it.
- When they disagree: the user's rules, then the project's design contract, then `corthex-uxui`, then these files.
