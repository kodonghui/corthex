# Exploratory testing (optional)

After the TC runs, you can explore the product with AI tester agents. For mobile apps, one option is [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers). Run exploratory testing only when the AI subscription's usage limit has room to spare.

Treat each finding as a claim until confirmed, as with an agent's verdict in [12-qa.md](12-qa.md) step 10. A person or a review worker checks the evidence and filters out false positives. Most findings can be false positives (71% in one pilot run). Write BUG files only for confirmed findings, following [bug-fix.md](bug-fix.md). Record the false positive rate and elapsed time in the QA run report under `runs/`.

TC runs, real-device checks (`device`) and the release gate still apply.
