# Common base

The rules every screen keeps, whatever its direction. Read the whole file once before building and return to section 7 when you check.

## 1. What wins

1. What the person asking says now, then the project's approved work: tokens, screen definitions, design policy, then an approved `DESIGN.md`.
2. The owner's personal references.
3. This skill. A number here is a starting point, never a reason to change approved work.

Build only what the brief and the project's documents ask for. A reference never adds a feature, a control or copy. Ask what you do not know in one go: devices, widths, real copy and data. When nobody can answer, choose, go on and write the choice in the report.

## 2. The person in front of the screen

- **The newcomer test.** Someone who has never seen the product answers the screen's questions from the screen alone and knows what each control will do.
- **Few words.** Structure and names carry the meaning. Write names people use, never an internal ID, a field name or a code.
- **Natural copy.** Titles are short topic nouns; no translationese, slogans or stock AI phrases. Run the `corthex` skill's term check on Korean text when that skill is installed, by its absolute path with every path in single quotes.
- **Data.** For a product screen, use real values at their full length: the longest name, the largest number, the missing value. Never change a value or make one up. For a mockup or demo, use synthetic records shaped by the contract and label illustrative values where needed. Keep personal data and secrets out of mockups and demos. Calculate derived values, such as time left, from the supplied data and the brief’s reference time.
- **Widths.** Settle the desktop layout first, at 1440 px unless the brief names another width, then compose the others.
- **Content only.** No notes about production, sample data or how to operate a demo, and no state switcher the brief did not ask for. Nothing in the delivered files names the method, the skill, the model or a tool: not the visible text, comments, class names, metadata or file names. The report is the one place for that.

## 3. What reads first

- The largest text on the screen is the answer or the thing to do, not the product's name or the page's title. Its reason stands beside it: the value and the time that justify it.
- The next most urgent fact reads second. The rest steps back with thin lines, space and weight, not with more cards.
- Never put the key decision in a narrow side column.
- Before building a new design, choose one design experiment: the one thing to be read first and the one visual device that puts it forward. Write it in the working screen brief with the place where it will show, and look for it again in the final captures. In a controlled pair, use the compared axis as the one experiment. For a mockup, link the working brief from the candidate comparison record. When implementing an approved mockup, use its recorded experiment if it has one.

```text
Design experiment: Make the pending approval the first thing a reviewer reads.
Visible in: The pending approval screen's largest heading, above the Approve button and before the task list.
```

- Take out what makes a screen look machine-made unless this product needs it: a purple-to-blue gradient, glass and glow, the same rounded shadowed card for everything, a row of big number tiles, pastel pills everywhere, a coloured bar down a card's side, emoji as icons, decorative charts. Repeating one row so that items can be compared is not such a habit. The full list is in [craft-principles.md](craft-principles.md) section 6.

## 4. States and values

- When the state changes, the title, the recommendation and the next action change with it. Keep the frame in place so that it is still the same screen.
- Give each state its own word and its own shape or mark. Colour only supports them: the screen still reads in greyscale.
- **A missing value is not a number.** Never draw "not read", "does not apply" or "not subscribed" as 0%, 100%, an empty bar or a healthy state. Say what is missing in the place of the value.

| State of a value | Show |
| --- | --- |
| Current | The value, its unit, what it measures, and when it was read |
| Near its threshold | The same, with the brief's own word for it and the time that matters |
| At its threshold | What stopped, when it returns and what to do until then |
| Out of date | The last value marked as old, with the time it was read |
| Expired | No value: what expired and that a new one has not arrived |
| Never read | That it was never read, apart from "expired" |
| Does not apply | That it is not part of this item, quieter than a problem |
| Loading | The loaded layout, held still, with the region marked busy |
| Everything failed | What failed and one way on. No earlier recommendation, and no earlier value without its time |

- Never recommend from a value that is expired or was never read. An old value may support a recommendation only when the screen says it is old.
- Bars that are compared share one scale and one starting line, and each has its number beside it. Say whether a number is used or left. Right-align numbers in tabular figures and keep one date format.
- Where times were read differ between items, give each item its own.

## 5. Small widths and Korean text

- At phone width recompose, do not shrink: the answer and its reason first, then the urgent fact, then the rest. Turn columns of facts into a "name – value" list. Three cells never wrap as two and one.
- Korean text breaks only at spaces, and a number stays with its unit.
- Text is at least 13 px, body text 16 px. Contrast is at least 4.5:1 for text, and 3:1 for large text, control borders and graphics that carry meaning. Targets are at least 24 px, 44 px where a finger uses them.
- Start from these lines:

```css
[hidden]:not([hidden="until-found"]) { display: none !important; }
body { word-break: keep-all; overflow-wrap: break-word; }
h1, h2, h3 { text-wrap: balance; }
p, li, dd { text-wrap: pretty; }
.num { white-space: nowrap; font-variant-numeric: tabular-nums; }
:focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) {
  *, ::before, ::after {
    transition-property: opacity, color, background-color, border-color !important;
  }
}
```

## 6. Motion

Work screens barely move. Animate only an answer to the person's action or a change of state, only `transform` and `opacity`, for up to 300 ms. No entrance effects unless already approved. Under reduced motion, remove movement and size changes in each part’s keyframes. Keep opacity and colour changes, and hold skeletons still.

## 7. Check

1. **Capture.** Every state in the brief at the widest width, and the main state at every width, first screen and full length on the phone. Use the project’s widths, or 390, 768 and 1440 plus 320 for reflow. Wait until the screen has settled. Keep captures and check scripts out of the delivered files.
2. **Measure.** Run `scripts/page-check.js` at each width and state. Fix every error; fix a warning or write its reason. [checklist.md](checklist.md) explains the check names and the checks by hand: Tab order, visible focus, reduced motion.
3. **Compare with the data.** Read every number, unit, date and bar in the captures against the source.
4. **Look.** Open the captures yourself. Say what reads first, whether the design experiment is where the brief says, and what is weakest.
5. **Fix the largest finding at least once**, capture the same width and state again, and compare before and after.
6. **Detector, once, at the end.** Run Impeccable `detect` 4.13.16, offline, with the command in [tools.md](tools.md#default-ai-pattern-detector), when that version is installed and approved. Otherwise write "detector not run" with the reason and look for the same habits by eye. Do not install it for this. No findings does not mean that the screen looks good.
7. **`DESIGN.md`.** Keep the rules settled before building and follow [the proposal and approval process](project-rules.md#5-building) for the root file: what each token is for, the meaning of each state's word, mark and colour, the number and date formats, and the narrow-width rule. Mark it as a proposal until the owner approves it. Never replace one you did not propose.

A **simulated user walk** is optional and never blocks: one agent gets a role and a goal, not the route, and six measures are recorded (goal completion, time, unnecessary clicks, backtracks, wrong presses, abandonment point). Run it only when asked, as `corthex-build`'s exploratory testing describes. Public part galleries such as 21st.dev are for looking only: make no account.

**Report**, in the file or place the brief names and otherwise in your answer: what was made and for whom, the design experiment and the capture where it shows, the references read and not read, the choices you made alone, check results as numbers, the largest finding before and after, the state of `DESIGN.md`, and what was not measured. Write "not measured", never "passed", for what you did not run. [checklist.md](checklist.md) section 3 has the long form.

### One script for captures and measurements

For Node with `playwright-core`. Save it outside the delivered files, put in the brief's widths and run `node shots.mjs <address> <path to page-check.js> <output folder> [state ...]`. Use an offline `file:///…` address for a local page and resources you trust. A state is what follows `#` in it. For a staging screen, use the browser checks in [checklist.md](checklist.md#2-running-the-scripts).

```js
import { createRequire } from "node:module";
import { mkdirSync, readFileSync } from "node:fs";
const SIZES = [[1440, 900], [768, 1024], [390, 844], [320, 740]];   // replace with the brief's widths
const [address, checkPath, out, ...states] = process.argv.slice(2);
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_CORE || "playwright-core");
const check = readFileSync(checkPath, "utf8");
mkdirSync(out, { recursive: true });
const home = new URL(address);
if (home.protocol !== "file:" || home.host) throw new Error("Expected a local file address");
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
for (const state of ["", ...states]) for (const [width, height] of SIZES) {
  const context = await browser.newContext({
    viewport: { width, height }, reducedMotion: "no-preference", offline: true, serviceWorkers: "block",
  });
  const errors = [], outside = [];
  await context.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.protocol === home.protocol && url.host === home.host) return route.continue();
    outside.push(url.origin);
    return route.abort();
  });
  await context.routeWebSocket("**/*", (socket) => {
    outside.push(new URL(socket.url()).origin);
    return socket.close();
  });
  const page = await context.newPage();
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(address + (state && "#" + state));
  await page.waitForTimeout(1000);
  const name = `${out}/${state || "main"}-${width}`;
  await page.screenshot({ path: `${name}.png` });
  if (width < 600) await page.screenshot({ path: `${name}-full.png`, fullPage: true });
  const report = await page.evaluate(check);
  console.log(name, report.pass ? "pass" : "FAIL", JSON.stringify(report.counts), { errors, outside });
  for (const issue of report.issues) if (issue.level !== "info") console.log("  ", issue.level, issue.check, issue.msg, issue.where);
  await context.close();
}
await browser.close();
```
