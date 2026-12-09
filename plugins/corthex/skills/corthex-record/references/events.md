# Event records

Read `corthex/references/stage-contract-events.md` in the installed entry skill for the activity dictionary, exact results, additional fields, and audit rules. Use those names in the machine-readable fields; keep the record's prose in the user's language. This supplements the progress, decision and handoff templates rather than replacing them.

## Shared fields

Use the same columns in the project's work log (including when the records tool uses a question tab, such as Dux). Keep a canonical stream, either a table with these fields in the designated records location or a companion UTF-8 JSON Lines file, one object per line.

| Field | Korean label | Fill from |
| --- | --- | --- |
| `timestamp` | 시각 | Actual event time in KST with minutes and `+09:00`; include seconds when known |
| `activity` | 활동 | Event dictionary name, not a trace ID |
| `actor` | 누가 | Actual `user`, `coordinator`, `bot`, `worker` or `delegate` |
| `target_id` | 대상 ID | Stable work item, question, PR, document tab, video, scene, stage or DEC ID |
| `evidence` | 근거 | Original words, precise source record or link |
| `result` | 결과 | Actual outcome, not the plan |
| `version` | 버전 | Immutable approved, checked or executed version, required as specified in the event contract |

Use extra columns for the activity-specific fields in the event contract (for example `item_id` for question creation; `operation`, `quote`, `where`, `decision_at` and, if delegated, `delegation` for approvals). Keep the existing decision's DEC ID and source reference. Do not use a decision ID in place of the actual approval target ID.

```jsonl
{"timestamp":"2026-01-05T14:20+09:00","activity":"progress_recorded","actor":"worker","target_id":"TASK-001","evidence":"https://example.com/repo/pull/12","result":"Local checks passed; PR open"}
{"timestamp":"2026-01-05T14:23+09:00","activity":"handoff_recorded","actor":"coordinator","target_id":"TASK-001","evidence":"https://example.com/records/handoff-1","result":"Worker will review CI results"}
```

## Write and check

- The bot or worker fills the fields; the user only gives their usual questions, answers or approvals. Read the original, not a reconstructed quote. When the worker copies the user's approval, the actor is the user, `decision_at` is when they approved, and `timestamp` is when the record was written. Record it against the approved version before the action. Never turn an emoji, an edit, or another agent's unsupported assertion into an approval.
- For each user-facing question on a work item, record `question_created` with its own question attempt ID and `item_id`. Entry in the designated human question log (the Dux question tab when that is the records destination) is a separate `question_log_recorded` event after confirming the question is there, with the question's same ID, source link and confirmed write time, not the time of a later export. Record a real answer or withdrawal with that ID; do not mark other questions answered. Before closing an item check that it has no open questions; reopen it before creating another question there. Report any recording failure.
- Keep the event history append-only. Update the prose of the same progress/decision record as before, without rewriting the historical event. Do not make the user repeat an answer to fill a field.
- Keep events in the authorized records location, not in a slide or document for readers. Never record credentials or other secrets; do not copy private evidence into a public repository. If a records tool needs a local export, export its event table to JSONL with the event contract's field names and types, once per event. Do not export placeholder columns for inapplicable fields. Preserve the actual sequence within equal timestamps (the whole minute if any row has only minute precision) and include the preceding history needed by the checker.
- To review waiting questions and rule violations, run the entry skill's `scripts/trace-check.py` by its absolute path with all paths in single quotes, using the agreed `--question-deadline-minutes`. The checker reads only; do not infer that a missing record proves an action did not happen. Its reports are not authorization.
