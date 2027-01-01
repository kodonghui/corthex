# ERD (`erd`)

| Slot | This stage |
| --- | --- |
| Inputs | The functional spec (SPEC) for the data each behaviour needs, the domain design's aggregate rules (CTX), and the glossary (TERM) for names |
| Outputs | `schema.sql`, by default `db/schema.sql`, with a TBL ID comment on each table, plus the migrations; optionally a Mermaid `erDiagram` in `docs/erd/` |
| Human view | On a project on NEXUS, by default the ERD that NEXUS draws from the schema, with an ERD tool for editing the diagram by hand. Otherwise an ERD tool, as set in `human`: by default ERD Editor for a new project; see "ERD Editor" below. A team that already uses another tool, such as ERD Cloud, keeps it unless the team decides to move |
| Sync | Compare the DDL in the repository with the tool's latest SQL export and name the export's date. Report the differences table by table and column by column, then apply them in the direction `truth` gives. If the AI cannot reach the tool, a person exports and imports the SQL, as step 5 in [SKILL.md](../SKILL.md) says. In a Notion view, create the inline database first. Put each TBL, its fields and constraints in one row, and keep only the review outline below it. |
| Human checkpoints | Schema freeze before the API contract is written, and every later breaking change |
| Trace IDs | TBL-001… |

## Steps

1. List the data each SPEC row reads or writes, starting from its `Data` column.
2. Group it into tables named with the glossary's words and one naming convention; map each entity's applicable CRUD letters and SPEC links to its implementing tables, including split and join tables.
3. Write keys, foreign keys with their on-delete behaviour, unique rules and indexes for the reads the spec needs. Translate aggregate rules the database can enforce into unique, foreign-key or check constraints, and name each rule in a comment.
4. Write a migration for every change; never edit a migration that has been applied somewhere.
   If a live table must change in a way a running version cannot read, such as a rename, a type change or a dropped column, split the change across releases. Add the new shape, keep both shapes in sync on writes and backfill existing rows. Verify that both agree, switch reads to the new shape, then remove the old one after every running version has stopped using it. Before removal, give a rollback for each step and say which writes made since that step would be lost. Removing the old shape cannot be rolled back. Take a backup and get the usual approval for deleting data first. [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html)
5. When the product calls an AI model (see the AI call entries in stage `functional-spec`), add a table that records each call: when it was sent, the model and the prompt version, the token counts, the time to the first token and to the end, the result (success, failure or a reached limit) and the request's trace ID. Keep personal data and secrets out of it, and keep the prompt and the answer only when the product needs them. Record also why the model stopped (the provider's stop reason), the cached tokens read and written, the reasoning settings, such as effort or thinking, each tool call with its name, result, conversation ID and target ID and its arguments with personal data masked, and why a fallback answer was used. The same personal-data and secret exclusions apply to all these fields.
6. In each table's SQL comment, name its context and the glossary TERM IDs of the aggregates or read models it represents, or write `terms: none` when it represents none. List the part's terms without a table in a `-- without a table: TERM-002` comment. Keep these annotations in the source-of-truth direction; do not invent a table to clear a missing-term warning.

## Checks

- Every data need in the spec maps to a table and a column.
- Every table has a primary key and a TBL ID, and no table is unused.
- Through the entity-to-table mapping, every table has a creating SPEC row or a recorded row source, such as a seed migration, system job or external integration, and a reading SPEC row or a recorded reader or use. If nothing updates or deletes the table's rows, carry the entity's reason from the spec or record a table-specific reason in its SQL comment.
- The migrations rebuild the schema from an empty database.
- The repository and the ERD tool's latest export agree, or their differences are listed with the export's date.

## ERD Editor

[ERD Editor](https://github.com/dineug/erd-editor) (MIT) keeps the diagram in a file in the repository and has an MCP server, so people and the AI edit the same diagram.

- Keep the diagram next to the DDL. For a new project, set the stage to `"human": "erd-editor"`, `"link": "db/schema.erd.json"`, `"source": "db/schema.sql"` and `"truth": "human"`; for an existing schema, start with the import check below.
- People open the file with the ERD Editor extension for VS Code, 4.0.0 or later, or its plugin for a JetBrains IDE or Obsidian, 1.0.0 or later, and share it through Git like any other file. Earlier releases speak an older protocol, and the current MCP server refuses every call that reaches them (`protocolMismatch`). Update the server and the extension or plugin together.
- Register the MCP server in the project folder. Install the reviewed exact `@dineug/erd-editor-mcp` package in a clean cache outside the project. Use an explicit `https://registry.npmjs.org/` registry, empty npm configs, disabled install scripts, verified archive integrity and a reviewed lock. Set `erd_launcher` to the verified launcher’s absolute path. Register it with `claude mcp add --transport stdio erd-editor -- "$erd_launcher"` or `codex mcp add erd-editor -- "$erd_launcher"`. The launcher starts from the tool cache and the server receives absolute input paths. Keep machine-specific cache paths local. The server needs Node.js 22.12 or later.
- Change the diagram through the MCP tools, never by writing its JSON. Each edit's result names its mode. In `live` mode an editor whose workspace holds the file applies the edit, opening the file if it is not open yet, and VS Code keeps the change unsaved until it is saved, so call `erd_save` before you read the file, sync or commit. In `headless` mode the server writes the file itself.
- Set the diagram's database to the project's database. Column types are kept as written, not converted. Start each table's comment with its TBL ID; the DDL carries the comment.
- The tables have no place for some SQL, and an import skips it: among others, `CHECK` constraints, columns added by `ALTER TABLE … ADD COLUMN`, `CREATE TYPE`, `CREATE DOMAIN`, `CREATE EXTENSION`, sequence statements and MySQL's `ON UPDATE CURRENT_TIMESTAMP`. With SQLite, table comments, which carry the TBL IDs, do not survive an export and import. See the [import notes](https://docs.erd-editor.io/docs/guide/guides/file-import-export/#schema-sql).
- Statements that stand apart from the tables, such as `CREATE EXTENSION`, `CREATE SCHEMA`, `CREATE TYPE`, sequences, views and grants, go in the diagram's two scripts with `erd_set_ddl_script`: one `before` the tables and one `after` them, each up to 10,000 characters and written for the diagram's database. The DDL of the whole document from `erd_read` includes them; the DDL of chosen tables does not. See the [tools reference](https://docs.erd-editor.io/docs/mcp/tools/).
- Build the first diagram from an existing `schema.sql` with `erd_import_sql`. Add what the import skipped, columns to their tables with `erd_add_column` and other statements to the scripts, then read the whole diagram back with `erd_read` and `format: "sql"` and compare it with the original. Switch the stage to `truth: human` only when the comparison loses nothing the project needs. Otherwise keep `truth: source`: change the DDL first, then make the same change in the diagram with the edit tools. After the first import, change the diagram only with the edit tools, because an import, by default, replaces the diagram and its layout.
- To sync with `truth: human`, read the whole diagram as DDL with `erd_read` and `format: "sql"`, and refresh `schema.sql` from it, starting the file with the diagram's path and the refresh time. Keep in `schema.sql` only what neither the tables nor the scripts can hold, such as a `CHECK` constraint in a SQLite table, with a comment saying it is kept outside the diagram. Add a migration for the difference and report the changes table by table.

## Output template

```sql
-- TBL-001 orders (CTX-001) ← SPEC-001, SPEC-002 | terms: TERM-001
CREATE TABLE orders (
  id          BIGINT PRIMARY KEY,
  customer_id BIGINT NOT NULL REFERENCES customers (id) ON DELETE RESTRICT,
  status      VARCHAR(20) NOT NULL,
  created_at  TIMESTAMP NOT NULL
);
```
