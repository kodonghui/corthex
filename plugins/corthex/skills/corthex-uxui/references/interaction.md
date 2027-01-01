# Interaction

What a screen does when a hand uses it: the wheel, a drag, a press, a key. A capture shows none of it, so a screen can pass every still check and be hard to use. Decide the behaviours below when the screen is defined, build them into the mockup, measure them with `scripts/interaction-check.py`, and have someone who did not build the screen use it by hand.

- The project's own decisions come first. Where a product behaves another way on purpose, write the reason beside the screen's definition and say so in the plan (section 7).
- `[default]` marks this skill's choice where products differ, and `[proposal]` a rule of thumb. The sources are in section 11, with what they do not cover.

## 1. Name each surface, then give it its behaviours

Each region of a screen is one of these kinds. Say which in the screen's definition: a region with no kind gets no behaviours, and nobody checks it.

| Surface | What people expect of it | Never |
| --- | --- | --- |
| **Picture viewer**: a diagram, a board, a canvas, a map | Ctrl or ⌘ + wheel, and a trackpad pinch, zoom it about the pointer. Dragging an empty spot with the left button moves it. Buttons zoom in, out and to fit, and show the percentage. Section 3 | Zooming the whole page along with it; a wheel or a drag as the only way |
| **Side panel**: a side sheet, a side peek, an inspector, a drawer | From 840 px wide it stands beside the content, which shrinks by the panel's width and stays usable. Under that width it is a modal over a scrim. It scrolls on its own, its header with the title and the close button stays in place, and Escape closes it | Covering content that still takes presses; a close button that scrolls away |
| **Document**: long reading | One scroll, the page's or the panel's. The way back or out stays in reach wherever the reader is. A long one shows where the reader is, with a list of its headings or a scroll bar in sight | A scroll box inside the document's own scroll, apart from code and tables |
| **List or table** | The header row stays while the rows scroll. Rows scroll in one box. A cell's cut text leads to the whole text (section 4) | A box that scrolls inside a box that scrolls the same way |
| **Dialog**: a modal | A scrim, with the rest of the screen inert. Focus moves in and comes back. Escape and a close button in sight close it. Its body scrolls, never the page behind | A layer over the content with no scrim |
| **Preview frame**: an `iframe` that shows a page or a mockup | The framed page is laid out at a real device's width, such as 390 or 1440, never at whatever width the box has left. A box that is smaller draws the frame scaled down and says the scale. A larger view is one press away. Its scroll bar is in sight, and its end does not move the page behind. Section 6 | A phone-sized hole in a wide screen; a frame wider than the box around it |
| **Long text in a small box** | The box grows or the text wraps. If it must be cut, a press or focus leads to the whole text. Section 4 | A cut heading, label or message; a `title` tooltip as the only way |

## 2. Scrolling

1. **One scroll in each direction.** A box that scrolls up and down inside another that does is a defect, unless it is a layer over the page (a panel, a dialog), a picture viewer, a preview frame, or code or a table inside a document.
2. **A layer keeps the wheel at its end.** By default the browser passes the wheel on to whatever is behind (scroll chaining). Set `overscroll-behavior: contain` on a panel, a dialog's body and a picture viewer. For a preview frame set it on the framed page's root, `html`: the property does nothing on the `iframe` element.
3. **Show that there is more.** A scroll bar in sight, or content that the edge cuts through. Never `scrollbar-width: none` with no other cue. A frame or box that is wider than what holds it puts its own scroll bar out of sight.
4. **What names and closes a layer stays put.** Its header is `position: sticky; top: 0` inside the part that scrolls, or sits outside that part.
5. **A bar that stays never hides the focused element** (WCAG 2.4.11): give the scrolling box a `scroll-padding-top` of the bar's height.

## 3. Pictures: zoom and pan

Ctrl + wheel is also the browser's zoom of the whole page, so a picture has to take that gesture over itself and leave it alone everywhere else.

- **Over the picture, Ctrl or ⌘ + wheel zooms the picture and nothing else.** Listen for `wheel` on the picture with `{ passive: false }` and call `preventDefault()` when `ctrlKey` or `metaKey` is set. A listener on `window`, `document` or `body` is passive unless told otherwise, and `preventDefault()` does nothing in a passive one. A trackpad pinch arrives as the same event with `ctrlKey` set, so it zooms too.
- **Everywhere else the browser keeps its zoom.** Ctrl + wheel outside the picture, and Ctrl with plus, minus or 0 anywhere, still zoom the page. A picture never takes those keys.
- **The wheel alone** `[default]`: it moves the picture when the viewer fills its panel or the window, as FigJam and draw.io do. When the picture sits in the flow of a page that scrolls, the wheel is left to the page, and the first plain wheel over the picture shows a short hint, such as "Ctrl + scroll to zoom", as Google Maps' cooperative mode and Mapbox do. A full-screen view may let the wheel zoom directly. Say which in the screen's definition.
- **A drag with the left button on an empty spot moves the picture.** Where a drag selects or moves things, as in an editor, Space + drag or the middle button moves the picture instead.
- **Never the only way.** Buttons zoom in, out, to fit and to 100%, with the percentage shown; with focus on the picture the arrow keys move it and plus and minus zoom it (WCAG 2.5.1, 2.5.7, 2.1.1).
- **Zoom about the pointer**, about 10% a notch, between the size that fits and 400% `[proposal]`. Open at the size that fits.
- **`touch-action: none` on the picture only**, so that the rest of the page still pinches and scrolls.
- **Text stays readable.** When text would be drawn under about 9 px, show less of it instead: a box's title only when zoomed out, its whole text at 100% (semantic zoom).

## 4. Long text in a small box

In order of preference:

1. **Let the box grow.** Wrap the text and size the box from what it holds; lay a diagram out after measuring its boxes.
2. **Shrink to a floor, then grow.** Step the text down to a floor such as 12 px, then let the box grow, as tldraw's notes do.
3. **Clamp and open on a press.** Two or three lines, then the whole text in a panel beside the picture when the box is selected, or in place under a "more" button (`aria-expanded`). The box is then a control: a `button`, or focusable with a role.
4. **Show by zoom.** The title alone when zoomed out, the whole text at 100%.
5. **A tooltip on hover and on focus, as an extra.** Touch has no hover, and a `title` attribute never shows for a keyboard.

Never cut a heading, a label, an error or a notice. Cut a name at its end, and a path or an ID in its middle when the end tells items apart `[proposal]`.

## 5. One shell on every route

The shell is what every route shares: the header, the navigation, and where the content starts. A route that was not part of the latest work keeps its old layout, and nobody opens it until a user does.

- The list of routes comes from the sitemap, never from the routes just built. Add each state that has its own address: a view in a new tab, a comparison, a thread.
- Open every route and compare the shell's parts with the first route's: there or not, their place, size, background and font. interaction-check does this for the routes of its plan (`shell-differs`), and reports a fixed part of the shell that lies over a route's content (`panel-covers`).
- A route that is meant to differ, such as a sign-in page or a full-screen view, is listed with its reason.

## 6. Preview frames and mockups

- **A mockup is something to press.** Hand it over as a link that opens, with the interactions of its surfaces working: the panel opens and pushes, the picture zooms and moves, the text overflows the way it will. A capture is a record of a mockup, never the mockup.
- **Real content.** Use the longest real name, sentence and number the product will hold, taken from the project's documents, and a real count of rows. Placeholder text hides overflow, cut text and scrolling until the product is built.
- **The frame's size is decided, not left over.** State the device width the framed page is laid out at, how the frame is scaled to fit its box, and how to see it larger: at full size, fitted to the width, or in its own window.
- **Check it the same way.** Run interaction-check on the mockup's link with the plan that the built screen will be held to, so that a behaviour missing from the mockup is found before the build.

## 7. interaction-check.py

It starts a headless Chromium, opens each scene of the plan, uses it with the wheel, Ctrl + wheel, a drag and Escape, and reports what the page did. It needs Python 3.8 or later and Chrome, Chromium, Edge or chrome-headless-shell. Run it on a local, development or staging copy, never on production: it clicks what the plan names and drags inside pictures. How to run it and its check names are in [checklist.md](checklist.md) section 2.

Without a plan it checks the one address it is given and finds panels, scroll boxes, pictures, frames and cut text itself. What it finds itself it reports mostly as warnings, since it cannot know what a region is meant to be. A plan says what each region is, and then a missing behaviour is an error.

```json
{
  "shell": ["header", "nav.side", "main"],
  "widths": [1440, 390],
  "scenes": [
    {"name": "board", "path": "/projects/1"},
    {"name": "board with its panel", "path": "/projects/1",
     "do": [{"click": "[data-open=panel]"}, {"wait_for": ".panel"}],
     "max_clicks": 1,
     "expect": [
       {"panel": ".panel", "mode": "push"},
       {"picture": ".panel .board", "wheel": "pan"},
       {"frame": ".panel iframe", "fill": 0.8, "device": 390},
       {"contain": ".panel .body"},
       {"pinned": ".panel .close", "in": ".panel"},
       {"visible": ".panel h2"}
     ],
     "skip": [".ad"]}
  ]
}
```

- `shell`: selectors of the shell's parts, compared across the scenes as each loads. Without it: the header, the navigation and where the main content starts.
- `do`: the steps that reach a state: `click` (with `button` `right` or `middle` for another button), `hover`, `press` (a key, such as `Enter` or `Escape`), `type`, `wait_for` (a selector), `wait` (ms). `max_clicks` fails a scene that needed more clicks than the screen's definition allows. A step that opens the browser's own confirm box is answered no and reported: the script never confirms for the user.
- `expect`: `panel` with `mode` `push` or `overlay`; `picture` with what the wheel alone does (`pan`, `zoom` or `page`) and `"pan": false` where a drag is not meant to move it; `frame` with the share of its room it must take (`fill`) and the device width its page must be laid out at; `contain` for a box that must keep the wheel; `pinned` for a control that must stay in reach while the box named by `in` scrolls; `visible`. What the plan names and the script cannot try, such as a frame out of view or a box whose content fits, is an error, so no entry passes unread. A plan in another form, such as a key set to `null` or a number given as text, ends the run before the browser starts: leave out what is not given.
- `--save` writes the report, with each scene's behaviours that work and the names of its controls. `--baseline` compares a later run with it (section 10).

Fix every `error`; fix a `warn` or give its reason; `info` is for reference. The report ends with what it did not measure: other browsers, touch, a real trackpad, the keyboard alone, and whether a newcomer understands the controls.

## 8. The hand walk, by someone who did not build the screen

The one who built a screen knows where to press and what it was meant to do, so they do not find what a newcomer finds. An independent person or agent walks using the address and tasks. Keep the maker's plan, notes, pull request, code and reasoning from the tester. On a short or single-role QA run, the orchestrator may be the tester if it meets these same rules. The agent uses a real browser window with a real pointer, not a script that reads the page.

On every screen kind in the sitemap, at the widest and the narrowest supported width:

| Surface | Try |
| --- | --- |
| Any | Do the screen's main task from its entry, counting presses. Press Escape, the browser's Back, and Tab through the controls |
| Picture viewer | Ctrl + wheel over it, then beside it. The wheel alone. A left drag. Each zoom button. The far corner of the picture |
| Side panel | Open it: is anything beside it covered? Scroll to its end, then once more. Close it from the bottom. Open another item while it is open |
| Document, list | Scroll to the end and back. Find the way out from the middle |
| Tree widget | Use the [WAI-ARIA Tree View pattern](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/): Tab enters/leaves the tree, Up/Down move among visible nodes, Right expands or moves to the first child, Left collapses or moves to the parent, Home/End move to ends, Enter activates; verify selection/focus, expanded state and accessible names. A simple disclosure navigation need not be an ARIA tree. |
| Preview frame | Read its smallest text. Scroll it to the end, then once more. Open the larger view |
| Long text | Find the longest item. Is it whole? If not, reach the whole text with the pointer, then with the keyboard |
| Every link out | Open it, also in a new tab: is it the same shell? |

The walker reports, for each try, what they did, what they expected and what happened, with a capture, and lists what they did not try. A try that surprised them is a finding even when the screen did what it was built to do.

## 9. Can a newcomer use it

"Easy enough for anyone" is a goal, not a check. These make it one:

| Measure | Pass | How |
| --- | --- | --- |
| Words | No label uses a term that only the makers know: an ID, a stage's working name, a file name | The control names that interaction-check lists for each scene, against the glossary |
| Labels | A reader who has never seen the product says what each main control will do, and is right | The label test, below |
| First press | For each main task the reader's first press is the right one | The label test, below |
| First look | From the first screenful alone the reader says what the screen is for, and it matches the screen's one-sentence purpose | The label test, below |
| Steps | Each main task takes no more presses than its screen definition allows | The plan's `max_clicks` |
| Way back | Every layer closes with a control in sight and with Escape; Back returns to where the reader was | interaction-check and the walk |
| No hidden gesture | Nothing is reached only by a wheel, a drag, a hover or a shortcut | Sections 3 and 4 |

**The label test.** Give a reader in a fresh session one capture of the screen and nothing else: no documents, no names of features. Ask, in this order: what is this screen for; for each main task, where would you press first; for each main control by its label, what happens when you press it. Compare the answers with the screen's definition. A wrong or unsure answer means that the label, its place or its grouping changes, and the test runs again with a new reader.

It stands in for a five-second test and a first-click test when no people are at hand, and it finds unclear labels cheaply. A model that reads a capture is not a person: it reads everything, tires of nothing and has seen many interfaces. Treat its answers as findings to fix and never as proof that people will manage. Agreement among several models is not user research or a taste vote. Where the product's users are available, five of them trying the main tasks find most of the problems that matter, and the user's own try at the checkpoint stays.

When people try the task themselves, use "Watching people try it" in the `corthex-discover` skill's `references/interviews.md` to record where they got and whether they noticed a wrong result.

## 10. Before reworking a screen

A rebuild drops what nobody wrote down: the zoom that worked, the shortcut, the link in the corner.

1. Before touching the screen, list what it does: each surface's behaviours from section 1, each control, each address that leads in or out. Save a baseline: `interaction-check.py URL --plan plan.json --save before.json`.
2. Each item is kept, changed or dropped on purpose. Dropping one that people use is a change to approved work, and the person asking decides it.
3. Pin the kept ones with end-to-end tests before the rework, so that the tests fail when the new screen loses one.
4. After the rework, run the check with `--baseline before.json`: a behaviour that worked and no longer does is an error (`behaviour-lost`), and a control that is gone is named (`control-gone`).

## 11. Sources

Read on 2026-11-29. Product behaviour is taken from each vendor's own documentation, not from trying the products.

| What | Source |
| --- | --- |
| Scroll chaining and `overscroll-behavior` | [CSS Overscroll Behavior Module Level 1](https://www.w3.org/TR/css-overscroll-1/); [MDN: overscroll-behavior](https://developer.mozilla.org/en-US/docs/Web/CSS/overscroll-behavior), which says it has no effect on an `iframe` element; [Chrome for Developers: Take control of your scroll](https://developer.chrome.com/blog/overscroll-behavior) |
| Scroll cues | [MDN: scrollbar-width](https://developer.mozilla.org/en-US/docs/Web/CSS/scrollbar-width), which advises against `none`; [Apple Human Interface Guidelines: Scroll views](https://developer.apple.com/design/human-interface-guidelines/scroll-views) on partial content at an edge and on a scroll view inside one of the same direction |
| Side panels | [Material Design 3: Side sheets](https://m3.material.io/components/side-sheets/guidelines), where the body shrinks beside a standard side sheet, a modal one disables the rest, and window classes change at 600 and 840; [Notion Help: Views, filters, sorts and groups](https://www.notion.com/help/views-filters-and-sorts) on side peek; [Carbon for IBM Products: SidePanel](https://github.com/carbon-design-system/ibm-products/tree/main/packages/ibm-products/src/components/SidePanel), with its slide-in mode that shrinks the page content |
| Dialogs | [WAI-ARIA Authoring Practices: Dialog (Modal) pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/); [Nielsen Norman Group: Modal and nonmodal dialogs](https://www.nngroup.com/articles/modal-nonmodal-dialog/) |
| Zoom and pan | [Figma Help: Pan and zoom in FigJam](https://help.figma.com/hc/en-us/articles/1500004414582-Pan-and-zoom-in-FigJam); [draw.io: Zoom](https://www.drawio.com/docs/manual/editor/zoom/) and [Pan and scroll](https://www.drawio.com/docs/manual/editor/pan-scroll/); [tldraw: TLCameraOptions](https://tldraw.dev/reference/editor/TLCameraOptions); [Google Maps Platform: Controlling zoom and pan](https://developers.google.com/maps/documentation/javascript/interaction); [Mapbox GL JS: Cooperative gestures](https://docs.mapbox.com/mapbox-gl-js/example/cooperative-gestures/) |
| The wheel event | [MDN: wheel event](https://developer.mozilla.org/en-US/docs/Web/API/Element/wheel_event), where a pinch fires `wheel` with `ctrlKey` and a cancelled event neither scrolls nor zooms; [MDN: addEventListener](https://developer.mozilla.org/en-US/docs/Web/API/EventTarget/addEventListener) on passive listeners; [MDN: touch-action](https://developer.mozilla.org/en-US/docs/Web/CSS/touch-action) |
| Gestures need another way | WCAG 2.2 Understanding [2.5.1 Pointer Gestures](https://www.w3.org/WAI/WCAG22/Understanding/pointer-gestures.html), [2.5.7 Dragging Movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html), [2.1.1 Keyboard](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html) |
| Cut text | [Carbon Design System: Overflow content](https://carbondesignsystem.com/patterns/overflow-content/); WCAG 2.2 Understanding [1.4.4 Resize Text](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) and [1.4.10 Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html), with its exception for content that needs two dimensions; [HTML Standard: the title attribute](https://html.spec.whatwg.org/multipage/dom.html#the-title-attribute); [tldraw's note shape](https://github.com/tldraw/tldraw/blob/main/packages/tldraw/src/lib/shapes/note/NoteShapeUtil.tsx), which shrinks its text and then grows; [Microsoft Learn: Semantic zoom](https://learn.microsoft.com/en-us/windows/apps/design/controls/semantic-zoom) |
| One shell | WCAG 2.2 Understanding [3.2.3 Consistent Navigation](https://www.w3.org/WAI/WCAG22/Understanding/consistent-navigation.html) and [3.2.4 Consistent Identification](https://www.w3.org/WAI/WCAG22/Understanding/consistent-identification.html) |
| Preview frames | [Storybook: Viewport](https://storybook.js.org/docs/essentials/viewport); [Figma Help: Play your prototypes](https://help.figma.com/hc/en-us/articles/360040318013); [Chrome DevTools: Device mode](https://developer.chrome.com/docs/devtools/device-mode) |
| Real content in mockups | [Basecamp, Getting Real: Use real words](https://basecamp.com/gettingreal/11.4-use-real-words); [Nielsen Norman Group: Prototype fidelity](https://www.nngroup.com/articles/ux-prototype-hi-lo-fidelity/) |
| A checker other than the maker | ISTQB glossary, "independence of testing" |
| What a rebuild loses | [Martin Fowler: Feature Parity](https://martinfowler.com/articles/patterns-legacy-displacement/feature-parity.html); characterization tests |
| Newcomers | [Nielsen Norman Group: 10 usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/), [Why you only need to test with 5 users](https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/), [The 5-second usability test](https://www.nngroup.com/videos/5-second-usability-test/), [Synthetic users](https://www.nngroup.com/articles/synthetic-users/) |
| Input from a script | [Chrome DevTools Protocol: Input domain](https://chromedevtools.github.io/devtools-protocol/tot/Input/); [Playwright: Mouse](https://playwright.dev/docs/api/class-mouse) |

Not confirmed: tldraw's default for the wheel, Miro's and Excalidraw's Ctrl + wheel behaviour from their own documentation, and what GitHub's diagram viewer does. Not measured by the script: Firefox, Safari, touch, a real trackpad pinch and screen readers.
