# Writing DESIGN.md

`DESIGN.md` holds the values and the reasons that every screen follows. Use the root of a project when its rules call for a proposal there, or keep a standalone working file beside the brief. If the project declines or defers a root file, keep the working rules in the brief. It is written before the first markup and changed before the markup changes. The format is [Google's DESIGN.md](https://github.com/google-labs-code/design.md) (Apache-2.0, alpha; read at CLI 0.5.0): tokens in YAML, reasons in Markdown. The state table, the part specifications and the checks below are this skill's additions, which the format allows as prose.

When the project has approved tokens or a design policy, `DESIGN.md` links to them and does not repeat or change their values. [project-rules.md](project-rules.md) section 3 says which file wins, and section 5 how a proposal is approved.

## 1. Order of writing

1. **Overview**: the purpose sentence, the scene of use, the dials, what leads the screen.
2. **State table** (section 3). It comes before colours, because it decides how many colours there are.
3. **Colours** by role, then the contrast of each pair that is used.
4. **Type and spacing**: count the kinds of text in the inventory, then give them three or four sizes.
5. **Parts**: the leading part, the repeated part, then the rest.
6. **Layout** and the narrow-width rules.
7. **Motion**, or the line "no motion" with its reason.
8. **Words and formats**.
9. **Do and do not**, only what someone is likely to get wrong here.

Write only what the inventory needs. Each token and each part is used at least once.

## 2. Template

Replace everything in square brackets. Section names follow the format's own order, which differs from the order of writing.

````markdown
---
version: alpha
name: [product or screen]
description: [one line]
colors:
  ground: "[#…]"
  ink: "[#…]"
  ink-quiet: "[#…]"
  line: "[#…]"
  accent: "[#…]"
  state-near: "[#…]"
  state-stopped: "[#…]"
  state-unknown: "[#…]"
typography:
  lead: { fontFamily: "[font]", fontSize: [px], fontWeight: [n], lineHeight: [n] }
  value: { fontFamily: "[font]", fontSize: [px], fontWeight: [n], lineHeight: [n] }
  body: { fontFamily: "[font]", fontSize: 16px, fontWeight: 400, lineHeight: 1.6 }
  small: { fontFamily: "[font]", fontSize: [px], fontWeight: 400, lineHeight: 1.5 }
spacing: { xs: 4px, sm: 8px, md: 16px, lg: 24px, xl: 48px }
rounded: { sm: [px] }
motion:
  change: { duration: [ms], timingFunction: "cubic-bezier(0.23, 1, 0.32, 1)" }
components:
  [leading-part]: { typography: "{typography.lead}", textColor: "{colors.ink}" }
  [repeated-part]: { typography: "{typography.body}", textColor: "{colors.ink}", padding: "{spacing.md}" }
---

> Proposal, [date]. Not approved yet.

## Overview
[Purpose sentence. Scene: who, where, in what light. Dials: variance, motion, density.]
Design experiment: [the first thing] is put forward by [one device], the rule of [part]. Visible in: [region], in [states].

## Colors
[Role by role: what it is for, what it is never for. Contrast of each pair: text on ground, ratio.]

### States
[The state table]

## Typography
[Which size is for what. Numbers: tabular figures, alignment.]

## Layout
[Regions in order. Widths and what changes at each. The narrow rule.]

## Motion & Micro-interaction
[What moves, when, why. Or: no motion, because …]

## Voice & Content Strategy
[State words, date and time format, units, "used" or "left", what is never shown.]

## Components
[One specification for each part]

## Do's and Don'ts
[Only what is likely to go wrong in this product]
````

## 3. The state table

One row for every state in the data, plus the states of the whole screen.

| State | When | Word on the screen | Mark | Colour role | Value shown | Next thing to do |
| --- | --- | --- | --- | --- | --- | --- |
| Current | [read within the brief's time] | [none, or the reading time] | none | ink | Value, unit, time of reading | Nothing |
| Near | [the brief's limits] | [the brief's word] | triangle | state-near | The same | [what helps before it stops] |
| Stopped | [the brief's limit reached] | [the brief's word] | filled square | state-stopped | The value as it is, and when it returns | [what to do until then] |
| Old | [read longer ago than the brief allows] | [old, with the time] | clock | state-unknown | The last value, marked | [read again] |
| Expired | [its period is over] | [no new value yet] | broken circle | state-unknown, because … | No number | [read again] |
| Never read | [no value has ever come] | [never read] | empty circle | state-unknown, because … | No number | [connect or read] |
| Does not apply | [not part of this item] | [not subscribed, none] | dash | ink-quiet | No number | Nothing, or how to add it |
| Loading | | [reading] | skeleton | line | The layout, still | Wait |
| All failed | | [what failed] | cross | state-stopped, because … | No earlier recommendation | [one way on] |

Then test the table:

- **Two rows with one word or one mark** are one state to the reader. Change one of them.
- **Two rows with one colour** need "because …" in the row. "Both mean that the value cannot be trusted" is a reason. "Both are orange" is not.
- **Different next actions with one colour**: give them different colours.
- **Cover the colour column.** The remaining columns still tell all the rows apart.
- **Read only the last column.** Each entry is something the reader can do, or an honest "nothing".

## 4. A part's specification

```text
Part: [name in the product's words]
Job: [one sentence] · serves question: [n]
Contents, in order: [piece → token → alignment]
States: [from the state table; what changes in each, what stays in place]
Narrow form: [order, which pieces become "name – value" lines]
Holds: [longest real value] · when missing: [words in place of the value]
Never: [the mistake that is likely here]
```

- Name every piece that a person sees. "A row with the usual information" is not a specification.
- The repeated part states where its numbers stand, so that they line up from row to row in every state, also in the rows without a number.
- The leading part uses the largest text size, and no other part uses it.

## 5. Searching for values outside the rules

Save this outside the delivered files and run `node outside.mjs index.html`, with any separate style sheets after it.

```js
import { readFileSync } from "node:fs";
const blank = (text) => text.replace(/[^\n]/g, " ");
const defined = new Map(), used = new Map();
for (const file of process.argv.slice(2)) {
  let text = readFileSync(file, "utf8");
  if (/\.html?$/.test(file)) {           // keep the style blocks and style attributes, and the line numbers
    let kept = "", end = 0;
    for (const part of text.matchAll(/<style[^>]*>([\s\S]*?)<\/style>|\sstyle="([^"]*)"/g)) {
      const body = part[1] ?? part[2], start = part.index + part[0].indexOf(body);
      kept += blank(text.slice(end, start)) + body + ";"; end = start + body.length;
    }
    text = kept + blank(text.slice(end));
  }
  text = text.replace(/\/\*[\s\S]*?\*\//g, blank);
  for (const [, name] of text.matchAll(/var\(\s*(--[\w-]+)/g)) used.set(name, file);
  for (const [, name, value] of text.matchAll(/(--[\w-]+)\s*:\s*([^;}]+)/g)) if (!defined.has(name)) defined.set(name, value.trim());
  text.replace(/--[\w-]+\s*:[^;}]*/g, blank).split("\n").forEach((line, index) => {
    if (/@(media|container)/.test(line)) return;
    for (const [raw] of line.matchAll(/#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|oklch|oklab|lab|lch)\([^)]*\)|(?<![\w.-])\d*\.?\d+(?:px|rem|em|ms|s)\b/gi))
      if (!/^(?:0|[12]px)/.test(raw)) console.log(`${file}:${index + 1} value outside the rules: ${raw}`);
  });
}
for (const [name, file] of used) if (!defined.has(name)) console.log(`${file} used but not defined: ${name}`);
for (const name of defined.keys()) if (!used.has(name)) console.log(`defined but not used: ${name}`);
const states = [...defined].filter(([name]) => name.includes("state"));
states.forEach(([a, value], i) => states.slice(i + 1).forEach(([b, other]) => { if (value === other) console.log(`same value: ${a} and ${b}`); }));
console.log(`${defined.size} variables`);
```

It reads text only. It does not see values set by a script, named colours such as `red`, or whether the right token was used in the right place: the table in step 5 of [the skill](../SKILL.md) covers that. A custom property that a page sets for one item, such as the length of a bar, is data and not a token.

## 6. What a lint cannot say

The format's command-line tool checks broken references, missing sections and the contrast of the pairs it knows. In a trial on 2026-12-19 it passed a file that gave "expired" and "waiting" one colour, and the reviewer of the screen marked its states down for that ([sources.md](sources.md) section 3). A clean result never answers these questions:

- Do two states that ask for different actions look different?
- Does the leading part lead?
- Is the number the one that the question asks for?
- Is the screen right for the place where it is used?

Run the tool only where the project installed and approved it ([tools.md](tools.md) section 2).

## 7. Changing the rules

For a change to approved work, first follow the [approval procedure](project-rules.md#5-building), showing the old value, proposed value and reason. Use the design policy and token resolver when those hold the rule. Follow the steps below for a working proposal, or after the applicable approval.

1. Change the working rules or the approved source, with the reason beside the value.
2. Change the part, then look at every state of it.
3. Change the screens that use it, and search again.

Record the change and its approval status in the report.
