# Screen specification (wireframe draft, integration completion)

| Slot | This stage |
| --- | --- |
| Inputs | For the draft: sitemap (SCR), flows (FL), requirements, policies and glossary. At completion: functional spec (SPEC), API contract (API), design policy baseline |
| Outputs | One screen definition per screen in the wireframe's `screens` folder, by default `docs/screens/SCR-001.md`: its purpose, the data it shows and the API it comes from, its states, the state each API response leads to, its actions, what each of its regions does when used and which component draws it, the copy it shows, and its rules |
| Human view | On a project on NEXUS, by default NEXUS's list of the screens and their states, with the wireframes or built screens to press; otherwise by default grayscale wireframes drawn from the screen definitions, as set in `human`. See Wireframes below |
| Sync | The definition is written or updated before the screen's code changes. When publishing screen definitions to Notion, use the wireframe result database first on the page. Keep all SCR states and copy in the screen's row and only the review outline below the database. |
| Human checkpoints | The draft structure is approved at wireframe; the completed definition is approved at integration before implementation |
| Trace IDs | SCR IDs, with states written as `SCR-001#empty` |

The screen definitions are the project's screen specification: a project that names its steps differently, such as a storyboard or a screen design document, still keeps one definition per screen with everything listed in Outputs. At wireframe draft the purpose, regions, components, actions, states, data needs and copy. In the Data Source, Action result/failure and From responses columns mark SPEC/API links and exact property paths still unknown as pending integration. Do not invent them. At integration, once API and the baseline are approved, complete those cells, the response-to-state mapping and error copy, using the same case names as the final functional spec tables rather than a separate cross-contract table; reconcile every changed frame and get the integration checkpoint.

Keep screen-wide display rules such as the form of error messages and date formats in the project's design policy ([design-policy.md](design-policy.md)), and each screen's own copy here. Only rules carrying a business decision belong in the stage `requirements` policy definition (POL).

## States

Cover each state that can happen on the screen, and say why any of these does not apply:

| State | What it covers |
| --- | --- |
| normal | The data is there and the user can act |
| loading | The data is on its way |
| empty | There is nothing to show yet |
| error | Loading or an action failed |
| permission | The user may not see or do this |
| stale | The data shown may be out of date |

## Responses and states

Every response the API contract lists for an operation the screen calls (stage `api`) leads to a state. Start from these defaults and write down where a screen differs:

| Response | State | What the user sees by default |
| --- | --- | --- |
| Success with data | normal | The data |
| Success with nothing to show | empty | What will appear here and how to add it |
| 202 | loading | The request was accepted. Use the job status lookup URL to show progress and the result when it is ready. |
| 400 or 422 | error | The message beside the input it concerns; the input is kept |
| 401 | permission | A sign-in prompt, then back to this screen. On the sign-in screen itself, an error: the message beside the form |
| 403 | permission | Why this is not allowed, and a way back |
| 404 | error | That the item no longer exists, and a link to where it was listed |
| 409 | stale | That the data changed; reload, then try again |
| 429, 503, `default`, a timeout or no network | error | A short message and a retry |

By default the screen shows the message of the error code in the API contract's list (stage `api`); write down where it says more. A screen can add states of its own, such as rate-limited or expired, with the responses that lead to them. The mock server returns any listed response on request, so each state can be built and checked before the back end is ready.

## Interactions

A definition that lists only what a screen shows leaves what it does to chance, and each build then guesses differently. For each region of the screen, name its kind of surface and what it does when used. The kinds and their default behaviours, with sources, are in the `corthex-uxui` skill's `references/interaction.md`; write down where this screen differs and why.

| Kind | Say in the definition |
| --- | --- |
| Picture viewer: a diagram, a board, a canvas, a map | What Ctrl + wheel, the wheel alone and a left drag do; the zoom buttons; the size it opens at |
| Side panel | Whether it pushes the content or covers it over a scrim, from which width; what stays in place while it scrolls; what closes it |
| Document, list or table | What scrolls and what stays; where the way back is |
| Dialog | What closes it; what is behind it |
| Preview frame | The device width its page is laid out at; how it is scaled; how to see it larger |
| Long text | Whether the box grows, wraps or cuts, and how the whole text is reached when it is cut |

Give each main task the number of presses it may take from the screen's entry, and give each control a name that says what it does in the user's words: a reader who has never seen the product should say what it does from its label alone.

Name the component that draws each region, from the component list in the project's design policy, such as a data table, a side panel or a tag. If the baseline has not been drafted yet, use the base system to draft its component list and copy rules alongside the screen definitions; approve the baseline before integration freeze even when mockup is skipped. A region no listed component fits is marked `new`, with what it needs, so the design policy adds it once rather than each build inventing its own.

## Copy

A screen built without its copy gets placeholder words, and each build then writes its own. List every text the screen shows that is not data: titles, labels, button names, helper text, and the empty, error and permission messages. Give each a short local key, the text, the state it shows in, and its longest length where space is tight. Use the stage `domain` glossary's terms for product words and the design policy's copy rules for tone and message form, and run the `corthex` skill's `scripts/term-check.py` on Korean copy. The keys are local labels, not trace IDs.

## Steps

At wireframe perform these steps as a draft (mark contract-dependent cells pending); at integration finish them against the approved contracts.

1. Write the screen's purpose in one sentence, from the flows that pass through it.
2. List each piece of data it shows, the API operation and exact schema property path it comes from, and the SPEC rule when applicable. Name derived values and their source fields; do not add storage-only fields to the client.
3. List the actions, each with its result and its failure.
4. Describe each state: what the user sees and what they can do, and which responses lead to it, such as `API-002#404`, starting from the defaults above.
5. Name each region's kind, what it does when used and its component, as Interactions above says.
6. Write the screen's copy, as Copy above says.
7. For a screen that already exists, first list what it does today: each region's behaviours, each control, and each address that leads in or out. Mark each one kept, changed or dropped. An item that people use is dropped or changed only by the `corthex` skill's change procedure, never by leaving it out of the new definition.

## Kinds of cases

Functional spec, API and QA use the same kinds. For each kind that reaches the screen, the definition says what the user sees:

| Kind | What the screen shows |
| --- | --- |
| Access | permission: a sign-in prompt, or why not and a way back |
| Input | error: the message by the input, and the input kept |
| Target | error: that the item no longer exists, and a link to its list |
| State changes | stale or error: what changed and what the user can do now |
| Repeats | The action disabled while it runs, and one result shown |
| Concurrency | stale: reload, then try again |
| Limits | error, or a state of its own: the limit and when it resets |
| Outside services | error: a short message and a retry, with the rest of the screen still working |
| Data exposure | Nothing the user may not see, on the screen or in the data it loads |
| Empty and streamed answers | empty, and what a cut stream leaves on the screen |
| Screen states | Every state of the screen, at the narrowest and the widest width |
| AI answers | The answer in its format, and the fixed answer to a forbidden request |

## Checks

At wireframe check structure, actions, states, regions and draft copy. At integration require all the contract-dependent checks below; no pending link is silently treated as complete.

- Every piece of data names its API operation.
- Every response of every operation the screen calls leads to a described state.
- Every action has a result and a failure.
- Every applicable state is described; long text and narrow screens are considered.
- Every kind of case that reaches the screen has what the user sees.
- Every described state has a wireframe.
- Every region names its kind and what it does when used, and every difference from that kind's defaults has a reason.
- Every region names a component from the design policy's list, or is marked `new` with what it needs.
- Every text the wireframes show that is not data is in the copy table, every described state has its message, and Korean copy passes `term-check.py`.
- Every main task has its number of presses, and no control's name is a term only the makers know.
- A definition that reworks an existing screen lists what that screen does today, each item marked kept, changed or dropped.

## Handing a screen to an agent

When a screen goes to an agent as a prompt rather than a file, write it in six parts, in this order: colours by role name (never raw values), shape, type and motion, the layout in words (top, middle, bottom; left and right; what shares a row and what overlaps what), behaviour and transitions, each part's style, and general rules. End with: "This is a sketch, not a spec. Where it breaks, working behaviour wins over the sketch." (After the prompt that M3E Canvas generates, lnkiai/m3e-canvas `lib/prompt.ts`, MIT.)

## Scoring a plan before building

To review a screen definition before building, score each dimension 0–10, say why it is not 10 and what would make it 10, ask about one gap at a time, apply only what the user picks, then score again; a dimension at 8 or more gets one line (after gstack plan-design-review, MIT).

## Wireframes

Wireframes show structure and states, not looks, so the review stays on what each screen does.

- Draw them from the screen definitions, one frame per state, labelled with the state's ID, such as `SCR-002#empty`. Use greys and the system font, the copy table's text for labels and messages, and placeholder text only for data; the approved baseline and mockup supply design tokens later.
- Draw the loading frame in the normal frame's layout, with grey shapes in the space of the content they stand for, so the review can see that nothing moves when the data arrives.
- Show each frame at the narrowest and the widest width the project supports, such as 360 and 1280 pixels.
- Put all the frames on one page, by default `docs/screens/wireframes.html`, and draw it again in the same change as the definitions. Where the host can publish a page, such as an artifact in Claude Code, publish it and put its link in `link`.
- A team that sketches in a design tool, such as Figma, names it in `human`; the definitions stay the source.

## Output template

The operation and other trace IDs in this order-detail example are illustrative, not a complete set of the other stages' templates; use the project's actual stage `api` operations and responses.

```markdown
# SCR-002 Order detail

Purpose: the customer checks one order and can cancel it while it is unpaid. (FL-002)

| Data | Source |
| --- | --- |
| Order items | API-002#200 `items[]` (SPEC-005) |
| Total | API-002#200 `total` (SPEC-005) |
| Status | API-002#200 `status` (SPEC-005) |

| Action | Result | Failure |
| --- | --- | --- |
| Cancel order (API-003) | Status becomes cancelled (SPEC-005, API-003#200) | Already paid → explain and keep the order (API-003#422); stale version → reload (API-003#409); sign in (API-003#401); explain and link home (API-003#403); missing order → link to orders (API-003#404); other failure → message/retry (API-003#default) |

| State | What the user sees and can do | From responses |
| --- | --- | --- |
| SCR-002#normal | Items and total; cancel only when unpaid; show cancelled status after cancellation | API-002#200, API-003#200 |
| SCR-002#loading | Placeholder rows; no actions | |
| SCR-002#error | "This order no longer exists" and a link to the orders (404); "This order has already been paid" (422); otherwise a message and a retry button | API-002#404, API-003#404, API-003#422, API-002#default, API-003#default |
| SCR-002#permission | A sign-in prompt, then back here (401); "This order belongs to another account" and a link home (403) | API-002#401, API-002#403, API-003#401, API-003#403 |
| SCR-002#stale | Reload before trying the cancel action again | API-003#409 |

| Region | Kind | Component | When used |
| --- | --- | --- | --- |
| Order items | List | Data table | The page scrolls; the header row stays. A long item name wraps |
| Receipt | Side panel | Side panel | From 840 px it pushes the list; under that it covers it over a scrim. Its title and close button stay while it scrolls; Escape closes it |

| Copy key | Text | Shows in | Longest |
| --- | --- | --- | --- |
| `title` | Order details | every state | |
| `cancel` | Cancel order | SCR-002#normal | 16 characters |
| `gone` | This order no longer exists | SCR-002#error | |
| `paid` | This order has already been paid | SCR-002#error | |
| `reload` | This order changed. Reload it and try again | SCR-002#stale | |

Main task: cancel an unpaid order, in 2 presses from this screen.

Empty state: not applicable; a successful detail has an order, and a missing order has the error state.

Chosen mockup (once approved): [pressable link or export and its revision]
```
