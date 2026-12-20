# Components

The parts to assemble widgets, dashboards, control boards and ordinary screens from, so that each screen is built from known parts with known states instead of being drawn from scratch. This file sets each part's job, states, sizes and tokens. Starting code in plain HTML and CSS is in [assets/parts/](../assets/parts/README.md). What a part looks like in this product is written in the project's `DESIGN.md` before it is used ([design-md.md](design-md.md) section 4).

## 1. Where a part comes from

1. **The project's own part.** Its component library and design contract come first: in CORTHEX, stage `mockup`'s tokens and the design policy's component list (`corthex-screen`).
2. **A part in [assets/parts/](../assets/parts/README.md)**, plain HTML and CSS without a framework. Replace its placeholder values with the project's tokens. In a React project that already uses shadcn/ui, go on to the next line instead.
3. **A shadcn/ui part** (MIT), copied into the project and dressed in the project's tokens. Keep the license notice with copied code and pin the version ([tools.md](tools.md)).
4. **Your own part**, only when none of them has one. Add it to the design policy's component list, or to `DESIGN.md` when the project has no policy, with the reason.

A part that is not in the rules yet is never built in the page first: write its specification, then its code, then use it.

For the AI product parts at the end of section 4, which shadcn/ui does not have, [beautifului.dev](https://www.beautifului.dev) (MIT) comes after the project's own part instead: copy a part's code from its site, keep its license notice with the code, record the page address and the date copied beside it, since the site has no versions to pin, and map its colours, type and motion to the project's tokens ([tools.md](tools.md)).

Use one name for a part in the screen definition, the design policy and the code. With another library, keep the structure below and use its names.

## 2. States

- **Control states (eight)**: default, hover, pressed, focus, disabled, loading, selected and error, as [ui-terms.md](ui-terms.md) section 4 defines them. A display-only part has default only; once it opens something, it takes hover, pressed and focus as well.
- **Data states**: loading, empty, error, stale (what is shown may be out of date) and no permission, as the screen definition lists them.
- **Worst cases**: the longest real text, the most items, zero, a missing value and a slow or failed load ([craft-principles.md](craft-principles.md) principle 11).

The table in section 4 names the states that apply to each part. Never leave out a state that applies because it is hard to draw.

### Which state, which part

| Situation | Part |
| --- | --- |
| The screen has an answer | Lead, with its reason inside the same block |
| The same facts about several items | Comparison rows; a table when there are more than about eight items or four facts `[proposal]` |
| A share of a whole, compared across items | A meter in each row, all on one scale, with the number beside it |
| One value of one item is missing | Words in the value's place, in the same row. No meter, no number |
| Some values are old | The mark "old" with the time in each row, and one notice when an action helps |
| Everything failed | A notice with one way on, in place of the lead. No earlier recommendation |
| Nothing exists yet | Empty |
| Waiting, less than about 1 s | Nothing, or the skeleton after 150 ms |
| Waiting for a first load | Skeleton in the loaded layout |
| Waiting in one part, 2 to 10 s | Spinner in that part, with words |
| Waiting, 10 s or more | Progress bar with the share done |
| A result of an action just taken | Toast, or a change in place when the result is in view |
| A choice that cannot be undone | Alert dialog |

## 3. Tokens

Parts use token roles, never raw values. The names below are those of the default base (IBM Carbon tokens with the CORTHEX layer, from `corthex-screen`); a project with its own tokens maps them by role.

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
| Sizes | `size-xs` to `size-xl` (24, 32, 40, 48, 64 px) |
| Type | `corthex.type.*`; Korean text at least 13 px, body 16 px ([ui-terms.md](ui-terms.md) "Korean text") |
| Motion | The lengths and curves of [motion-values.md](motion-values.md) |

## 4. Parts

Every part that can be pressed keeps the 24 × 24 px target floor and aims at 44 pt on iOS and 48 dp on Android ([checklist.md](checklist.md)). Sizes marked `[proposal]` are starting points without a source.

| Part | Use it for | Must have | States that apply | Minimum size | Start from (shadcn/ui, or `assets/parts/`) |
| --- | --- | --- | --- | --- | --- |
| Lead | The answer to the screen's first question, or the thing to do | The largest text on the screen, as a sentence or a name; its reason within the block: the value and the time; at most one main action | An answer; no answer, with why and one way on; old values, saying so; loading; failed | The full width of the main column, at most about 36 em | `lead` |
| Comparison row | One item among several with the same facts | The name; the main value with its unit; the same pieces in the same places in every row, also in rows without a value; its state mark; the time that matters | Every state in the state table; loading at the same height | 48 px tall on touch, 40 px with a pointer `[proposal]` | `item` |
| Meter | One share of a whole, next to its number | A track that shows the whole; one scale for all compared meters; the number as text beside it. Left out when there is no value | With a value; near; old | 8 px tall `[proposal]`, 3:1 against its ground | `meter`; Progress |
| Facts | Two to six facts about one thing | Names quiet, values plain; one line each | Values missing, in words | 13 px text | `facts` |
| Notice | Something about the whole screen or region | What happened, in one line; one way on | Old; failed | The width of its region | `notice`; Alert |
| Metric tile (the stat card of [ui-terms.md](ui-terms.md)) | One current value that the screen's question needs | A label in sentence case; the value with its unit; the change with sign, word and period ("+12% from last week"); the time of the data when it refreshes; a sparkline only when the trend matters. Not a row of numbers nobody acts on ([craft-principles.md](craft-principles.md) section 6, item 2) | Default; loading (a skeleton of the same size); empty ("—" with the reason); error (with a retry); stale; unknown. Hover, pressed and focus only when it opens detail | 160 px wide, value text 24 px `[proposal]` | Card |
| Sparkline | The trend beside a metric's value | One series, no axes, the last point marked, the number in text beside it, the period in its label, and a text alternative | Loading; empty (under two points: no line, and say so); error | 64 × 20 px `[proposal]` | Chart, or inline SVG |
| Chart card | Comparing values, or showing change across more than one | A title that states the finding; axis labels with units; a legend from two series; a table view as its accessible twin; a container whose height includes the axis labels | Loading; empty; error; stale; focus and selected on legend items that filter | The smallest size at which the axis labels do not overlap, checked at each width | Chart |
| Status chip | The state of one thing | Words with an icon or shape, coloured from the status tokens; "unknown" and "not checked" have their own neutral look. No dot of colour alone | Default; hover, focus and selected only when it filters | 24 px tall, 13 px text | Badge |
| List row | One item with its key facts and actions | Main text, one secondary line, a trailing value or status, row actions in a menu; cut text leads to the whole text ([interaction.md](interaction.md) section 4) | All eight control states when it opens detail; the list's loading rows, empty and error | 48 px tall on touch, 40 px with a pointer `[proposal]` | Item, Dropdown Menu |
| Table | Comparing items across the same fields | A sticky header; units in the header; numbers aligned right with tabular figures; a sort indicator; one height for header and rows; past one screen of rows, pagination or "load more" with the total | Row hover, focus and selected; sorted columns; loading rows of the same height; empty (no rows, or no results with "clear filters"); error; stale | Rows 40 px (Carbon's default "md"); 32 px for compact; 24 px only for dense data without row actions | Table, Data Table |
| Empty state | Nothing to show | One line on why, and one action that leads on (add, clear filters, retry). First use, no results and no permission are different screens | Default; the action's control states | Fits the region it replaces, without pushing the page's controls away | Empty |
| Loading | Waiting for data | Nothing for about the first 150 ms; a skeleton of the loaded layout for a first load; otherwise the control's own loading state, and a spinner on the waiting part once it passes 1 s; a progress bar with the share done beyond 10 s; a refetch keeps the content on screen; `aria-busy` on the region | Pulse; reveal; reduced motion (skeletons hold still) | The size of what it stands for | Skeleton, Spinner, Progress |
| Error | Something failed | What happened, what to do and a retry or a way out, next to what failed; what the person typed stays. Not as a toast | Default; the retry's loading | The width of what failed | Alert |
| Toast | The result of an action just taken | One sentence; at most one action, such as "Undo"; without an action 2–3 s for information and 3–4 s for caution, with one at least 4 s ([sources.md](sources.md) section 2); one at a time; a polite live region. Never an error that needs action | Enter; leave; paused while hovered or focused | One line at the narrowest width | Sonner |
| Dialog | A decision that has to interrupt | A title, one sentence, the main action and "Cancel"; focus stays inside; Escape closes it; focus returns to what opened it. Before something that cannot be undone, an alert dialog with focus on "Cancel". The last resort, after inline and on-page options | The buttons' control states; the main action's loading; error | Its content at the narrowest width without scrolling sideways | Dialog, Alert Dialog |
| Tabs | Switching sections in one place (a segmented control switches views of the same content) | A selected indicator that is not colour alone; arrow keys move between tabs; the labels fit without being cut | Default, hover, pressed, focus, selected, disabled with its reason | 40 px tall `[proposal]` | Tabs, Toggle Group |
| Filter bar | Narrowing a list | A labelled search field; filter chips or selects; the applied filters in sight, each removable, with "clear all"; the number of results | Default, focus, selected chips, disabled options with their reason; loading results (the old ones stay); no results (an empty state with "clear filters") | Chips 32 px tall `[proposal]` | Input Group, Combobox, Toggle Group, Badge |

### AI product parts

Parts for screens where agents ask, wait and work. The states are the point of these parts: an agent's request that has lapsed or failed must never look like one that still waits. Minimum sizes follow the part each is built on: an approval card and an agent question take the metric tile's 160 px width, a task plan's steps are list rows (48 px tall on touch, 40 px with a pointer), a tool chip is a status chip (24 px tall, 13 px text), and thinking and streaming text take the body text size `[proposal]`.

| Part | Use it for | Must have | States that apply | Start from (beautifului.dev) |
| --- | --- | --- | --- | --- |
| Approval card | An agent asks a person to allow one action | What will happen and to what, in the largest text on the card; why, one line; what it touches (files, checks, cost); the time left, in tabular figures; "Decline" and "Approve", the accent on "Approve" only. On the screen it is the first thing read, never a narrow side column | Waiting; sending; approved (folds to one quiet line with the time); declined; expired, timed out and failed, each with its own colour, word and shape, a title that no longer asks, and exactly one way on (ask again, resume or retry); the buttons' eight control states | Approval Card, Expired Approval |
| Agent question | An agent needs an answer to go on | One question at a time; the step and the count ("2 of 3"); the choices; "Skip" and "Continue"; one choice moves on by itself, several wait for "Continue" | Waiting; answered; skipped; expired, timed out and failed, each with its own colour, word and shape, a question that no longer asks, and exactly one way on (ask again or resume); the controls' eight states | Agent Ask, Approval Card |
| Thinking indicator | An agent is working and has nothing to show yet | What it is doing in words ("Reading 6 files"), with the time it has taken; never a spinner alone past 1 s | Working; done (gives way to the result); stopped; failed with the reason; reduced motion (still) | Thinking, Loading State |
| Streaming text | An answer that arrives as it is written | Text that grows in place without moving what is above it; the reading position kept when the person scrolls away; a way to stop | Streaming; stopped by the person; done; failed with what arrived kept | Streaming Text |
| Task plan | The steps an agent will take or is taking | Each step as a short line with its own state; the current step marked by more than colour; the count done | Each step: to do, running, done, skipped, failed; the plan: loading, changed (what changed in sight) | Task Plan, Task Rows |
| Tool chip | One action an agent ran: a search, a file read, a command | The tool and its subject in words; the result in one line; the whole input and output a press away | Running; done; failed; hover, pressed and focus when it opens detail | Tool Chips |

## 5. Charts and numbers

When a chart skill or the project's chart rules are installed, they decide forms, marks and colours; the rows above only place the parts on a screen.

- One current value is a metric tile, never a one-bar chart; a handful of headline values is a row of metric tiles.
- Thin marks on a hairline grid with room around them; saturated colour only on small marks and the accent.
- Every chart has a table view, and a legend from two series.
- Proportional figures for a large standalone value; tabular figures where numbers line up, in tables and on axes.
- A chart's colours come from the chart palette, never from the status set, and never carry meaning by colour alone ([craft-principles.md](craft-principles.md) principle 6).

## 6. Sources

Read on 2026-12-19 (UTC).

| What | Source |
| --- | --- |
| Part names | [shadcn/ui components](https://github.com/shadcn-ui/ui/tree/b37b8de/apps/v4/content/docs/components/radix) at `b37b8de` (MIT) |
| Table row heights | [Carbon data table usage](https://carbondesignsystem.com/components/data-table/usage/): five heights from 24 to 64 px, with 40 px ("md") as the default |
| Token names and sizes | The Carbon tokens copied into `corthex-screen`'s assets (Apache-2.0), and the CORTHEX layer |
| Toast lengths and count | [KRDS toast](https://www.krds.go.kr/html/site/component/component_12_05.html): information 2–3 s, caution and warning 3–4 s; [KRDS snackbar](https://www.krds.go.kr/html/site/component/component_12_06.html): one per page, at most one action |
| AI product parts | [beautifului.dev](https://www.beautifului.dev) (MIT; keep its copyright notice with copied code), its Approval Card, Expired Approval, Agent Ask, Thinking, Loading State, Streaming Text, Task Plan, Task Rows and Tool Chips; the states above are written for this skill, not copied. Tried on 2026-12-19: a blind review found an approval card built on its structure, with the reason strip behind the card, uncommon and little machine-made, and marked it down for giving "expired" the colour of "waiting" ([sources.md](sources.md) section 3) |
| Waiting | [NN/g, progress indicators](https://www.nngroup.com/articles/progress-indicators/): no looped animation under 1 s, a spinner for 2–10 s, a percent-done bar from 10 s. This skill keeps its spinner from 1 s and its 150 ms skeleton delay ([ui-terms.md](ui-terms.md) "Loading without a jump") |
