# UX principles

Nine principles a screen must pass before anyone looks at its style, each with the reason and its source, when it applies, a pass test an agent can count, and a bad and a fixed example. Then the Laws of UX this skill did not name before, and what to check on common screens.

- Open this file when you build or review a screen that people act on: a form, a flow of steps, sign-up, checkout, pricing, a list, settings, a dashboard with actions. Read section 1 in step 4 before building those regions (for a single form, principles 3, 5 and 7 are enough), and only the row of section 3 for your screen; use the pass tests in step 5. Section 2 is for naming the reason in a review.
- The sources are restated, not copied: NN/g articles (all rights reserved), Laws of UX (CC BY-NC-ND 4.0) and the posts listed in section 3 carry no licence to copy text. Names, figures and the studies they cite are facts; the wording here is ours. Read on 2026-12-21.
- The project's design contract and screen definitions come first. Where a principle below meets [craft-principles.md](craft-principles.md) or [checklist.md](checklist.md), they say the same thing; this file adds the reason and the test.

## 1. Principles

### 1. Show what the system is doing, within 400 ms

- Why: people trust a screen that answers ([NN/g heuristic 1, visibility of system status](https://www.nngroup.com/articles/ten-usability-heuristics/)); below about 400 ms neither side waits for the other ([Doherty threshold](https://lawsofux.com/doherty-threshold/)). Showing the work that is going on makes a wait feel shorter (labour perception bias, [growth.design case studies](https://growth.design/case-studies)).
- When: every action that does not finish at once: save, send, search, upload, payment, an agent run.
- Pass: every press changes something on screen within 400 ms (pressed state, busy label); past 1 s the waiting part shows a spinner or skeleton; past 5 s it says what it is doing in words ("Checking 3 of 12 files"); past 10 s a progress bar with cancel ([components.md](components.md) "Loading").
- Bad: the "Pay" button stays as it was for 3 s, then the page jumps. Fixed: the button reads "Paying…" with a spinner inside the same box at once, the form locks, and the result replaces the button.

### 2. Speak the person's words, never the system's

- Why: [NN/g heuristic 2, match between the system and the real world](https://www.nngroup.com/articles/ten-usability-heuristics/): words, order and icons the person already knows.
- When: every screen a person reads, including empty states, errors and toasts.
- Pass: 0 internal IDs, trace codes (REQ-, SCR-, DEC-), enum keys, file paths or English error codes visible on a human-facing screen, unless the person works with those IDs (a developer console); dates, money and units in the reader's locale.
- Bad: "Status: PENDING_APPROVAL (REQ-014)". Fixed: "승인 기다리는 중 · 김하늘 님 확인 전".

### 3. One clear next step per screen

- Why: the more equal choices, the longer the decision ([Hick's law](https://lawsofux.com/hicks-law/)); a person who cannot tell what to do in five seconds leaves ([NN/g five-second test](https://www.nngroup.com/articles/5-second-usability-test/)).
- When: every screen with an action; sharpest on landing, pricing, checkout and onboarding.
- Pass: one primary button per screen or per dialog; two buttons side by side are never equally emphasised; a person shown the screen for five seconds can say the one thing to do (ask a reviewer who did not build it, or write the sentence yourself and check it against the largest element).
- Bad: "Subscribe now", "Start free trial" and "Compare plans" as three filled buttons. Fixed: "Start 7-day free trial" filled, "Compare plans" as a text link, "Subscribe now" inside the plan card.

### 4. Show the common first, the rest on request

- Why: progressive disclosure keeps the first view learnable and the advanced options reachable ([NN/g, progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/)); the label of the control that opens the next level must say what is behind it (information scent).
- When: settings, filters, forms with optional fields, wizards, any screen with more than about seven controls.
- Pass: what goes first is decided by task frequency, written in the screen definition; advanced options sit behind one control named for what it opens ("Advanced filters", not "More"); a step's "Next" button names the screen it leads to ("Next: delivery address").
- Bad: a settings page that lists 40 switches. Fixed: the five used daily, then "Notifications", "Privacy" and "Advanced" sections that open in place.

### 5. Prevent errors; when one happens, say where, what and how to fix

- Why: [NN/g heuristics 5 and 9](https://www.nngroup.com/articles/ten-usability-heuristics/), [error-message guidelines](https://www.nngroup.com/articles/error-message-guidelines/) and [indicators, validations and notifications](https://www.nngroup.com/articles/indicators-validations-notifications/): an error belongs next to its cause, in more than colour, not before the person has finished answering.
- When: every form, every action that can fail.
- Pass: the message sits directly under its field, with an icon, bold text and a border change, never colour alone; a field is validated only after the person leaves it or submits, never while typing the first characters; what was typed stays after an error; the message names the problem and the fix in plain words and does not blame ("Enter the 6-digit code from the text message", not "Invalid input"); a step that cannot be undone asks first ([components.md](components.md) "Dialog").
- Bad: a red banner on top, "Error 422", and the form emptied. Fixed: the phone field keeps "010-123-456", shows "전화번호가 한 자리 모자라요. 010-1234-5678처럼 11자리를 넣어 주세요." under it with a warning icon.

### 6. Same thing, same look, same place

- Why: internal consistency (every screen of the product uses one frame and one name for one thing) and external consistency (platform conventions), [NN/g, consistency and standards](https://www.nngroup.com/articles/consistency-and-standards/); people expect a site to work like the others they use ([Jakob's law](https://lawsofux.com/jakobs-law/)).
- When: any product with more than one screen; moving from one screen to the next.
- Pass: the shell (top bar or side rail, page title place, primary button place) is the same on every route ([interaction.md](interaction.md), one shell); one object has one name across screens, buttons and messages; no screen change looks like a different product. Standard controls behave as the platform does (back, swipe, Escape).
- Bad: the list calls it "프로젝트", its detail page "작업 공간", and the detail page drops the side rail. Fixed: "프로젝트" everywhere, the rail stays and marks where you are.

### 7. Let people recognise, not remember

- Why: [NN/g heuristic 6, recognition rather than recall](https://www.nngroup.com/articles/ten-usability-heuristics/); working memory holds only a few chunks ([Miller's law](https://lawsofux.com/millers-law/)), so group and show instead.
- When: forms that need values from elsewhere, comparisons, multi-step flows, search.
- Pass: no screen asks for a value shown only on an earlier screen (it is shown again or filled in); long numbers are grouped (card number in fours, phone number in its local groups); recent and suggested items appear before typing.
- Bad: step 3 asks "Enter the order number from step 1". Fixed: step 3 shows "주문 2026-1221-0042" and uses it.

### 8. Make the target easy to hit, and the dangerous one hard to hit by mistake

- Why: the time to reach a target grows with distance and shrinks with size ([Fitts's law](https://lawsofux.com/fittss-law/), Fitts 1954).
- When: every pressable control; most on phones and in dense tables.
- Pass: targets meet the floor and the aims in [checklist.md](checklist.md) (24 px floor, 44 pt iOS, 48 dp Android); the primary action on a phone sits in the lower half or stays fixed at the bottom; a destructive action is not next to the primary one, or is at least 8 px apart and looks different.
- Bad: "Delete" and "Save" as two equal buttons touching each other at the top right on a phone. Fixed: "Save" fixed at the bottom, full width; "Delete" as a text button at the end of the page with a confirm step.

### 9. Show the way to the goal, and design the end

- Why: people speed up as they near a goal ([goal-gradient effect](https://lawsofux.com/goal-gradient-effect/)); an experience is remembered by its peak and its end ([peak-end rule](https://lawsofux.com/peak-end-rule/)); fewer steps before the first real value keep new users ("aha moment", [growth.design](https://growth.design/case-studies)).
- When: sign-up, onboarding, checkout, any flow of more than two steps, and the screen after a task finishes.
- Pass: a flow shows "step 2 of 4" or what remains; the steps before a new user sees the core value are counted and written in the screen definition; the last screen says what was done and what happens next, with one next action, never a blank "Done".
- Bad: after payment, an empty page "완료되었습니다". Fixed: "예약했어요 · 12월 24일 19:00, 2명" with "캘린더에 추가" and the cancellation rule.

## 2. Laws of UX this skill did not name before

Read the law's page for its key takeaways and origin. Ask the question on the screen it fits.

| Law and source | Ask on the screen |
| --- | --- |
| [Fitts's law](https://lawsofux.com/fittss-law/) | Is the most used target large and near where the hand or pointer already is? (principle 8) |
| [Goal-gradient effect](https://lawsofux.com/goal-gradient-effect/) | Can the person see how much is left? (principle 9) |
| [Peak-end rule](https://lawsofux.com/peak-end-rule/) | What is the best moment of this flow, and does the last screen end well? (principle 9) |
| [Jakob's law](https://lawsofux.com/jakobs-law/) | Does it work like the products the person already uses? (principle 6) |
| [Tesler's law](https://lawsofux.com/teslers-law/) | Which complexity can the system take on instead of the person: defaults, autofill, remembered choices? |
| [Doherty threshold](https://lawsofux.com/doherty-threshold/) | Does every action answer within 400 ms? (principle 1) |
| [Miller's law](https://lawsofux.com/millers-law/) | Is long content chunked into groups? Never use "7 ± 2" as a hard limit on menu items (principle 7) |

Hick's law (principle 3) and the Gestalt laws of grouping are already used in [ui-terms.md](ui-terms.md) and [craft-principles.md](craft-principles.md).

Testing with people: five people find most problems of one design in a qualitative test; with distinct user groups, three or four from each; a card sort needs about fifteen per group ([NN/g, how many test users](https://www.nngroup.com/articles/how-many-test-users/)). After each task, ask the one Single Ease Question (how easy was the task) and use it beside task completion and time, never alone: a person who failed may still answer "very easy", so look closer at those cases and ask "why?" ([UX Hints, SEQ](https://uxhints.com/user-testing/ux-metric-single-ease-question-seq/)). Agent walks are not user tests (`corthex-build` browser-agents.md).

## 3. What to check on common screens

Rules from the app UI series by @leem0gi on Threads (November–December 2026), with the studies each post names. The figures are those the posts cite; prices and discounts in their mockups are examples and are not repeated here.

| Screen | Check | Basis |
| --- | --- | --- |
| Chart in an app | Only the values that matter are printed on the chart; the rest opens on request; a hover explanation on desktop becomes a tap on a phone | [Post, 12-12](https://www.threads.com/@leem0gi/post/Dg1Ku-lAceo): Kopp et al. 2018 (Computers in Human Behavior), CMU data visualisation guidelines |
| Subscription offer | Show what changes after paying ("118 GB of 128 GB used → 95 GB, 23 GB freed"), not a feature checklist; turn units into what the person counts (photos, months); the pay button visible without scrolling | [Post, 12-11](https://www.threads.com/@leem0gi/post/DgzN65KilvS) |
| Paywall and plan page | Order: plan → benefits → reviews → free vs paid table of only the 3–5 rows that differ; the button names the chosen plan; "Cancel anytime" under it; the close control is never hidden; the pay button stays fixed at the bottom | [Post, 12-07](https://www.threads.com/@leem0gi/post/DgpTtaomgok) |
| Order and checkout form | One field per row; only fields that belong together (expiry and CVC) sit side by side | [Post, 12-05](https://www.threads.com/@leem0gi/post/DgjnODKkqEE): Baymard Institute 2023 (16% of shops studied put fields side by side) |
| Product list | Unit price shown (67% of shops did not); three or more photos swipeable in the list (80% did not offer it); colour variants of one product grouped as one (42% listed them apart); a quick view to pick size and colour and add to cart, with the detail link kept | [Post, 12-03](https://www.threads.com/@leem0gi/post/Dge66DdEsN-), [12-04](https://www.threads.com/@leem0gi/post/Dgg5_uGEluP): Baymard Institute |
| Pricing with plans | Three plans: a starter, a recommended one and a comparison one; a decoy plan shifts choices (Economist test: 68%/32% became 16%/0%/84%), so use a third plan only when it is a real offer | [Post, 11-28](https://www.threads.com/@leem0gi/post/DgRSahcjAew): Ariely 2008 |
| Loading | A skeleton of the coming layout feels shorter than a spinner for the same 2 s (a demonstration, not an experiment) | [Post, 11-27](https://www.threads.com/@leem0gi/post/DgPGH_xjpG7) |
| Any screen with choices | One button that must be pressed, made the most visible; advanced options open on request; two side-by-side buttons never equally emphasised; unused options hidden | [Post, 11-26](https://www.threads.com/@leem0gi/post/DgMtjWXjRrr): Hick 1952 |
| Cart | Delivery fee and total shown early; the amount left to free delivery as a progress bar, with items in that price range | [Post, 11-25](https://www.threads.com/@leem0gi/post/DgKhPAgDOwg): UPS × comScore (58% added items for free delivery); Baymard (extra costs are the first reason to abandon checkout) |
| Button | Shape, colour and words say what it does; it changes the moment it is pressed; when it cannot be pressed, it looks disabled and says why | [Post, 11-24](https://www.threads.com/@leem0gi/post/DgHieramquG) |
| Header on a long page | Hides when scrolling down, comes back when scrolling up | [Post, 11-24](https://www.threads.com/@leem0gi/post/DgG3ufzEmMt): Joseph Joseph A/B test on desktop and tablet (+6.3% conversion, +15.6% revenue per visitor) |
| Notification permission | Never on first launch; ask at a moment that earns it (an order placed), say the benefit, ask inside the app first, and show the system prompt only to those who said yes | [Post, 11-23](https://www.threads.com/@leem0gi/post/DgE_DGdGigY) |
| Onboarding | Count the steps before the first real value and cut them; ask only what changes the first screen | growth.design, "aha moments" |
| Long task (agent run, upload, report) | Show the stage it is in, in words, and what is done so far | growth.design, labour perception bias; principle 1 |
