# Three layers of mockup review

Before showing an initial candidate, apply layers 1 and 2. For the shortlist (at most three candidates) and the final chosen direction, apply all three. The goal is a readable, usable screen that holds its contract, not a winning score. The project contract and accessibility requirements override every external tool's style preferences.

## 1. Numerical and functional evidence

Use `corthex-uxui`'s page, interaction and token checks on the actual render; use the expected set derived from the sources as the plan's coverage denominator. Check all applicable states at the supported widths, or record each not run. Verify field values and requests, roles, messages, route shell and interactions. Report measured numbers, warnings with dispositions, and what required a manual check. Measure text after fonts load; measure the real contrast, overflow, target sizes, focus and reduced motion. A screenshot is not a hand walk. Run on a local or authorized development/staging preview, never on production.

**Recommendation:** keep these as the common baseline for all methods. **Counterargument:** they cost time and only measure declared cases and visible geometry; a green report can hide wrong data, an omitted state or an ugly composition. They do not substitute for the expected set or a person using the screen.

## 2. AI-pattern review (anti-slop)

Use Impeccable's `detect` 4.13.16 by default when installed and approved. Run it without network access and follow the version pin and command in `corthex-uxui`'s `references/tools.md`. Set up tools separately with the user's approval. Record the version and configuration. Separate Floor, Reflex and Finish (or the corresponding severities) and keep the original report. Only a reproduced Floor finding that violates an applicable product contract or independently verified usability/accessibility requirement blocks the work on this layer. Fix and rerun it. Inspect the others with a reason and a decision, whether to fix or keep; no grade or aggregate count ranks the candidates.

- The patterns to review are the AI-tell list in `corthex-uxui`'s `references/ai-tells.md`, the same list its Look check uses on every screen. Test the indicated control or state before calling it broken.
- Check whether the experiment in the working screen brief linked from the comparison record is still visible where planned. Cite the screen, state and capture in the Look review when there is an experiment.
- A method-specific stamp, styling convention or token naming requirement is not a common Floor. Distinguish the project's own token contract from one tool's format. Korean text mixed with legitimate uppercase abbreviations can be flagged as all-caps when a detector ignores Hangul. Preserve the approved terms and mark a reproduced false positive; do not lowercase them or remove required information to improve a score.
- A detector that finds nothing is not enough to pass this layer: it finds habits, not whether the task reads first. In a trial on 2026-12-19 the candidate built to satisfy one detector had no findings from it and came last in the blind comparison (`corthex-uxui`'s `references/sources.md`, section 3). The same rule holds in `corthex-uxui`'s Look check.
- If the default detector is absent or cannot run offline, write "detector not run" with the reason. Inspect the same AI patterns by eye on the actual render. Continue with page-check and compare eligible candidates with names hidden.

**Recommendation:** it catches repeated visual patterns outside numerical checks, with a narrow blocking rule. **Counterargument:** style heuristics and static CSS are method-biased, false positives can be high (especially mixed Korean/Latin), and a prescriptive floor can replace one template with another. Treat suggestions as observations until reproduced.

## 3. Capture, watch, fix, recapture

Borrow the rehearsal concept from [Stageshow](https://github.com/benjitaylor/skills/tree/main/stageshow), not its promotional faux UI or its assets. A stage-specific screenshot/jump scanner is not a general recording tool. Use an authorized local browser and screen capture, or the tools already available in the project. Capture only synthetic data and the approved preview; keep evidence local unless the user authorizes sharing it. For each finalist and the chosen revision:

1. At the widest and narrowest supported widths capture real interactions with time labels: first paint, scroll, pointer entry/exit, focus with the keyboard, open/close, navigation, loading, success and failure as applicable. Include reduced motion where relevant. Capture stills at each state and frame strips or video for transitions; slow down or take close-ups for short actions. Record actual timing and any insufficient frame sampling. A contact sheet can miss a one-frame flash; use a continuous recording or frame scan for that claim.
2. Look at the recording and full-size frames yourself. Check whether content gets clipped, a region jumps, focus/hover is visible, a dialog appears/vanishes abruptly, text shifts or a notice obscures a task. Cite timestamp, width, state and frame for each observation. Automatic motion/hover flags are leads, not failures; a card that is not clickable does not need hover motion.
3. Fix the highest-impact reproduced defect, capture again on the changed revision, compare before and after and rerun affected earlier checks. Keep original evidence and findings. Stop when the confirmed defects are resolved or the review budget is reached; record outstanding problems and what was not measured. A budget stop is not a pass. Do not churn the chosen appearance after a vote without re-confirming a material change.
4. Someone independent of the maker still tries the final screen by hand with the approved tasks, without the maker's explanation. Self-review is not user observation, an independent try, or the final checkpoint.

**Recommendation:** temporal evidence reveals interruptions a still or a scripted interaction result may miss; limit the cost to three or fewer finalists and the chosen direction. **Counterargument:** recordings take machine time and review context, frame sampling misses events, and an automatic motion warning may be a deliberate static or reduced-motion state. If recording is unavailable, say so; don't substitute a fabricated pass.

## Rubric and preference catch different things

In Contra Labs' Frontier Design Benchmark (read 2026-12-21) the designers' own work scored sixth of sixteen on a 34-point rubric, yet reviewers chose it in 74% of pairs (425 of 574): the rubric caught execution slips (a button lost in its background, a clipped wordmark), preference caught direction. Keep both: layer 1 and 2 for slips, the blind vote for direction. When the user judges a board, ask for three marks per finding: blocking (goes back to a fix round), irritating (fix if cheap), taste (record in the taste log, no fix round) (after the design harness loop shared by @lucy._of, Threads).

## Model choice (proposal)

Use a capable research/reasoning model for source reconciliation and policy drafting: in Claude Code, consider Opus first or Fable when authorized and available. For visual generation and iterative fixes, start with Sonnet, escalate contract-heavy or unresolved work to Opus. Use Haiku for cheap bounded tasks only with independent coverage verification. Do not set the user's model, install tools, buy credits or make a paid call on this suggestion. Check [model configuration](https://code.claude.com/docs/en/model-config) and plan/credit availability; Fable can consume usage credits instead of included limits. Equivalent models in other hosts are choices for the user, not inferred from this pilot.

A single pilot of one candidate per model on two screens (same brief) recorded these wall times and scored omissions:

| Model | Elapsed | Scored gaps against the screen contract |
| --- | --- | --- |
| Haiku | 10 min 22 s | 3 states |
| Sonnet | 14 min 52 s | No scored missing states or API entries |
| Opus | 21 min 50 s | No scored missing states or API entries |
| Fable | 35 min 16 s | 1 API entry |

The local-only operation was excluded from Opus's scored API omissions but counted missing for Fable; neither result proves it was implemented. Partial fields were present, API mappings were not real-server tests, and some checks had different coverage. The inputs were provided equally, but not all models read them in full. A green numerical check did not prove complete coverage. Subscription usage, actual cost, independent usability and repeated runs were not measured. These are observations of one trial, not rankings of aesthetic quality or a model's reliability. Sonnet's shorter measured time with no scored missing state/API suggests an iteration default, not proof it is cheaper. Opus/Fable may handle long-source synthesis better, but that research advantage was not measured here; the longer Fable run missed an API entry. Repeat matched comparisons before promoting or replacing a default. Record model/version, prompt and source revisions, elapsed time, scope, check counts and usage if available; leave unknowns unknown.
