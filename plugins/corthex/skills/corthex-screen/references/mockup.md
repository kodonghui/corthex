# Mockup (`mockup`)

| Slot | This stage |
| --- | --- |
| Inputs | Domain design and glossary (CTX, TERM), product brief, requirements (REQ), policy definition (POL), user flows (FL), functional spec (SPEC), schema (TBL), API contract (API), sitemap (SCR), and screen definitions (SCR states); brand assets, approved design contract, earlier votes, user references, any stage 0 reference mockups as reference material only, and the default base (IBM Carbon with the CORTHEX layer) |
| Outputs | Design tokens in the Design Tokens Community Group format (default `design/base.tokens.json` over IBM Carbon with the CORTHEX layer), chosen pressable mockups linked from screen definitions, [design policy](design-policy.md) baseline and approved taste rules, input/coverage and candidate records, direction evidence and votes when applicable |
| Human view | On a project on NEXUS, the stage's record, talk and checkpoint in NEXUS beside the design tool; the design tool by default Figma or Claude Design, as set in `human`. See [design-tools.md](design-tools.md) |
| Sync | Tokens are the shared language: the design tool and the code use the same token names. By default the token file is the source and the tool takes the tokens from it; when the design tool is the truth, export the tokens from it. In a Notion view, create the inline database first. Use one row per mockup or published token, and keep only the review outline below it. |
| Human checkpoints | The mockup checkpoint owner approves the design policy baseline before integration freeze. Record the direction before drawing more screens, using a response for one candidate or blind selection and a response for several. Obtain separate approval of its revision, token resolver and shared frame before development uses them. Each feature has its own mockup checkpoint. The first feature's approved tokens and frame hold for later features (`corthex` feature cycle) |
| Trace IDs | SCR IDs for mockups; token names for tokens |

## Rules for candidates

- For an open look on a representative screen, follow the `corthex-uxui` skill's reference procedure. One to three chosen originals yield one candidate each. Use the chosen original's visual values within the design contract. General references supply principles. Each direction needs more than a recolour of the same layout.
- Describe each candidate's construction method and its effect. For a user-requested test of one design preference, use existing variants as a controlled pair where only one method or design axis changes and other choices stay fixed.
- Hold scope, contract-shaped data, approved copy, interactions, states, widths, accessibility and render conditions fixed across candidates. Cite the existing direction for later screens and use the shared frame.
- A stage 0 reference mockup (the `corthex` skill's starting conversation reference) is a reference input. It counts as no approved direction, candidate, vote or checkpoint pass, even when the user said they liked it. Make the candidates anew from the contracts, and take no feature, field, copy or state from it into the expected set. The look the user picked may be the starting point of one candidate. The user has already seen every stage 0 direction, so record a break in the blinding for each candidate that starts from or resembles one.
- For multiple candidates, compare at actual size with quick switching and a neutral overview. Hide method, model and creator using stable labels. Record display order and any broken blinding. Keep required notices outside the blind view. The user chooses.
- Show each candidate in the states and at the widths that matter, and say which ones you showed.
- A mockup draws the screen as it will ship: its real copy at its real size, in each state. Techniques of promotional "faux UI", such as cutting text to a few words and grey bars or cropping windows past the edge, are for product demos, never for mockups.
- A mockup is something to press. Hand over the chosen one as a link that opens, with the interactions of its screen definition working: the panel opens and pushes or covers as defined, the picture zooms and moves, the long text overflows the way it will. A capture is a record of a mockup, never the mockup: a decision made on a capture decides nothing about what the screen does.
- Use the longest permitted values, edge cases and representative row counts derived from the contracts; use synthetic records and real approved UI copy, never personal data or secrets. Placeholder text hides overflow, cut text and scrolling.
- A mockup shown inside a frame says the device width it is laid out at, how it is scaled and how to see it larger. A phone-sized frame in a wide page is unreadable.

## Steps

1. Read and reconcile the brief through integration before generating anything, by [screen-inputs.md](screen-inputs.md). Build the expected fields, actions, flows, responses, routes and states from the sources first. Record each source's revision and any gap; do not infer a missing contract from a candidate.
2. Start from the default base: copy it into the project's `design` folder with `python3 '<absolute skill directory>/scripts/tokens.py' init -- '<project>/design'` (on Windows `py -3`), with every path in single quotes. When the project or the user names another base, skip this and record the decision. Never update a project with approved tokens merely because this skill's default changes; approve the diff for each layer before any update. Compare the copied layer with the shipped one without writing, e.g. `git diff --no-index -- '<project>/design/corthex' '<absolute skill directory>/assets/corthex'` (exit 1 means differences; use `carbon` for the other layer).
3. Read the design policy baseline approved before integration by [design-policy.md](design-policy.md): the base and token files, the accessibility floors, Korean typography, how each screen state is presented, the component list and the copy rules. The candidates then vary the look within it, and every candidate is held to the same floors. When the baseline was approved earlier, as in a later feature or a project whose screens were built before this stage, read it and list what this stage would change.
4. Keep each candidate's token changes in its own overlay. Use one resolver per candidate. Copy the shared resolver in `design/`. Add a named set for the overlay with its token file in `sources` and append its `#/sets/` reference to `resolutionOrder`. Use the candidate resolver in both CSS generation and the colour check until the checkpoint. Bring the selected values into the approved resolver at the checkpoint.
5. Link the working screen brief from the [candidate manifest](taste-log.md#candidate-manifest). Check the working screen brief and its enjoy line against each candidate's render. Give pages tokens as CSS custom properties with `python3 '<absolute skill directory>/scripts/tokens.py' css -- '<project>/design/tokens.resolver.json'`. For dark mode use `python3 '<absolute skill directory>/scripts/tokens.py' css --input theme=dark -- '<project>/design/tokens.resolver.json'`. Use the candidate resolver path for candidate renders. Run [numerical and anti-slop checks](design-review.md) on each candidate. Record models, timings and unmeasured work.
6. Film and check at most three finalists by [design-review.md](design-review.md). Use the `corthex-uxui` reference procedure for the response to each checked revision. For one candidate, record the response and omit the ballot. For multiple candidates obtain a blind choice, record actual votes and the candidate manifest by [taste-log.md](taste-log.md), then reveal the methods. A tie or unanswered response leaves the direction open. A change that could affect the choice needs a fresh review of the revised candidate. For an unchanged approved direction cite its decision and still check the mockup.
7. For light, dark, high-contrast or other modes, put each mode's tokens in a file of its own and list the files in a resolver document (see Modes below).
8. Apply the chosen direction to the remaining screens, build every applicable scene and repeat the numerical and anti-slop checks; film the chosen direction at its final revision. Before showing the mockup, run the `corthex-uxui` skill's `scripts/interaction-check.py` on its link with the interaction plan the built screen will be held to. Have someone who did not make the screen use it by hand; say what they pressed, at which widths, and what does not work yet.
9. Before showing a mockup or handing it to development, find colours with no token. Run `python3 '<absolute skill directory>/scripts/tokens.py' check -- '<project>/design/tokens.resolver.json' '<file or folder>'` with the candidate resolver path during review and the approved resolver path for handoff. It lists each colour with its place and nearest token across all mode combinations. It reads hex, `rgb()`, `hsl()` and CSS colour names in properties that take a colour, custom properties and gradients included, skipping comments and text between HTML tags. It reports `oklch()`, `lab()`, `lch()`, `hwb()` and `color()` as colours it cannot compare. It cannot see computed colours, colours in images, or a colour name outside a colour property. Inspect declarations and the render for the right token name. A file it cannot read as UTF-8 fails the check until converted or left out with its reason.
10. Carry approved taste rules into the design policy with their decision. Link selected mockups, the direction decision and coverage evidence from the screen definitions. Put the reference check results and record ID in the checkpoint, and show where and in which state the enjoy line's moment appears on the chosen render. At that checkpoint, freeze the chosen revision, tokens, resolver/modes, shared frame and interaction plan. No failed contract check or missing approval is cleared by a vote or response. For repository HTML on NEXUS, name the page or folder in stage `mockup`'s `page` setting in `.corthex/project.json`. The text is sent under the existing authorization. Keep private data out. The `source` still names the token file.

Before requesting the freeze, verify the pressable links and selected revision, complete all required contract/coverage rows and token modes, resolve blocking numerical, reproduced Floor and captured interaction defects, and record outstanding non-blocking findings and any explicitly approved exceptions. If an input was allowed to be absent or a check could not run, name the unverified scope; don't claim that it passed. The user's direction choice is not permission to bypass a requirement. The checkpoint approves the exact handoff; until then no task building the dependent screen starts; backend and independent shell work may overlap under the integration and WBS checkpoints.

## Checks

- Every mockup uses token names, not one-off values. `tokens.py check` finds no colour outside the tokens, or each one left has a reason on its line in a comment that starts with `off-token:`, such as a partner's logo colour or an ID in a script that looks like a colour, such as `'#bad'`.
- The token file follows the format: groups are objects without `$value`, tokens have `$value` and a `$type`.
- Every token has one value. Each mode's values are in that mode's file, and the resolver document lists every token file.
- The chosen direction and the user's words are recorded.
- The design policy has an approved baseline from before integration freeze, and the approved taste rules with their decisions. Every component the screen definitions name is in its component list, or was added with a decision.
- The input inventory covers the brief through integration (including explicit skipped or inapplicable inputs), each applicable expected field/action/transition/response/state/route is reconciled against the rendered candidate and chosen mockup with coverage evidence, and no failed or not-run row is called a pass. Report separate counts of active screen types, routes, states and API operations.
- Save candidate labels, revisions and the user's exact response. Where there is a ballot, record only shown alternatives, the actual choice and its reason. The checkpoint and usage checks provide their own evidence.
- The three check layers' results and limits are separate, and the final selected render and token revision match the recorded decision. Each shown candidate has its required checks reported.
- The chosen mockup opens from a link and its interactions work, or the report names each one that does not; it uses real approved copy and synthetic contract-shaped records with the longest permitted values.
- For each local mockup link check the file exists, then open its exact URL or file with the development/staging interaction check and record the result. For a tool link, open the exact approved view or dated export and record whether it opened. Never claim a missing or inaccessible link passed. A capture alone is not the handoff.

## Default base: IBM Carbon

A project starts from IBM Carbon's design tokens, unchanged, with a thin CORTHEX layer over them. `tokens.py init` copies three layers into the `design` folder; a later layer wins over an earlier one for the same token name, and in `tokens.py css` for the same CSS name, such as a project's `text.primary` over Carbon's `text-primary`. Within one layer or mode, a later file in its list wins the same way. The output names each token it left out this way.

| Layer | Files in `design/` | What it holds | Who changes it |
| --- | --- | --- | --- |
| Carbon | `carbon/`: `colors.tokens.json`, `layout.tokens.json` and `themes/<theme>/` | The colour palette, spacing, sizes and radius scale, and the theme tokens such as `background`, `layer-01`, `text-primary`, `support-success` and the AI tokens | Nobody. A new Carbon version comes with a new version of this skill; after approval, `init --update-layer carbon` refreshes just its copies and lists copied files the new version no longer has |
| CORTHEX | `corthex/`: `base.tokens.json`, `light.tokens.json` and `dark.tokens.json` | Rounded corners, fonts and type styles, the colours of AI proposals, stage states and event-storming stickies, using Carbon aliases where applicable | This skill, by a decision |
| Project | `base.tokens.json` | The project's own tokens. A token here replaces a Carbon or CORTHEX token of the same name in every mode | The project |

- **Themes.** The light mode uses Carbon's Gray 10 theme and the dark mode Gray 100. `init --light` and `--dark` choose among `white`, `g10`, `g90` and `g100`, and each mode takes the CORTHEX layer's light file with `white` or `g10` and its dark file with `g90` or `g100`; running `init` again keeps the themes chosen before unless they are given again. To give a token of the project's own a value per mode, add the project's mode file at the end of that mode's list in `tokens.resolver.json`. Once the resolver is no longer the one `init` wrote, `init` keeps it and says so, and writes nothing and fails when `--light` or `--dark` is given; change its theme lists by hand. A project that had its own resolver before keeps it too: add the `carbon` and `corthex` sets and the theme lists to it, in the order `init` writes them: `carbon`, `corthex`, the theme, then the project's `base`.
- **Earlier frozen layers.** Plain `init` recognizes the original CORTHEX base shipped in 0.15.0 through 0.22.0 by its file hash and keeps it, including on a theme-only change. For the current and that earlier CORTHEX base, comparison normalizes CRLF to LF and removes a leading UTF-8 BOM without rewriting either copy. It reports that the older layer was kept. Unknown differences still make plain `init` write nothing. Do not use `--update` merely to get past that check: it replaces both copied layers and would change previously approved typography/radii. On an initialized project, `init --update-layer carbon` leaves the entire CORTHEX layer intact, including local edits; `init --update-layer corthex` migrates only that layer, after its own diff and approval. Neither validates the kept layer: the script reports missing files relative to the current shipped layer but never copies them into the unselected layer. Neither may be combined with `--light` or `--dark`; choose approved themes separately. Use `--update` only when both layers' changes were approved. For an independently approved theme-only change to a project with a locally edited CORTHEX layer, check its base and mode files are approved, including any listed conflicts, and edit only the resolver's theme context list to select the already copied Carbon theme and matching CORTHEX light/dark file, preserving all project overrides. Resolve and check the modes afterwards, including compatibility with the kept layer after a refresh.
- **Rounded corners.** Use `corthex.radius.box` (8 px, a Carbon alias), `corthex.radius.panel` (12 px, a CORTHEX value) and `corthex.radius.pill` for tags. The 12 px panel radius is a proposed design default, not a Carbon scale value.
- **Type.** For new projects, `corthex.font-family.sans` starts with Pretendard Variable and Pretendard, then IBM Plex Sans KR and system fonts; mono remains IBM Plex Mono. Body 16 px at a 16 px root, line height 1.5–1.6 and letter spacing 0; compact rows can use 14 px, labels/helpers/small code 13 px. Code styles retain Carbon's monospace tracking and line-height ratios for technical text; the body settings are not code styles. Headings retain Carbon's spacing and sizes: use `heading-03` (20 px) or larger in the CORTHEX type group for section titles above 16 px body text; `heading-02` (16 px semibold) for subheadings distinguished by weight, and `heading-01` (14 px) only with 14 px compact body. These defaults are grounded in [KRDS typography](https://www.krds.go.kr/html/site/style/style_03.html) and [W3C Korean layout requirements](https://www.w3.org/TR/klreq/), not an accessibility standard or a vote result. Pretendard uses [SIL OFL 1.1](https://github.com/orioncactus/pretendard/blob/main/LICENSE): if distributing font files, pin the version, include copyright/license, and follow reserved-name terms; never sell the font on its own. This skill ships token names, not font files. Load a licensed local copy, not an unapproved CDN; record what actually rendered, including fallback.
- Keep Carbon's palette, spacing, themes, hashes and tokens.py pipeline. The Korean layer can improve fit without replacing the foundation, but its maintenance and compatibility cost can grow and typography alone may not improve a layout. Reconsider the base only after repeated controlled preference evidence ([taste-log.md](taste-log.md)); a different design system is a separate approval, not a consequence of the new layer.
- **AI proposals, stages and stickies.** `corthex.ai` marks what the AI proposed and a person has not accepted. `corthex.stage` gives the colours of done, in progress, not started and skipped, always beside a word or an icon, never alone. `corthex.sticky` gives one colour to each element of the event-storming legend of stage `domain`, with `corthex.sticky.text` readable on all of them.
- **License.** Carbon's token files are Apache-2.0, Copyright 2015 IBM Corp. Keep `carbon/LICENSE` and `carbon/source.json` with the copies: `source.json` names each package, its version, its download address, its integrity hash, its Git commit and each file's SHA-256. `python3 '<absolute skill directory>/scripts/tokens.py' verify -- '<project>/design/carbon'` compares a copy with it.

## Modes

Modes, such as light, dark and high contrast, follow the Design Tokens Resolver Module 2025.10. Never put several modes' values inside one token's `$value`. Keep the tokens every mode shares in the base file, put the tokens that change in one file per mode under the same names, and choose between them with a resolver document, by default `design/tokens.resolver.json`:

```json
{
  "$schema": "https://www.designtokens.org/schemas/2025.10/resolver.json",
  "version": "2025.10",
  "sets": {
    "base": { "sources": [{ "$ref": "base.tokens.json" }] }
  },
  "modifiers": {
    "theme": {
      "contexts": {
        "light": [{ "$ref": "theme/light.tokens.json" }],
        "dark": [{ "$ref": "theme/dark.tokens.json" }]
      },
      "default": "light"
    }
  },
  "resolutionOrder": [{ "$ref": "#/sets/base" }, { "$ref": "#/modifiers/theme" }]
}
```

Paths in `$ref` are relative to the resolver document. Later entries in `resolutionOrder` win, so a mode's value replaces the base value with the same name. A tool builds one token set per mode from an input such as `{ "theme": "dark" }`; without one, it uses the `default`, and `tokens.py css` asks for `--input` when a modifier has none. The module's own text is inconsistent about the `version` string; its JSON schema and current tools use `2025.10`.

## Output template

The format is the Design Tokens Community Group report of 2025.10. Colours are objects with a colour space and components, and dimensions are objects with a value and a unit (`px` or `rem`).

```json
{
  "color": {
    "$type": "color",
    "primary": { "$value": { "colorSpace": "srgb", "components": [0.12, 0.44, 0.92] } }
  },
  "space": {
    "$type": "dimension",
    "md": { "$value": { "value": 16, "unit": "px" } }
  }
}
```

Keep the [input and coverage table](screen-inputs.md), [candidate manifest and any votes](taste-log.md), and final check receipts with the artifact. Use the [design policy template](design-policy.md). The token source and SCR IDs hold.
