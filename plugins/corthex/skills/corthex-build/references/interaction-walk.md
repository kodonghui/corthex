# Using every screen, not capturing it

A walk that opens each screen with a script and saves a capture proves that the screen draws. It does not show what the screen does when a hand uses it: a panel that covers what is beside it, a picture that does not zoom, a close button that scrolls away, a scroll box that drags the page along. Stage `development` reads this file before it reworks a screen and for each pull request that changes a screen; stage `qa` reads it for every walk of a screen. The behaviours themselves, with their sources, are in the `corthex-uxui` skill's `references/interaction.md`.

## Who walks

- **Never the one who built it.** The session, agent or person that built or changed a screen does not walk it: they know where to press and what it was meant to do. The orchestrator gives the walk to an independent tester. For a short or single-role run, it may walk the screens itself if it meets the same tester rules, including staying unfamiliar with the maker's plan and code. Name in the report who built the screen and who walked it.
- **The tester gets** the address, the roles, the tasks from the user flows and the screen definitions. It does not get the maker's plan, notes, pull request, code or reasoning.
- **A person's try stays.** Before a checkpoint that shows a screen, the report says plainly that an agent used it and no person has, when that is so.

## What a walk of a screen is

Three parts, each with its own evidence. A screenshot taken by a script is evidence for a step, never a walk by itself.

1. **The interaction check.** Run the `corthex-uxui` skill's `scripts/interaction-check.py` with the project's plan, by default `docs/qa/interaction-plan.json`, on the development or staging server, never on production, at the widest and the narrowest width the screen definitions name. The plan's scenes are every route of the sitemap (stage `wireframe`), each state with its own address, and each state a screen definition (stage `wireframe`) reaches by a press, such as an open panel; its expectations are each region's kind and behaviours from the screen definition. An `error` is a failed row and becomes a bug with the screen's SCR ID. A `warn` is fixed or given its reason in the report.
2. **The hand walk.** In a real browser window with a real pointer and keyboard, the tester makes the tries listed for each kind of surface in section 8 of that skill's `references/interaction.md`: Ctrl + wheel over a picture and beside it, a drag, scrolling each layer to its end and once more, closing a layer from its bottom, reading a frame's smallest text, finding the longest text and reaching the whole of it, Escape, Back and Tab, and each link out, also in a new tab. For each try it reports what it did, what it expected and what happened, with a capture taken after the try, and it lists what it did not try. Use Aside, or the first browser of [browser-agents.md](browser-agents.md) that can be reached; in a headless browser the tries are made with real input events, and the report says that no window was on screen.
3. **The newcomer's reading.** A reader in a fresh session gets one capture of the screen and nothing else, and says what the screen is for, where it would press first for each main task and what each main control does (the label test in section 9 of that skill's `references/interaction.md`). Wrong or unsure answers are impressions, and never pass or fail a case.

## Every route, one shell

The run list for screens starts from the sitemap, not from the screens the change touched. Compare the sitemap's routes with the router's own list where the product has one, and add each state that has its own address: a view opened in a new tab, a comparison, a thread. A route that still wears an older layout is found here. A route left out is named in the report with its reason.

## Before reworking a screen

1. List what the screen does today, before any code changes: each region's behaviours, each control, and each address that leads in or out. Save it with the screen's definition, and save a baseline: `interaction-check.py URL --plan <plan> --save <file>`.
2. Mark each item kept, changed or dropped. Dropping or changing one that people use is a change to approved work: it goes to whoever answers for the screen, as the `corthex` skill's change procedure says. Nothing is dropped by being forgotten.
3. Pin each kept behaviour with an end-to-end test that passes on the old screen, before the rework starts.
4. After the rework, run the pinned tests, and the check with `--baseline <file>`: a behaviour that worked and no longer does is an error.

## In the report

Add to the run report of [browser-agents.md](browser-agents.md): who built and who walked each screen; the interaction check's command, widths and counts by check name; the hand walk's tries with their captures; the newcomer's answers beside what the screen definition says; and what was not measured, such as Safari, touch or a real trackpad.
