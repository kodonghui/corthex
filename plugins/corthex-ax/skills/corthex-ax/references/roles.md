# Roles

| Role | Who | Does | Does not |
| --- | --- | --- | --- |
| Owner | the user | decides, talks to the client, signs in, films the voice demo, sends mail, approves merges | routine checking |
| Coordinator | the assistant session talking with the user | records, writes the slides 1–3 spec, hands off, checks results, drafts mail | send, pay, delete, merge |
| Spec writer | a worker on Claude Opus, effort `high` | slide specs 4–end, task designs, demo packages, seed data, scripts | review its own work |
| Reviewer | a worker on a different model, such as Codex `gpt-6.2-sol` at `max` | independent review, reflection table, video QA | write what it reviews |
| Deck builder | a worker, GPT in the example engagement | the HTML deck from a reviewed spec | change content without a spec |
| Recorder | the bot that runs the recording machine | recording setup, real-app recordings, narrow network workarounds | sign in for the user; change system routing |
| Drive keeper | the bot that manages the user's drive | folder tidy-up and moves | delete |
| Researcher | a worker on one named model | source checks | substitute another model when limited |

The plugin's `agents/` folder has a definition for each worker role. Map them to the bots you have.
