# Choosing references

References decide **how** to make something. **What** to make, the features, screens and copy, comes from the request and the project's documents: requirements, user flows and screen definitions.

Read the user's personal references, [craft-principles.md](craft-principles.md) and the project's `DESIGN.md` first, as step 2 of the skill says. The galleries and devices here come after them, to find a shape by picture or to move away from a first answer.

## 1. Rules

- Never add a feature, a screen or copy that the documents do not have because a reference has it.
- Take structural principles only: grouping, order, proportions, and the timing and curves of motion. Never copy the exact colours or layout; captures, copy, logos, numbers and photos never go into the result.
- Settle the likeness first (section 3).
- When comparing what one tool does, do not mix in references. Bring references in to refine a direction already chosen, and to give feedback on a screen with shared names.
- Put the references you used in the report, on one line. Without that record nobody can tell later what helped.
- Personal references steer before any gallery: when they show a direction, a gallery adds detail to it and does not replace it.
- Some sites do not open from every working environment. Hand a page that does not open to the configured browser agent, read only, and report the pages still unread. A person can also pick three to five per screen on their own computer and collect the links and captures on one page, so "something like this" can be matched by picture.
- To settle structure before colour takes over, draw grayscale wireframes without colours or fonts first and agree on them. In a CORTHEX project these are stage `wireframe`'s wireframes.

## 2. Galleries

Collections of real product screens. The captures belong to each site and to the products shown. Some have paid sections.

| Site | What it collects | Open it for | Instruct like this |
| --- | --- | --- | --- |
| [navbar.gallery](https://navbar.gallery) | Navigation bars: sticky, dropdown, mega menu, sidebar, search (534 on 2026-12-21: mega menu 153, dropdown 131, full screen 106, sticky 82, side bar 52; side bars are rare on websites, so take app shells elsewhere) | The frame of the whole screen; menu on top or at the side | "Take the navigation principles of these two captures, a sticky top bar and a side menu, for two candidates with five menu items. Draw our own layout; colours, fonts and logo are ours" |
| [unsection.com](https://unsection.com) | Page sections: hero, testimonials, features, CTA, pricing, FAQ (6,102 on 2026-12-21; feature 2,377, hero 860, CTA 536, footer 436, testimonials 367) | The order of sections on a landing page or an about page | "Grayscale skeleton first, in this order: first screen, problem, features, how it works, FAQ, start button" |
| [bentogrids.com](https://bentogrids.com) | Layouts of cells of different sizes | Summing up several features | "Six features as a bento grid, only the main one in a 2×2 cell, and one line on why bento" (a layout AI often picks, so give the reason) |
| [60fps.design](https://60fps.design) | Short recordings of app and web motion: loading, done, empty, chat | Finding a motion by name before setting its time and curve | "The done check draws itself within 0.4 s, curve cubic-bezier(0.23, 1, 0.32, 1)" |
| [cta.gallery](https://cta.gallery) | Buttons, forms and pop-ups that lead to an action | The main button, the screen that explains a permission before asking, empty-state prompts | "Before the notification permission prompt, a panel that explains why. One button, 'Turn on notifications'; 'Later' as a text button" |
| [404s.design](https://404s.design) | 404 pages | The tone and pictures of error, empty and failure screens | "Instead of a big number, one line of help and one home button, like the minimal ones" (services that depend on trust avoid the playful ones) |
| [jiro.build](https://jiro.build) | Design prompts for AI site builders: landing pages and sections | How a section prompt is put together | "Write our pricing section's prompt anew in the order name, purpose, elements, states" (take the structure, never the sentences) |
| [footer.design](https://footer.design) | Website footers, filtered by 11 styles (typographic, small type, illustrative, grid, flat, animated, cards, bright, dark, large type, bold) | The last area of a page; necessary notices and sources | "Footer: three small lines with the data sources, the notices and the team" |

### Apps

For phone and tablet apps: [Apple HIG](https://developer.apple.com/design/human-interface-guidelines/) and its [design tips](https://developer.apple.com/design/tips/), [Material 3 components](https://m3.material.io/components), [Ionic components](https://ionicframework.com/docs/components) and [daisyUI](https://daisyui.com/components/) for code names, [Mobbin](https://mobbin.com/) for real app screens (partly behind sign-in). Units are pt and dp, never px. Names: [ui-terms.md](ui-terms.md) section 8; navigation by width: StyleGallery [adaptive-navigation.md](../originals/stylegallery/platform-guides/adaptive-navigation.md); platform-wide principles: [hig-universal-principles.md](../originals/stylegallery/platform-guides/hig-universal-principles.md). A Korean consumer service: StyleGallery [korean-service.md](../originals/stylegallery/expression/directions/korean-service.md), starting values from 23 Korean services, as a candidate direction, never as the answer.

### Principles and copy

Sites that give reasons and wording rather than pictures. Checked on 2026-12-19; all open without an account.

| Site | What it collects | Open it for |
| --- | --- | --- |
| [Laws of UX](https://lawsofux.com) | Principles from psychology, such as choice overload, chunking and the aesthetic-usability effect | Naming why a layout works or fails in a review |
| [Microcopy](https://www.microcopy.me) | Error, notice and empty-state wording from real products | Messages for failures, limits and endings, such as a trial that ends in two days |
| [Growth.Design](https://growth.design/case-studies) | Case studies of real product flows, drawn as comics | How a flow loses people, before changing one |
| [Design Good Practices](https://goodpractices.design) | Guides on component design and keeping a design system | Writing parts and their states down |
| [UX Hints](https://uxhints.com) | Research, usability testing and working material | Planning a usability walk |
| [Sharpen](https://sharpen.design) | Random design briefs | Practising a direction away from the first answer |

## 3. Likeness dial

When you get a reference, ask first. Without an answer, 50% `[default]`. "Not too different" starts at 70%.

| Likeness | Keep | Change | Instruct like this |
| --- | --- | --- | --- |
| 30% · distant inspiration | Principles only: mood, density, contrast | Everything else | "Take only the calm density of this screen (30% likeness). New colours, layout and fonts" |
| 50% · visible influence | The medium and the grain of the emotion | Colours, composition, subject, type system | "Keep the warm feel (50% likeness), with our own colours, composition and fonts" |
| 70% · neighbouring brand | The logic of the composition, texture, colour relations, how much people appear, the size of the name | Subject, action, layout, letterforms | "Composition logic and colour relations like this reference (70%), with a different subject, layout and letterforms" |
| 85% · close neighbour | Most of the visual grammar | Four or more signature elements. A real company's identity is never rebuilt | "Nearly the same visual grammar (85%), change four or more signature elements, and use none of its logo, copy or photos" |

- The number conveys intent; it is not a score anyone measures.
- When overlap worries someone, list what was taken over as is (copy, numbers, images, composition, motion) with evidence from both sides, and tell it apart from visual grammar everyone uses. Looking alike is not proof of copying.

## 4. Getting away from the same answer

When neither the documents nor the request set colours and fonts, screens made in different ways come out in the same colours and the same fonts. Instead of growing a list of things to avoid, use devices that move away from the first answer that comes to mind. They make the same answer less likely; they do not prevent it.

1. **One scene sentence**: who looks at this screen, where, under what light, to do what. That sentence decides between a light and a dark screen, not a default.
2. **Materials**: 8–12 real objects, places, documents and printed things from the product's world. When four or more share one material (all paper, all screens), look further until there are at least three families.
3. **Five paths**: one idea each from the material world, the emotion, the audience, the common answer turned around and an unfamiliar format. Narrow these ideas before rendering: outside stage `mockup` use two or three candidates; at least one should not be the first obvious answer. In CORTHEX stage `mockup` use its distinct-method candidates and blind comparison: three by default, two when the direction is narrow, at most three. Candidates with the same main layout count as one direction; a controlled one-axis pair can test a specific preference within the limit, but is not a second direction.
4. **Colour strategy first**: pick one and start from it.
   - Restrained: neutrals and one accent
   - Committed: one colour over 30–60% of the screen
   - Full: three or four colours by role
   - Drenched: the screen is that colour
   - Spend colour on states, data and selection rather than scattered decoration.
5. **The field-guess test**: when a colour or font is what anyone would guess from the field's name alone, or from "the field, but avoid colour X", choose again or write why this product needs it.

## 5. Ask with values

Naming only what to avoid moves the result to the next most common answer. Name what you want, as values.

- ✗ "Avoid greens"
- ✓ "Background #EAF2F8, text #152D40, one accent #175B80, used only on the primary button and the selected state"
- Fonts as values too: "Headings [font] 700, 40 px, letter-spacing −0.02em; body [font] 400, 16 px, line-height 1.6"

## 6. What to open first, by task

| Task | Order |
| --- | --- |
| Web app screens | Whole frame: navbar.gallery → empty and error states: 404s.design, cta.gallery → motion: 60fps.design → names: [ui-terms.md](ui-terms.md) → motion values: [motion-values.md](motion-values.md) → checks: [checklist.md](checklist.md) |
| Widgets, dashboards and control boards | Personal references → [craft-principles.md](craft-principles.md) and [ai-tells.md](ai-tells.md) → the project's `DESIGN.md`, when it has one → parts and states: [components.md](components.md) → names: [ui-terms.md](ui-terms.md) → checks: [checklist.md](checklist.md) with the Look row |
| Landing or about page | Section order: unsection.com, jiro.build (structure only) → footer.design |
| Approved interactive deck screens | Use the approved stage `presentation` content and visual direction; implement and check each screen and its keyboard and pointer states |
| Comparing what one tool does | That tool only. Do not look at results made another way either |
