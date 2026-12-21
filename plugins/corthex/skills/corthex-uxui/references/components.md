# Components

The parts to assemble widgets, dashboards, control boards and ordinary screens from, so that each screen is built from known parts with known states instead of being drawn from scratch. This file sets each part's job and the states it must show. The code lives in `originals/`: open the part's file before drawing it.

## 1. Where a part comes from

1. **The project's own part.** Its component library and design contract come first: in CORTHEX, stage `mockup`'s tokens and the design policy's component list (`corthex-screen`).
2. **The original code in `originals/`**, read first and adapted to the project's tokens. Keep its `LICENSE` and `SOURCE.md` with any code you copy.
   - Ordinary parts: `originals/shadcn/apps/v4/registry/new-york-v4/ui/<part>.tsx` (shadcn/ui, MIT, commit `b37b8de`). For a new design system or a page that shows every part in every state, follow `originals/shadcn/skills/shadcn/design-system.md` and `design-system-page.md`; review code against `rules/styling.md`, `composition.md`, `forms.md` and, for chat screens, `chat.md`.
   - AI product parts: `originals/beautiful-ui/components/primitives/<Part>.tsx` with the atoms and `app/beautifui/foundation.css` they import (Beautiful UI, MIT). Each file's header comment is its storyboard: the order of states and their timings in ms. Keep them unless the project's motion rules differ.
   - Whole-screen structure in Korean (login, search, list and detail, settings, checkout, confirm, empty, dashboard): `originals/giting-ui-menu/plugins/ui-menu/components/rcp-*.html`. Take the regions and their order; take the look from the tokens.
3. **Your own part**, only when none of these has one. Add it to the design policy's component list with the reason.

The parts use React and Tailwind 4. Resolve each import through the project's approved libraries before copying code. The shadcn examples reference helpers and siblings such as `@/lib/utils`, `button`, `input`, `textarea` and `separator`, some of which are outside the bundle. Map these to compatible project parts. If no approved equivalent exists, adapt the design and behavior with the project's stack or get approval for the missing dependency. For plain HTML and CSS, use the references for token values and implement the keyboard, focus and state rules below in the project's stack. The AI parts' `foundation.css` has CSS variables for those tokens. See [tools.md](tools.md) for dependency approval.

Use one name for a part in the screen definition, the design policy and the code. With another library, keep the structure below and use its names.


### Rules the parts table does not show

- Toast queue (Create UI `toast.tsx`, MIT): at most three visible, the rest wait; one countdown for the stack that restarts when a new one arrives; hover or keyboard focus spreads the stack and pauses it; a toast with an action stays until closed; a key (Alt+T there) moves focus to the newest and Escape closes it, focus returning to where it was; an ordinary toast is `role="status"`, a danger one `role="alert"`. Use the Toast row in section 4 for the CORTHEX duration and count.
- A part's contract (what it takes, what it shows in each state, what it never does): StyleGallery [component-contract.md](../originals/stylegallery/design-engineering/component-contract.md); loading and feedback timings to compare with ours: [loading-and-feedback.md](../originals/stylegallery/design-engineering/loading-and-feedback.md); a form that keeps a draft against its saved value: [draft-and-baseline.md](../originals/stylegallery/design-engineering/state-management/patterns/draft-and-baseline.md). Ours win where they differ.
- Fields: mark required fields with a word or a legend, and first ask whether an optional field can go; buttons of different rank must look different side by side; at most one icon on a button (restated from [goodpractices.design](https://goodpractices.design/), CC BY-NC, principles only).
- From the comparison of eleven mockup methods (2026-12, the owner's own record): a calendar day with many items shows three lines and "+N"; people are told apart by colour plus a shape (● ■ ▲ ◆) plus a name; information that was not checked never looks safe, official data in solid lines and the person's own input in dashed lines, and every information screen has a "source · updated" line; a delete that takes much with it needs a 2 s press and hold, others a confirm dialog; no "님" after a relation name ("엄마님"); no sensitive detail (a medicine's name) on a lock-screen notification; decide whether dialogs and errors count as screens or states before counting screens.

## 2. States

- **Control states (eight)**: default, hover, pressed, focus, disabled, loading, selected and error, as [ui-terms.md](ui-terms.md) section 5 defines them. A display-only part has default only; once it opens something, it takes hover, pressed and focus as well.
- **Data states**: loading, empty, error, stale (what is shown may be out of date) and no permission, as the screen definition lists them.
- **Worst cases**: the longest real text, the most items, zero, a missing value and a slow or failed load ([craft-principles.md](craft-principles.md) principle 9).

The table in section 4 names the states that apply to each part. Never leave out a state that applies because it is hard to draw. To show them side by side without interaction, use `originals/shadcn/skills/shadcn/assets/showcase/` (`state-matrix.tsx`, `preview-states.css`).

## 3. Tokens

Parts use token roles, never raw values; the original code's own colour names (`bg-primary`, `--ink`) are mapped to the project's roles when copied. The names below are those of the default base (IBM Carbon tokens with the CORTHEX layer, from `corthex-screen`); a project with its own tokens maps them by role.

| Role | Default base |
| --- | --- |
| Ground, raised surface | `background`, `layer-01` |
| Text, secondary text | `text-primary`, `text-secondary` |
| Border, focus | `border-subtle-01`, `focus` |
| Accent: action and selection | `interactive`, `background-selected` |
| Status | `support-error`, `support-warning`, `support-success`, `support-info` |
| Unknown or not checked | `support-caution-undefined` |
| Skeleton | `skeleton-background`, `skeleton-element` |
| Gaps | `spacing-03` (8 px) inside a part, `spacing-05` (16 px) between parts, `spacing-07` (32 px) between groups `[proposal]` |
| Corners | `corthex.radius.box` (8 px), `corthex.radius.panel` (12 px), `corthex.radius.pill` |
| Type | `corthex.type.*`; Korean text at least 13 px, body 16 px ([ui-terms.md](ui-terms.md) "Korean text"). Where the original code uses `text-xs` (12 px), as Badge does, Korean text takes 13 px |
| Sizes | `size-xs` to `size-xl` (24, 32, 40, 48, 64 px) |
| Motion | The lengths and curves of [motion-values.md](motion-values.md) |

## 4. Parts

Every part that can be pressed keeps the 24 × 24 px target floor and aims at 44 pt on iOS and 48 dp on Android ([checklist.md](checklist.md)). Use the project's sizes first. The row gives the CORTHEX defaults for gaps the project leaves open.

| Part | Use it for | Must have | States that apply | Minimum size | File in `originals/shadcn/…/ui/` |
| --- | --- | --- | --- | --- | --- |
| Metric tile | One current value that the screen's question needs | A label in sentence case; the value with its unit; the change with sign, word and period ("+12% from last week"); the time of the data when it refreshes; a sparkline only when the trend matters. Not a row of numbers nobody acts on | Default; loading (a skeleton of the same size); empty ("—" with the reason); error (with a retry); stale; unknown. Hover, pressed and focus only when it opens detail | 160 px wide, value text at least 24 px `[proposal]` | `card.tsx` |
| Sparkline | The trend beside a metric's value | One series, no axes, the last point marked, the number in text beside it, the period in its label, and a text alternative | Loading; empty (under two points: no line, and say so); error | 64 × 20 px `[proposal]` | `chart.tsx`, or inline SVG |
| Chart card | Comparing values, or showing change across more than one | A title that states the finding; axis labels with units; a legend from two series; a table view as its accessible twin; a container whose height includes the axis labels | Loading; empty; error; stale; focus and selected on legend items that filter | Axis labels fit without overlap at each supported width | `chart.tsx` |
| Status chip | The state of one thing | Words with an icon or shape, coloured from the status tokens; "unknown" and "not checked" have their own neutral look. No dot of colour alone | Default; hover, focus and selected only when it filters | 24 px tall with 13 px text | `badge.tsx` |
| List row | One item with its key facts and actions | Main text, one secondary line, a trailing value or status, row actions in a menu; cut text leads to the whole text ([interaction.md](interaction.md) section 4) | All eight control states when it opens detail; the list's loading rows, empty and error | 48 px tall on touch, 40 px with a pointer `[proposal]` | `item.tsx` |
| Table | Comparing items across the same fields | A sticky header; units in the header; numbers aligned right with tabular figures; a sort indicator; the same height for header and rows at each density; past one screen of rows, pagination or "load more" with the total | Row hover, focus and selected; sorted columns; loading rows of the same height; empty (no rows, or no results with "clear filters"); error; stale | 40 px for header and rows, 32 px compact, 24 px only for dense data without row actions | `table.tsx` |
| Empty state | Nothing to show | One line on why, and one action that leads on (add, clear filters, retry). First use, no results and no permission are different screens | Default; the action's control states | Fits the region it replaces without pushing controls away | `empty.tsx` |
| Loading | Waiting for data | Nothing for about the first 150 ms; a skeleton of the loaded layout for a first load; otherwise the control's own loading state, and a spinner on the waiting part once it passes 1 s; a progress bar with the share done beyond 10 s; a refetch keeps the content on screen; `aria-busy` on the region | Pulse; reveal; reduced motion (skeletons hold still) | The size of what it stands for | `skeleton.tsx`, `spinner.tsx`, `progress.tsx` |
| Error | Something failed | What happened, what to do and a retry or a way out, next to what failed; what the person typed stays. Not as a toast | Default; the retry's loading | The width of what failed | `alert.tsx` |
| Toast | The result of an action just taken | One sentence; at most one action, such as "Undo"; without an action 2–3 s for information and 3–4 s for caution, with one at least 4 s ([sources.md](sources.md) section 2); one at a time; a polite live region. Never an error that needs action | Enter; leave; paused while hovered or focused | Aim for one line at the narrowest supported width | `sonner.tsx`; for stacking, pausing and focus read `originals/createui/toast.tsx` |
| Dialog | A decision that has to interrupt | A title, one sentence, the main action and "Cancel". Keep focus inside, close with Escape, and return focus to what opened it. Before something that cannot be undone, an alert dialog with focus on "Cancel". The last resort, after inline and on-page options | The buttons' control states; the main action's loading; error | Content fits at the narrowest width without horizontal scrolling | `dialog.tsx`, `alert-dialog.tsx` |
| Tabs | Switching sections in one place (a segmented control switches views of the same content) | A selected indicator that is not colour alone; arrow keys move focus between tabs within one tab stop; the labels fit without being cut | Default, hover, pressed, focus, selected, disabled with its reason | 40 px tall `[proposal]` | `tabs.tsx`, `toggle-group.tsx` |
| Filter bar | Narrowing a list | A labelled search field; filter chips or selects; the applied filters in sight, each removable, with "clear all"; the number of results | Default, focus, selected chips, disabled options with their reason; loading results (the old ones stay); no results (an empty state with "clear filters") | Chips 32 px tall `[proposal]` | `input-group.tsx`, `toggle-group.tsx`, `badge.tsx` |

### AI product parts

Parts for screens where agents ask, wait and work, using the [Beautiful UI registry](https://www.beautifului.dev) with its [source and the date copied](../originals/beautiful-ui/SOURCE.md). The states are the point of these parts: an agent's request that has lapsed or failed must never look like one that still waits. The original components show the waiting and done states; the failed, expired and stopped states below are ours and must be added where the file lacks them. Use the metric tile minimum for approvals and agent questions, list-row heights for task steps, status-chip size for tool chips and body text size for thinking and streaming.

| Part | Must have beyond the original | States that apply | File in `originals/beautiful-ui/components/primitives/` |
| --- | --- | --- | --- |
| Approval card | What will happen and to what, in the largest text on the card; why, one line; what it touches (files, checks, cost); the time left, in tabular figures; the accent on "Approve" only. Leave out a line the data does not have, such as a reason or a deadline; never invent one, and say in the report which were missing. On the screen it is the first thing read, never a narrow side column | Waiting; sending; approved (folds to one quiet line with the time); declined; expired, timed out and failed, each with its own colour, word and shape, a title that no longer asks, and exactly one way on (ask again, resume or retry) | `ApprovalCard.tsx`, `ApprovalExpired.tsx` |
| Agent question | The step and the count ("2 of 3") | Waiting; answered; skipped; expired, timed out and failed, as above, with a question that no longer asks | `AgentAsk.tsx`, `ApprovalCard.tsx` |
| Thinking indicator | What it is doing in words ("Reading 6 files"), with the time it has taken; never a spinner alone past 1 s | Working; done; stopped; failed with the reason; reduced motion (still) | `ThinkingState.tsx`, `LoadingState.tsx` |
| Streaming text | The reading position kept when the person scrolls away; a way to stop | Streaming; stopped by the person; done; failed with what arrived kept | `StreamingText.tsx` |
| Task plan | The current step marked by more than colour; the count done | Each step: to do, running, done, skipped, failed; the plan: loading, changed (what changed in sight) | `TaskRowsPlan.tsx`, `TaskRows.tsx` |
| Tool chip | The whole input and output a press away | Running; done; failed; hover, pressed and focus when it opens detail | `ToolChips.tsx` |

## 5. Charts and numbers

For which chart shows which relation (67 charts in nine relations), see `corthex-present`'s `references/slide-visuals.md` section 3.

When a chart skill or the project's chart rules are installed, they decide forms, marks and colours. Otherwise pick the chart type from `originals/ui-ux-pro-max/src/ui-ux-pro-max/data/charts.csv` (when to use it, when not to, data volume, accessible alternative); the rows below override it.

- One current value is a metric tile, never a one-bar chart; a handful of headline values is a row of metric tiles.
- Thin marks on a hairline grid with room around them; saturated colour only on small marks and the accent.
- Every chart has a table view, and a legend from two series.
- Proportional figures for a large standalone value; tabular figures where numbers line up, in tables and on axes.
- A chart's colours come from the chart palette, never from the status set, and never carry meaning by colour alone ([craft-principles.md](craft-principles.md) principle 3).

For a finished product screen and data picture to compare against, open `originals/taste-skill/skills/taste-skill/assets/craft/pairs/` (`product-window.html`, `data-picture.html`, `phone-app.html`): each shows a first attempt beside the finished one.

## 6. Sources

Read on 2026-12-19 and 2026-12-21 (UTC). Each `originals/` folder has its `LICENSE` and `SOURCE.md` (repository, commit or fetch time, files).

| What | Source |
| --- | --- |
| Table row heights other than the header | [Carbon data table usage](https://carbondesignsystem.com/components/data-table/usage/): five heights from 24 to 64 px, with 40 px ("md") as the default |
| Token names and sizes | The Carbon tokens copied into `corthex-screen`'s assets (Apache-2.0), and the CORTHEX layer |
| Toast lengths and count | [KRDS toast](https://www.krds.go.kr/html/site/component/component_12_05.html): information 2–3 s, caution and warning 3–4 s; [KRDS snackbar](https://www.krds.go.kr/html/site/component/component_12_06.html): one per page, at most one action |
| States of the AI product parts | Written for this skill. Tried on 2026-12-19: a blind review found an approval card built on Beautiful UI's structure uncommon and little machine-made, and marked it down for giving "expired" the colour of "waiting" ([sources.md](sources.md) section 3) |
| Waiting | [NN/g, progress indicators](https://www.nngroup.com/articles/progress-indicators/): no looped animation under 1 s, a spinner for 2–10 s, a percent-done bar from 10 s. This skill keeps its spinner from 1 s and its 150 ms skeleton delay ([ui-terms.md](ui-terms.md) "Loading without a jump") |
