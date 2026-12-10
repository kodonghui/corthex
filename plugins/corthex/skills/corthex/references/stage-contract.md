# Stage contract

Every CORTHEX stage fills the same six slots. The slots make each stage's work traceable to the stage before it, and they separate what people look at from what the AI reads and writes.

| Slot | Meaning |
| --- | --- |
| Inputs | Outputs of earlier stages that this stage reads, with their trace IDs |
| Outputs | Text sources this stage writes in the product repository |
| Human view | Where people look at and edit the stage's work |
| Sync | How the human view and the text source are kept in line, and which side is the truth |
| Human checkpoints | Moments when the user, or the delegate that the user named for the stage, fixes or approves the work before the next stage uses it. Each one first lists the approved items the work drops or changes, and asks about each on its own |
| Trace IDs | IDs this stage creates and passes on |

The human view can change from team to team, but the text source stays in one place in the repository, joined to tools through MCP servers or exports.

Record stage and workflow boundaries as they occur, by the [event dictionary](stage-contract-events.md).

## Stages

| Key | Stage | Skill | Creates IDs | Default source |
| --- | --- | --- | --- | --- |
| `01-domain` | Domain discovery | `corthex-discover` | CTX, TERM | `docs/01-domain/` |
| `02-prd` | PRD | `corthex-define` | REQ, POL | `docs/02-prd/brief.md`; `docs/02-prd/requirements.md`; `docs/02-prd/policies.md` |
| `03-user-flow` | User flow | `corthex-define` | FL | `docs/03-user-flow/` |
| `04-functional-spec` | Functional spec | `corthex-define` | SPEC | `docs/04-functional-spec/spec.md` |
| `05-erd` | ERD | `corthex-contract` | TBL | `db/schema.sql` |
| `06-api` | API | `corthex-contract` | API | `api/openapi.yaml` |
| `07-sitemap` | Sitemap | `corthex-screen` | SCR | `docs/07-sitemap/sitemap.yaml` |
| `08-screen-states` | Screen states | `corthex-screen` | screen states under SCR | `docs/08-screens/` |
| `09-mockup` | Mockup | `corthex-screen` | design tokens | `design/base.tokens.json` |
| `10-wbs` | WBS | `corthex-build` | TASK | `docs/10-wbs/wbs.md` |
| `11-development` | Development | `corthex-build` | none; links TASK and SPEC | the code and its tests |
| `12-qa` | QA | `corthex-build` | TC, BUG | `docs/12-qa/` |
| `13-presentation` | Presentation | `corthex-present` | SCENE | `docs/13-presentation/script.md` |
| `record` | Meetings, decisions, progress | `corthex-record` | DEC | the project's records location |

09's design policy and vote/coverage records are linked evidence, not changes to its source or IDs. The design policy's baseline is written before the first candidate, or before the first built screen when a project skips 09.

In the `feature` cycle, 01 and 02 run once, after stage 0's starting conversation, and 03 to 13 once per feature, which is no feature change while it changes no approved item ([feature-cycle.md](feature-cycle.md)).

02 writes the product brief first, then its feature list where applicable, requirements and policy definition. The latter is one living project-wide file, not release- or feature-scoped.

## Trace IDs

- Default format: a prefix, a hyphen and three digits, such as `REQ-001` or `POL-001` (kind `policy`).
- A project can set other prefixes, several prefixes for one kind (such as one per bounded context) and another number of digits in `.corthex/project.json` under `ids`, with these keys: `context`, `term`, `requirement`, `policy`, `flow`, `spec`, `table`, `api`, `screen`, `task`, `test`, `bug`, `decision`, `scene`. See [project.md](project.md).
- Never reuse or renumber an ID. Mark a removed item as removed, with the date, and keep its ID. Mark a deferred item as deferred, with the decision, the date to look at it again and its owner, and keep its ID.
- Each item names the IDs it comes from, such as `SPEC-014 ← REQ-003, FL-002`.
- A translation keeps its original's IDs and follows it ([project.md](project.md#translations)).
- A screen state or an API response is written after its ID with `#`: `SCR-002#empty`, `API-001#401`. Test cases name the responses and states they check.

## Who answers a checkpoint

The user answers every checkpoint unless their profile's `checkpoints` is whole, as [profile.md](profile.md) defines it: then the user answers the stages it lists and the delegate it names answers the others. A project can give the user more stages, never fewer ([project.md](project.md)). Read both settings from their files, never from a summary of them.

- Ask a delegate in the form of any checkpoint request, with one recommendation, its reason and the main argument against it. The delegate passes it, asks for changes, or passes it up to the user.
- A delegation covers a stage's checkpoint and nothing else. It never covers an action in `ask_before` or one that cannot be undone; a merge, a release or a deploy, unless the user's own words gave that one to the delegate; a waiver or the go/no-go at the release gate; a change to an item that the user approved in person or that a stage the user answers approved; or a change to `checkpoints` or `ask_before` themselves.
- A session never answers a checkpoint on work that it did itself, and neither does an agent that it started.
- A question that the delegate cannot judge, or that reads as product direction or taste, goes up to the user.
- Record a delegated pass, or a delegate's answer about an item, with the delegate's role, their words, where and when, and the decision that set the delegation. It is not the user's own approval, and no record says that it is.

## Changing approved work

After a stage's checkpoint, a feature change goes through every stage again from 01, and a bug fix is recorded and reproduced, then fixed in the document of the stage with its cause before the code; neither skips a step. Each approved item a change drops or changes is asked about on its own. A withdrawn pass sends the work back to its stage. See [changes.md](changes.md).

## Kinds of cases

Stages 04, 06, 08 and 12 go through one list of kinds of cases, so that every case the functional spec names has a response in the API contract, a state on the screen and a test: access, input, target, state changes, repeats, concurrency, limits, outside services, data exposure, empty and streamed answers, screen states and AI answers. Each of those stages' reference files gives the list with what that stage writes for each kind. A kind that cannot happen in a behaviour is marked as not applicable, with the reason.

## Source of truth

- `truth: source`: change the text source first, then update the human view.
- `truth: human`: people edit in the human view. Refresh the text copy from it and do not edit the copy directly. Start each copied file or item with where it came from and when: its link, the human view's last edit time if the tool shows one, and the refresh time.
- When the two sides differ, list the differences and ask before changing either side.
- When the copy is older than the human view's last edit, say so before you rely on it, and offer to refresh it.

## Default human views

When a project is registered, or a stage is set up for the first time, propose each stage's default human view.

On a project on the user's NEXUS server, NEXUS is every stage's default human view. It draws the DDD board of 01, the ERD of 05 and the sitemap of 07 as pictures and every other stage as a list of its items, from the text source on the default branch, and the user talks about the items and passes the checkpoints there. With NEXUS as the human view the source is the truth (`truth: source`), since NEXUS cannot edit yet. The tool in the table stays where people edit by hand or hold a workshop, such as the Miro board on which stage 01's steps run, since NEXUS draws the board only once the contexts have IDs; name it in `human` and say in `note` that NEXUS shows the stage too. [nexus-work.md](nexus-work.md) says how a project goes on NEXUS and how its work reaches it.

Without a NEXUS server, or for a project kept off it, propose the tool in this table. Each one keeps the stage's text source in the repository, and the AI can reach it through an MCP server, a command-line tool or the files themselves. When the user or the team picks another tool, record the choice as a decision, with the user's words and the date, and say it in the stage's `note`. A team that already works in a tool keeps it unless the team decides to move.

| Stage | Default human view without NEXUS, or for editing by hand | How the AI reaches it | Default `truth` |
| --- | --- | --- | --- |
| 01 Domain discovery | An event storming board in Miro | Miro's MCP server | `source` once the last checkpoint is passed |
| 02 PRD | A Notion brief page, a requirement database and a policy database (or page) | Notion's MCP server | `human` in a team project, otherwise `source` |
| 03 User flow | A Notion database, one row per flow with its Mermaid diagram; a Miro board for a workshop | Notion's or Miro's MCP server | `source` |
| 04 Functional spec | A Notion database, one row per SPEC | Notion's MCP server | `human` in a team project, otherwise `source` |
| 05 ERD | ERD Editor, with the diagram in the repository | ERD Editor's MCP server | `human` |
| 06 API | Swagger UI, or another viewer of the contract file | The contract file | `source` |
| 07 Sitemap | A board, a list and slides, drawn from the YAML | The AI draws them from the file | `source` |
| 08 Screen states | Grayscale wireframes, drawn from the screen definitions | The AI draws them from the files | `source` |
| 09 Mockup | Figma or Claude Design | Figma's MCP server; Claude Design in Claude Code | `source` for the tokens |
| 10 WBS | GitHub Projects, or a Notion database | `gh project`, or Notion's MCP server | `human` |
| 11 Development | Pull requests | `gh` or the GitHub MCP server | `source` |
| 12 QA | The test plan, test and run reports, and one Markdown file per bug | The files in the repository | `source` |
| 13 Presentation | Scene review document first; presentation files from the scene table after agreement | The AI writes the document, then builds the files after approval | `source` |

Each stage's reference file says how to work with its default tool.

## Human views the AI cannot reach

At the start of a stage, check whether this session can reach the human view through an MCP server, a connector or an API. Some tools offer none and only import and export files. For such a tool:

- The text copy is only as fresh as the last export a person made. Ask for a new export at the start of the stage and before each human checkpoint, and give the date of the copy you used when you report.
- With `truth: human`, give each change you propose as a list a person can apply in the tool, item by item, or as a file the tool can import. Until a newer export shows the change, report it as proposed, not as done.
- With `truth: source`, a change is done once it is in the source. Give the person the file to import and the steps to import it, and report the tool as not yet updated until a newer export shows the change.
