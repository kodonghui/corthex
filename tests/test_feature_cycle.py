"""Checks the feature cycle: stages run once or per feature, the starting conversation, and how a checkpoint waits."""

import json
import unittest

from _common import PLUGINS, ROOT, read_text, section, split_frontmatter
import test_hub
from test_delegation import STAGE_SKILLS
from test_stages import table

SKILLS = PLUGINS / "corthex" / "skills"
CORE = SKILLS / "corthex" / "references"


class CycleTest(unittest.TestCase):
    """The user decided (2026-11-29) that 0, 01 and 02 run once per project and the rest per feature."""

    def setUp(self):
        self.text = read_text(CORE / "feature-cycle.md")

    def test_two_cycles_and_the_old_order_stays_for_a_project_without_one(self):
        cycles = {row[0]: row for row in table(self.text.split("## Stages and checkpoints", 1)[0])}
        self.assertEqual(set(cycles), {"`feature`", "`project`, or not set"})
        self.assertIn("`brief`, `domain`, `requirements`", cycles["`feature`"][1])
        self.assertIn("`user-flow` through `presentation`", cycles["`feature`"][2])
        self.assertIn("so an upgrade does not change the order of a project under way", self.text)
        # Registering a repository whose stages have started keeps its order too.
        self.assertIn("Propose `feature` when a project is registered before any of its stages has started", self.text)
        self.assertIn("A repository whose stages are already under way is registered without `cycle`", self.text)
        row = next(line for line in read_text(CORE / "project.md").splitlines() if line.startswith("| `cycle` |"))
        for rule in ("Not set, or in any other form, it counts as `project`", "Propose `feature` when a project is "
                     "registered", "change it only on the user's word, recorded as a decision"):
            with self.subTest(rule=rule):
                self.assertIn(rule, row)
        # A session-start context may leave the field out.
        self.assertIn("Read `cycle` from `.corthex/project.json` itself, never from a summary of it", self.text)
        with open(SKILLS / "corthex" / "assets" / "project.example.json", encoding="utf-8") as handle:
            self.assertIn(json.load(handle)["cycle"], ("feature", "project"))

    def test_the_arrangement_names_every_stage_and_keeps_the_owner_rules(self):
        stages = section(self.text, "## Stages and checkpoints")
        rows = [row[0] for row in table(stages)]
        self.assertEqual(rows, ["0 Starting conversation", "`brief`", "`domain`", "`requirements`", "`user-flow`",
                                "`service-flow`", "`wireframe`", "`functional-spec`, `erd`, `api`, `integration`, `wbs`",
                                "`mockup`", "`development`", "`qa`", "`presentation`"])
        for rule in (
            "Without that setting the user answers every checkpoint, in either cycle",
            "`\"user\": [\"brief\", \"domain\", \"wireframe\", \"mockup\", \"qa\"]`",
            "The session that wrote a stage never passes it",
            "never placeholder text alone",
            "Keep personal data and secrets out of the page",
            "The delegate against the transcript",
            "undecided product direction goes to the user",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, stages)

    def test_features_have_keys_statuses_and_records(self):
        features = section(self.text, "## Features")
        self.assertIn("and never `all`, which a requirement names when it holds for every feature", features)
        self.assertIn("`planned`, `in_progress`, `released`, `deferred` and `removed`", features)
        records = section(self.text, "## Records")
        self.assertIn("Start the stage's next action with the feature key and a colon", records)
        for rule in ("set the stage's record back to `in_progress` with that feature in its next action",
                     "also record each pass with `corthex-record`", "the records of each pass",
                     "With parts, each part's `requirements` lists that part's features, and each part goes through its own list"):
            with self.subTest(rule=rule):
                self.assertIn(rule, records)
        # A mockup shows data shaped like the product's, and real records only on the user's word.
        self.assertIn("sample data shaped like the project's real records, with their fields, lengths and amounts", self.text)
        self.assertNotIn("may be shown", self.text)

    def test_shared_sources_change_by_difference(self):
        shared = section(self.text, "## Shared sources")
        for rule in ("never one per feature", "as a difference from the version its last passed checkpoint approved",
                     "changes only through [changes.md](changes.md)", "check the shared sources as a whole"):
            with self.subTest(rule=rule):
                self.assertIn(rule, shared)

    def test_reading_a_stage_passes_nothing(self):
        reading = section(self.text, "## Reading a stage to the user")
        self.assertIn("Reading passes nothing", reading)
        self.assertIn("one at a time", reading)

    def test_the_entry_skill_and_the_contract_point_to_it(self):
        self.assertIn("(references/feature-cycle.md)", read_text(SKILLS / "corthex" / "SKILL.md"))
        # A listed feature's own run is not a feature change, in the always-read text as in changes.md.
        self.assertIn("a listed feature's run from `user-flow` is not one while it changes no approved item",
                      section(read_text(SKILLS / "corthex" / "SKILL.md"), "## 5. Change approved work"))
        self.assertIn("`user-flow` through `presentation` run per feature, which is no feature change while it changes no approved item",
                      read_text(CORE / "stage-contract.md"))
        self.assertIn("(references/starting-conversation.md)", read_text(SKILLS / "corthex" / "SKILL.md"))
        self.assertIn("(feature-cycle.md)", section(read_text(CORE / "stage-contract.md"), "## Stages"))
        for skill in STAGE_SKILLS:
            steps = section(read_text(SKILLS / skill / "SKILL.md"), "## How a stage runs")
            with self.subTest(skill=skill):
                self.assertIn("In a feature cycle, stages `user-flow` through `presentation` read the feature's inputs and the shared sources whole", steps)
                self.assertIn("Then wait for the answer; a withdrawn pass goes by the `corthex` change procedure", steps)

    def test_the_entry_description_routes_feature_changes_and_bug_fixes(self):
        fields, _ = split_frontmatter(read_text(SKILLS / "corthex" / "SKILL.md"))
        self.assertIn("add, remove or change a feature or fix a bug in a project whose stages were approved",
                      fields["description"])


class StartingConversationTest(unittest.TestCase):
    """The user chose (2026-11-29) the whole conversation and a summary over a one-page brief with required parts."""

    def setUp(self):
        self.text = read_text(CORE / "starting-conversation.md")

    def test_stage_0_keeps_the_whole_transcript_and_a_summary(self):
        intro = self.text.split("\n## ", 1)[0]
        self.assertIn("the whole conversation, word for word, as a transcript, and a summary of it", intro)
        self.assertIn("no checkpoint and no required parts", intro)
        where = section(self.text, "## Where it lives")
        for rule in ("in the project's records location as it happened", "Do not shorten, reorder, correct or translate it",
                     "a later change of mind is a new sitting, never an edit of an earlier one",
                     "a summary alone is not a transcript", "Point each of its lines to the turns it comes from",
                     # Another agent can hold the conversation and pass on only parts of it.
                     "or another agent held it and passed on only parts of it, say at the top of the summary what you have",
                     "Ask that agent for the whole transcript first; ask the user how to keep the conversation when "
                     "nobody can export it",
                     "`docs/00-conversation/summary.md`", "Keep the transcript out of the repository unless the user asks",
                     # Records kept in the repository, or none, give the transcript no place of its own.
                     "The records location is the project's, or else the profile's",
                     "When it is a path in the repository, or neither names one, ask the user",
                     # Before 01 passes nothing is approved, so a later conversation is no feature change yet.
                     "Before the brief's checkpoint has passed, it is one more input of the stage under way",
                     "In a public repository, ask before committing the summary as well"):
            with self.subTest(rule=rule):
                self.assertIn(rule, where)

    def test_the_summary_is_a_guide_and_nothing_waits_for_it(self):
        self.assertIn("is a guide, not a form", section(self.text, "## What the summary covers"))
        # The parts of the summary hold nothing back: no stage waits for them to be filled.
        for gate in ("Required", "do not start 01", "is not ready"):
            with self.subTest(gate=gate):
                self.assertNotIn(gate, self.text)

    def test_reference_mockups_are_optional_and_stay_in_stage_zero(self):
        intro = self.text.split("\n## ", 1)[0]
        self.assertIn("no stage key, no trace IDs, no checkpoint and no required parts", intro)
        self.assertIn("It is optional. The conversation goes on the same way without one",
                      section(self.text, "## Reference mockups"))
        entry = read_text(SKILLS / "corthex" / "SKILL.md")
        routes = table(section(entry, "## 4. Route to a stage"))
        self.assertIn(["—", "Starting conversation (stage 0), with optional reference mockups",
                       "[references/starting-conversation.md](references/starting-conversation.md)"], routes)
        cycle = section(read_text(CORE / "feature-cycle.md"), "## Stages and checkpoints")
        starting = next(row for row in table(cycle) if row[0] == "0 Starting conversation")
        self.assertIn("None: the transcript holds the user's own words, and a reference mockup approves nothing",
                      starting[2])
        self.assertIn("[참고 시안](../plugins/corthex/skills/corthex/references/"
                      "starting-conversation.md#reference-mockups)을 선택 사항으로 활용할 수 있습니다.",
                      read_text(ROOT / "docs" / "architecture.ko.md"))

    def test_reference_mockups_follow_the_users_purpose_and_show_distinct_directions(self):
        procedure = section(self.text, "## Reference mockups")
        for rule in (
            "**Offer it once.**",
            "When the user asks for one, skip the offer",
            "When the user declines, go on in words and do not offer again",
            "Draw after the user has said in their own words who uses the product and to do what",
            "One line is enough. When they have not said it, ask that one question before drawing",
            "Only while planning in words, offer to look at originals once",
            "find and show originals immediately, even without a project or brief",
            "Use the request and mark any assumptions when preparing that board",
            "If the user declines the planning offer, draw two or three clearly different directions with the same content, never recolours of one",
            "Skip the originals record in that case",
            "Keep that choice for later mockups in the conversation unless the user asks for originals",
            "Once a board is shown, use the `pick` selection and retry rules",
            "Stage 0 needs no brief, screen definitions, SCR IDs, tokens, policy, candidate manifest or blind vote",
            "Hand over each direction with its label, as a page or picture that opens",
            "say that the data is made up and list what you added that the user did not say",
            "Keep both notes out of the screen itself",
            "revise into a new version",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, procedure)

    def test_reference_mockup_records_keep_versions_reactions_and_open_questions(self):
        where = section(self.text, "## Where it lives")
        self.assertIn("Keep every version beside the transcript, each in a file or at an address of its own", where)
        self.assertIn("never overwrite the one the user reacted to", where)
        self.assertIn("Continue the letters in a later sitting.", where)
        self.assertIn("and treat the reference mockups the same way", where)
        summary = section(self.text, "## What the summary covers")
        self.assertIn("Each version's link, what the user liked and disliked about it, quoted with the turns", summary)
        self.assertIn("Keep the notes on invented data and added items with the version", summary)
        self.assertIn("Each feature, piece of data or step that only a reference mockup shows belongs here "
                      "unless the user has already said no to it.", summary)
        self.assertIn("compare every version with the user's words", summary)
        self.assertIn("List each extra field, control or step that still has no answer of its own, "
                      "even one missed when the version was shown", summary)
        self.assertIn("When a mockup repeats an item or groups items under one action, list one question on how many items "
                      "that action can cover if the user left it open.", summary)
        self.assertIn("Put shared or per-item scope into that value's own question. "
                      "If the user already asked for the value, list its scope as a question by itself. "
                      "Do this when the mockup raises it and the user has left it open.", summary)
        self.assertIn("Listing it is enough: do not hold the summary back to ask", summary)
        self.assertIn("When the user asks to wrap up, leave the questions in the summary", summary)
        procedure = section(self.text, "## Reference mockups")
        for rule in ("Name the version in the turn that shows it", "A reaction to the look decides only the look",
                     "It settles no feature, data or flow in the picture. "
                     "Quote it under Reference mockups in the summary, not under Decisions.",
                     "Whatever only the mockup shows is an open question until the user answers it.",
                     "Ask about each as a question of its own",
                     "Until the user answers, keep it out of the summary's goals, first features and decisions",
                     "When the user says no, take it out of the next version and record the answer under Decisions."):
            with self.subTest(rule=rule):
                self.assertIn(rule, procedure)

    def test_downstream_stages_use_reference_mockups_only_as_references(self):
        catalog = {
            "brief": ("corthex-define", "Treat anything shown only in a reference mockup as an open question unless the user has already said no to it. Keep it out of the draft features."),
            "domain": ("corthex-discover", "Treat what only a stage 0 reference mockup shows as a hotspot unless the user has already said no to it. Leave it off the event timeline."),
            "requirements": ("corthex-define", "This includes a feature that only a reference mockup shows"),
            "mockup": ("corthex-screen", "It counts as no approved direction, candidate, vote or checkpoint pass"),
        }
        for stage, (skill, rule) in catalog.items():
            with self.subTest(stage=stage):
                text = read_text(SKILLS / skill / "references" / (stage + ".md"))
                inputs = next(line for line in text.splitlines() if line.startswith("| Inputs |"))
                self.assertIn("reference mockups as reference material only", inputs)
                self.assertIn(rule, text)
        reading = section(self.text, "## Reading it in brief, domain and requirements")
        self.assertIn("The source of a goal, a term, a feature, a policy or a requirement is the turn where the user "
                      "said it. What only the mockup shows is an open question, as item 3 says, unless the user has "
                      "already said no to it.", reading)
        mockup = read_text(SKILLS / "corthex-screen" / "references" / "mockup.md")
        rules = section(mockup, "## Rules for candidates")
        self.assertIn("Make the candidates anew from the contracts", rules)
        self.assertIn("The look the user picked may be the starting point of one candidate", rules)
        self.assertIn("The user has already seen every stage 0 direction, so record a break in the blinding for each "
                      "candidate that starts from or resembles one.", rules)

    def test_screen_skills_route_early_screen_requests_to_the_stage_zero_procedure(self):
        screen = read_text(SKILLS / "corthex-screen" / "SKILL.md")
        notes = section(screen, "## Notes for these stages")
        self.assertIn("While talking the product through before its brief, use stage 0 for reference mockups", notes)
        self.assertIn("Follow the `corthex` skill's starting conversation reference and skip this skill's stage inputs",
                      notes)
        uxui = read_text(SKILLS / "corthex-uxui" / "SKILL.md").split("\n## ", 1)[0]
        self.assertIn("Keep stage 0 reference mockups quick", uxui)
        self.assertIn("Follow the `corthex` skill's starting conversation reference", uxui)
        self.assertIn("run the line break and contrast checks and look at the render yourself", uxui)
        self.assertIn("Skip the Rules file step", uxui)
        references = read_text(SKILLS / "corthex-uxui" / "references" / "design-references.md")
        self.assertIn("set `stage0` and fill only `actor_task` and `enjoy`", references)

    def test_direct_screen_requests_find_originals_without_the_stage_zero_offer(self):
        entry = read_text(SKILLS / "corthex" / "SKILL.md").split("## 1. Read the profile", 1)[0]
        self.assertIn("Direct screen requests start with `corthex-uxui`'s vision", entry)
        self.assertIn("Changes to approved work follow section 5", entry)
        self.assertIn("Otherwise show originals immediately for an open look, even without a project or brief", entry)
        uxui = read_text(SKILLS / "corthex-uxui" / "SKILL.md")
        references = read_text(SKILLS / "corthex-uxui" / "references" / "design-references.md")
        for source in (uxui, references):
            with self.subTest(source=source.splitlines()[0]):
                self.assertIn("find and show originals immediately in `pick`, even without a project or brief", source)
                self.assertIn("Offer originals once only during stage 0 planning in words", source)
        find_and_show = section(references, "## Find and show")
        self.assertIn("Without a product brief, fill those fields from the request and reasonable defaults", find_and_show)
        self.assertIn("Use `none` for `token` when no design token applies", references)

    def test_the_entry_and_records_skills_route_a_starting_conversation_summary(self):
        fields, _ = split_frontmatter(read_text(SKILLS / "corthex" / "SKILL.md"))
        self.assertIn("summarize the starting conversation (stage 0)", fields["description"])
        records = read_text(SKILLS / "corthex-record" / "SKILL.md")
        self.assertIn("follow the `corthex` skill's starting conversation reference for the transcript, summary, "
                      "reference mockups and what the user's words decide", records)

    def test_question_rounds_follow_decision_dependencies_not_a_required_form(self):
        how = section(self.text, "## How to ask")
        for rule in ("product and users, problem, goals and non-goals, first features and constraints",
                     "note the decisions that depend on it", "none of these branches is required",
                     "Keep a skipped branch as an open question",
                     "Only ask a question once the decisions it depends on have been settled",
                     "all relevant questions that can be answered independently of one another in one numbered message",
                     "Wait for the answers and work out the next round from them",
                     "A question that needs an answer from this round waits until a later one",
                     "In a voice conversation, ask one question at a time",
                     "marked as a recommendation, not a decision",
                     "When asking several numbered questions in conversation",
                     "count a decision only for a question whose number the user names",
                     'a named range, such as "1 to 3", identifies every number in it',
                     'A short answer such as "all fine" answers one question at most, and none if it replies to several',
                     'identifying a number or saying "as recommended" does not settle the intent on its own',
                     "apply Facts and decisions below before counting a decision",
                     "In any round of several numbered questions, if a prose answer gives particular answers without numbers",
                     "quote the user's words beside the matching question numbers",
                     "ask once which numbers the reply settles",
                     "instead of repeating the questions",
                     "Keep them open until the user names the numbers",
                     "if the clarification does not settle them, leave them open without asking again in the same round",
                     "in `domain`, a person's answer on the board still counts as its checkpoint procedure says",
                     "Do not keep asking in stage 0 about questions the user leaves open",
                     "A later stage asks again when it needs that input"):
            with self.subTest(rule=rule):
                self.assertIn(rule, how)

    def test_the_ai_finds_facts_and_defers_questions_that_need_later_evidence(self):
        how = section(self.text, "## How to ask")
        for rule in ("Take the intended purpose, users and goals of the product from the user's words",
                     "A bare assent to an AI-proposed intent does not supply those words",
                     "ask about that intent or read the user's earlier words before using existing product code or documents as material",
                     "Stage 0 can still leave any skipped branch open",
                     "These are decisions, not facts to infer from what is built",
                     "For facts, look up what can be found in the repository, documents or primary sources instead of asking the user",
                     "In stage 0, put the findings with their sources in the summary's Evidence, apart from guesses",
                     "in `domain`, cite them on the board as the domain reference says",
                     "only if the host provides one and the work permits it",
                     "Leave decisions to the user",
                     "If the user already declined, go on in words without offering again",
                     "Keep the question open and name the stage that can settle it",
                     "decide from the mockup candidates in stage `mockup`"):
            with self.subTest(rule=rule):
                self.assertIn(rule, how)

    def test_questions_end_without_an_extra_gate_and_keep_the_existing_records(self):
        how = section(self.text, "## How to ask")
        for rule in ("When there are no more useful questions to ask now, say so and show the remaining open questions",
                     "The user still ends stage 0 by ending the conversation or saying to go on to `brief`, even if questions remain",
                     "The method adds no checkpoint or required parts",
                     "every round, including the AI's recommendations and the user's answers, belongs in the whole transcript",
                     "Only the user's deciding words, quoted with their turns, enter the summary's Decisions"):
            with self.subTest(rule=rule):
                self.assertIn(rule, how)

    def test_domain_preparation_and_hotspots_use_the_question_method(self):
        domain = read_text(SKILLS / "corthex-discover" / "references" / "domain.md")
        steps = section(domain, "## Steps")
        prepare = next(line for line in steps.splitlines() if line.startswith("- **Step 0 "))
        hotspots = next(line for line in steps.splitlines() if line.startswith("- **Step 4 "))
        for step in (prepare, hotspots):
            with self.subTest(step=step.split("**")[1]):
                self.assertIn('"How to ask" section of the `corthex` skill\'s starting conversation reference', step)
        self.assertIn("Even without a stage 0 transcript", prepare)
        purpose = prepare.index("Establish the user's purpose from their words first")
        existing = prepare.index("Only then read the existing code and documents")
        self.assertLess(purpose, existing)
        self.assertIn("do not use the existing code or documents to answer that question", prepare)
        self.assertIn("Set the way of working before the board work, defaulting to draft and correct unless the user chooses another", prepare)
        self.assertIn("At the first stop for the user in the Ways of working table, ask only questions whose dependencies are settled", prepare)
        self.assertIn("keeping that stop's checks and any checkpoint question limits below", prepare)
        self.assertIn("If the purpose is still open, wait for the user's words before reading existing material or drafting dependent work", prepare)
        self.assertIn("not stops of steps 1 to 9 in the Ways of working table or checkpoint questions", prepare)
        self.assertIn("the checkpoint question limits do not postpone a missing input needed now", prepare)
        self.assertIn("continue only with work that does not need it", prepare)
        self.assertIn("Keep that input open with its dependency noted, and ask again before beginning the work that needs it", prepare)
        self.assertIn("Keep every non-blocking unasked or unanswered question, including those over a question limit, as an open hotspot", prepare)
        self.assertIn("keep the chosen way of working's stops", prepare)
        self.assertIn("do not add, move or bypass a checkpoint", prepare)
        self.assertIn("one question per hotspot", hotspots)
        self.assertIn("the stage that can settle it where it needs later work", hotspots)
        self.assertIn("Mark them; do not solve them now", hotspots)
        self.assertIn("keeping the question limits, owners and timing of this stage's checkpoints and its rule for answers on the board; do not add or bypass a checkpoint", hotspots)

    def test_01_and_02_follow_the_transcript_and_ask_about_unclear_passages(self):
        reading = section(self.text, "## Reading it in brief, domain and requirements")
        for rule in ("The transcript is the source, and the summary is a map to it",
                     "Where the summary and the transcript differ, follow the transcript",
                     "Where a passage could be a decision or could be talk", "ask the user",
                     "Quote the passage with its turn, one question each, using the rounds in How to ask above", "nothing is built on it",
                     "Keep the stage's own checkpoint timing, owner and question limits; the rounds do not change those",
                     "Look up facts as How to ask says", "Ask for it when its answer could change the result, before relying on it",
                     "Otherwise record your assumption and continue",
                     "Only defer questions that need later work to answer, naming that stage",
                     "do not treat a deferred question as a settled input"):
            with self.subTest(rule=rule):
                self.assertIn(rule, reading)
        for path in (SKILLS / "corthex-discover" / "references" / "domain.md",
                     SKILLS / "corthex-define" / "references" / "requirements.md"):
            inputs = next(line for line in read_text(path).splitlines() if line.startswith("| Inputs |"))
            with self.subTest(stage=path.stem):
                self.assertIn("the transcript of stage 0", inputs.lower())
                self.assertIn("read as the `corthex` skill's starting conversation reference says", inputs)
                # A project without stage 0 has another input in its place.
                self.assertTrue("or else the product idea" in inputs or "where there is one" in inputs)
        self.assertIn("that the user did not decide in their own words in the transcript is asked of the user",
                      read_text(SKILLS / "corthex-define" / "references" / "requirements.md"))
        # A private records link stays out of a public copy, header included.
        self.assertIn("where the records page's link is private, the copy's header gives its title alone",
                      section(self.text, "## Where it lives"))
        # The brief is written first; the feature list still precedes its requirements.
        prd = read_text(SKILLS / "corthex-define" / "references" / "requirements.md")
        self.assertIn("Read the approved product brief", prd)
        self.assertIn("\n2. In a feature cycle, reconcile the draft feature list", prd)
        self.assertIn("its context (CTX), in a feature cycle its feature,", prd)
        # The template names the turns that a requirement comes from, as the reading rules ask.
        rows = table(test_hub.output_blocks("corthex-define", "02-prd")[1].split("## Requirements", 1)[1])
        self.assertTrue(rows)
        for row in rows:
            with self.subTest(requirement=row[0]):
                self.assertRegex(row[6], r"^Starting conversation, \d{4}-\d{2}-\d{2}, turns? \d+")


class ApprovalTest(unittest.TestCase):
    """A one-word yes was once read as approval of seven open questions; it passes one request only."""

    def test_a_short_answer_passes_one_request(self):
        approval = section(read_text(CORE / "principles.md"), "## Approval")
        self.assertIn("\"all approved\" answers one question at most, and none of several", approval)
        ask = section(read_text(CORE / "nexus-work.md"), "## Ask for a checkpoint")
        self.assertIn("answers one question at most: the request it replies to, when that message asked nothing else", ask)
        self.assertIn("or a stage together with another question in the same message", ask)
        decisions = read_text(SKILLS / "corthex-record" / "references" / "decisions.md")
        self.assertIn("decides one question at most", decisions)
        self.assertIn("it decides none of them until the user names each", decisions)


class WaitTest(unittest.TestCase):
    def setUp(self):
        self.nexus = read_text(CORE / "nexus-work.md")

    def test_a_checkpoint_request_is_followed_by_a_wait(self):
        ask = section(self.nexus, "## Ask for a checkpoint")
        for rule in ("Start no work that depends on the pass", "whose turn it is, the user's or the delegate's", "with `address_as` for the user",
                     "send the coordinator that line as well", "Do not poll or schedule a wake-up for the answer"):
            with self.subTest(rule=rule):
                self.assertIn(rule, ask)
        # The read before a request is fresh, so --if-due would not read again for a day and would miss the pass.
        again = section(self.nexus, "## Read the to-do again")
        self.assertIn("While a checkpoint request waits, at the start of each turn, also without `--if-due`", again)
        # A withdrawal shows before work built on the pass is merged, and the once-a-day read stays elsewhere.
        self.assertIn("Before each merge of stage work, such as a stage's draft of documents or a pull request of a later "
                      "stage, also without `--if-due`", again)
        self.assertIn("Where a unit of stage work starts or ends, run `todo PROJECT --session SESSION --if-due --json`", again)
        self.assertIn("from the delegate's answer for a delegated stage", ask)
        # Work that does not depend on the pass goes on; the line comes when the turn ends.
        self.assertIn("other work goes on. When the turn ends, end it with one line", ask)
        self.assertNotIn("사용자님", self.nexus)
        # The summary that every stage skill loads names the same moments.
        self.assertIn("once daily where work starts or ends, and afresh before each checkpoint request or "
                      "merge and each turn while a request waits", section(read_text(SKILLS / "corthex" / "SKILL.md"), "## Work in NEXUS"))
        take = section(self.nexus, "## Take up a pass or a withdrawal")
        self.assertNotIn("with it otherwise", take)
        # A withdrawal can come after the pass is recorded, while work built on it goes on; either moment reads.
        self.assertIn("at each of two moments: when a turn starts while its stage waits for a pass, and before each merge "
                      "of stage work", take)
        for rule in ("without `--if-due` whatever the turn's message says", "**Passed.**", "**Withdrawn**", "**Still waiting.**",
                     "counts the same as a press in NEXUS", "send no press for it"):
            with self.subTest(rule=rule):
                self.assertIn(rule, take)

    def test_a_withdrawn_pass_sends_the_work_back(self):
        changes = read_text(CORE / "changes.md")
        self.assertIn("[A pass withdrawn](#a-pass-withdrawn)", section(changes, "## Which procedure"))
        withdrawn = section(changes, "## A pass withdrawn")
        steps = [withdrawn.index("\n%d. " % number) for number in range(1, 5)]
        self.assertEqual(steps, sorted(steps))
        for rule in ("takes effect at once", "Merge none of them meanwhile", "close or delete none either",
                     "Set the stage to `in_progress`", "ask for its checkpoint again", "stays released",
                     # The stages that passed on the withdrawn one do not stay done meanwhile.
                     "Set each later stage that passed on it back to `in_progress` as well",
                     "work that it drops is closed or dated as Feature change's step 5 says",
                     # A feature's withdrawn pass leaves the records of another feature's passes as they are.
                     "When the withdrawn pass is one feature's, in a feature cycle, a stage whose record holds another "
                     "feature's pass stays as it is, the withdrawn stage included"):
            with self.subTest(rule=rule):
                self.assertIn(rule, withdrawn)
        self.assertIn("A withdrawn pass sends the work back to its stage",
                      section(read_text(CORE / "stage-contract.md"), "## Changing approved work"))

    def test_pins_are_read_fixed_and_marked_handled(self):
        pins = section(self.nexus, "## Pins on a picture")
        for rule in ("Until then this section holds for comments on a picture's items",
                     "only the words it quotes from the user are; the rest is a proposal",
                     "together in one pull request", "reply on each pin with the pull request's link",
                     "is asked about on its own first", "Fix the other pins meanwhile, and this one after the answer",
                     "After the merge and the push",
                     "`decide PROJECT COMMENT --link HTTPS_URL`", "stays open, with a reply that says why",
                     # A fix goes where the stage's truth is, and an AI's own proposal is not the user's request.
                     "where the stage's truth is", "in the human view and then its copy where `truth` is `human`",
                     "an AI's own proposal in a pin goes to the user first"):
            with self.subTest(rule=rule):
                self.assertIn(rule, pins)
        # The read before a checkpoint request comes after the draft's merge and push, so nothing stands in for it.
        self.assertNotIn("serves both", section(self.nexus, "## Read the to-do again"))
        # Only a request sent to NEXUS can be passed there.
        self.assertIn("say in that line, for a request sent to NEXUS, that a pass there takes effect",
                      section(self.nexus, "## Ask for a checkpoint"))
        # A feature change in the feature cycle also changes the other features' items that the answers name.
        self.assertIn("in each later stage the items of other features that the answers change, defer or remove",
                      read_text(CORE / "changes.md"))
        # A feature that a change adds waits for its turn, since features go one at a time.
        for rule in ("goes through its own cycle from `user-flow` in its turn", "a feature not yet released at its place in the list's order",
                     "a released one after the feature under way has passed its release gate"):
            with self.subTest(rule=rule):
                self.assertIn(rule, read_text(CORE / "changes.md"))
        # While the stage waits, the to-do lists no checkpoint of it to show yet.
        self.assertIn("`show` for the stage's checkpoint once the to-do lists one", section(self.nexus, "## Take up a pass or a withdrawal"))
        # The entry skill keeps one copy of the NEXUS question, with its condition, in Work in NEXUS.
        entry = read_text(SKILLS / "corthex" / "SKILL.md")
        self.assertEqual(entry.count("ask once to put it there"), 1)
        self.assertIn("Whether to put a project there is asked once, as Work in NEXUS below says, and the answer written as "
                      "`on_nexus`.",
                      section(entry, "## 2. Find the project"))


class NumberedAnswerTest(unittest.TestCase):
    def test_a_question_the_answer_does_not_name_stays_open(self):
        domain = read_text(SKILLS / "corthex-discover" / "references" / "domain.md")
        self.assertIn("a question that the answer does not name stays open", domain)
        self.assertIn("apply the starting conversation reference's Facts and decisions rule before counting an intent decision", domain)
        self.assertNotIn("name only the numbers to change", domain)


class PrdTemplateTest(test_hub.HubCase):
    """The hub reads the PRD's feature list without taking a feature row for an item."""

    def test_the_feature_list_template_keeps_its_requirements(self):
        blocks = test_hub.output_blocks("corthex-define", "02-prd")
        self.assertEqual(len(blocks), 2)
        self.assertIn("| Feature | Name | For | In scope | Out of scope | Depends on | Order | Status |", blocks[1])
        self.write(self.repo / "docs/02-prd/requirements.md", blocks[1])
        self.project(cycle="feature")
        snapshot = self.snapshot()
        items = {ident: item for ident, item in self.items(snapshot).items() if item["stage"] == "02-prd"}
        self.assertEqual(sorted(items), ["REQ-001", "REQ-002", "REQ-003", "REQ-004"])
        self.assertEqual({item["kind"] for item in items.values()}, {"requirement"})
        self.assertEqual(items["REQ-003"]["type"], "non-functional")
        self.assertEqual([check for check in snapshot["checks"] if check["level"] == "error"], [])


if __name__ == "__main__":
    unittest.main()
