# Exploratory testing (optional)

After the TC runs, you can explore the product with AI tester agents. For mobile apps, one option is [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers). Run exploratory testing only when the AI subscription's usage limit has room to spare.

Treat each finding as a claim until confirmed, as with an agent's verdict in [qa.md](qa.md) step 10. A person or a review worker checks the evidence and filters out false positives. Most findings can be false positives (71% in one pilot run). Write BUG files only for confirmed findings, following [bug-fix.md](bug-fix.md). Record the false positive rate and elapsed time in the QA run report under `runs/`.

TC runs, real-device checks (`device`) and the release gate still apply.

## Simulated user walk

Consider a simulated user walk after the required TC runs when a change alters a user-facing flow. Use a local or staging build and test data. Give each simulated user a role, starting screen, goal and time or step limit. Let them choose the route. Repeat under the same conditions when comparing revisions.

Estimate model and device costs before running. Stay within the approved budget. Record the tool, model, number of attempts and actual cost or reported subscription usage. Mark unknown costs as unknown.

Record the six measures under **Impressions → Simulated user walk** in the [QA run report](browser-agents.md#the-report).

- **Goal completion rate.** Report successful attempts out of all attempts, with the percentage.
- **Elapsed time.** Time each attempt from its starting screen to completion or stop.
- **Unnecessary clicks.** Count clicks per attempt that did not help reach the goal.
- **Backtracks.** Count each return to an earlier step in the flow.
- **Wrong-button clicks.** Count clicks on controls that led to an unintended action.
- **Abandonment point.** Name the screen and step where the attempt stopped without completing the goal.

Keep this optional walk outside TC verdicts and merge and release gates. Keep the required coverage and hand walks. Reproduce suspected defects in regular QA before filing bugs.

```markdown
## Impressions

### Simulated user walk (optional)

First-time buyer · Find the delivery estimate from the cart · Goal completion rate 1/2 (50%)

Tool and model: [tool and model used] · Attempts: 2 · Estimated and actual model/device cost: [amounts or usage, unknown where unavailable]

| Attempt | Elapsed time | Unnecessary clicks | Backtracks | Wrong-button clicks | Abandonment point |
| --- | --- | --- | --- | --- | --- |
| 1 | 24 s | 1 | 0 | 0 | None |
| 2 | 60 s | 3 | 1 | 2 | Cart, at the delivery options step |
```
