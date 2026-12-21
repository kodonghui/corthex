# Screen terms and instructions

Write a screen instruction in four slots: **[which screen, where] + [part name] + [content] + [numbers and states]**. A part's name picks the right part, and a fix changes one thing at a time: "card gap 12 px → 20 px" gets fixed in one go, "more space" does not. The numbers in the examples are starting points; the project's design contract wins.

## Which section to open

Open only the section the task needs; the file is long because it is a dictionary.

| When | Open |
| --- | --- |
| Any screen with Korean text, and every check of line breaks or type | 1 (read it first) |
| The request uses a feeling word ("clean", "premium") | 2 |
| Layout, grid, position, spacing, sizes | 3, 4 |
| A part's states, buttons, forms, overlays, loading, icons | 5 |
| Two parts people confuse (drawer or sheet, toast or alert) | 6 |
| Which parts make a settings, dashboard or checkout screen | 7 |
| A phone or tablet app | 8 |
| A landing page, a marketing page or a web part not found above | 9 |
| Someone names a look ("glassmorphism", "Swiss") | 10 |
| A loading, feedback or flow term not found above (optimistic UI, wizard, skip link) | 11 |

## 1. Type and Korean text

| Name | What it is | Instruct like this |
| --- | --- | --- |
| `font-weight` | The thickness of the strokes, 100–900 | "Headings 700, body 400, buttons 600. No weight the font does not have" |
| `line-height` | The distance between lines, as a multiple of the font size | "Korean UI body 1.5, long reading 1.625, headings 1.3–1.4; Latin display text may go to 1.1–1.2" (Korean scale: [Montage typography](../originals/montage/packages/theme/src/theme/typography/index.ts); Chinese and Japanese: [Open Design typography](../originals/open-design/craft/typography.md)) |
| `letter-spacing` | Tightens or opens the space between letters | "Korean in Pretendard: follow the Montage scale, about −3% at 56 px, −2.5% at 32 px, 0 at 17 px, +0.6% at 16 px, +1.9% at 13 px; Chinese and Japanese display text 0; ALL CAPS 0.06–0.1em" |
| Heading hierarchy | Steps of size and weight that show importance and grouping | "One H1 per page, H2 for sections; 40, 28 and 16 px" |
| `text-align` | Which side the lines align to | "Long paragraphs left-aligned; centred only for headings of two lines or fewer" |
| `text-overflow`, `line-clamp` | Hides what overflows and shows "…" | "Descriptions clamped at two lines; product names and prices never cut" |
| `word-break: keep-all` | Breaks Korean lines only at spaces, so no word is split | "keep-all on Korean headings and body text; if it overflows, fix the box" |
| `text-wrap: balance`, `pretty` | `balance` evens out the lines of a heading; `pretty` avoids a lone word on the last line | "Headings balance, body pretty" |
| `tabular-nums` | Gives every digit the same width, so columns line up and numbers do not jitter | "Price tables and count-up numbers in tabular-nums" |
| Chunks that stay together (`nowrap`, `&nbsp;`, `<wbr>`) | Keep a short chunk on one line, or mark where a long word may break | "'$9.90/month' nowrap; a `<wbr>` where a long compound may break" |
| Font family | The design of the letters | "Body [chosen font] 400 and 600; fallback `system-ui, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif`". Korean candidates, how each loads and whether it may be bundled: [font-menu](../originals/giting-font-menu/menu.json). At most two Korean families on a screen; a font that has one weight stays at that weight |

### Korean text

- Start ordinary Korean body text at 16 px (at a 16 px root); use at least 13 px for readable compact labels and small secondary text, and measure after the actual font loads. The 13 px floor is a design default for Korean screens, not a WCAG threshold; [KRDS typography](https://www.krds.go.kr/html/site/style/style_03.html) recommends body sizes of at least 16 px and supplies a 13 px small scale. Do not shrink required content to fit the box.
- Korean blocks: `word-break: keep-all` with `overflow-wrap: break-word`. Headings `text-wrap: balance`, body `text-wrap: pretty`, code and URLs `overflow-wrap: anywhere`. A project with no rule yet takes the zero-specificity default block in [hangul-wrap](../originals/giting-hangul-wrap/skills/hangul-wrap/SKILL.original.md) §2. Measure with page-check, then check 200% text as described in [checklist.md](checklist.md#2-running-the-scripts).
- When a narrow box (a table cell, a badge, a button, a tag) overflows, keep `keep-all`: widen the box, let the row wrap, clamp the text, or shorten the copy. Give `nowrap` only to short chunks that must not break. Where the box truly cannot grow, add `overflow-wrap: anywhere` to that box, so a word breaks only when it alone is wider than the box; never drop `keep-all` there. A table that does not fit a phone becomes a list of cards or scrolls inside its own frame.
- Do not: put `word-break: break-all` on Korean, put `nowrap` on large areas, put `keep-all` on text mixed with Chinese or Japanese, or call it done after looking at one width.
- Not every browser supports `text-wrap: pretty` yet. A browser that does not know it ignores the line, so leave it in.
- Body line spacing 1.5 or more (WCAG 1.4.8; the W3C's Korean layout requirements give 160% as an example). Do not fix the height of text boxes, so text does not get cut off when a user increases the spacing (1.4.12).
- Keep numbers with their units, and use one format for dates, times and money across the product. Right-align numbers in tables.
- On fixed-width deck screens, you may break lines by hand at units of meaning.
- Measure at several widths after the real fonts have loaded (`document.fonts.ready`). If you did not measure, write "not measured".

**Contrast**: text 4.5:1; large text (18 pt ≈ 24 px, or 14 pt ≈ 18.7 px bold) 3:1 (WCAG 1.4.3). The unit is the point: reading it as "18 px, or 14 px bold" loosens the rule. The borders and states of controls, and graphics needed to understand the content, need 3:1 against their neighbours (1.4.11). Disabled controls, decoration and text in logos are exempt. Measure translucent backgrounds by the colour that actually results, and text on photos at the worst spot.

**Time to read**: Netflix's Korean timed-text style guide allows up to 12 characters per second for adult programmes and 9 for children's; for other languages, use that language's guide. Hold a key Korean sentence on screen for its number of characters ÷ 10 seconds, plus 0.5 s [proposal].

## 2. Turning feeling words into candidates [proposal]

When the request uses a feeling word, show two candidates made of names and numbers, and let the person pick. In CORTHEX stage `mockup` follow its candidate and blind-vote procedure instead.

| Feeling word | Candidate A | Candidate B |
| --- | --- | --- |
| Clean | Spacing only in multiples of 8, one accent colour, two weights (400 and 700) | No dividers, groups made by spacing alone; cards without borders, one step of background colour |
| Premium | 128 px above and below each section, large headings at −0.02em, neutrals and one accent | Motion decelerating over 0.5–0.8 s, one large photo, half the words |
| Make it stand out | Only the primary button filled with the accent colour, everything else secondary | The key number as large as the screen allows, its unit small |
| Dense but easy to read | A 12-column grid; table numbers right-aligned with `tabular-nums`; sticky header row | Grouped in cards, each with one title line, one number and at most two lines of text |
| Friendly | Corners rounded 12–16 px, plain conversational copy, an empty state with a short line and one button | One illustration and a warm background colour given as a value, such as #F6F1E7 |
| Easy on a phone | The key action as a sticky bottom button, 52 px tall, raised clear of the home indicator | Targets 48 px or more, at most three inputs per screen |

## 3. Page frame, layout and position

| Name | What it is | Instruct like this |
| --- | --- | --- |
| Header | The band across the top with the brand and the main ways to move around | "Header: logo on the left; 'Sign in' and 'Start free' on the right" |
| Navigation | The links that lead elsewhere in the site | "Three navigation items, Features, Pricing and Contact; the current page in bold" |
| Sticky header | A header that stays at the top while the page scrolls | "Sticky header, 64 px tall, 56 px once the page scrolls" |
| Hero section | The introduction that fills the first screen | "Hero: one H1 line, at most two lines of description, one primary button" |
| Section | A part of the page that tells one thing | "Four sections: problem, solution, how it works, FAQ" |
| CTA (call to action) | The button or line that asks for the next step you want | "One CTA, 'Try it free for 14 days', at most twice on the page" |
| Footer | The end of the page: company details, policies, contact | "Company details and links to the terms and the privacy policy, on two lines" |
| Anchor link | A link that jumps to a point on the same page | "'Pricing' jumps to the pricing section, its heading not hidden under the sticky header" |
| Sidebar | A vertical menu or table of contents that stays at the side | "Left sidebar, 240 px on desktop; below 768 px a hamburger menu" |
| Breadcrumb | A line that shows where you are: Home › Category › This page | "Above the product detail: 'Home › Laptops › [product name]'" |
| Hamburger menu | The three-line icon; the panel it opens is a drawer | "At 390 px the menu becomes a hamburger that opens a drawer from the right" |
| Grid | Rows and columns laid out first, with things placed on them | "Nine cards: three columns at 1280 px, two at 768 px, one at 390 px" |
| Column | A vertical division of the screen | "Body in two columns, 8 and 4 of 12" |
| Flexbox | Items in one line, with their gaps and alignment | "Two buttons side by side, 12 px apart, aligned right" |
| `flex-wrap` | Sends items that do not fit to the next line | "Tag chips wrap to the next line, 8 px apart" |
| Split layout | One area split in two, text beside a picture | "Text 55% on the left, the product screen 45% on the right; at 390 px the text goes on top" |
| Gallery | Many images in a grid to browse | "Eight case photos as a gallery; a click opens one large" |
| Card | A box that holds one thing's picture, text and actions | "Three plan cards of equal height; only the recommended one gets a stronger border" |
| `aspect-ratio` | Fixes a box's ratio of width to height | "Thumbnails fixed at 16:9, cropped with `object-fit: cover`" |
| Bento grid | Cells of different sizes fitted together like a lunch box. AI picks it by default, so give the reason when you choose it | "Six features as a bento grid, only the main one in a 2×2 cell" |
| Breakpoint | A screen width where the layout changes | "Only two breakpoints, 768 px and 1280 px" |
| `position: absolute` | Placed by coordinates from a corner of its containing box; out of the flow | "Close (X) 16 px in from the modal's top right corner" |
| `position: fixed` | Stuck to the screen; does not move when the page scrolls | "Chat button fixed at the bottom right, raised by the home indicator's height" |
| `position: sticky` | Sticks once it reaches a set point, only inside its parent | "Table header row sticky" |
| `z-index` | The layer number that decides what is in front | "Layers: content 0, fixed buttons 10, scrim 20, modal 30, toast 40" |
| Overlay, scrim | A translucent layer that covers or darkens what is underneath | "Black 50% scrim behind the modal; a tap on it closes the modal" |
| Badge | A small mark on a corner that shows a state or a count | "Count badge at the notification icon's top right; above 99, '99+'" |
| Back to top | A button that returns to the start of a long page at once | "Appears at the bottom right after two screens of scrolling" |
| Safe area | The area clear of the notch and the home indicator | "Below the sticky bottom button, a gap of `env(safe-area-inset-bottom)`" |

- With a sticky header and anchor links, give `scroll-padding-top` the header's height. A focused control must not be entirely hidden by a sticky header or a sticky bottom button (WCAG 2.4.11).
- A layout instruction is complete only with the widths it applies to.

## 4. Spacing and size

| Name | What it is | Instruct like this |
| --- | --- | --- |
| Padding | Space inside a box | "Card padding 20 px on every side" |
| Margin | Space outside a box; the distance it keeps from its neighbours | "96 px above and below each section, 56 px at 390 px" |
| Gap | One space given between all the items in a row or grid | "Card gap 16 px → 24 px" |
| Container | The outer frame with a maximum width | "Content at most 1120 px wide, 24 px at the sides, centred" |
| Width, height | The horizontal and vertical size | "Bottom button width 100%, height 52 px" |
| Divider | A thin line that shows where a group ends | "1 px light grey line between list items, none under the last" |
| Spacing scale | The agreement to pick spacing only from multiples of 4 or 8 | "Spacing only 8, 12, 16, 24 and 32" |

**Target size**: WCAG 2.5.8 (AA) sets 24×24 CSS px as the floor, with exceptions such as enough spacing around the target or a link inside a sentence; 2.5.5 (AAA) asks for 44×44. Apple asks for 44×44 pt, and Material for 48×48 dp (about 9 mm) with 8 dp between targets. Aim for the platform's convention.

**Surface separation** [proposal]: choose a border or a surface colour difference to distinguish ordinary cards/rows; don't pile decorative border, different fill, glow and shadow on each repeated item. Reserve elevation/shadow for an actually overlapping layer such as a menu or dialog. A product-specific reason is an exception for review, not a failure of accessibility by itself.

**Alignment by eye**: the eye judges letters and edges, not boxes.

- A line box leaves room below the letters, so capitals beside an icon, in a pill or in a button look low. Centre the capital height instead: `text-box: trim-both cap alphabetic`, where the browser supports it.
- Nested rounded shapes, such as an icon in a button or a pill in a field, sit at an even distance from every edge, with outer radius = inner radius + that distance.
- Two edges that almost meet, 1–3 px apart, look accidental: make them meet exactly, or separate them by the layout's gap and by no less than 8 px.
- When an amount is centred, centre its digits and let the currency sign sit outside that box.

## 5. Parts and states

### Buttons and choices

For web screens, start primary button height at 44 CSS px and secondary at 40 CSS px [proposal]; the hit region must still meet the applicable target-size rule and platform convention. A secondary action is not an excuse to shrink its text or focus area.

| Name | What it is | Instruct like this |
| --- | --- | --- |
| Primary, secondary button | The most wanted action is filled; the next one is outlined | "'Pay' primary, 'Add to cart' secondary. One primary per screen" |
| Ghost, text button | The lightest button: text with no background or border | "'Cancel' as a ghost button, left of the primary" |
| Icon button | A button with only a picture; it needs an `aria-label` | "X icon button, aria-label 'Close', 44 px target" |
| Destructive button | Does something that cannot be undone; paired with a confirmation | "'Delete account' as a red button that asks for confirmation first" |
| Sticky CTA | The key action's button, stuck to the bottom while the page scrolls | "At 390 px, 'Apply' sticky at the bottom, 52 px tall" |
| FAB (floating action button) | A round button floating over the screen for the one most frequent action | "'+ New post' at the bottom right of the list" |
| `border-radius` | How much the corners are rounded | "Buttons 8 px, cards 12 px, chips 9999 px (a pill)" |
| Link | Going somewhere is a link; doing something is a button | "'View terms' is a link; 'Agree and continue' is a button" |
| Segmented control | A few joined buttons, one of which picks the view | "'Day · Week · Month' above the chart, 'Week' by default" |
| Tabs | Swap the content shown in the same place | "Three tabs, 'Profile · Notifications · Billing'; the selected one underlined" |
| Chip, tag | A small pill-shaped label for filters or categories | "Filter chips 'All · In progress · Done', several selectable" |
| Switch | Turns something on or off at once | "'Email notifications' switch, applied at once with no save button" |

**Eight states to decide together** for each control: default; hover (none on touch devices); pressed (`:active`, such as `scale(0.97)` over 160 ms); focus (`:focus-visible`, a 2 px outline at 3:1 against the background); disabled (with the reason in words); loading (no second submit); selected; and error (a red border and the cause). Before disabling a control, consider letting it be pressed and saying what is missing [proposal]. These are the states of a control; the states of a whole screen (normal, loading, empty, error, permission, stale) come from its screen definition, stage `wireframe` in CORTHEX.

Button copy: a verb for what happens, plus the object or benefit ("Start free trial", "Save draft"), never "Click here" or "Submit"; first person reads well on sign-up ("Create my account"); urgency only when it is true. Restated from [CTA Gallery's writing tips](https://www.cta.gallery/cta-tips).

Unselected does not mean disabled. Keep ordinary text on unselected rows, diagram nodes and tabs at least 4.5:1 against the actual background (large text 3:1); use the selected indicator, not heavy dimming of other items, to signal selection. Check [WCAG text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) on both states.

### Forms

| Name | What it is | Instruct like this |
| --- | --- | --- |
| Input | A one-line text field | "Phone number field with `inputmode="numeric"`" |
| Textarea | A large field for long text | "Message field five lines tall, with a 0/500 counter" |
| Label | The name that says what a field takes | "Labels always visible above the field, never replaced by grey text inside it" |
| Placeholder | Faint example text in an empty field; never a replacement for the label | "Format examples only: 'e.g. 2026-01-31'" |
| Helper text | One line under the field with a condition or a tip | "'At least 8 characters, including a number'" |
| Select | Opens a list to pick one value | "Country select, defaulting to the account's country" |
| Checkbox, radio | Pick several independently / only one of a group | "Notifications as a checkbox; billing cycle as radios" |
| Consent checkbox | Consent items split into required and optional, each with 'View details' | "Required consent and marketing consent kept apart" |
| Inline error | Under the wrong field: what is wrong and how to fix it | "Checked when the field loses focus; one line that says how to fix it" |
| Submit | The last button, which sends the input | "On success a toast, 'Received'; on failure an error summary above the form" |
| Search, combobox | A field with a magnifier / a list of candidates while typing | "Filter 300 ms after typing stops; arrow keys pick a candidate" |
| Date picker | A field that opens a calendar | "Past dates cannot be picked" |
| Stepper | Shows where you are among several steps | "Three steps, 'Shipping · Payment · Confirm'" |
| OTP input | One digit per cell | "Six cells; typing moves to the next; pasting works" |
| Dropzone | Pick a file, or drag one in | "PDF only, up to 10 MB, with progress while uploading" |

- Error and limit copy in three parts: what did not work, what the person can do, and the limit if there is one ("이름은 14일에 두 번까지 바꿀 수 있어요. 다음 변경은 12월 30일부터 돼요."). Pattern restated from the error and account examples on [microcopy.me](https://www.microcopy.me/).
- Fields need labels or instructions (WCAG 3.3.2). Errors are described in text (3.3.1) and come with a suggested fix (3.3.3). Do not block pasting or password managers (3.3.8).

### Overlays, loading and navigation

| Name | What it is | Instruct like this |
| --- | --- | --- |
| Modal, dialog | A window on top; what is behind cannot be used until it closes | "Closes with Esc; focus stays inside; on close, focus returns to the button that opened it" |
| Alert dialog | Asks once more before an action that cannot be undone | "Default focus on 'Cancel'" |
| Bottom sheet | A panel that rises from the bottom | "Share as a bottom sheet, closed by dragging its handle down" |
| Drawer | A panel that slides in from a side | "280 px from the left, with a scrim behind" |
| Dropdown menu | A list of actions or destinations that opens on a click | "Each row's '⋯' holds Edit, Duplicate and Delete" |
| Popover | A small panel opened by a click | "Filter button → a list of checkboxes and 'Apply'" |
| Tooltip | A short explanation that appears on hover or focus | "Also appears on keyboard focus; Esc closes it" |
| Toast, snackbar | A notice that appears in a corner for a moment and goes | "'Saved', 4 s, with 'Undo'. Errors go in an alert, not a toast" |
| Alert, banner | A notice that stays in place | "A failed payment as a red alert above the form" |
| Skeleton | Grey shapes of the content, drawn before it arrives | "Three card-shaped skeletons, each the size of the card it stands for" |
| Spinner, progress bar | The end is unknown / how much is done is known | "A spinner only when it takes over 1 s" |
| Empty state | What shows when there is nothing to show; complete only with a button for the next step | "'No results', a suggestion to change the search, and 'Clear filters'" |
| Accordion | Headings that open and close their content | "FAQ, several open at once" |
| Pagination, load more | Numbered pages / a button that appends more | "The product list uses 'Load more', so the footer stays reachable" |
| Carousel | A list you move through sideways | "No autoplay; arrows and dots" |
| Bottom navigation | The fixed main menu at the bottom of a phone screen | "Four items, icon and text together" |
| Table | Data in rows and columns | "Sticky header row; number columns aligned right" |
| Stat card | A dashboard unit with one number and its change | "'+12% from last week' under the big number" |

- Content that appears on hover or focus can be dismissed, and stays while the pointer moves onto it (WCAG 1.4.13).
- Anything that moves on its own for more than 5 s, such as an auto-advancing carousel or a scrolling ticker, needs a way to pause it (2.2.2).

### Loading without a jump

A loading state is the loaded screen with its content not yet in: when the data arrives, only the content changes and nothing moves.

- Give each placeholder the exact space of what it stands for: the same width, height and number of lines. Images get a `width` and `height`, or an `aspect-ratio`, so their space is known before they load.
- Show a skeleton only once the data has taken about 150 ms; data that comes sooner appears at once, with no grey flash in between. The 1 s rule for spinners stays (the table above).
- Skeletons are for the first load only. A refetch keeps the content on screen; if what is shown may now be out of date, that is the stale state (stage `wireframe` in CORTHEX).
- Draw the shapes from samples of typical length in the screen's language. Korean breaks lines at different points from English, so a skeleton drawn from English samples has the wrong number of lines.
- If skeletons shimmer, they all shimmer together, in one phase. The swap from skeleton to content is a crossfade within the 300 ms cap ([motion-values.md](motion-values.md) section 3). Under reduced motion, skeletons hold still and the crossfade stays.
- Mark the loading region `aria-busy="true"` until its content is in, hide the skeleton from screen readers (`aria-hidden="true"`), and give the region a label that says what is loading, such as "Loading profile". Move focus to the content only when the person was waiting for it [proposal].
- If the shapes are saved between visits, save the shapes only, never the text they were measured from, and clear them on sign-out [proposal].

### Icons and marks

- One icon family per product, with one stroke weight and one size per screen. Compare the strokes, not the boxes: at the same size, a filled icon looks heavier than an outlined one.
- An AI feature shows what it does: the question, the answer and its sources. A sparkle, a wand or a star, or purple as "the AI colour", says nothing about it. If the product's own icon happens to be a sparkle, it stays.
- Emoji belong in messages and reactions, not in place of icons.
- Do not invent a logo, such as an initial on a coloured tile, for a name that has none.

## 6. Pairs people mix up

Look the words up in [ui-menu](../originals/giting-ui-menu/menu.json): 132 parts with 396 Korean aliases, and a `vs` line for 53 of them (sidebar, drawer, bottom sheet, dropdown, select, modal, toast, tooltip, popover, alert, spinner, badge, chip, tabs, accordion, overlay among them). Quote the `vs` line and let the person pick. One pair it lacks: a link goes somewhere, a button does something.

## 7. Parts by screen (a starting point, in shadcn/ui names)

| Screen | Parts |
| --- | --- |
| Settings | Tabs for the areas, a Card per area, Field for inputs, Switch for on and off |
| Dashboard | Sidebar on the left, Card for metrics, Chart for trends, Table for lists, Badge for states |
| Sign-in, sign-up | A centred Card, Field, InputGroup for inputs with icons, Separator before social sign-in |
| List and detail | Table; a click on a row opens a Sheet on the right; DropdownMenu for row actions |
| Checkout | A step indicator on top, a Card per step, RadioGroup for shipping and payment |
| Dangerous actions | AlertDialog (with a title), Alert for warnings that stay |
| Search and filters | InputGroup with a magnifier, Combobox for suggestions, filter chips, ToggleGroup for sorting |
| Empty and loading | Empty (icon, message and action), Skeleton, Spinner for short waits |

With another library, keep the structure and use its names. The project's own component library comes first.

## 8. App screens

Names for phone and tablet app screens, from the app UI glossary by @juuouse (Threads, 2026), restated; the English names follow Ionic and daisyUI code names where they exist. Parts already in sections 3–7 are not repeated. Units on apps are pt (iOS) and dp (Android), never px.

- Frame: phone content sits 16 dp from the screen edge; two parts in a row share it with a 16 dp gutter ([M3E Canvas](https://github.com/lnkiai/m3e-canvas) `lib/tokens.ts`, MIT, after Material 3). Respect the safe area.
- Navigation by width: a bottom navigation bar (tab bar) for 3–5 destinations on a phone; from 840 dp wide (Material 3 "expanded") the same destinations move to a navigation rail on the left (80 dp, or 96 dp collapsed and 220 dp expanded in M3 Expressive). One destination list, two widths.
- A screen handed to an agent as a sketch: say "a sketch, not a spec; when it breaks, working behaviour wins over the sketch" (`corthex-screen`'s `references/screen-spec.md`).

| Korean | English | Use it when |
| --- | --- | --- |
| 스플래시 | Splash | The app starts and needs 1–2 s; logo only, never a wait you could skip |
| 온보딩 | Onboarding | First launch only; 2–4 cards, always skippable |
| 앱바 | App bar, navigation bar | The title row at the top; its title changes per screen |
| 툴바 | Toolbar | A row of actions inside or under the app bar |
| 스택 내비게이션 | Stack navigation | Screens pile on top of each other and come off on back |
| 푸시 | Push | Opening a detail on top of the current screen |
| 뒤로가기 | Back button | Left of the app bar; in a full-screen modal it becomes ✕ |
| 햄버거 버튼 | Menu button | ☰ that opens a drawer; only when the tab bar cannot hold the destinations |
| 내비게이션 레일 | Navigation rail | Wide screens: the tab bar's destinations as a vertical strip |
| 딥링크 | Deep link | A link that opens one screen inside the app |
| 백 제스처 | Back gesture | Swiping in from the left edge goes back; never put a horizontal swipe there |
| 리스트 헤더 | List header | The name row above a group of list items |
| 스와이프 액션 | Item sliding, swipe action | Sliding a row reveals its actions (archive, delete); keep a visible way too |
| 드래그 정렬 | Reorder | Press and hold a handle to move an item in a list |
| 무한 스크롤 | Infinite scroll | Feeds without an end; never where people need the footer or a position |
| 풀 투 리프레시 | Pull to refresh (Refresher) | Pulling the top of a list reloads it |
| 비밀번호 토글 | Password toggle | An eye icon shows or hides the password |
| 유효성 검사 | Validation | Checking a field against its rule; say the word in the instruction |
| 슬라이더 | Range, slider | Dragging along a bar to set a value |
| 타임피커 | Time picker | Choosing a time |
| 태그 입력 | Tag input | Typed words turn into chips on Enter |
| 수량 스텝퍼 | Number stepper | − 2 + for small counts |
| FAB 리스트 | FAB list, speed dial | Pressing the floating action button fans out 2–5 related actions |
| 터치 영역 | Tap target | The pressable area: 44 × 44 pt on iOS, 48 × 48 dp on Android |
| 햅틱 | Haptic | A short vibration on a key press or a completed action |
| 액션 시트 | Action sheet | A list of choices rising from the bottom, with Cancel |
| 오프라인 배너 | Offline state | The connection is gone: a banner, what still works, retry |
| 아바타 | Avatar | A round profile picture or initials |
| 테마 컨트롤러 | Theme controller | Switching light and dark |
| 아우라 | Aura | A soft glow behind an element (daisyUI); decoration, use rarely |
| 텍스트 로테이트 | Text rotate | One word in a line changes in place; marketing pages only |
| 3D 호버 카드 | Hover 3D card | A card tilts with the pointer; not on touch or work screens |
| 호버 갤러리 | Hover gallery | Pictures change in one place as the pointer moves |
| 카운트다운 | Countdown | Digits roll down to a deadline; the deadline must be real |
| 래디얼 프로그레스 | Radial progress | Progress as a filling ring |
| 스테이터스 | Status | A small dot that says online, busy or offline, with a word |
| 스택 | Stack | Cards piled on top of each other, the top one active |
| 마스크 | Mask | An image cut to a shape |
| 필드셋 | Fieldset | Several inputs grouped under one border and legend |
| 밸리데이터 | Validator | A field shows at once that its rule is met (password rules) |
| 컬랩스 | Collapse | One section that folds and unfolds; several together are an accordion |
| 메가메뉴 | Mega menu | A menu that opens a large panel of grouped links |
| 챗 버블 | Chat bubble | Messages, mine on one side and theirs on the other |
| 독 | Dock | daisyUI's name for a bottom bar of icons, the tab bar |
| 목업 · 브라우저 | Mockup browser | A browser frame around a screenshot |
| 목업 · 윈도우 | Mockup window | A desktop window frame |
| 목업 · 폰 | Mockup phone | A phone frame around an app screen |
| 목업 · 코드 | Mockup code | A code editor frame |

## 9. More web parts

Web page parts from the web UI glossary by @juuouse (Threads, 2026) that sections 3–8 lack, restated.

| Korean | English | Use it when |
| --- | --- | --- |
| GNB, 네비게이션 바 | Navbar, global navigation bar | The menu row inside the header |
| 카드 그리드 | Card grid | Items of equal weight in a grid; not for a list people compare |
| 목차 | Table of contents | A long article: headings listed beside it, the current one marked |
| 가격표 | Pricing table | Comparing plans ([ux-principles.md](ux-principles.md) section 3) |
| 후기 | Testimonial | Real users' words with name and role; never invented |
| 통계 | Stats section | Three or four numbers in a row, each with its source |
| 로고 모음 | Logo cloud | Real customers' logos, with permission |
| 타임라인 | Timeline | Events in time order |
| 라이트박스 | Lightbox | A picture opens large over the page |
| 인용문 | Blockquote | A quoted sentence set apart with a rule |
| 코드 블록 | Code block | Code in monospace with a copy button |
| 프로필 카드 | Profile card, user card | Avatar, name and one action |
| 알림 목록 | Notification list | Notifications with read and unread told apart |
| 드래그 앤 드롭 | Drag and drop | Moving items or files by dragging; always with a button alternative |
| 컬러피커 | Color picker | Choosing a colour |
| 버튼 그룹 | Button group | Joined buttons for related actions |
| 쿠키 배너 | Cookie banner, consent banner | Asking consent to cookies; accept and reject equally easy |
| 확인 창 | Confirmation dialog | "Delete 3 files?" before what cannot be undone |
| 아바타 그룹 | Avatar group | Overlapping avatars with "+5" |
| 키보드 키 | Kbd | A keyboard key drawn as a key (⌘ K) |
| 반응형 | Responsive | The layout changes with the width |
| 모바일 먼저 | Mobile first | Design the phone width first, then widen |
| 모서리 둥글기 | Border radius | How round the corners are, in px |
| 그림자 | Box shadow | A shadow giving depth; give offset, blur and colour |
| 페이드인 | Fade in | Opacity from 0 to 1 |
| 스크롤 애니메이션 | Scroll reveal | An element appears as it scrolls into view; never on work screens |
| 트랜지션 | Transition | A change between two states over time ([motion-values.md](motion-values.md)) |
| 다크 모드 | Dark mode | A dark theme, chosen by the person or the system |

## 10. Style names

Names to say when someone means a look ("글래스 느낌"), from the presentation style table by @juuouse (Threads, 2026). A style name picks a family of values; turn it into values (colour, radius, shadow, type) before building, and run [ai-tells.md](ai-tells.md) on the result: several of these (gradient background, glassmorphism, aurora, neon glow, bento grid) are on that list when used as a default.

| Korean | English |
| --- | --- |
| 그라디언트 배경 | Gradient background |
| 글래스모피즘 | Glassmorphism |
| 미니멀리즘 | Minimalism |
| 다크 모드 | Dark mode |
| 그레인·노이즈 | Grain, noise texture |
| 빅 타이포그래피 | Big typography |
| 뉴모피즘 | Neumorphism |
| 네오 브루탈리즘 | Neo-brutalism |
| 벤토 그리드 | Bento grid |
| 데 스틸 | De Stijl |
| 바우하우스 | Bauhaus |
| 듀오톤 | Duotone |
| 오로라 UI | Aurora UI |
| 메시 그라디언트 | Mesh gradient |
| 국제 타이포그래피(스위스) | Swiss, International Typographic Style |
| 모노크롬 | Monochrome |
| 아이소메트릭 | Isometric illustration |
| 코퍼릿 멤피스 | Corporate Memphis |
| 블롭·유기적 형태 | Blob, organic shapes |
| 맥시멀리즘 | Maximalism |
| 라인 아트 | Line art |
| 네온·글로우 | Glow, neon |
| 플랫 2.0 | Flat 2.0 |
| 플랫 디자인 | Flat design |
| 머티리얼 디자인 | Material Design |
| 키네틱 타이포그래피 | Kinetic typography |
| 구성주의 | Constructivism |
| 아르데코 | Art Deco |
| 팝 아트 | Pop art |
| 미드센추리 모던 | Mid-century modern |
| 스큐어모피즘 | Skeuomorphism |
| 클레이모피즘 | Claymorphism |
| 브루탈리즘(웹) | Brutalism |
| 3D 렌더 | 3D render |
| 멤피스 디자인 | Memphis |
| 프루티거 에어로 | Frutiger Aero |
| 레트로 퓨처리즘 | Retro-futurism |
| 스칸디나비안 | Scandinavian |
| 아크릴 | Acrylic |
| 리퀴드 글래스 | Liquid Glass |
| Y2K | Y2K futurism |
| 베이퍼웨이브 | Vaporwave |
| 사이버펑크 | Cyberpunk |
| 아르누보 | Art Nouveau |
| 재팬디 | Japandi |
| 와비사비 | Wabi-sabi |

## 11. Pattern terms the glossary added

Sixteen terms from the UX and UI pattern glossary (the owner's own, 72 terms) that the sections above did not name.

| Korean | English | Use it when |
| --- | --- | --- |
| 진행 링 | Progress ring | Determinate progress in a small round space |
| 블로킹과 논블로킹 | Blocking and non-blocking | Say whether the person must wait (blocking: a modal or a locked form) or can go on (non-blocking: progress in a corner); prefer non-blocking |
| 낙관적 UI | Optimistic UI | Show the result at once and roll back with a message if the server refuses; only for actions that almost always succeed and can be undone |
| 지연 로딩 | Lazy loading | Load images and sections when they come near the view; reserve their space |
| 무한 스크롤 | Infinite scroll | See section 8 |
| 당겨서 새로고침 | Pull to refresh | See section 8 |
| 스플래시 화면 | Splash screen | See section 8 |
| 오프라인과 재시도 | Offline and retry | Say what failed, keep what was entered, retry by itself when the connection returns and offer a button |
| 액션 시트 | Action sheet | See section 8 |
| 토글팁 | Toggletip | A small "i" button that opens help on press, for touch and keyboard where a tooltip fails |
| 코치마크 | Coach mark | A pointer to one new control on first use; one at a time, dismissible |
| 마이크로인터랙션 | Microinteraction | One small trigger → feedback loop (a like, a toggle); values in [motion-values.md](motion-values.md) |
| INP | Interaction to Next Paint | The delay from an input to the next frame; good at 200 ms or less (`corthex-build` web-quality-core-web-vitals) |
| 점진적 공개 | Progressive disclosure | See [ux-principles.md](ux-principles.md) principle 4 |
| 위저드 | Wizard | A task split into ordered steps with "step 2 of 4", back and a summary before the end |
| 건너뛰기 링크 | Skip link | The first focusable link, "본문으로 건너뛰기", visible on focus |
