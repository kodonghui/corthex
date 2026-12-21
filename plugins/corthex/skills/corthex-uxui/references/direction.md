# Choosing a visual direction

Read this in step 2 when a screen, page or deck needs a **new** visual direction: a new product, a replacement look, or a request with no approved direction. Skip it when you extend a screen inside an approved direction or design contract; then you inherit that world and only solve the new content, hierarchy and states.

The backbone is Huashu Design's three-directions procedure ([original, Chinese](../originals/huashu-design/references/directions.md), MIT, Copyright (c) 2026 alchaincyf), restated in English for this skill. For work screens (dashboards, consoles, admin, tools) the limits of Impeccable's Operate mode apply on top ([mode-operate.md](../originals/impeccable/skill/reference/mode-operate.md), Apache-2.0). In a CORTHEX project, stage `mockup` in `corthex-screen` still owns the candidate count, the blind vote and the token freeze; this file says how the candidates are made.

## Why this procedure

Huashu ran it through three rounds of blind choices by its user and recorded what failed:

1. **Three skins on one skeleton.** The difference must sit in the layout structure, not the palette.
2. **Metaphors pushed too far.** Forcing a "big idea" turned whole pages into filing cabinets, library cards and metro maps; they lost 3 of 4 blind votes.
3. **Too many bans became boring.** Banning familiar looks pushed all three versions to pale, cool, regular grids ("too regular, too boring"), and they lost to versions made without the bans.

So: **add options, not bans.** A familiar look is not a defect by itself. It needs changing only when all candidates crowd into one look family or repeat what was shipped recently. The AI-tell list ([ai-tells.md](ai-tells.md)) is applied to the finished candidates, not used to forbid directions in advance.

## Steps

1. **Ask once.** At most three questions in one round: audience, core message, emotional tone, output format; and ask for every reference at once (name, logo, brand colours, fonts, "like this" sites or captures). With no answer, write assumptions, mark them, and go on. Show, do not keep asking.
2. **Restate.** Say the real need, the audience, the scene of use and the unspoken expectation in your own words. End with "I will make three real versions for you to see", not "which direction do you want?": a choice made before seeing pictures is not a choice.
3. **Fix one spec for all candidates.** What the screen says (not how it looks), audience and scene, the real content, the output size (one size for all, or they cannot be compared), constraints, images needed. Use the same real content in every candidate.
4. **Six candidates from three logics, two each.**
   - **Best designer:** which studio or designer, with no budget limit, would be right for this user and subject? Pick two of different temperament (bold and restrained, or Western and East Asian) and work with their thinking, never the look of one of their pieces.
   - **Real reference:** two excellent real works in the **same medium** (an app for an app, a site for a site, a publication for a deck). Confirm they exist, capture them and measure them (grid, type ratio, area share of the main colour, picture–text relation). Write what you could not see as "not seen".
   - **Random draw:** take the current second S and draw shape `S % 21 + 1` from Hallmark's [macrostructures](../originals/hallmark/skills/hallmark/references/macrostructures.md) for a public page. On a work screen, draw the navigation model instead (side rail, top bar, command-first) and let the subject decide the rest. The draw takes you somewhere you would not go yourself; redraw once if it lands on what was shipped recently.
   - On a **work screen**, take candidates from the audience's wider world (its graphic traditions, publications, notation, places), never from the instrument it operates: a terminal, a scope or a control panel handed to a working screen comes back as a costume of that tool (Impeccable new-work-world, step 2).
5. **Borrow one layer, not the body.** Split each source into problem, mechanism and expression. Borrow only the **mechanism** (screen shape, the shape data is drawn in, the order information appears, a grid relation, one interaction), written as one sentence that does not describe the source's look. Never borrow the expression (palette, type, shape language, illustration, voice, metaphor): grow it again from this subject. The most visible thing on the screen must be the subject's own, not the borrowed mechanism. Cite the source on the card.
6. **Write six direction cards**, one paragraph each: logic and source; what is borrowed (one sentence, with measured numbers); what is not borrowed and where colour, type and shape come from instead; hero material; skeleton in one sentence; where the boldness is spent (one place only); what comes from this content alone. A card too vague to imagine the screen from is an unfinished candidate: replace its source, do not sketch to find out.
7. **Pick three to build in full.** In order: good enough alone; different from each other in skeleton and temperature, not crowding one look family; not repeating recent work; at most one that pushes a device hard (a whole page as a prop, a universal metaphor such as metro map, terminal, newspaper front or dashboard), and only when the content needs it. Test: remove the device; if the information gets clearer, it was too much.
8. **Build each alone.** Each candidate is built from the spec plus its own card only, without looking at the others. Real content, the same size, at least web body 14 px and labels 12 px (deck body 24 px, labels 16 px), body contrast 4.5:1.
9. **One polish round each.** Capture at real size, write the three worst spots, fix them. The first viewport must stand, the hero material must be present, and the page must not run into identical cards. Then the recognition test for each candidate with a real reference: put it beside the reference with the words ignored; if someone who knows the original would call it "its new version", keep the mechanism and redo the expression.
10. **Show, then stop.** Show the three captures at the same size with a short card summary each, and one or two sentences on the three unbuilt candidates. End the turn and wait for the choice.
11. **Record the choice** with what was shown, the capture paths and the user's own words. When they mix ("A's layout with C's colours"), record which fields they mixed. Record taste statements word for word ("too plain", "not AI-looking at all") with their scope; in a CORTHEX project these go to the project's decision log and `corthex-screen`'s taste log.

## Work screens: what the world may lend

On a dashboard, console, admin screen or tool, a direction lends four things only: **type, palette, density and one signature move**. Never the layout, the navigation model or the controls; those stay the platform's standard ones. Name the signature move concretely (service health drawn as a transit map, a schedule in a timetable's column rhythm). Candidates two and three vary the product's organisation (navigation model, how work areas divide the screen, which data leads, density, where the signature sits), and must differ at thumbnail size. With the name covered, each must read as a working product of its category. Details: [mode-operate.md](../originals/impeccable/skill/reference/mode-operate.md) and [operate.md](../originals/impeccable/skill/reference/operate.md).

## Colour, after the direction is chosen

1. **Gather** from brand assets, real photographs and cultural context.
2. **Converge** in OKLCH: two or three hues plus a neutral lightness ramp; hues at least 60° apart or lightness 0.3 apart. Chroma: large grounds 0.01–0.04, main colour 0.08–0.15, small accents 0.15–0.22; above 0.25 on a surface, take care.
3. **Argue** in one sentence why this colour belongs to this product. If you cannot write it, you copied a recipe.

Decide light or dark from one sentence of physical scene: who looks, where, under what light (Impeccable craft floor, `skill-reflex-theme-by-habit`).

Values from Huashu design-styles.md (lines 23–60) and SKILL.md section 5, restated.

## What does not carry over

Huashu's scripts (`learn.py`, `design_lint.py`, `ref_board.py`, `ref_card.py`, `polish.py`), its file names (`direction-approved.md`, `polish-log.md`, `design-demos/`) and its sub-agent instructions are not part of this skill. Use this skill's capture and check tools and the project's records instead. Impeccable's `concept-seed`, `serve-question` and decision page are not used.
