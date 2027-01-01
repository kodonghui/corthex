# Brief sections for particular products

Read the section that [brief.md](brief.md) sends you to for the question at hand. Record the result in a few lines under Assumptions and risks. Give each number a source or mark it as a guess. Give the brief's checkpoint owner a recommendation. Any change to an approved goal, price or feature needs its own decision.

## People pay for it

Work out how many sales the product needs before deciding what to build.

1. List the monthly costs even with no sales, such as servers and tools. Include the user's own time if they want it counted. Keep the one-off build cost separate.
2. Work out what one sale leaves after tax, store or payment fees, refunds and the cost of serving that buyer, such as model calls, messages, delivery or manual work. For a subscription, one sale is one paying month. If the amount is zero or below, propose a change to the price, costs or product before counting on more sales.
3. Divide the monthly costs by what one sale leaves and round up to get the number of sales needed to break even. For a subscription, count the people still paying. To recover the one-off build cost, add a monthly share over the period the user allows.
4. Estimate how many intended buyers the user can reach in a month, through which channel, and what share would need to buy. For a subscription, choose the month by which the product must break even. Estimate the active paying subscribers in that month by starting with those already paying, adding each month's new subscribers and subtracting expected cancellations. Work backwards from the required count to the share of people reached who need to subscribe each month. Check that the user has time to serve the paying customers.
5. Use that share to set the pass range for the check on the riskiest assumption. Add a margin above break-even when the plan commits the user for a long time. Show the calculation with both a low and a high guess for uncertain values.

For a one-time sale with invented numbers, a price of 9,900 won leaves 8,000 won after tax, fees, refunds and service costs. With monthly costs of 240,000 won, 30 sales break even. If the user can reach 200 people a month, 15% of them need to buy.

## The first user needs other users

Use this for a marketplace, matching service, group or chat where the first person to arrive needs someone else there.

1. Write what the first success looks like in one sentence. Say what one person does, who needs to respond and how soon.
2. Start with the smallest place that can support that exchange, such as one school, neighbourhood, office or event. Use the expected requests and what one person can actually handle to work out how many active people each side needs there.
3. Say which side is harder to recruit and what gives those people a reason to come first, such as a tool they can use alone, pay, or the operator doing some of the work by hand at first.
4. For each place, divide answered requests by all requests, including refusals, expirations and requests that got no answer. Report requests the operator answered by hand separately.
5. Recommend a second place after the first holds the agreed rate for the agreed period with little work by hand. Use real members, reviews and activity.

## The first release cannot solve every problem

1. Group problems that share a cause.
2. For each group, say what else gets easier if it is solved and whether the user's time, money and skills can solve it now.
3. Propose one main obstacle, the evidence for that choice and the observation that would overturn it.
4. Say in one sentence how the release addresses it and which tempting features that leaves out. Propose an unrelated feature as a non-goal or for later. Keep each approved feature until the user decides about it on its own.
5. Set a date or a measurement that prompts another look at the choice.

These methods draw on [lean-startup](https://github.com/wondelai/skills/tree/b42b7c3fe20682c33d7153d81cfb7eb880394479/lean-startup), [cold-start-problem](https://github.com/wondelai/skills/tree/b42b7c3fe20682c33d7153d81cfb7eb880394479/cold-start-problem) and [good-strategy-bad-strategy](https://github.com/wondelai/skills/tree/b42b7c3fe20682c33d7153d81cfb7eb880394479/good-strategy-bad-strategy) from `wondelai/skills` at commit `b42b7c3fe20682c33d7153d81cfb7eb880394479` (MIT, [LICENSE](https://github.com/wondelai/skills/blob/b42b7c3fe20682c33d7153d81cfb7eb880394479/LICENSE)). They are rewritten for CORTHEX. The copyright is in the plugin's NOTICE. No upstream skill text or code is bundled.
