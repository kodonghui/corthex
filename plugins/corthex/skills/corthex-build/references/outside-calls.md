# Calls to services outside the product

Read this when the back end calls a service it does not control, such as payment, maps, mail, sign-in or another team's API, including when that service slows down or goes down. For a model's API, start with [ai-calls.md](ai-calls.md).

## Settle for each call

| Item | What to decide |
| --- | --- |
| Total deadline | Set how long the person or job can wait for the whole operation. Include the wait for a connection, every attempt and the pauses between them. Apply the deadline across those waits as well as setting connect and read timeouts |
| Time passed on | Pass downstream what remains of the deadline after allowing for the caller's own work |
| Who retries | Pick one layer. Three attempts at each of three layers can make 27 calls to the service |
| What to retry | Retry only when the failure may clear and the call is safe to repeat, such as a read or a write with an idempotency key. If a payment or order times out, check its status with the service before sending it again |
| Pauses | Increase the wait with a random part (jitter) and honour `Retry-After` as the minimum. Stop when another attempt cannot fit in the deadline |
| While it is down | Decide what people see and can still do, what to save for later and how to reconcile it when the service returns |
| Kept apart | Limit concurrent calls to each service so one slow service leaves workers and connections available for other work |
| When to stop calling | For busy calls, set the failure share, minimum sample and time window that trigger a pause, its duration and the number of probes for recovery. Use the product's traffic to choose those values. A small product may leave out this circuit breaker and record why |

Describe what people see during an outage in the spec row's exceptions. If the row is silent, settle that behaviour there first.

## Test on a local or staging copy with a stand-in

- Try a response past the deadline, a connection that accepts but never answers, a refused connection, an error, a 429 that asks the caller to wait, and an operation that succeeds but whose answer arrives after the deadline.
- In each case, check the person gets an answer within the deadline, operations happen at most once, unrelated screens still work and calls resume on their own after recovery.
- Keep both the load and the injected faults on the stand-in, away from production and the real service.

For the deadline and retry rules, see [Google SRE on cascading failures](https://sre.google/sre-book/addressing-cascading-failures/#deadline-propagation-1), [AWS on timeouts, retries and jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) and [HTTP Semantics on Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#name-retry-after).

This method draws on [release-it](https://github.com/wondelai/skills/tree/b42b7c3fe20682c33d7153d81cfb7eb880394479/release-it) from `wondelai/skills` at commit `b42b7c3fe20682c33d7153d81cfb7eb880394479` (MIT, [LICENSE](https://github.com/wondelai/skills/blob/b42b7c3fe20682c33d7153d81cfb7eb880394479/LICENSE)). It is rewritten for CORTHEX. The copyright is in the plugin's NOTICE. No upstream skill text or code is bundled.
