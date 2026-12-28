# Targets

Where a diagram will be shown decides which Mermaid it meets. The facts below were measured on 2026-11-20; measure again when a target behaves differently.

Use this reference when repository source must stay in Mermaid. Generate images from JSON for reader-facing copies.

## 1. Mermaid versions

| Target | Mermaid | How it was measured | Not verified |
| --- | --- | --- | --- |
| Notion, a code block whose language is Mermaid | 12.1.0 | The version string in the Mermaid script that Notion's web app loads | Whether a frontmatter `look` applies, and which theme Notion uses in dark mode; see section 5 for what was checked |
| GitHub, a `mermaid` fence in Markdown, issues and pull requests | 12.3.0 | The version string in the script of GitHub's diagram viewer | Whether it honours frontmatter `config` |
| A page you publish, such as an artifact | The version the page loads | Pin an exact version in the script's address | |

- To measure a target again, draw a block that holds only `info`; Mermaid draws its own version, such as `v12.1.0`.
- Use no syntax newer than the oldest target that will show the source. `@{ shape: ... }` needs 11.3, line IDs and classes need 11.10; both targets above have them. Read the release notes before using anything added after 12.1 in a diagram that Notion shows.
- Mermaid also wraps text, and lays out, differently from version to version: render in the target, or in the target's version, before you call a diagram done.

### Routing settings

Use an explicit flowchart curve setting; do not rely on a target's default.

```text
---
config:
  flowchart:
    curve: step
    wrappingWidth: 240
---
flowchart LR
```

`step`, `stepBefore` and `stepAfter` request orthogonal interpolations; `linear` joins points with straight segments and is suitable for a single aligned route. Linear does **not** guarantee horizontal/vertical segments. The source lint rejects an absent or curved setting and curved edge-level overrides. If the target uses a directive instead of frontmatter, use `%%{init: {"flowchart": {"curve": "step"}}}%%`. Do not let a `linkStyle ... interpolate` or edge property override it with a curve.

For a supported target, try `layout: elk` under the frontmatter's `config`, alongside `flowchart` with `curve: linear`, and render it. Native ELK Layered has orthogonal edge routing (`org.eclipse.elk.edgeRouting = ORTHOGONAL`), but Mermaid does not necessarily expose this ELK option, and the rendered paths can still contain rounded corners, line hops, diagonal segments, crossings or overlaid labels. Check the paths, not the layout name. See the primary documentation for [Mermaid curve settings](https://mermaid.js.org/syntax/flowchart.html#styling-line-curves), [Mermaid layouts](https://mermaid.js.org/config/layouts.html) and [ELK Layered](https://eclipse.dev/elk/reference/algorithms/org-eclipse-elk-layered.html) (read 2026-12-09).

When the rendered labels sit on rather than above the arrows, role chips are stripped, or the lines cannot be aligned and separated, generate fixed SVG with the matching script in [the drawing step](../SKILL.md#2-draw-by-the-grammar). Keep the meaning of each relationship. Generate fixed SVG for the system context form and narrated focus frames.

## 2. Limits found in Mermaid 12.1 and 12.3

| Limit | What to do |
| --- | --- |
| `id@{ ... }:::class` does not parse | Put the class on a `class` line; the lint reports this as G0 |
| A Markdown string, a label in backticks, inside `@{ label: ... }` shows its backticks; the bracket form renders it | Do not use Markdown strings `[default]`; use `<br/>` for a line break |
| No double-bordered box | `fr-rect` stands in for the LLM; D2 draws the double border |
| No built-in legend | A legend `subgraph`, as [grammar.md](grammar.md) shows |
| A dark theme turns default text light but keeps a fixed fill | Set `color` in every class that sets `fill` |
| `linkStyle` counts lines by position | Give lines IDs and classes |

## 3. Korean line breaks

- With the default settings, Mermaid 12.1 broke Korean labels at about 115 px, roughly six syllables with their spaces, and sometimes inside a word even where a space was near: "출처 페이지 적중" came out as "출처 페이지 적" and "중". English labels broke only at spaces.
- Keep each line of a Korean label to about six syllables, and break longer labels with `<br/>` between words. Each line must be clearly short: "문서 참조 단서가<br/>있는 질문인가?" still broke inside its first line.
- Add `wrappingWidth: 240` to the frontmatter as a second safeguard:

  ```text
  ---
  config:
    flowchart:
      wrappingWidth: 240
      curve: step
  ---
  ```

  Mermaid 12.1 then kept "문서 참조 단서가 있는 질문인가?" on one line, and so did Notion in the maintainer's check on 2026-11-20. Whether GitHub honours it is not verified. The same source often goes to both, so the lint measures against 120 px whatever the frontmatter says; pass `--wrap 240` for a diagram shown only in Notion.
- The lint's G6 estimates a line's width at 16 px for each Korean, Japanese or Chinese character, 8.5 px for other characters and 4 px for a space, and warns above the limit minus 5 px.

## 4. Dark mode

- Rendered in Mermaid 12.3's dark theme: fills set in a class stay light, and text with its colour set stays dark on them. The orange and blue lines and the red key border stay clear; the grey borders of the process, grading and not-in-the-source boxes fade.
- Check a diagram with colours that matter in both themes. In Notion the theme used in dark mode is not verified.

## 5. Notion

- Put the Mermaid code in a code block with the language set to Mermaid. The block can show the code, the diagram or both. Copy the code from the repository file unchanged.
- Notion shows the diagram from the source each time, so a fix in the source needs only the block replaced.
- In the maintainer's check on 2026-11-20, Notion drew a frontmatter `flowchart.wrappingWidth` and the theme of a `%%{init}%%` directive as the library does, but ignored a theme set in the frontmatter. Set colours in classes, as the grammar does, and never rely on a theme.
- A concept figure ([concept.md](concept.md)) goes into Notion as a PNG rendered at scale 2, with its spec and SVG kept next to the document.
- A system context map and its focus frames ([forms.md](forms.md), [stepped.md](stepped.md)) use the same fixed SVG source for slide stills, GitHub and PNGs in Notion.
- A stepped figure ([stepped.md](stepped.md)) goes into Notion as a sheet PNG rendered at scale 2, or into GitHub as individual SVG steps. Keep the JSON spec beside the document; interactive HTML is deferred.
- For a figure that must look the same in every theme and in exports, such as a study page's main figure, also attach an image rendered locally at twice the size (scale 2), and keep the source block beside it.

## 6. Images

- Render the checked SVG on the user's machine at scale 2. Keep its JSON beside the image. For a source-only Mermaid flow, use a local Mermaid renderer to inspect the target output.
- **D2 with the TALA layout** draws every shape of the grammar exactly, including the LLM's double border, and adds a legend titled "Legend". TALA became open source, under MPL-2.0, in D2 v0.9.0. Use it only when the user has `d2` installed, from a path they gave or an absolute folder on PATH. Its default font has no Korean, so pass a Korean font file: `d2 --layout tala --font-regular '<regular .ttf>' --font-bold '<bold .ttf>' '<in.d2>' '<out.svg>'`. A test on 2026-11-20 used a build of the source that reports itself as v0.8.1-HEAD.
- **Graphviz** measures Korean text too narrow: labels ran out of their boxes and branch labels overlapped. Do not use it for Korean labels.

### Check the render, not just the config

Export the actual SVG locally and run `diagram-check.py --require-check -- '<rendered.svg>'` using the absolute script path. Run it on every frame. The lint checks plain lines, polylines, and paths with absolute or relative M/L/H/V/Z commands and axis-aligned transforms. Between two straight orthogonal segments it also accepts a tangent Q or quarter-circle A with radius up to 14 px. It restores the square corner for crossing checks. R2 covers unsupported curves, gaps and diagonals. R3 covers box and text intersections, R4 covers edge intersections and shared tracks, and R1 with `--require-check` rejects unmeasured geometry. The Mermaid source check G13 covers the explicit routing choice.

In linked SVGs, R4 reports an error when a later opaque rectangle, circle or ellipse covers a label's ink bounds by more than 1 px on both axes. For measured single-line text with a known font size and supported baseline, it keeps the measured advance and estimates the ink across the line. Other measured labels use the full measured box. Text with zero opacity or with neither a visible fill nor a visible stroke is skipped. If two labeled cards partly overlap and the smaller has at least one quarter of the larger's area, R4 warns while both labels are visible. This lets badges, tabs and other intentional overlays pass the check.

For SVG that needs measured geometry, use `data-diagram-edge="true"` on connectors, `data-diagram-box="x1 y1 x2 y2"` on nonrectangular node shapes (bounds in the element's own coordinates), and `data-diagram-decoration="true"` on backgrounds, group outlines or other nonconnector ornaments. Plain rects and single-line text are checked without metadata. The lint warns when marker size scales with stroke width (R5). Text width is estimated, and the lint cannot infer arbitrary CSS geometry, clipping or unknown transformed/multi-span text.

Mermaid may use stroke-scaled markers in its own SVG. If R5 identifies one, inspect the head at the final viewing size. Keep the render if its tips and spacing are clear, and record why the advisory warning remains. Generate fixed SVG if a scaled head obstructs a connector or box.

For an on-line pill, place `data-diagram-label-for="<connector id>"` on a rect with opaque fill or on a group holding that rect and its text. Draw it above the connector in paint order and keep the text inside the backing. Reserve at least 10 px of visible straight line on each side. Mark endpoint circles with `data-diagram-port-for="<connector id>"` and arrowhead paths, polygons or polylines with `data-diagram-arrow-for="<connector id>"`. R6 checks the backing, the endpoint references and contact with unrelated geometry. R7 checks that each arrowhead's tip meets its connector terminal and that the head enters no node by more than 1 px. Small unmarked shapes that resemble arrowheads get an R7 warning.

Stylesheets make the geometry unchecked (R1), except the fixed SVG generator's embedded WOFF2 font rule. For a stylesheet-dependent browser render, capture an inspection-only SVG of the **actual rendered geometry** without the stylesheet. Use the browser's computed connector coordinates, path commands, transforms relative to the SVG and stroke widths. Record each text label and unfamiliar node outline with `getBBox()` as `data-diagram-box="x1 y1 x2 y2"` in the element's local coordinates, and keep each label's computed `font-size` in pixels and `dominant-baseline`. Lint the measured snapshot and verify any remaining unsupported geometry in the browser.

Open the PNG at its intended viewing size. Check orthogonal routes, spacing, clear labels, legible chips and unclipped glyphs. In a stepped presentation inspect the intermediate frames and recap too.


## 7. Tools for editing by hand

Use these only when a person wants to move boxes by hand, and ask before one sends the diagram away from the user's machine:

| Tool | What it does | Where the diagram goes |
| --- | --- | --- |
| draw.io's MCP server (`@drawio/mcp`, Apache-2.0) | Turns Mermaid into an editable `.drawio` file | The tool server runs locally; opening the diagram in draw.io's own app server sends it out |
| Excalidraw's MCP server | Draws a hand-drawn style whiteboard | A remote server, so the diagram leaves the machine |
| Miro, through its MCP server | The project's board, as stage `domain` sets it up in `corthex-discover` | The user's Miro account |
| Kroki | One API that renders many diagram languages | The public kroki.io receives the source; use only a server the user runs |

None of these checks the grammar. Bring the result back to the Mermaid source, which stays the source.
