# Blind ballots and durable taste evidence

The ballot records a person's preference under particular conditions; it does not approve a design contract, accessibility waiver or policy. The agent never casts or infers a vote. Keep this in the project's records, not in the plugin or the user's global settings. Use synthetic data and omit private content, personal names and secrets from public records.

## Candidate manifest

Keep a versioned `design/candidates.json` (or in the existing records location) with one entry per immutable candidate revision: ID, stable blind label, method, model/version if known, screen/flow and fixture revisions, token resolver, render/interaction link, measured feature tags, checks and creation revision. Keep a separate record of which labels were shown in which order, at which state and width, and of any blinding break. Link the working screen brief from this comparison record. The brief names the design experiment and where to see it. Do not show the method/model/creator or their identifying labels until the comparison ends; preserve original attribution notices outside the blind comparison. A revised candidate gets a new ID; a previous ballot still refers to the old one.

Example for a controlled pair; the IDs and data are illustrative:

```json
{
  "candidates": [
    {"id": "a-r1", "blind_label": "Option 01", "tags": ["method:baseline", "body:16"], "revision": "example-a1"},
    {"id": "b-r1", "blind_label": "Option 02", "tags": ["method:baseline", "body:18"], "revision": "example-b1"}
  ]
}
```

## One line per ballot

Copy the [schema](../assets/taste-log.schema.json) alongside the project's `taste-log.jsonl` (for example `design/taste-log.jsonl`). One actual choice between shown candidates is one line. Use the project's SCR prefix and digits; a suffix can name the state. Required keys: time with offset, unique vote ID, screen or state, chosen candidate ID, list of other candidates actually shown and not chosen, the reason in the user's own words, and feature tags; optional voter is a role only. If the user gives no reason, record that no reason was given rather than inventing one. If the reason contains private data, keep the original in the authorized private record and cite a safe redacted explanation. Example, not a vote:

```json
{"date":"2026-01-05T10:30:00Z","vote_id":"V-20260105-01","screen":"SCR-002#normal","chosen":"b-r1","rejected":["a-r1"],"reason":"I can read the description at that size.","tags":["method:baseline","body:18"],"voter":"owner"}
```

Validate each line against the schema with date-time format validation enabled. The pattern checks the timestamp's shape and timezone, not calendar validity; if the validator only annotates formats, validate the date-time separately before appending. Check the configured screen IDs and chosen and rejected IDs against the recorded comparison; chosen must not be in rejected. Tags describe the chosen revision, not the voter's inferred preference. For comparison statistics use the measured tags in the manifest for rejected revisions too. The ballot schema is for actual choices only. Record a tie or unanswered comparison in the comparison record, not `taste-log.jsonl`: its time, shown revisions and outcome, any reason given, and no winner. Never count it as a selection or invent a ballot when there was no choice. Keep old lines; a changed mind is a new line with a new ID and a reference to the earlier vote in the reason/decision record. Do not rewrite or silently discard ballots.

## Use votes without over-learning

1. Use the manifest to count exposure and selection per measured tag; count only actually shown alternatives, report the denominator, context and missing measurements, and keep contradictory choices visible. Use the exact reasons, not invented explanations. A combined method/model comparison cannot isolate its font, spacing or layout effect.
2. Brief the next round with those observations and the same contracts; when testing a causal preference, change one axis at a time (a method, type, density or other visual variable) and keep the other variables and conditions fixed.
3. Following the idea of [learn-taste](https://github.com/emilkowalski/skills), extract a narrow proposed rule from repeated evidence: scope, rationale, counterexample, token/style change, associated vote IDs and a possible check. Discuss it with the user. Apply only explicitly approved rules to the project's [design policy](design-policy.md), tokens or executable checks. Use `DESIGN.md` when it serves as the policy or while there is no approved separate policy. Keep the ballot log as evidence, not a competing source of truth. A one-off favourite does not generalize across screens or projects.
4. As an initial review trigger [inference], compare the same isolated variable on three independent ballots before proposing a repeated preference. Propose a change of token base only after at least five comparable methodology ballots with a consistent majority and passing contract checks. These thresholds are discussion triggers, not automatic approval or statistical significance. If choices split across methods, keep the base and test the CORTHEX layer. Each global or existing-project change needs its own decision. Record the decision, scope, old/new rule, date and ballot IDs in the policy's change table; do not relax standards because a candidate won.

Two loops, kept apart: a fix to one screen stays in that task and is checked again by the same criteria; a gap in the criteria found twice becomes a proposed rule (item 3) for review, never a silent edit. The same remark from the user in two rounds is a rule candidate, not another round of feedback (after @lucy._of, Threads).

One person's preference is not representative usability research; an agent or several models agreeing is not a user vote. Counterargument: separate records take effort and tags can be sparse. Keep one append-only source and link from approved rules instead of copying the evidence; only automate a check that has a reproducible, approved expectation.
