# Starting brief

In the feature cycle, stage 0 comes before 01 domain discovery; a project without `cycle` may use it too, and 01 then reads the brief as an input without waiting for it. The user talks the product idea through with an AI, by voice or in writing, with research where it helps, and the conversation ends with a starting brief: the input that 01 and 02 read first. Stage 0 has no stage key, no trace IDs and no checkpoint. The brief holds the user's own words, and 01 starts from it once it is ready.

## Where it lives

- The brief is written where the conversation happens, such as a page in the project's records location. Copy it into the product repository as `docs/00-brief/brief.md`, and start the copy with the page's title and link, its last edit time and the time of the copy, as a copy of a human view starts ([stage-contract.md](stage-contract.md)). The page is the truth: change it there, then refresh the copy.
- The brief holds the user's plans and words. In a public repository, ask before committing it, and keep personal data and private links out of the copy; without a copy, 01 names the page as its input.
- Once 01 has started, a change to the brief that adds, removes or changes a goal, a feature or a constraint is a feature change ([changes.md](changes.md)).

## What it holds

Required, since 01 and 02 cannot start well without them:

1. **Product and users.** What the product is, in one or two sentences, and who uses it, by role.
2. **Problem.** What those users cannot do now, or what it costs them, in the user's words.
3. **Goals and non-goals.** What a first release must achieve, and what it leaves out on purpose.
4. **First features.** The features of the first releases in order, one line each, with the one to build first. 02's feature list starts from these.
5. **Constraints.** The time the user gives the work, platforms, money, technology that must or must not be used, and data and privacy limits. Write "none" for a kind that has none.
6. **The user's words.** The sentences in which the user decided the parts above, quoted, with where and when they said them.
7. **Go.** The user's own words to start, with where and when. A brief without them is not ready.

Optional:

- **Evidence.** What the research found, each claim with its source linked by title, kept apart from the user's observations and from guesses, as the principles say.
- **Choices weighed.** Other directions talked about, and why the user left them.
- **Open questions.** Questions the conversation left open; 01 takes them up as hotspots.

## Ready for 01

1. Check the brief against the required parts. For each one that is missing or unclear, ask the user once, with a question of its own and a recommendation where you have one, in one numbered message.
2. In the feature cycle, do not start 01 while a required part is missing, unless the user says to start without it. 01 then lists the missing part among its inputs, as every stage lists a missing input.
3. 01 reads the brief at its step 0: the product, its users, the problem and the goals in the user's own words, and the scope from the goals and non-goals. The open questions become hotspots. 02 reads the first features and the constraints, and the brief is named as a source of the requirements that come from it.
4. Record that stage 0 has ended with `corthex-record`: the brief's link, the time of the copy and the user's words to start.
