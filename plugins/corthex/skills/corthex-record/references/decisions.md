# Decision log

One row per decision. Follow the project's records location. If none is set, continue in the existing decision log, including `docs/decisions.md` if the project used it. Keep its decision IDs. With no project setting or existing log, use the profile default. If no default exists, ask once and suggest `docs/records/decisions.md` in the repository.

## Template

```markdown
| ID | When | Decision | Decided by | Their words | Where | Replaces | Affects | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEC-001 | 2026-01-05 14:20 KST | The spec database is the source of truth for stage `functional-spec` | Product owner | "Let's keep the spec in the shared database" | Kickoff meeting minutes | none | functional-spec | in force |
```

Add the corresponding machine-readable event by [events.md](events.md) without changing these DEC columns. For an approval use the specific approval, checkpoint or storyboard activity rather than a second generic decision event. Keep the exact approved `version`, `quote`, `where` and `decision_at` (the time of the words) alongside the event's own recording time. A withdrawal also gets an event; it must not overwrite the original approval in the event log.

## Rules

- Write the decision as a sentence that says what was decided. Link the source in `Where` by its document or page title, and keep exact IDs in `ID`, `Replaces` and `Affects`.
- `Their words` is a quote, not a summary. `Where` is enough to find the quote again: the meeting, the thread or the message, with its time.
- An AI recommendation, a read receipt, an emoji or an edit timestamp is not a decision. Record a recommendation as a recommendation until someone decides.
- A short answer that names no item, such as "all approved", decides one question at most: the one that the message it replies to asked. When that message asked several, it decides none of them until the user names each, such as by number ("1 to 3 as recommended"); then record one decision per question named, each with those words.
- When a decision replaces an earlier one, set the earlier one's status to `replaced by DEC-…` and fill `Replaces` on the new one.
- `Affects` names the stages or trace IDs that change, so later stages can find the decisions that bind them. Record a policy's source decision or change as a DEC, naming its POL in `Affects`; the policy row's Source points back to the DEC.
- When a change removes, defers or changes approved items, record one decision per item, with the user's answer for that item. Approval of the change as a whole is not a decision about any of them. A deferral also records the date to look at the item again and its owner, in `Status`, such as `deferred, look again 2027-03-02, owner: product owner`.
- A checkpoint that a delegate passes, or an item that a delegate answers, is recorded with the delegate's role in `Decided by` and their own words in `Their words`. `Where` also names the decision in which the user set the delegation, as the profile's `checkpoints.decision` gives it, such as `Coordinator thread, 2026-11-27 09:12, under acme-shop DEC-012`. Never record it as the user's words.
