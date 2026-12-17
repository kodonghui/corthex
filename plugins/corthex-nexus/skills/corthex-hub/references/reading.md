# What the hub reads and checks

`hub.py` reads each project's stage sources as plain text. It does not run a project's code, and it does not need the tools of the human views.

## Stage migration

`hub.py migrate-records PROJECT` is the same offline, read-only preview as the core skill's `settings.py migrate-stages PROJECT`. Use either to migrate settings and all repository stage records as a single transaction. Original evidence stays under `legacy`; no brief, service-flow or integration approval is inferred. Wireframe prefers each screen-state human view/link/note, falling back to sitemap, and skips only if both old stages explicitly skip. Preview names the choices and warns on mixed views or retained skipped scope; differing truth settings and incomplete approval scopes require review.

Check the owner's answers and a clean Git checkout, then use the same options with `--apply`. Use repeatable `--move OLD NEW` only for an agreed relocation (old paths are kept by default), and `--hub-pin FULL_SHA --hub-checkout FOLDER` when the project has a push workflow. The pin is checked for the 0.4 schema in the local supplied repository, not fetched. The private timestamped backup beside project.json includes original bytes of every touched file. Apply adds a local Git exclude rule if needed, as preview reports; never force-add the backup. `--rollback BACKUP` restores those bytes and paths, including the old workflow pin, without committing; it rejects unrelated uncommitted changes or a later edit to the migrated files, and retains the backup and exclude rule. An incomplete scope's `legacy_scope_unconfirmed` marker prevents even a later status-only write from promoting historical passes to done without a new combined checkpoint.

Use `--path FOLDER` to preview a disposable review checkout. Pre-existing broken local links, missing/invalid source paths and non-UTF-8 documents are warnings; new broken paths caused by moves block apply. Inspect dynamic, fragment, external and other-format references separately. Check the proposed snapshot at its candidate default commit, then commit all plan files and the workflow pin together. After fetching the real default commit, run `hub.py snapshot PROJECT --format corthex-hub/0.4 --print`: verify current keys, valid records and no newly broken trace/source links before pushing. Profile and device status stay untouched; preserve any legacy device-only evidence in the repository first.

## Stages and files

- A stage is read when it has a text source: its `source` in `.corthex/project.json`, or the default path of the stage contract when the stage has no entry. A stage with `skip: true`, or with an entry but no `source` (even an empty `{}`), is not read.
- Requirements also reads its project-wide policy definition, `docs/requirements/policies.md` by default or the file named by `stages.requirements.policies`. The old PRD uses its old default and setting. It does not read it twice if it is already in the primary source folder. If the default file is absent, a conventional policies.md in the configured primary source is recognized; name a different file explicitly in policies. A missing default policy file is normal for older projects. Reading policies alone does not establish that the requirements source was read. A skipped stage reads neither output.
- Brief defines goal and metric IDs in 0.4. Integration links existing IDs. The old PRD's optional `brief` path remains a product document, not an additional ID source or approval in 0.2/0.3.
- `mockup` and `development` (or their old keys) are never read for IDs, because their sources are design tokens and code. Their settings still show on the page.
- A source is a file or a folder. Folders are read with their subfolders.
- In a folder, a file whose name ends in a language tag, such as `spec.ko.md`, `spec.pt-BR.md` or `spec.zh-Hans.md`, is a translation when the same folder holds the name without the tag, `spec.md`, and that file defines all of its IDs. Only the original is read, so the IDs are not defined twice, and the translation is only counted, like files of other formats. A file with an ID of its own is read like any other: one that only looks like a translation, such as `spec.ui.md` for the screens, or a translation that is ahead of its original, whose shared IDs then show as duplicates. A translation without its original is read, and so is one that a stage's `source` names on its own.
- These files are read: `.md`, `.markdown`, `.mdx`, `.yaml`, `.yml`, `.json`, `.sql`, `.csv`, `.tsv`, `.txt`, `.mmd`, `.mermaid`, `.feature`, `.rst` and `.adoc`. Other files are only counted.
- These are skipped: hidden files and folders, `node_modules`, `__pycache__` and `venv`, files over 1 MB, files after the first 400 of a stage, files whose names look like secrets or that sit in a folder whose name does (such as `secrets.yaml`, `api-key.txt`, `*.pem` or anything under `credentials/`), also when a link leads to them, and links that lead outside the repository. The stage's `files-skipped` note says how many and why.

Old-key projects preserve the 13-stage layout and its defaults. New projects use the 15-key layout; neither reader rewrites a configuration or approval.

## Trace IDs

An ID is a prefix, a hyphen and one to six digits, not inside a longer word: `REQ-001`, `AUTH-012`, `POL-ROLE-01`. A prefix may have hyphen-separated uppercase segments; the longest matching prefix wins. The prefixes come from `ids` in `.corthex/project.json`, or else the defaults: `CTX`, `TERM`, `REQ`, `POL`, `FL`, `SPEC`, `TBL`, `API`, `SCR`, `TASK`, `TC`, `BUG`, `DEC`, `SCENE`, `GOAL` and `METRIC`. The policy kind is enabled only when the project has a policy definition or sets `ids.policy`, so older projects keep their ID configuration. In the current layout, explicitly set `ids.internal_api` (IAPI) or `ids.job` (JOB) to track each kind in `api`.

The current brief defines the goal and metric kinds. The other stages recognize them after the brief defines an item of either kind or the project configures `ids.goal` or `ids.metric`. If a brief default already belongs to another kind, keep that assignment and choose an unused prefix for the brief kind.

An ID is defined only in the stage that creates its kind, as the stage contract says: `REQ` in `requirements`, `FL` in `user-flow` and so on. Anywhere else it is a mention. A mention inside a defined item links the two items. General trace checks can follow links in both directions. A metric must name its goal IDs in its own row.

The wireframe uses two source roles: YAML sitemap (`source`) defines SCR IDs; Markdown screen definitions (`screens`) add states and links without claiming another strong definition of the same ID. The old `08-screen-states` role is unchanged. A screen ID there attaches the file to the screen as its definition, and a suffix such as `SCR-002#loading` adds a state to the screen.

In a current API source, a visible JOB row defines its ID in a Markdown, CSV or TSV table. Put `ID` in the first column and include `SPEC` or `Started by`. These two columns provide its trace links. The other contract details are for manual review. Confirm a starter’s active status after registering its kind. An ambiguous job row reports unreadable evidence and leaves its trace unconfirmed. Server-to-server HTTP definitions use direct OpenAPI operation metadata. Use JSON or a single YAML document with block metadata or a one-line flow mapping.

## Forms that define items

| Form | Defines | Title | Links from the item |
| --- | --- | --- | --- |
| A Markdown file named by an ID, such as `REQ-023.md` or `REQ-023 Login.md`, or with `id: REQ-023` in its front matter | that ID | front matter `title` or `name`, else the first `#` heading without the ID | every other ID in the file |
| A Markdown heading that starts with an ID, such as `## CTX-001 Ordering` | that ID | the rest of the heading | IDs under the heading, up to the next heading of the same or a higher level |
| A Markdown table with an ID column | the ID in each row | the first title column, else the first other cell with words | the other IDs in the row |
| A Markdown table row whose first cell is an ID, in a table without an ID column | nothing | | the other IDs in the row |
| A YAML mapping with `id: SCR-001`, in any place among its keys | that ID | its `title` or `name` | the other IDs in the mapping; a nested mapping with its own `id` records this one as its `parent` |
| An OpenAPI operation with `x-corthex: { id: API-001 }`, in YAML or JSON | that ID | the method and the path, such as `POST /orders` | the other IDs in the `x-corthex` block, such as `spec: SPEC-001` and `also: [SPEC-002]` |
| An SQL table comment that starts with an ID: a `--` comment such as `-- TBL-001 orders ← SPEC-001` before `CREATE TABLE`, or the comment the database keeps with the table, in the forms ERD Editor writes: `COMMENT 'TBL-001 …'` after the columns (MySQL, MariaDB, Snowflake, Databricks), `COMMENT ON TABLE orders IS 'TBL-001 …'` (PostgreSQL, Oracle) or an `MS_Description` property from `sp_addextendedproperty` (SQL Server) | that ID | the first words after the ID, else the table's name | IDs in the statements about that table: its `CREATE TABLE` with the column comments, `ALTER TABLE`, `CREATE INDEX … ON` and the comments on its columns. Other lines link from the ID defined last above them |
| A CSV or TSV file with an ID column | the ID in each row; a quoted cell may run over several lines, and the row's place is the line it starts on | as for tables | the other IDs in the row |

Any other text only mentions IDs. A file named by an ID links its mentions from that ID. For goal and metric IDs, this filename rule applies only in the brief.

- **ID columns** use the first matching header in source order: `ID`, `Key`, `아이디`, `키`, the legacy `번호` or a header ending in ` ID`. In new brief tables, put the trace ID column before any related ID.
- **Title columns** are headed `Title`, `Name`, `Requirement`, `Behaviour`, `Task`, `Case`, `Term`, `Message`, `Decision`, `Summary` or `Item`, or the Korean `제목`, `이름`, `항목`, `요구사항`, `기능명`, `화면명`, `용어`, `작업`, `케이스`, `장면`, `메시지` or `결정`. `Flow`, `Feature` and `내용` count when no other title column is there.
- **Fields** come from columns, front matter keys or two-column rows with these names: `Status`, `State` or `상태`; `Type`, `Category`, `유형`, `구분` or `종류`; `Priority`, `우선순위` or `중요도`; `Link`, `URL`, `Notion` or `링크`.
- **Policy rows** use the English headers `ID`, `Policy`, `Context`, `Source`, `Status`, `Used by`. The Policy cell supplies the title. A Used by cell that gives a reason instead of IDs (prefer `none: reason`) accounts for a deliberately unlinked rule; `pending: change` records an unresolved trace gap instead. The hub checks those fields locally; it sends policies in the same item shape as requirements, not the entire rulebook. Fenced blocks in the policy file define no items and make no links; a Mermaid block is checked separately for unknown or removed POL IDs.
- **Brief rows** define goal and metric items in the current brief source. Put each metric's related goal IDs in its row.
- **Copy time**: front matter `exported_at`, `refreshed_at`, `copied_at` or `synced_at` shows on the page as the time of the text copy.
- **Deleted text**: struck-through Markdown, `~~…~~`, is ignored, as in exports from Notion.
- **YAML comments**: text after ` #` is not part of a value, so `- id: SCR-001 # Home` defines `SCR-001`.
- **SQL**: a statement ends at `;`, at a `GO` line (SQL Server, also with a count such as `GO 2`) or at a `/` line (Oracle). A comment inside a column list, such as a column's comment in SQLite, and an ID in any other string only mention IDs, and `--` inside a string is not a comment.
- **Backslashes in SQL strings**: MySQL, MariaDB, Snowflake and Databricks read a backslash in a string as an escape, so `\'` is a quote there, while PostgreSQL (except in `E'…'`), Oracle, SQL Server and SQLite read it as a character. A file with `\'` in it is read the way that keeps its strings from running on over the code after them.
- **Schemas**: tables of the same name in different schemas, such as `sales.orders` and `archive.orders`, are told apart, and so are `orders` and `archive.orders`. A name whose schema matches no table the file creates, such as `ALTER TABLE orders` or a SQL Server property for `'schema', 'dbo'`, means the table of that name when the file creates only one, and no table when it creates more.
- **Listings**: a file named `index`, `README`, `list` or `목록`, or one whose name starts with `_`, only fills in what the items' own files leave out. It never counts as a second definition.
- **Removed items**: an item whose status says removed, deleted, dropped, cancelled, deprecated or obsolete (or `삭제`, `폐기`, `제외`, `취소`) is left out of the link checks: it is not checked, and a link to it does not count. A deferred item, whose status says deferred or postponed (or `보류`, `연기`), is left out of these checks the same way, and is still drawn as it is, not as removed.

## Checks

For SPEC/API checks, use the main SPEC table in Markdown, CSV or TSV. Put the primary `ID` or `SPEC ID` before other ID columns and headers such as `Key`, `번호`, `키` and `아이디`, then add one relationship column. Set off a Markdown table from surrounding examples or quoted text with blank lines. Repeat the header after a block comment within a table to resume relationship checks. Export `API` for typed evidence or `API ID` for compatibility. If both exist in the working database, choose one for the export with the team. For relation exports, put the target rows' whole trace IDs in the compatibility column. Empty compatibility cells leave roles unconfirmed. The hub reports them as untyped when an operation declares the link. Use lowercase role keywords and whole IDs in plain text. The hub reads those role clauses. Review any relationship described indirectly in prose at the checkpoint. Combine per-item exports into that table to compare their declarations. Repository and page links still let you navigate older sources. A legacy `spec` list without roles can still generate an API page. The hub warns if its IDs repeat or do not match the project's SPEC format.

| Rule | Level | Meaning |
| --- | --- | --- |
| `duplicate-id` | error | The ID is defined in more than one place. |
| `unknown-ref` | warn | The ID is mentioned but not defined, although the stage that creates its kind was read. |
| `missing-upstream` | warn | The item links no active upstream item. Each `METRIC` must name a `GOAL` in its own row. Other kinds are checked when their upstream kinds have items: `FL` and `SPEC` name a `REQ`; `TBL`, `API` and `TASK` a `SPEC`, and `IAPI` and `JOB` an active `SPEC` in their own contract; `TC` a `REQ`, `FL` or `SPEC`; `BUG` a `TC`, `SCR` or `SPEC`. |
| `spec-api-mismatch` | warn | A declared SPEC/operation pair is missing on one side or has incompatible roles. Compare membership alone for untyped links. Current stage layout only. Migrate a 13-stage project first. |
| `spec-api-incomplete` | warn or info | The source does not establish the roles or coverage. A team needs an owning SPEC before approval. An unread source proves no mismatch. Current stage layout only. Migrate a 13-stage project first. |
| `server-id-unconfigured` | info | The current API source uses default server IDs without a settings entry. Configure each kind before relying on its links. |
| `server-contract-gap` | warn | Check the caller, provider or starter of an internal operation, or the SPEC or starter of a job. Current layout only. |
| `req-without-spec` | warn | A Must requirement (`Must`, `required`, `P0` or `필수`) that is not non-functional has no `SPEC` linked to it that `functional-spec` defines and that is not removed or deferred. A deferred requirement is not checked. In a feature cycle, requirements naming exactly one feature whose single feature-list row says `planned`, `deferred` or `removed` are not checked yet. Shared, unknown or ambiguous features remain checked, and so does a requirement defined in more than one place, such as an index row, unless each place names that feature. A row in an HTML comment or in code, or one that holds a comment, assigns no feature or status, and neither does any row of a 02 file with a code fence indented four or more spaces or started on a list item's line, or any row after a `<!--` that nothing closes, even one in indented code, so those requirements remain checked. These tables are read by their English headers, `Feature`, `Name` and `Status`, and need at least two hyphens in each separator cell, such as `---`. With `parts`, the feature list and its requirements are matched only inside a part-named folder or file under the 02 source, so a shared file's requirements remain checked. Checked when that stage was read. |
| `cycle-invalid` | warn | `cycle` is present but is neither `feature` nor `project`; it is treated as a project cycle. |
| `req-without-priority` | info | Requirements have no priority, while others have one. |
| `policy-fields` | warn | A policy row has a missing required cell or no valid policy ID. |
| `policy-unused` | warn | An active policy is not named by any non-removed/non-deferred REQ or SPEC, and Used by gives no reason, or Used by is still `pending:`. A downstream ID in the policy's own row alone does not prove that item names the policy. |
| `policy-inactive-ref` | warn | A non-removed/non-deferred REQ, SPEC or TC names an open or removed policy. |
| `policy-figure-ref` | warn | A fenced Mermaid figure in the policy file names an unknown or removed POL. Figures do not define IDs or prove downstream coverage. |
| `screen-not-in-sitemap` | warn | A screen has a file in the wireframe's screen specification (`screens`) but is not in the sitemap. |
| `screen-without-states` | info | Screens in the sitemap have no file in the wireframe's screen specification (`screens`) yet. |
| `id-format` | info | IDs have another number of digits than `ids` sets. |
| `id-config` | warn | One prefix is set for two kinds. It counts as the first. |
| `source-missing` | warn | A source set in `.corthex/project.json` does not exist. |
| `source-invalid` | error | A source is not a relative path with forward slashes. |
| `source-outside` | error | A source leads outside its repository. |
| `unknown-alias` | error | A source names a repository that is not in `repos`. |
| `no-checkout` | warn | The source's repository has no local checkout in `~/.corthex/projects.json`. |
| `files-skipped` | info | Some files of the stage were not read, and why. |
| `truncated` | warn | The snapshot was cut to stay under its size limit. |
| `review` | any | A finding recorded with `hub.py status --check`. |

The checks find structure, not meaning. Two items can link correctly and still contradict each other; that takes a review, recorded as a `review` finding.

## Picture sources in 0.2

Pictures use only regular blobs from the fetched origin default commit. A picture source has `format: 1`; every element keeps its repository-relative `where` at that commit. Each list stops at its contract limit and an incomplete form adds `picture-partial`.

- **DDD (`domain`, or legacy `01-domain`)**: context headings and purpose/external-system text; English/Korean context summary and command tables, including policy rows; glossary terms for aggregates and read models; dependencies, hotspots and optional timeline lanes with ordered, stacked events. Names match glossary rows ignoring Unicode case and spacing. An explicit TERM ID wins; duplicate glossary matches use the first with a warning. A missing term leaves the element on the board without a term. A document with no context contributes no board.
- Its context-card additions in 0.7 keep `format: 1` and the earlier field names, including the original `given_by`, `command`, `aggregate`, `read_model` and event-name array. The actor is the non-policy `given_by`; the target of a policy is its own context and command row. New fields are optional for a reader:

  | Field | Meaning and limits |
  | --- | --- |
  | `status` | Header Status or 상태; first such line in the pictured documents, up to 300 characters |
  | `glossary[]` | `{id, term, definition, context, removed, where}` from the glossary, including removed terms, up to 500 entries |
  | `contexts[].rules[]` | `{aggregate, text, source, where}` from the named bullets under Aggregate rules (or the earlier inline form), one entry per source-delimited rule, up to 500 per context. Confidence stays in the text or source as written; do not invent a source |
  | `contexts[].rows[].read_model_state` | `named`, `not_needed` (explicit not needed / 필요 없음), or `open` (blank or legacy empty marker); explicit not-needed is not a read-model definition |
  | `contexts[].rows[].outcome` | `together` for comma-separated events, `one_of` for comma-separated alternatives with or / 또는. Omitted for a single event or a mixed cell |
  | `contexts[].rows[].trigger` | For a policy row, `{kind, event, contexts, condition, note}`: `event` for the documented when/이면 form, `time` for at/시간, or `text` for other prose. Empty contexts means the policy's own context for an event trigger; text triggers may retain explicit parenthesized CTX references as candidate relationships, not as matched event sources. Note holds the transaction annotation (or other text retained from an older CTX parenthetical), time text or original unstructured policy text respectively. Only an explicit transaction annotation means one transaction; a nonempty note alone does not. Match names ignoring Unicode case and spacing, not by guessing a similar event. An unmatched legacy event phrase ending with a non-ID parenthetical is ambiguous text, not a guessed event or context |
  | `dependencies[].pattern` | The Pattern / 패턴 cell, if present. Kind additionally recognizes 호출 and 이벤트 as call and event |

  Missing fields in older snapshots are unavailable information, not evidence of a decision. Empty new fields mean not yet written. The checks below report gaps without stopping a draft or producing synthetic values. Unassociated aggregate rule text adds a partial-picture warning at its line. New board checks keep at most 50 warnings per rule per picture, with a partial-picture count of omissions; a repeated unmatched timeline event is reported once, in the retained lanes.
- **ERD (`erd`, or legacy `05-erd`)**: inert SQL tokenization of CREATE TABLE, column types/nullability, primary and unique keys, foreign keys (including ALTER TABLE), unique/partial indexes and table metadata comments. CTX/TERM IDs and removed marks belong to their table. `terms: none` is an explicit empty term list; `-- without a table: TERM-001` exempts a board term.

- **Sitemap (`wireframe`, or legacy `07-sitemap`)**: the template's YAML list and nested `children`, quoted scalar values, inline/block lists, screens with or without IDs, parent indexes, flows, context/terms, removed status and `# without a screen: TERM-001`. YAML constructors, tags and aliases are not executed or accepted. An unreadable file contributes a check rather than an empty current picture.

Git text objects use the same UTF-8 BOM handling as working-tree sources. Picture readers count the first 400 supported original documents of their stage, after filtering formats and translations; a check names the first omitted file and the omitted count when that limit is reached. The DDD reader removes struck-through Markdown text before reading its tables, as the existing item reader does.

| Added rule | Level | Meaning |
| --- | --- | --- |
| `pictures-not-sent` | warn | No readable origin default commit; fetch and record origin HEAD |
| `part-unknown` | info | A pictured document matches no declared part; it belongs to the project picture |
| `board-term-missing` | warn | An aggregate/read model has no glossary term, or more than one matching row |
| `board-trigger-unmatched` | warn | A structured event trigger has no matching command-table event in its source context |
| `board-event-unmatched` | warn | A timeline event has no matching command-table event (after command rows exist) |
| `board-events-mixed` | warn | One event cell mixes alternative and together relations |
| `board-rule-missing` | warn | An aggregate has neither a rule nor a rules-unknown hotspot naming it |
| `ask-before-invalid` | warn | The project/profile value is not a list of strings; use the next inherited list |
| `ask-before-long` | info | Keep the first 30 distinct actions |
| `on-nexus-invalid` | warn | The project settings' `on_nexus` is not `true` or `false`, so it counts as not set (0.4.0) |
| `records-in-status-file` | info | No repository records exist at that commit; migrate the explicit device fallback |
| `records-invalid` | warn | A repository record cannot be read as format 1 or has invalid state/checkpoint data |
| `parts-invalid` | warn | Ignore invalid project parts |
| `picture-left-out` | warn | A whole picture was omitted for size or because its source is in another repository |
| `picture-partial` | warn | The place named in the check was not fully readable or exceeded a picture limit |

## Picture sources added in 0.3

A `corthex-hub/0.3` snapshot, which a push sends only to a server that lists that format, also carries stages 03, 08 and 09 from the same default commit. NEXUS parses them itself, so the hub sends text, not a parsed picture: one picture per file, with the file's repository path as `key` and its whole text as `source.text`, redacted as every other string is. A translation beside its original, such as `FL-001-signup.ko.md` beside `FL-001-signup.md`, is never sent.

- **User flows (`03-user-flow`)**: each Markdown file of the stage's source that the hub reads as defining a flow, such as `FL-001-signup.md` with its Mermaid flowchart. A listing such as `README.md` or `index.md` is not a flow.
- **Screen states (`08-screen-states`)**: each Markdown file of the stage's source that the hub reads as defining a screen, such as `SCR-001.md`. Listings and other formats, such as wireframe pages, are not sent.
- **Mockup (`09-mockup`)**: each HTML page that the stage's `page` setting names, a file or a folder of them. The stage's `source` stays the design tokens, which the hub does not send. Without `page`, the snapshot has no mockup.

A file over 1 MiB is left out, named in `left_out` with `why: size` and counted by a `picture-left-out` check. The 400-file limit counts each stage's files as in 0.2. A snapshot holds at most 1,000 pictures, as the format allows, and the files after that are not read; nor are the files after the texts read pass the snapshot's budget. A `picture-partial` check counts them. Past the format's 1,000 `left_out` entries, an omission is named only by its `picture-left-out` check. The file's part follows the 0.2 rule: a name that starts with a part name followed by `/`, `.` or `-`, or the project as a whole.

| Added rule | Level | Meaning |
| --- | --- | --- |
| `mockup-page-invalid` | warn | Stage 09's `page` is not a relative path with forward slashes |
| `mockup-page-missing` | warn | No HTML page is at stage 09's `page` on the default branch |

## Picture sources in 0.4

The interpreted domain, ERD and sitemap drawings use the keys `domain`, `erd` and `wireframe`. The keyed text sources are `user-flow` (flow definitions and a `map.md` overall map, including part folders), `service-flow` (Markdown flows that reference FL/REQ/POL without defining new IDs), `wireframe` (Markdown screen definitions from `screens` and HTML wireframe pages there), `integration` (Markdown documents), and `mockup` (HTML pages from `page`). The unkeyed sitemap drawing and keyed text files of wireframe are distinct pictures. Text is selected from the fetched default commit using the same bounds, translation and redaction rules as 0.3. The scan's screen definition is still a reference to the existing SCR ID, not a second ID. Brief contributes goal and metric items, its source path and its recorded state. The snapshot does not carry the full text of the brief as a picture.

See [snapshot.md](snapshot.md#snapshot-corthex-hub04) for negotiation, ordering and approval provenance.
