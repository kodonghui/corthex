# Starting conversation

In the feature cycle, stage 0 comes before 01 domain discovery; a project without `cycle` may use it too, and 01 then reads it as an input without waiting for it. The user talks the product idea through with an AI, by voice or in writing, with research where it helps. Stage 0 keeps two things: the whole conversation, word for word, as a transcript, and a summary of it. 01 and 02 read them first. Stage 0 has no stage key, no trace IDs, no checkpoint and no required parts. It ends when the user ends the conversation or says to go on to 01.

## Where it lives

- **The transcript.** Keep the whole conversation in the project's records location as it happened: every turn of the user and of the AI, in order, with who spoke and when, as the tool exported or transcribed it. Do not shorten, reorder, correct or translate it. A conversation held over several sittings keeps one transcript per sitting, in order, each with its date; a later change of mind is a new sitting, never an edit of an earlier one. The records location is the project's, or else the profile's. When it is a path in the repository, or neither names one, ask the user where to keep the transcript. When the tool cannot export the conversation, say so and ask the user how to keep it, since a summary alone is not a transcript.
- **The summary.** Write it beside the transcript and link the two. Point each of its lines to the turns it comes from, by time or turn number. Copy it into the product repository as `docs/00-conversation/summary.md`, unless the records location already keeps it there, and start the copy with the page's title and link, its last edit time and the time of the copy, as a copy of a human view starts ([stage-contract.md](stage-contract.md)). The records location is the truth: change the summary there, then refresh the copy.
- Both hold the user's plans and words. Keep the transcript out of the repository unless the user asks to put it there. In a public repository, ask before committing the summary as well, and keep personal data and private links out of the copy: where the records page's link is private, the copy's header gives its title alone. Without a copy, 01 names the summary page and the transcript as its inputs.
- Keep the transcript of a later conversation beside the first. Before 01's checkpoint has passed, it is one more input of the stage under way. After that, one that adds, removes or changes a goal, a feature or a constraint is a feature change ([changes.md](changes.md)).

## What the summary covers

The list below is a guide, not a form. Write what the conversation said, mark what it left open, and add nothing that it did not say. Where the conversation covered them:

- **Product and users.** What the product is and who uses it, by role.
- **Problem.** What those users cannot do now, or what it costs them, in the user's words.
- **Goals and non-goals.** What a first release must achieve, and what it leaves out on purpose.
- **First features.** The features of the first releases in order, with the one to build first. 02's feature list starts from these.
- **Constraints.** The time the user gives the work, platforms, money, technology that must or must not be used, and data and privacy limits.
- **Decisions.** The user's sentences that decided something, quoted, with the turns where they said them.
- **Evidence.** What the research found, each claim with its source linked by title, kept apart from the user's observations and from guesses, as the principles say.
- **Choices weighed.** Other directions talked about, and why the user left them.
- **Open questions.** What the conversation left open or unclear, with the passages that may be a decision or may be talk. 01 takes them up as hotspots.

## How to ask

Use this method to help the user explore the idea, not to turn the conversation into an interview form.

- **Decision tree.** Use the summary guide's product and users, problem, goals and non-goals, first features and constraints as starting branches. Under each, note the decisions that depend on it. Follow the user's interests; none of these branches is required. Keep a skipped branch as an open question.
- **Rounds.** Only ask a question once the decisions it depends on have been settled. In writing, put all relevant questions that can be answered independently of one another in one numbered message. Wait for the answers and work out the next round from them. A question that needs an answer from this round waits until a later one. In a voice conversation, ask one question at a time.
- **Recommendations and answers.** Give a recommended answer for each question, marked as a recommendation, not a decision. When asking several numbered questions in conversation, count a decision only for a question whose number the user names; a named range, such as "1 to 3", identifies every number in it. A short answer such as "all fine" answers one question at most, and none if it replies to several. If a prose answer gives particular answers without numbers, quote the user's words beside the matching question numbers and ask once which numbers the reply settles, instead of repeating the questions. Keep them open until the user names the numbers; if the clarification does not settle them, leave them open without asking again in the same round. These are conversation rules: in 01, a person's answer on the board still counts as its checkpoint procedure says. Do not keep asking in stage 0 about questions the user leaves open. A later stage asks again when it needs that input.
- **Facts and decisions.** Take the intended purpose, users and goals of the product from the user's words. For the branches under discussion, ask about that intent or read the user's earlier words before using existing product code or documents as material. Stage 0 can still leave any skipped branch open. These are decisions, not facts to infer from what is built. For facts, look up what can be found in the repository, documents or primary sources instead of asking the user for it. Tell the user what you found. In stage 0, put the findings with their sources in the summary's Evidence, apart from guesses; in 01, cite them on the board as the domain reference says. Use a subagent for research only if the host provides one and the work permits it. Leave decisions to the user, not the research or the AI's recommendations.
- **Questions better answered by seeing or trying something.** When an answer needs something to look at or try, do not press the user for words alone, as with the appearance or feel of a screen. Keep the question open and name the stage that can settle it, such as "decide from the mockup candidates in stage 09".
- **Ending the questions.** When there are no more useful questions to ask now, say so and show the remaining open questions, including what was skipped or left to a later stage. The user still ends stage 0 by ending the conversation or saying to go on to 01, even if questions remain. The method adds no checkpoint or required parts.

In stage 0, keep the existing records: every round, including the AI's recommendations and the user's answers, belongs in the whole transcript. Only the user's deciding words, quoted with their turns, enter the summary's Decisions.

The method draws on [grill-me](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/productivity/grill-me/SKILL.md) and [grilling](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/productivity/grilling/SKILL.md) at commit `c31e1691f9d22911b0819d8bf8e4624fdf190a9f` (2026-12-06, checked 2026-12-06 UTC), MIT ([LICENSE](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/LICENSE); copyright notice in the plugin's NOTICE). The method is rewritten for CORTHEX's conversation and records; no upstream skill text or code is bundled.

## Reading it in 01 and 02

1. The transcript is the source, and the summary is a map to it. Read the transcript, and use the summary to find your way in it.
2. Where the summary and the transcript differ, follow the transcript. Correct the summary in the records location, refresh its copy and say what you corrected.
3. Where a passage could be a decision or could be talk, such as an idea raised and dropped, an option weighed or a guess said aloud, ask the user. Quote the passage with its turn, one question each, using the rounds in How to ask above. Keep the stage's own checkpoint timing, owner and question limits; the rounds do not change those. Until the user answers, it is an open question, and nothing is built on it.
4. Name the turns of the transcript as the source of what comes from them: a requirement's source in 02, a context's or a hotspot's in 01.
5. What the conversation did not cover is a missing input of the stage that needs it, listed as every stage lists one. Look up facts as How to ask says. For an input that is still missing, ask about it rather than fill it in: the stage that needs an input asks for it now, before relying on it. Only defer questions that need later work to answer, naming that stage; do not treat a deferred question as a settled input.
6. Record that stage 0 has ended with `corthex-record`: the links to the transcript and the summary, the time of the copy, and the user's words to go on, with where they said them.
