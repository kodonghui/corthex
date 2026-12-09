# Progress records

For procedure text and next actions, read `corthex/references/writing.md` in the installed `corthex` skill.

Write a progress record when a unit of work ends, when a decision is made and when work is blocked. Continue the record of the same work instead of starting a new one.

In addition to the prose below, append the actual boundary events and `progress_recorded` to the event log by [events.md](events.md). Keep the question, check, publication, merge and other boundary times from their sources; the progress write time is not their event time. Never log a planned or failed action as a completed one.

## Template

```markdown
### <YYYY-MM-DD HH:MM, time zone> · <work>

- Done: what was done
- Why: the request or decision it serves
- Result: what exists now, with links. Numbers are copied from the command output or source, which is named.
- Checked: what was verified, and what was not
- Next: the next action and who takes it
```

For a blocker, add:

```markdown
- Blocked by: what is missing, such as a login, an access right or a decision
- Needed from: who can unblock it, where, and the exact action
```

## Rules

- Name the work and result in words and link the evidence by its document or page title. Before delivery, check titles and summaries for natural language rather than translationese or stock AI prose, together with the Korean term check in the record skill. Preserve exact quotes and sources. Put any ID after the description in parentheses or in the titled link.
- Write what happened, not what was planned. A plan goes under `Next`.
- Say which checks ran. "Tests pass" names the tests; "looks right" names what was looked at.
- Never include secrets or credentials.

## Handoff

Write a handoff when work moves to another session, agent, account or person, and before a planned compaction or a long break. It is a briefing for whoever continues, not a diary: give what they need to act, and point to the rest. Keep it to about one screen, 60 lines at most.

Append one `handoff_recorded` event by [events.md](events.md), with the work's target ID and a pointer to the handoff. Point to the existing event log in the handoff instead of copying its rows.

```markdown
### Handoff <YYYY-MM-DD HH:MM, time zone> · <work>

- Goal: the result asked for, in one line, with the requester's own words or a link to them
- Facts: exact paths, commands, values and errors that were confirmed, each with its source; label guesses and unverified ideas as such
- Changed: each file, record or setting that was changed, and whether the change was verified
- Checks: the checks that ran, with their results, failures and workarounds
- Dead ends: approaches that failed and should not be tried again, and why
- Next: the remaining steps in order, starting with the very next action or command
- Done when: the condition that ends the work
- Pointers: where to read more: file paths with line ranges, commit SHAs, record links, transcript lines and words to search for
```

### Handoff rules

- In the human-facing summary, describe each change and next action in words. Link supporting records by title. Keep exact IDs, paths and commit SHAs in the pointers or agent-to-agent details.
- Do not paste large material, such as a long log, a whole file or an earlier handoff. List the files, the words to search for and the line ranges to read, so the next session reads only what it needs.
- Copy exact values from their source. A number, a path or an error retyped from memory is a guess and is labelled as one.
- A handoff points to the records it comes from and does not replace them. When the same work moves again, update its handoff instead of writing a second one.
- Never include secrets, credentials or private personal material.
- Write it in the field's standard terms, as the `corthex` skill's principle 9 says. The next session copies the handoff's wording and rules, so a coined word or a rule such as "write in easy words" spreads from here. In Korean, run the `corthex` skill's `scripts/term-check.py`, by its absolute path in that skill's folder and with every path in single quotes, on it before it goes out.
