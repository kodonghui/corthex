# Worked pilot: one answer per question

This is the result record from a verification-only pilot on an existing message bridge. The original product repository, implementation and runnable model are access-controlled, not part of CORTHEX; this summary is published as a teaching example, not an independently reproducible verification package. It contains no real questions, answers, accounts or runtime identifiers.

## Property and scope

One incoming question ID may get multiple answer requests, including two different answer values. Count delivery at the runtime mailbox commit, not at the HTTP response or at the recipient's reading of the message.

- Safety: at most one mailbox commit; the bridge makes at most one first submission and the submitted body and any success response agree with the reservation and delivery.
- Liveness: once the bridge has durably reserved an answer, it eventually reaches the mailbox; separately, the reservation eventually becomes completed.
- The finite model has one question, two abstract answers, one serialized active call and a FIFO of at most two waiting calls. Safety includes at most two IPC losses, one HTTP process restart and one sender replacement, with loss of a client's observed response. The liveness configurations allow one named transient fault, fair retries/work and a usable current mailbox.
- The external runtime is assumed to deduplicate a stable request ID and keep its receipt; the journal is durably stored, one bridge instance runs, and valid registered requests can progress. Runtime rejection, receipt expiration, storage corruption, multiple questions and other work occupying the sender are outside scope. Thus the at-most-once mailbox count is conditional on the runtime contract; the bridge-only checks address first submission and consistency.

## Run evidence

TLA+ distribution v1.7.4, TLC 2.19 (revision 5a47802), Eclipse Adoptium JDK 21.0.13.1+2, Linux, 2026-12-06 UTC, one worker, fingerprint index 0, seed 1. The last TLC lines gave these numbers:

| Configuration | Generated | Distinct | On queue | Finished in | Verdict / TLC exit |
| --- | ---: | ---: | ---: | --- | --- |
| Safety, bounded fault combinations | 25761 | 5836 | 0 | 01s | No violation / 0 |
| Healthy, both safety and liveness | 523 | 231 | 0 | 01s | No violation / 0 |
| One IPC loss, eventual delivery | 1805 | 679 | 0 | 01s | Temporal violation / 13 |
| One HTTP restart, eventual delivery | 2203 | 742 | 0 | 01s | Temporal violation / 13 |
| One IPC loss, eventual completion | 1805 | 679 | 0 | 01s | Temporal violation / 13 |

Separate scratch-model mutations made the first-submission, body-consistency and at-most-once invariants fail (TLC exit 12 in each). The last mutation deliberately removed the assumed external deduplication rule; this was a check of the model's sensitivity, not a finding about the actual runtime. Existing product tests passed, but they did not prove eventual delivery.

## What the counterexample means

The bridge first reserves an answer durably. A transient failure occurs before the external request is handed off, so the reservation remains pending and there is no runtime receipt or delivered answer. The bridge recovers. It refuses a different answer and the same-answer retry looks for the earlier receipt. No receipt exists, so the uncertain-outcome policy refuses a new submission. Even with more retries the model returns to the same pending state.

The HTTP restart has the same effect: persistent reservation survives while the as-yet-unsubmitted request is gone. The issue is a conflict between preventing duplicate delivery and promising eventual delivery when a remote outcome cannot be established. The pilot recorded the finding separately, did not change product code or reproduce a fault in production, and leaves the recovery-policy decision and a deterministic implementation regression to the follow-up.

The practical lesson is not that a passing safety model proves the bridge correct. A small model can expose a progress failure that examples miss, and an assumptions/atomicity review matters as much as executing the checker.
