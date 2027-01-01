# When people leave a flow before its end

Use this when people start a live sign-up, booking, order or payment flow and leave before finishing.

1. **Count people.** Choose one group and one period. Count distinct people at each step and give each person the same time to finish. Name the source and the gaps. If there are no counts, propose the events to record and walk the flow by hand in the meantime. Get the usual approval for a new tracking tool or new personal data.
2. **Try the flow.** Go through it as a newcomer on the devices people use. If an error, a dead button or a page that fails to load blocks the flow, use the `corthex-build` bug-fix procedure before weighing other changes.
3. **Choose where to work.** For each step, multiply the people reaching it by the share of those people you expect to recover from the loss at that step, then by the share of people reaching the next step who finish. Work on the step with the largest estimated gain in completions. Compare with the product's earlier figures or another group of its users. Mark guesses.
4. **Ask people who left.** Read their messages and follow `corthex-discover`'s `references/interviews.md` when talking with them. Count reasons by group, such as lack of trust, price, poor fit, timing or too much effort. Treat a reason from one person or one channel as unconfirmed.
5. **Address the most frequent reason where it comes up.** Show the full price, explain what follows or how to cancel, or remove a field. Use accurate deadlines and genuine reviews, show every cost and leave consent unticked.
6. **Set the measure before going live.** Define completions per person who entered, such as sign-ups or payments after refunds. Specify the smallest gain worth having, the sample size or test period, a measure that must hold and when to undo the change.
7. **Compare fairly.** With enough people, assign them at random over the same period, work out the required sample size in advance and run to the planned finish. With few people, change the flow for everyone and compare equal periods before and after. Write "before and after, cause not shown" because a season, advertisement or another change may explain the result.

Record the result by its METRIC ID. A change to an approved requirement, flow or spec row goes by the `corthex` change procedure.

This method draws on [conversion-optimization](https://github.com/wondelai/skills/tree/b42b7c3fe20682c33d7153d81cfb7eb880394479/conversion-optimization) and [cro-methodology](https://github.com/wondelai/skills/tree/b42b7c3fe20682c33d7153d81cfb7eb880394479/cro-methodology) from `wondelai/skills` at commit `b42b7c3fe20682c33d7153d81cfb7eb880394479` (MIT, [LICENSE](https://github.com/wondelai/skills/blob/b42b7c3fe20682c33d7153d81cfb7eb880394479/LICENSE)). It is rewritten for CORTHEX. The copyright is in the plugin's NOTICE. No upstream skill text or code is bundled.
