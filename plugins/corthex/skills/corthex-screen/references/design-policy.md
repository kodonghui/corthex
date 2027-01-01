# Project design policy

The design policy is the project's design contract for every screen: what the tokens are for, which components exist, how states look and how the copy reads. It is distinct from the stage `requirements` policy definition (POL); do not put business decisions here. Use the project's existing design policy. Use `DESIGN.md` as the policy when a project decision or stage `mockup` evidence names `DESIGN.md` as the policy file. For a new policy, default to `design/design-policy.md`. Give it two parts:

- **Baseline**, after the wireframe checkpoint and alongside API, approved by the mockup checkpoint owner before integration freeze, even when mockup is skipped: the base system and token files, the accessibility floors, Korean typography, how each screen state is presented, the component list and the copy rules. These come from the contracts, the standards and the default base, not from taste, so builders and candidates share them from the start.
- **Approved taste rules**, after the user chooses a direction: the rules that make it repeatable, such as its accent use, density or type scale.

The policy is a design contract only after its checkpoint owner approves it; a draft or taste vote is not a contract. Keep exactly one authoritative document and link it from stage `mockup` evidence. When `DESIGN.md` becomes the policy, its previously approved and confirmed rules stay in force while the policy awaits its checkpoint. Its other proposed rules only steer. A separate `DESIGN.md` from before the policy, whether `corthex-uxui` proposed it or a person or another tool wrote it, is an input: carry its approved rules into the policy with their decisions. Until the policy is approved, an approved file stays in force, and one still marked as a proposal only steers, except the rules in it the user confirmed, which are carried over as approved rules. Once the policy is approved, it wins where the two differ: propose that the file point to it, and change it only when the user agrees. Keep token values in the resolver; the policy names tokens and explains their use. The project contract, standards and accessibility take precedence over aesthetic preferences. Do not send the policy or private data to an external tool without authorization.

When proposing a root `DESIGN.md` alongside a separate policy, point it to the policy and its token resolver. While the policy is a draft, keep confirmed rules in `DESIGN.md` and in force. Carry them into the policy with their decisions at its approval. Keep unconfirmed proposals in the draft until the policy checkpoint.

Each rule has a scope, instruction, source link, reason/check and status (proposed or approved, with decision and revision). Link directly to primary standards, official documentation or the project's approved evidence. Use the `corthex-uxui` chosen-original procedure for visual values within the baseline. If evidence is missing, or a value goes beyond the linked evidence, mark the statement **[inference]** (in Korean **[추정]**) and say what would test it. Distinguish normative requirements from proposed defaults and exceptions. Do not present an observation of preference as a universal rule.

Use the project's domain glossary (stage `domain` TERM) for product labels and its approved UI-pattern glossary, if any, for component and interaction terminology and the glossary's linked measurement sources. Resolve a conflict in the owning glossary; a glossary's value is not a standard without its underlying evidence. Keep private glossary links in the project's authorized private records or user-specific extension, never in the public core or a published policy.

## Template

Use these sections; the examples are starting points, not mandated design values. Add only rules that help the project. The source and method belong on each line rather than in a detached bibliography.

| Section | Example rule and scope | Evidence / check |
| --- | --- | --- |
| Principles | Put the information needed for the user's primary task first; do not invent features, data or copy | [Apple HIG layout](https://developer.apple.com/design/human-interface-guidelines/layout); compare with the approved screen purpose and fields |
| Colour, fonts, spacing, corners | Use named tokens consistently; consider a neutral working surface, one action accent and separate semantic state colours [inference] | [Carbon tokens](https://carbondesignsystem.com/guidelines/color/tokens/); compare resolver and render; test alternate choices by vote |
| Grid and responsive layout | Preserve the required information at the project's widths; avoid whole-page horizontal scroll, with standards' allowed exceptions for content requiring two dimensions | [WCAG reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html); measure each width |
| Components | Give fields real labels, actions accessible names and adequate targets | [WCAG names and roles](https://www.w3.org/WAI/WCAG22/Understanding/name-role-value.html), [target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html); keyboard and target checks |
| States | Empty, loading, error, permission, stale and normal look the same way on every screen: where the message sits, what a loading placeholder looks like, how a retry is offered. Make status changes available to assistive technology | Approved screen definitions and [WCAG status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html); response-state coverage |
| Component list | One row per component the screens use, such as a data table, a side panel or a tag: its name, the base system's component it follows, its tokens and its states. Stage `wireframe` names these in each region; a region marked `new` adds a row by decision | [Carbon components](https://carbondesignsystem.com/components/overview/components/); every region in the screen definitions names a listed component |
| Copy rules | One voice for the product: the glossary's terms for product words, how an error says what happened and what to do next, how a button names its action, and date, number and currency formats | Stage `domain` glossary, [WCAG error suggestion](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html); the screen definitions' copy tables and `term-check.py` |
| Motion | Keep frequent actions immediate and give reduced-motion users the same task | [Apple HIG motion](https://developer.apple.com/design/human-interface-guidelines/motion); interaction and reduced-motion measure |
| Accessibility | Keep ordinary text contrast at least 4.5:1, large text 3:1 and essential control/graphic contrast 3:1; do not rely on colour alone | [WCAG contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html), [use of colour](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html); measure and try |
| Korean typography | Start general body text at 16 px with line height 1.5–1.6 and letter spacing 0 [inference for this token choice]; protect Hangul word boundaries | [KRDS typography](https://www.krds.go.kr/html/site/style/style_03.html), [W3C Korean layout requirements](https://www.w3.org/TR/klreq/); actual loaded font, width and spacing checks |
| Prohibited examples | Investigate decorative stacking on interchangeable cards, unsupported claims, excessive radius or unnecessary movement [inference]; a visual heuristic is not a universal ban | Evidence of the actual issue, source, severity and exception or approved rule; anti-slop review, not a style-score gate |
| Inspection methods | Record numerical, anti-slop and capture/review results separately; preference votes never replace usage evidence | Stage `mockup`'s [design-review.md](design-review.md) and the project's source-based plan; name unmeasured and failed rows |

### Example prohibited-pattern review

Distinguish an actual prohibited result (in a contract or a standard) from an aesthetic warning that needs a reason. These are prompts for investigation, not a universal taste blacklist:

| Look for | Why / source and how to verify |
| --- | --- |
| Repeated role with inconsistent padding, typography, corners or colour | [Carbon design tokens](https://carbondesignsystem.com/guidelines/color/tokens/); compare token roles and rendered repetitions |
| Card-in-card borders, glow, gradient text or ornamental accent strips without a task purpose [inference] | [Impeccable craft guidance](https://github.com/pbakaus/impeccable/blob/main/skill/reference/craft-floor.md); inspect whether separation or hierarchy is actually improved |
| Unexplained cream/serif or fluorescent-dark template, identical feature tiles, meaningless uppercase kickers or AI sparkles [inference] | [Hallmark](https://github.com/Nutlope/hallmark); review in context, preserve meaningful product vocabulary |
| Dimmed readable text, field labels replaced with placeholders or states identified only by colour | [WCAG contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [labels](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html), [use of colour](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html); measure actual state and try with keyboard |
| Korean words split, text clipped or essential mobile content squeezed into a tiny frame | [Korean layout requirements](https://www.w3.org/TR/klreq/), [WCAG reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html); actual narrow/wide renders and text expansion |
| Unexplained empty state, loading that jumps, or error that erases the user's work | [Carbon empty states](https://carbondesignsystem.com/patterns/empty-states-pattern/), [loading](https://carbondesignsystem.com/patterns/loading-pattern/), [WCAG error suggestion](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html); exercise each approved state |
| Gratuitous repeated motion or an animation that blocks a frequent action [inference] | [Apple HIG motion](https://developer.apple.com/design/human-interface-guidelines/motion); compare duration, reduced motion and recorded interaction |
| Made-up claims or numbers, faux UI bars instead of required copy, or copying another product's identity | Approved product sources and stage `mockup`'s actual-content rule; compare every expected field and action and check rights before using material |

Include project scope, revision, approver role (not personal details) and unresolved proposals at the top. Under each section use a table:

| Rule / scope | Status and rule | Source / confidence | How checked |
| --- | --- | --- | --- |
| [ordinary local label, not a trace ID] | [proposed / approved, token name and measurable instruction] | [link or inference, decision] | [test or review reference, exception] |

Append a change table with date, rule, old/new instruction, decision and vote IDs or source evidence. Preserve earlier approved values until the change is approved. Keep accessibility floors even when a preferred direction does not meet them; borrow only its compatible parts.
