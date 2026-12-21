# Exploratory testing (optional)

After the TC runs, you can explore the product with AI tester agents. For mobile apps, one option is [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers). Run exploratory testing only when the AI subscription's usage limit has room to spare.

Treat each finding as a claim until confirmed, as with an agent's verdict in [qa.md](qa.md) step 10. A person or a review worker checks the evidence and filters out false positives. Most findings can be false positives (71% in one pilot run). Write BUG files only for confirmed findings, following [bug-fix.md](bug-fix.md). Record the false positive rate and elapsed time in the QA run report under `runs/`.

TC runs, real-device checks (`device`) and the release gate still apply.

## Mobile personas

For a phone, tablet or mobile browser persona pass, use the checks and report format in [AGENT_BRIEF.md](../originals/mobile-agent-testers/AGENT_BRIEF.md) and select the closest persona to the PRD's user from [personas.json](../originals/mobile-agent-testers/personas.json) by device, font scale, theme and locale. Use [briefs/improve.md](../originals/mobile-agent-testers/briefs/improve.md) for an improvement pass. Use this skill's device and browser tools, as described in [SOURCE.md](../originals/mobile-agent-testers/SOURCE.md).

## Targeted screen checks

For web performance, read [Core Web Vitals](../originals/web-quality-core-web-vitals/SKILL.original.md) and open only the reference for the failing metric: [LCP](../originals/web-quality-core-web-vitals/references/LCP.md) for loading, [INP](../originals/web-quality-core-web-vitals/references/INP.md) for responsiveness or [CLS](../originals/web-quality-core-web-vitals/references/CLS.md) for layout shift. For worst-case screen data, exercise long names, empty states, huge counts and slow or failed loads with [break-ui](../originals/emil-skills/skills/break-ui/SKILL.original.md). For jumping content, use [fix-layout-shift](../originals/emil-skills/skills/fix-layout-shift/SKILL.original.md) with its [catalogue](../originals/emil-skills/skills/fix-layout-shift/CATALOG.md).

## Simulated user walk

Consider a simulated user walk after the required TC runs when a change alters a user-facing flow. Use a local or staging build and test data. Give each simulated user a role, starting screen, goal and time or step limit. Let them choose the route. Repeat under the same conditions when comparing revisions.

Estimate model and device costs before running. Stay within the approved budget. Record the tool, model, number of attempts and actual cost or reported subscription usage. Mark unknown costs as unknown.

Have the walker plan only with controls visible on the screen, one step at a time, and write after each step, in the first person, whether that step did what they expected; keep the reason apart from the outcome ([UXAgent](https://github.com/neuhai/UXAgent), method restated).

Record the six measures, the ease score and the round trips under **Impressions → Simulated user walk** in the [QA run report](browser-agents.md#the-report).

- **Goal completion rate.** Report successful attempts out of all attempts, with the percentage.
- **Elapsed time.** Time each attempt from its starting screen to completion or stop.
- **Unnecessary clicks.** Count clicks per attempt that did not help reach the goal.
- **Backtracks.** Count each return to an earlier step in the flow.
- **Wrong-button clicks.** Count clicks on controls that led to an unintended action.
- **Abandonment point.** Name the screen and step where the attempt stopped without completing the goal.
- **Ease.** After the task, one question: "How easy or difficult was this task?", 1 (very difficult) to 7 (very easy), the Single Ease Question. Report the median and quote the reason for any score of 3 or less.
- **Round trips.** Count each A → B → A move between the same two screens; it comes from the step log, not from the walker's opinion.

Keep this optional walk outside TC verdicts and merge and release gates. Keep the required coverage and hand walks. Reproduce suspected defects in regular QA before filing bugs.

```markdown
## Impressions

### Simulated user walk (optional)

First-time buyer · Find the delivery estimate from the cart · Goal completion rate 1/2 (50%)

Tool and model: [tool and model used] · Attempts: 2 · Estimated and actual model/device cost: [amounts or usage, unknown where unavailable]

| Attempt | Elapsed time | Unnecessary clicks | Backtracks | Wrong-button clicks | Round trips | Ease (1–7) | Abandonment point |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 24 s | 1 | 0 | 0 | 0 | 6 | None |
| 2 | 60 s | 3 | 1 | 2 | 1 | 2 | Cart, at the delivery options step |
```

After fixing what a walk found, walk again under the same conditions and put both rows in one table with the commit of each: a fix counts only when the second row is better.

### Two candidates

To add evidence when a person has to choose between two candidates, give the same roles, goal and step limit to both, half the walks each, and compare completion rate and median steps. Simulated users are more goal-directed than people: in the study behind this ([Agent A/B, arXiv 2504.09723](https://arxiv.org/abs/2504.09723)) they took 6.05 actions per session against 15.96 for people. Read only the direction of the difference; the person's own choice decides.
