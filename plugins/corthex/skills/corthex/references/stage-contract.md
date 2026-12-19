# Stage contract

Six shared slots distinguish human views from text sources and trace work to earlier stages.

| Slot | Meaning |
| --- | --- |
| Inputs | Outputs of earlier stages that this stage reads, with their trace IDs |
| Outputs | Text sources this stage writes in the product repository |
| Human view | Where people look at and edit the stage's work |
| Sync | How the human view and the text source are kept in line, and which side is the truth |
| Human checkpoints | Approval by the user, or the delegate that the user named for the stage, before downstream use; first ask separately about each approved item dropped or changed |
| Trace IDs | IDs this stage creates and passes on |

Teams choose human views; each text source stays in one repository location, connected through MCP or exports.

Record stage and workflow boundaries as they occur, by the [event dictionary](stage-contract-events.md).

## Stages

Numbers are display order, never keys. Stage 0 and records (`record`, DEC) have no numbered stage key.

| Order | Key | Stage | Skill | Creates IDs | Default source |
| --- | --- | --- | --- | --- | --- |
| 1 | `brief` | Product brief | `corthex-define` | GOAL, METRIC | `docs/brief/brief.md` |
| 2 | `domain` | Domain discovery | `corthex-discover` | CTX, TERM | `docs/domain/` |
| 3 | `requirements` | Requirements and policies | `corthex-define` | REQ, POL | `docs/requirements/requirements.md`; `docs/requirements/policies.md` |
| 4 | `user-flow` | User flow | `corthex-define` | FL | `docs/user-flow/` |
| 5 | `service-flow` | Service flow | `corthex-define` | none; links existing IDs | `docs/service-flow/` |
| 6 | `wireframe` | Wireframe | `corthex-screen` | SCR, screen states under SCR | `docs/screens/sitemap.yaml`; `docs/screens/` (`screens`) |
| 7 | `functional-spec` | Functional spec | `corthex-define` | SPEC | `docs/spec/spec.md` |
| 8 | `erd` | ERD | `corthex-contract` | TBL | `db/schema.sql` |
| 9 | `api` | API | `corthex-contract` | API, IAPI, JOB | `api/openapi.yaml` |
| 10 | `integration` | Integration | `corthex-define` | none; links existing IDs | `docs/integration/integration.md` |
| 11 | `wbs` | WBS | `corthex-build` | TASK | `docs/wbs/wbs.md` |
| 12 | `mockup` | Mockup | `corthex-screen` | design tokens | `design/base.tokens.json` |
| 13 | `development` | Development | `corthex-build` | none; links TASK and SPEC | the code and its tests |
| 14 | `qa` | QA | `corthex-build` | TC, BUG | `docs/qa/` |
| 15 | `presentation` | Presentation | `corthex-present` | SCENE | `docs/presentation/script.md` |

In a `feature` cycle, stage 0, `brief`, `domain` and `requirements` run once; `user-flow` through `presentation` run per feature, which is no feature change while it changes no approved item ([feature-cycle.md](feature-cycle.md)). Policies stay project-wide; design and coverage evidence introduce no ID kind.

### Overlapping stages

- After wireframe approval, draft the design policy baseline alongside API; the `mockup` owner approves before integration freeze, even if mockup is skipped.
- Integration freezes the final functional spec case tables, CRUD matrix, write ownership, completed screens, contract pack and QA drafts. After integration and WBS approval, backend and mockup overlap. Shell work uses approved baseline tokens/components; screen work waits for its mockup pass, or uses the integration-approved screens/baseline when mockup is explicitly skipped. Mark unapproved inputs, reconcile a difference table at approval and retest.
- After the fork, update the owning SPEC/API/screen sources → final functional spec case tables → mock responses → affected design policy/tokens → test drafts → both tracks → DEC. Renew approvals ([changes.md](changes.md)).
- Record variant order, equivalent outputs and skip decisions; never silently omit outputs or checkpoints.

### Legacy stage aliases

Keep an unmigrated project's old 13-stage layout, paths and approvals. Aliases route work and checkpoint owners.

| Old key | Current key |
| --- | --- |
| `01-domain` | `domain` |
| `02-prd` | `requirements` |
| `03-user-flow` | `user-flow` |
| `04-functional-spec` | `functional-spec` |
| `05-erd` | `erd` |
| `06-api` | `api` |
| `07-sitemap` | `wireframe` |
| `08-screen-states` | `wireframe` |
| `09-mockup` | `mockup` |
| `10-wbs` | `wbs` |
| `11-development` | `development` |
| `12-qa` | `qa` |
| `13-presentation` | `presentation` |

Carry forward legacy checkpoint passes only where the alias table maps them to the current stage. Wireframe requires both old passes. No old pass implies brief, service-flow or integration approval. Keep original evidence (`legacy`) and surface conflicts. Before new-key writes, use explicit migration ([project.md](project.md)).

## Trace IDs

- Default: prefix, hyphen, three digits (`REQ-001`, `POL-001`).
- Set custom prefixes and digit counts under `ids`, with these keys: `context`, `term`, `requirement`, `policy`, `flow`, `spec`, `table`, `api`, `screen`, `task`, `test`, `bug`, `decision`, `scene`, `goal`, `metric`, `internal_api`, `job`. See [project.md](project.md).
- Never reuse or renumber IDs. Keep removed IDs with dates. Mark a deferred item as deferred and keep its ID, decision, review date and owner.
- Name upstream IDs, e.g. `SPEC-014 ← REQ-003, FL-002`.
- Translations keep original IDs ([project.md](project.md#translations)).
- Append screen states/API responses with `#`: `SCR-002#empty`, `API-001#401`. Tests name checked responses/states.

## Who answers a checkpoint

The user answers every checkpoint unless their profile's `checkpoints` is whole, as [profile.md](profile.md) defines it: then the user answers the stages it lists and the delegate it names answers the others. A project can give the user more stages, never fewer ([project.md](project.md)). Read both settings from their files, never from a summary of them. Resolve aliases in both user lists before checking membership; mixed old and new keys are valid.

- Ask a delegate in the form of any checkpoint request, with one recommendation, its reason and the main argument against it. The delegate passes it, asks for changes, or passes it up to the user.
- A delegation covers a stage's checkpoint and nothing else. It never covers an action in `ask_before` or one that cannot be undone; a merge, a release or a deploy, unless the user's own words gave that one to the delegate; a waiver or the go/no-go at the release gate; a change to an item that the user approved in person or that a stage the user answers approved; or a change to `checkpoints` or `ask_before` themselves.
- A session never answers a checkpoint on work that it did itself, and neither does an agent that it started.
- A question that the delegate cannot judge, or that reads as product direction or taste, goes up to the user.
- Record a delegated pass, or a delegate's answer about an item, with the delegate's role, their words, where and when, and the decision that set the delegation. It is not the user's own approval, and no record says that it is.

## Changing approved work

After a stage's checkpoint, a feature change goes through every stage again from `brief`, and a bug fix is recorded and reproduced, then fixed in the document of the stage with its cause before the code; neither skips a step. Each approved item a change drops or changes is asked about on its own. A withdrawn pass sends the work back to its stage. See [changes.md](changes.md).

## Kinds of cases

`functional-spec`, `api`, `integration` and `qa` share one case list: access, input, target, state changes, repeats, concurrency, limits, outside services, data exposure, empty and streamed answers, screen states and AI answers. Connect cases to API responses, screen states and tests. Each stage reference gives its outputs per kind. Mark inapplicable cases with reasons.

## Source of truth

- `truth: source`: change the text source first, then update the human view.
- `truth: human`: people edit in the human view. Refresh the text copy from it and do not edit the copy directly. Start each copied file or item with where it came from and when: its link, the human view's last edit time if the tool shows one, and the refresh time.
- In domain, follow the documented board sync direction and preserve human edits as dated feedback before refreshing. If both sides changed since the last sync or the direction is unset, list the differences and ask before changing either side. In other stages, list differences and ask before changing either side.
- When the copy is older than the human view's last edit, say so before you rely on it, and offer to refresh it.

## Default human views

At registration or stage setup, propose the default human view.

On a project on the user's NEXUS server, NEXUS is every stage's default human view. It draws the DDD board of `domain`, ERD of `erd` and sitemap of `wireframe` as pictures, user and service flows as flow lists, other stages as item lists, from default-branch sources. Checkpoints and discussion happen there; NEXUS cannot edit yet (`truth: source`). Name a hand-editing/workshop tool in `human`, e.g. Miro before domain context IDs exist, and note that NEXUS also shows it. See [nexus-work.md](nexus-work.md).

Off NEXUS, propose the tool below. Preserve team tools unless changed by agreement; record the user's words/date as a decision and in `note`.

| Stage key | Default human view without NEXUS, or for editing by hand | How the AI reaches it | Default `truth` |
| --- | --- | --- | --- |
| `brief` | A Notion brief page and linked goal and metric pages, each with its inline database first | Notion's MCP server | `source`, or `human` for a shared page |
| `domain` | An event storming board in Miro | Miro's MCP server | `source` once the last checkpoint is passed |
| `requirements` | Separate inline Notion databases for requirements and policies. Reuse an existing policy page | Notion's MCP server | `human` in a team project, otherwise `source` |
| `user-flow` | A Notion database, one row per flow with its Mermaid diagram; a Miro board for a workshop | Notion's or Miro's MCP server | `source` |
| `service-flow` | A Notion database, one row per service flow with its Mermaid diagram | Notion's MCP server | `source` |
| `wireframe` | Sitemap views from YAML and grayscale wireframes from the screen specification | The AI draws them from the files | `source` |
| `functional-spec` | Notion, one row per SPEC with API links | Notion's MCP server | `human` in a team project, otherwise `source` |
| `erd` | ERD Editor, with the diagram in the repository | ERD Editor's MCP server | `human` |
| `api` | Generated Notion API/IAPI/JOB rows and Swagger UI | Notion MCP, OpenAPI | `source` |
| `integration` | A document and CRUD matrix with the final functional and screen specifications | The repository files | `source` |
| `wbs` | GitHub Projects or Notion, one status per TASK | `gh project`, or Notion's MCP server | `human` |
| `mockup` | Figma or Claude Design | Figma's MCP server; Claude Design in Claude Code | `source` for the tokens |
| `development` | Pull requests | `gh` or the GitHub MCP server | `source` |
| `qa` | The test plan, test and run reports, and one Markdown file per bug | The files in the repository | `source` |
| `presentation` | Scene review document first; presentation files from the scene table after agreement | The AI writes the document, then builds the files after approval | `source` |

Stage references cover tool use. For any Notion output follow [the database-first procedure](notion-database.md).

## Human views the AI cannot reach

Check access to the human view at stage start. For import/export-only tools:

- The text copy is only as fresh as the last export a person made. Ask for a new export at the start of the stage and before each human checkpoint, and give the date of the copy you used when you report.
- With `truth: human`, give each change you propose as a list a person can apply in the tool, item by item, or as a file the tool can import. Until a newer export shows the change, report it as proposed, not as done.
- With `truth: source`, a change is done once it is in the source. Give the person the file to import and the steps to import it, and report the tool as not yet updated until a newer export shows the change.
