# Checklist

Measure on a real render before showing anything. Write "not measured" for what you could not measure, never "passed". If you measured the numbers but did not look at or use the screen, write "measured only".

- The scripts only help. Even when their results are clean, a person still looks once, uses the screen by hand.
- Where the scripts cannot run, measure the same criteria by hand and say how you measured.
- For a fresh-eye review, a reviewer who did not make the work, person or agent, sees only the render or its frames and this checklist. Leave out the maker's plan and reasoning, so the review judges what is on screen.

## 1. Screens (web, app, HTML slides)

Measure each width on its own: the widths the project supports come first; otherwise 390, 768 and 1440, plus 320 for reflow `[default]`. Add 1280 when many users are on laptops.

| Check | Pass | How |
| --- | --- | --- |
| Natural copy | Titles use short topic nouns, not English-derived structures or rhetorical questions. No translationese, exaggerated parallelism or stock AI phrases; preserve verbatim quotations, actual source titles and trace IDs | Read Korean copy against the Build rule and run the `corthex` skill's term check by its absolute path with every path in single quotes |
| Copy | Only the content is visible: no production commentary, incidental fictional-data disclaimers or extraneous operating instructions. Necessary evidence and the source or basis of illustrative values appear alongside the relevant content; control labels and accessible text remain | Read the rendered copy by hand against the content and sources |
| Korean line breaks | Korean blocks have `word-break: keep-all` and `overflow-wrap: break-word`; no `break-all`; no word split at a line end, also with text at 200% (WCAG 1.4.4); numbers stay with their units, also in SVG text | page-check: `hangul-keepall`, `hangul-breakall`, `hangul-split`; then check 200% text at 390 and 1440 (split, overflow, clipped button text and buttons that cannot be pressed); inspect vertical or rotated text by hand |
| Overflow and clipping | No text outside its box, and none cut off without an ellipsis | page-check: `text-overflow`, `text-clipped`; turned text by hand |
| Text cut with an ellipsis | A press or focus leads to the whole text; no heading, label or message is cut; a `title` is never the only way | page-check: `text-ellipsis`, also inside an SVG's boxes; interaction-check: `text-cut`, which also tries hovering |
| Sideways scrolling | None; readable at 320 without scrolling sideways (WCAG 1.4.10) | page-check: `page-overflow`, which names the likely causes |
| Orphans | No heading, button or short text ends with one short word on its last line | page-check: `orphan` (headings warn; body text is only counted) |
| Text contrast | Text 4.5:1; large text (24 px, or 18.7 px bold, at the size drawn) 3:1 | page-check: `contrast`. Text over images, gradients or other boxes (`contrast-image`): measure the worst spot by hand. A gradient on `body` marks every text this way: check the lightest and darkest end once per text colour |
| Token colours | Every colour comes from the project's tokens, or has a reason on its line in a comment that starts with `off-token:` | When the project has a resolver document, `tokens.py check` of the `corthex-screen` skill, on the page's files |
| Contrast of controls and states | Field borders, check marks, focus indicators and essential graphics 3:1 against their neighbours (1.4.11) | By hand: pick both colours and compute the ratio the same way |
| Target size | 24×24 px floor (with the spacing, in-sentence link and browser-sized control exceptions); aim for 44 pt on iOS and 48 dp on Android | page-check: `target-size`, `target-goal` |
| Keyboard | Every control works with Tab; focus is visible (2.4.7), never hidden by something else (2.4.11), and follows the visual order | By hand, with Tab and Shift+Tab |
| WCAG 2.2 additions | A drag always has a one-pointer alternative, such as buttons (2.5.7); help (contact, chat, FAQ) sits in the same relative place on every page (3.2.6); nothing already entered in the session is asked again, except to re-confirm security (3.3.7); sign-in does not rest on a memory test or puzzle unless paste or autofill, or another way in such as a passkey or email link, is offered (3.3.8) | By hand. A Lighthouse or axe score of 100 is not WCAG conformance |
| States | Default, hover, pressed, focus, disabled, loading, selected and error, plus the screen's empty, loading and error states | By hand, against the list |
| Loading | Nothing moves when the data arrives; data that comes within about 150 ms shows with no skeleton; a refetch keeps the content on screen; under reduced motion, skeletons hold still | By hand, with the network slowed in the developer tools; in Chromium, the Performance panel shows layout shifts |
| Forms | Every field has a label; errors say in text what is wrong and how to fix it (3.3.1, 3.3.3); a placeholder is not a label | page-check: `label`; the wording by hand |
| Content on hover or focus | It can be dismissed, stays while the pointer moves onto it, and does not vanish by itself (1.4.13) | By hand |
| Text spacing | No clipping or overlap at line height 1.5, 2em after paragraphs, letter spacing 0.12em and word spacing 0.16em (1.4.12) | Add the snippet below and run page-check again |
| Motion | Only `transform` and `opacity` move; no `transition: all`; reduced motion drops changes of position and size; anything that moves on its own for more than 5 s can be paused (2.2.2) | page-check with reduced motion off: `transition-all`, `transition-layout`, `reduced-motion` (`motion-reduced` says it ran with reduced motion on); then by hand with reduced motion on. Before a motion review, read the blocking list and fix order in [review-animations/STANDARDS.md](../originals/emil-skills/skills/review-animations/STANDARDS.md). On the source folder, run `node '<absolute skill directory>/scripts/motion-scan.mjs' '<source directory>'`: it adds `hover-without-transition` (a hover that changes colour or border while the transition names only `transform`), `slow-duration` (over 1 s, `var()` chains resolved), `untransitioned-overlay` and `inconsistent-durations`, which page-check does not see |
| Flashes | No more than three a second | Record the actual screen and use the read-only media check in `corthex-video`, or a flash analysis tool |
| Basic accessibility | Meaningful images have alt text, decorative ones `alt=""`; `html` has `lang` | page-check: `img-alt`, `lang` |
| Look (aesthetics) | Findings written against [craft-principles.md](craft-principles.md) and named from [ai-tells.md](ai-tells.md); when there are findings, the largest fixed at least once, captured again and compared before and after; with none, the captures looked at listed; detector name and version, or "detector not run" with the reason; a detector that finds nothing is not enough to pass this row | Look at the real render at the narrowest and widest width. Check the recorded design experiment where applicable. Compare two or more candidates with names hidden. Run the [default detector](tools.md#default-ai-pattern-detector) offline when installed and approved (see "Order in the Check step"). If it cannot run, inspect the AI patterns by eye and continue with page-check and the blind comparison where applicable. |
| Parts | Each region uses a part from [components.md](components.md) or the project's library, with every state that applies drawn | By hand, against the parts table |
| Trunk test | Dropped on the page with no context, a person can tell the site, the page, the main sections, what they can do here, where they are and how to search. All six pass; four or five is partial; three or fewer fails | By hand on the capture (gstack design-review, MIT, restated) |
| Landing and sign-up pages | From the screen alone a reader answers what it is, what they get and where to start, quoting the screen's words; review in order: value, headline, call to action, visual order, trust, objections, friction. Record words, filled buttons, other exits and steps to the result before and after | [screen-simplification.md](../originals/marketingskills/skills/cro/references/screen-simplification.md) and its `screen-counts.mjs`; claims and proof: gstack [craft-audit.md](../originals/gstack/design-review/sections/craft-audit.md) from section 2 |

Interaction: what the screen does when it is used. The rules are in [interaction.md](interaction.md). Measure each state a plan reaches, at the widest and the narrowest supported width.

| Check | Pass | How |
| --- | --- | --- |
| Scroll chaining | A panel, a dialog, a picture viewer and a preview frame keep the wheel at their end | interaction-check: `scroll-chain` |
| Scroll cues | A box that scrolls shows it: a scroll bar in sight, or content cut by its edge | interaction-check: `scroll-cue`, `frame-clipped` |
| Side panels | From 840 px the content beside a panel shrinks and stays in sight; a layer over content has a scrim and closes with Escape | interaction-check: `panel-covers`, `panel-modal`, `escape` |
| Close in reach | The close control stays in reach wherever its layer is scrolled | interaction-check: `close-away`, `close-missing` |
| Pictures | Ctrl + wheel zooms the picture and not the page; a left drag moves it; buttons zoom in, out and to fit | interaction-check: `zoom-missing`, `zoom-browser`, `pan-missing`, `zoom-controls`, `wheel-plain` |
| Preview frames | The framed page is laid out at a device's width, readable, and takes the room it has | interaction-check: `frame-narrow`, `frame-tiny`, `frame-small`, `frame-clipped` |
| One shell | Every route of the sitemap wears the same header and navigation, and its content starts in the same place | interaction-check with every route in its plan: `shell-differs`, `route-error` |
| Nothing lost in a rework | What worked before the rework still works | interaction-check `--baseline`: `behaviour-lost`, `behaviour-changed`, `control-gone` |
| Used by hand | Someone who did not build the screen walks it with a real pointer and keyboard | By hand: interaction.md section 8 |
| A newcomer's reading | A reader with no knowledge of the product says what the screen is for, where to press first and what each main control does | The label test: interaction.md section 9 |

Record screen critique in this form: **location (screen/state/width) · observation (capture or interaction) · effect on the task · proposed fix**. Add severity P0 (blocks a task or requirement), P1 (material usability problem), or P2 (polish), and distinguish a reproducible defect from a taste preference. Fix blocking defects and recheck; a taste proposal requires a choice, not a claim that the other style is broken.

Text spacing test (1.4.12): paste this into the console and run page-check again. Reloading the page undoes it.

```js
document.head.insertAdjacentHTML("beforeend", "<style>*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}</style>")
```

Reduced motion: in the developer tools, Rendering → Emulate CSS media feature `prefers-reduced-motion: reduce`. In Playwright, `page.emulateMedia({ reducedMotion: "reduce" })` (Node) or `page.emulate_media(reduced_motion="reduce")` (Python).

Before producing a moving presentation screen, verify the agreed project-designated storyboard and section-detail document and that approval predates assets, building and rendering. For video or MP4, use the separate `corthex-video` checks.

After the screen checks, give `corthex-present` the per-screen review sheet (one row per screen or beat: SCENE ID, final capture, its line and what changes on screen); narration audio and the final video wait for its line check.

## 2. Running the scripts

**Order in the Check step.** Run these checks where applicable.

1. page-check on every screen at 320, 390, 768 and 1440 (rendered: contrast, targets, overflow, Korean breaks, motion CSS).
2. On Korean screens, double text size at widths of 390 and 1440 on a local or staging copy. Check overflow, clipped buttons, split units and SVG labels. Inspect hidden or intentionally scrolling text in context.
3. The AI-pattern detector, [Impeccable `detect` 4.13.16](tools.md#default-ai-pattern-detector), offline on the source folder (under 1.5 s). It found contrast on gradients, cramped padding, skipped headings and a cream page that the other checks missed.

When they apply:

- For Korean layout measurements, use the browser text-size check above. The bundled [wrapcheck script](../originals/giting-hangul-wrap/scripts/wrapcheck.mjs) is a reference for additional checks of split units and SVG labels.

- The screen has motion: use Node.js 18.3 or later to run `node '<absolute skill directory>/scripts/motion-scan.mjs' '<source directory>'` on the approved local source directory. Use a trusted local copy without external symlinks or concurrent file changes. The scan runs offline and prints findings or writes a new file with `--out`.
- If Impeccable is unavailable or unapproved, run giting's [slop_check.mjs](../originals/giting-skills/plugins/design-brief/scripts/slop_check.mjs) with the absolute paths to the installed script and one trusted saved HTML file, with the file argument first. Check that its linked local CSS stays within the approved inputs. Add `--allow g6` after the file for an intentional card grid and record why. Read the printed G1–G6 report. A hit is a prompt to review the render. A failed read or a missing report means the check did not run.
- A landing page before launch: read StyleGallery's [audit-browser.mjs](../originals/stylegallery/scripts/audit-browser.mjs) and [audit-slop.mjs](../originals/stylegallery/scripts/audit-slop.mjs) as references for viewport, fallback and layout checks. Apply the relevant scenarios to an authorized local or staging copy through the browser route below. The upstream modules require their own browser runner, and some scenarios can reach other hosts.
- Do not run `motion-lint` from canvas-motion on DOM screens: it greps for the words `prefers-reduced-motion` and flagged two screens with no canvas.

Record each tool, its version, widths and counts in the report.

### page-check.js (in the browser; changes nothing on the page)

- **Console**: if the system prefers reduced motion, turn that setting off for the run first; the developer tools' Rendering panel can emulate only `reduce`, while the automation below can set `no-preference`. Paste the file's contents into the developer tools console and press Enter. A summary is printed, and the full result stays in `window.__pageCheckReport`. Change the window width and paste it again.
- **Automation**: pass the file's contents as a string to `evaluate` (Playwright, Puppeteer or a browser tool) and the report object comes back. Run with reduced motion off: some systems report it on by default (a Windows Server 2025 CI runner did), and then `motion-reduced` warns. Playwright's pages start with it off (`reducedMotion: "no-preference"`); in Puppeteer, first call `await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "no-preference" }])`. In Node: `await page.evaluate(fs.readFileSync("scripts/page-check.js", "utf8"))`.
- **Options**: before running, `window.__pageCheckOptions = { maxIssues: 300, maxChars: 40000 }`. With more text than that, only part is measured and the report says `truncated: true`. Findings about the whole page, a handful, are kept beyond `maxIssues`.

```python
# Python. Once: pip install playwright && playwright install chromium
import pathlib
from playwright.sync_api import sync_playwright

src = pathlib.Path("scripts/page-check.js").read_text(encoding="utf-8")
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(reduced_motion="no-preference")  # whatever the system says
    page.goto("http://localhost:3000/")  # the page to check
    for w in (320, 390, 768, 1440):
        page.set_viewport_size({"width": w, "height": 900})
        r = page.evaluate(src)
        print(w, "pass" if r["pass"] else "fail", r["counts"])
        for i in r["issues"]:
            if i["level"] != "info":
                print("  ", i["level"], i["check"], i["msg"], i["where"])
    browser.close()
```

- **Result**: `pass` (true when there are no errors), `counts` (errors, warnings, info), `byCheck`, `issues` (level, check name, message, a selector for where, the start of the text), `notMeasured`, `viewport` and `env` (reduced motion and dark mode).
- **Levels**: an `error` must be fixed to pass; a `warn` is fixed or given a reason; `info` is for reference.
- **Check names**: `hangul-keepall`, `hangul-breakall`, `hangul-overflowwrap`, `hangul-split`, `latin-split`, `text-overflow`, `text-clipped`, `text-ellipsis`, `text-ellipsis-control`, `orphan`, `orphan-body`, `page-overflow`, `contrast`, `contrast-image`, `contrast-opacity`, `target-size`, `target-size-spacing`, `target-goal`, `img-alt`, `label`, `lang`, `transition-all`, `transition-layout`, `transition-long`, `reduced-motion`, `motion-reduced`.

### interaction-check.py (uses the page; never run it on production)

It needs Python 3.8 or later and a Chromium browser (Chrome, Chromium, Edge or chrome-headless-shell), and uses the standard library only. It takes the browser from `--chrome`, from `CHROME_PATH` or from the absolute folders on PATH, never from the current folder. The browser it starts may reach only the hosts of the address given and of `--allow-host`, each given by its exact name, and this machine when the address is on it: no other host name resolves, and a request to any other host, one written as numbers included, is refused before it leaves. A plan's paths stay on those hosts, and open a file only when the address given is a file. The script talks to that browser alone, on this machine.

Resolve the installed script by absolute path from this skill's SKILL.md. Quote paths with single quotes (PowerShell: double a single quote inside a path, POSIX shells: write it as `'\''`). Put options before `--`, which ends option parsing for positional inputs. On Windows, use `py -3`.

```sh
python3 '<absolute skill directory>/scripts/interaction-check.py' -- 'http://localhost:3000/'
python3 '<absolute skill directory>/scripts/interaction-check.py' --plan 'plan.json' -- 'http://localhost:3000/'
python3 '<absolute skill directory>/scripts/interaction-check.py' --route /a --route /b -- 'http://localhost:3000/'
python3 '<absolute skill directory>/scripts/interaction-check.py' --plan 'plan.json' --save 'before.json' -- 'http://localhost:3000/'
python3 '<absolute skill directory>/scripts/interaction-check.py' --plan 'plan.json' --baseline 'before.json' -- 'http://localhost:3000/'
```

- **Options**: `--width` (repeat it; 1440 by default) and `--height`; `--json`; `--chrome`; `--chrome-arg` (a flag the browser needs, such as `--chrome-arg=--no-sandbox` in a container); `--allow-host`; `--settle` (ms to wait after each step, 250 by default); `--timeout` (seconds to wait for the browser and for each page, 30 by default; a page still loading then is a `route-error`).
- **The plan** and what it can expect: [interaction.md](interaction.md) section 7.
- **What it changes**: on the page, it clicks what the plan names, scrolls boxes to their end and back, turns the wheel over pictures and scroll boxes and puts back what that scrolled, drags inside pictures and presses Escape, and marks what it found with `data-ic` attributes that it removes again. On disk, a folder under `~/.corthex/tmp` that it deletes at the end, which holds the browser's profile and, on Linux, a home folder of the browser's own, so that its font cache, certificate store and crash reports stay out of the user's (the user's fonts and font settings are linked into it); the browser is told to keep the key of its cookies out of the system's keychain or keyring; and the file named by `--save`, which holds the names of the page's controls, so read it before committing it when the page shows private data. It closes the browser's own alert box and answers no to a confirm or prompt box: it never confirms for the user. A press that starts a download saves nothing: the browser is told to refuse each one.
- **Exit code**: 0 pass (there may be warnings), 1 fail, 2 could not measure (no browser, or no page that loaded).
- **Check names**: `route-error`, `page-error`, `native-dialog`, `not-found`, `shell-differs`, `scroll-chain`, `scroll-chain-flow`, `scroll-cue`, `panel-covers`, `panel-modal`, `close-away`, `close-missing`, `escape`, `zoom-missing`, `zoom-browser`, `pan-missing`, `zoom-controls`, `wheel-plain`, `frame-narrow`, `frame-tiny`, `frame-small`, `frame-clipped`, `text-cut`, `task-clicks`, `expect-visible`, `behaviour-lost`, `behaviour-changed`, `control-gone`.
- **Limits**: Chromium with a mouse only. It does not measure Firefox, Safari, touch, a real trackpad pinch, the keyboard alone or a screen reader, and it reaches only the states its plan reaches. A picture drawn on one surface, such as a canvas, has no parts to measure, so it is compared by what is drawn: the script cannot tell its pan from its zoom, and it leaves out one that redraws by itself. A browser packaged as a snap cannot write its profile under `~/.corthex`; give another with `--chrome`. While a run lasts, the browser's DevTools port is open to the programs of this machine, so run it where you trust the other users. What a browser writes outside the profile it is given was measured on Linux, and on Windows for the folders under the user's home; on macOS it was not measured. A baseline finds a region again by its id, or else by its tag and first classes: give the regions that must keep working an id before a rework renames their classes.

## 3. Report template

```text
Made: [screen name, file or address]
Personal references: read [titles] · not read [title (reason)] / or: no personal references · DESIGN.md [approved / proposal / unmarked, holds / unmarked, does not hold / none; proposed or revised this time; what tokens, screen definitions or the design policy override in it]
Dials: [variance, motion intensity, density for each compared direction / existing approved values]
References used: [name, link] · likeness [50]% · what was taken (layout, rhythm, curves)
Look review: design experiment [screen brief or the brief linked from the comparison record, capture location, visible or lost / none and reason] · detector [name version / detector not run and reason] · blind comparison [candidates and the pick / one candidate] · findings [principle or tell, place] · fixed [largest finding] · before/after [captures]
Defaults used: widths 390, 768, 1440 + 320 … (the person asking did not set them)
Check results: page-check at 320, 390, 768, 1440: 0 errors, 2 warnings (reasons) / Korean text check at 390 and 1440, text 100% and 200%: split 0, overflow 0 (before: split 11, overflow 2) / detector [Impeccable detect 4.13.16: 0 findings / slop_check: 0] / motion-scan: 0 kept, or not run (no motion) / interaction-check, 6 scenes at 1440 and 390: 0 errors, 1 warning (reason)
Code/format evidence: [contract/schema, tokens and static check results]
Real render review: [widths/states, captures and observations]
Behaviour evidence: [task/response assertions and observed inputs]
Automated accessibility evidence: [tool, rules and results; limits of page-check, or not run]
Actual user observation: [who by role tried which task; or not run; agent trials are not user research]
Used by hand: [who walked it, on which browser and widths, what surprised them]
Not measured: [keyboard order, contrast of text over images, Safari, touch …]
Measured only: [which numeric checks ran without looking at the screen]
Review notes (screen): [screen/state/width] · [observation] · [effect] → [fix] · [P0/P1/P2, defect or taste]
```

These five kinds of evidence are separate; one cannot substitute for another. Record a kind as not run or not applicable with its reason instead of claiming a pass from the other four.
