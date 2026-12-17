# Notion stage results

Use this procedure whenever a stage result is written to Notion. Keep the project's chosen tools, source of truth and write permissions. For example, a Notion review of an ERD still uses the stage's schema source and table IDs.

## Write the database first

1. Locate the designated stage page and its result database. Reuse their IDs and schema. For a new stage page, create the page with its title and properties and leave the body empty. Create the result database as an inline database before writing any other block. The database belongs at the top of the body, directly below the page title and properties.
2. Fetch the database, its data source and the default view. Configure a new default view using the table below. Match rows by the authoritative item's exact trace ID or stable key, and put one row per item. Use a readable title. Keep all the item details in its properties and row body, including its diagram or case table where applicable. Keep removed rows with their original key and removal date. If row creation partially fails, fetch the current rows by key before retrying the missing writes.
3. Add the review outline below the database. For a revised result, apply the revision marks below. Store the database link with the stage's human-view settings and in the source where the stage contract calls for it and the project's privacy rules allow it. Report a blocked write if access, placement or verification fails. A page of prose alone is not a published stage result.

Use one database per stage result collection. Keep separate result collections on their own pages, database first. For example, the requirements and project-wide policies have separate result collections. For a new or adopted view, the API stage combines HTTP operations and jobs from its source files into one collection. Error codes remain a separate collection. Link to related collections without copying their rows. Edit implementation progress only at the WBS source. On SPEC, API, IAPI and JOB rows show TASK owners and statuses by relation, rollup or link. Use a linked view of the same tasks for the PM board. Preserve team-owned properties and blocks on regeneration. A stage page can itself be a row in a project records database. Its inline stage database still comes first inside that row's body.

Treat a standalone list of terms or roles as items in their owning database. A list that only describes one item stays inside that item's row.

Keep the product brief, goals and success metrics as three result collections on separate pages. Create the goals database before the metrics database. Assign a GOAL ID to each goal and a METRIC ID to each metric, following the project's [trace ID formats](project.md#trace-id-formats-ids). Set the metrics database's `Goal` property to a relation targeting the goals data source. Write the referenced goal rows before the metric rows. Keep goal and metric links in the brief's review outline and its source where permitted. Put the collection pages alongside the brief page so child-page blocks do not displace its outline.

## Default view

Use the following displayed properties in order for a **new** default table view. In a new database create these properties alongside the full stage schema. Where a stage template already uses a different name (such as `Behaviour` for the functional spec's `Name`), use that property. Preserve the schema and its values when hiding detailed fields. Keep the full trace links and source properties. Include single-line `API` text in the full functional spec schema and the owning and linked SPEC IDs in the full API schema.

If a collection has row IDs, omit the `Number` or `#` property and sort the new view by the ID property ascending. Collections without row IDs may use a number column when order matters. For an existing view, preserve user settings. If the schema has a legacy number property, use the ID and obtain agreement before removing or hiding the old property.

| Stage or collection | One row for | Visible properties in a new view |
| --- | --- | --- |
| `brief` | A brief item or prose section without its own item rows, keyed by its source heading or label | Section, Name, Summary, Open items |
| `goals` | A product goal (GOAL) with its evidence | ID, Name, Summary, Status |
| `metrics` | A success metric (METRIC) linked to its goal rows | ID, Name, Goal, Target, Measure when |
| `domain` | A bounded context (CTX) or glossary term (TERM) | ID, Name, Kind, Summary, Open items |
| `requirements` | A requirement (REQ) | ID, Name, Type, Priority, Status |
| `policies` | A project-wide policy (POL), or a listed role keyed by its source label | ID, Name, Summary, Status, Decide by |
| `user-flow` | A flow (FL) with its steps and diagram | ID, Name, Goal, Requirements, Status |
| `service-flow` | A service flow keyed by its stable source path | Source path, Name, Summary, User flows, Status |
| `wireframe` | A screen definition (SCR) with its states and frame | ID, Name, Path, States, Status |
| `functional-spec` | A behaviour (SPEC) with its cases | ID, Name, Summary, Status, Open items |
| `erd` | A table (TBL) with its fields and constraints | ID, Name, Purpose, Key relations, Status |
| `api` | An HTTP operation (API or IAPI) or a background job (JOB) | ID, Name, Tags, Method, Path, Contract status, Errors |
| `error-codes` | A project error keyed by its OpenAPI business code | Business code, HTTP, Message, Common |
| `integration` | A CRUD matrix entry keyed by the SPEC and TBL pair | Key, Specification, Table, Operations, Status |
| `wbs` | A task (TASK), with dependencies, ownership and completion condition | ID, Name, Owner, Wave, Status |
| `mockup` | A screen mockup keyed by SCR, or a token by its name | Key, Name, Kind, Approved design, Status |
| `development` | A pull request keyed by its repository and number | Pull request, Name, Tasks, Status |
| `qa` | A test case (TC) or a bug (BUG), with its run evidence | ID, Name, Kind, Priority, Status |
| `presentation` | A scene (SCENE) with its full review detail | ID, Name, Message, Time, Status |
| `records` | A record, matched by its record ID or source | Name, Kind, Stage, Status, Last changed |
| `decisions` | A tracked decision (DEC) | ID, Name, Status, Date |
| `action-items` | A tracked action, matched by its ID or source reference | Key, Name, Owner, Status, Due date |

For an **existing** view, read its current visible properties first. Keep them in their current order, including columns a person opened. Add only the needed columns using a per-property visibility control. Do not reset the view to this table or send a replacement list. If there is no additive control in the available tool, leave the visibility settings alone and report any addition still needed.

The API database's Errors (`오류`) property is text. Use the value generated from OpenAPI: one `HTTP number: condition` per line, excluding HTTP 400, 401, 403 and 500. Keep all documented errors inside the operation page. Apply generated HTTP fields only to operations. In a combined API view use a sub-item relation for the parent and text for Callers and triggers and Called APIs and external services. Show the WBS timeline from this same collection. Sort a new error-code view by its business code, and put the error-code database on its own page with the database first.

## Review outline

Keep only the following sections below the database, when they have something to report. Use plain level-two headings and one level of short bullets. Use links to point to rows or supporting files, including shared diagrams. Start a bullet with its subject, a titled link or a Notion page or database mention. Put a bare trace ID after its subject.

- **Questions** — what the user needs to decide, unresolved assumptions and whether a change belongs in the PRD.
- **Decisions** — decisions already made.
- **Rules** — shared conditions, retry behaviour, permission responses and other rules that apply across items.
- **Discrepancies** — differences between sources or stage documents.
- **Checks** — results and scope still unverified.

Put per-item procedures, conditions, diagrams, tables, cases and examples in the rows. Before removing existing prose, compare every item with its row, copy any missing detail, and read the saved rows back. Remove only the verified duplicate content with a targeted edit. Keep a short outline entry if it helps the user make a decision or review evidence.

## Revision marks

Apply [the revision marking rules](writing.md#marking-revised-stage-results) on the result page and inside each affected row. If an outline bullet changes, mark the updated text there. Keep each item's marked changes in its own fields or body. For example, mark a retry change next to the retry rule in the SPEC row and mark a new relation next to that relation in the TBL row.

Make changed rows recognizable in the table. Use a visible `Revision change` select if the schema and view allow it. Its values are Added, Changed, Proposed removal and Removed. Leave unchanged rows blank. A new default view for a revised result can append this column to the table above. Keep existing views additive. If the property cannot be added or shown, use a short text label in a suitable visible summary or name property while preserving the trace key, title used as a key and lifecycle status. Keep exact wording and identifiers in the source.

Read back the revised outline and changed rows before reporting. Check that the table flags each changed row and its content marks the change beside the affected text. Keep marks through review and recompute them for the next reviewed comparison as the writing guide specifies.

## Notion MCP

- Connect once per host. In Claude Code use `claude mcp add --transport http notion https://mcp.notion.com/mcp`, then sign in with `/mcp`. Add `--scope project` when the team wants the connection in `.mcp.json`. In Codex use `codex mcp add notion --url https://mcp.notion.com/mcp`, then `codex mcp login notion`. OAuth uses a workspace member's sign-in and the server acts with that member's access. Ask before creating a database in a shared workspace unless the user has already approved it.
- Check the workspace and the connection for tool access. Use `notion-get-tool-access` where the host exposes it. SQL and rows queries may be metered. A saved-view query is the fallback when that quota is exhausted. Resolving discussion threads may require a higher plan.
- Use `notion-create-database` with `parent.page_id` and `is_inline: true`. The tool offers no position argument. In a private draft test (`creation_mode: draft`), it appended to a populated page. Creating the database on an empty page and later using `notion-update-page` with `command: insert_content` and `position.type: end` kept the same database first. Do not use the position argument of a page creation tool for database creation.
- On an existing page, fetch the body first and move the actual database block to the top when needed. In a simple draft, `notion-update-page` with `command: replace_content` and `new_str` containing the full fetched body in the new order preserved the database IDs and rows when both exact database tags were retained. Use that only for a fully fetched body you can safely round-trip without dropping blocks or overwriting someone else's edits. Otherwise use a block move that preserves its ID, or report placement as blocked. Re-fetch and verify the order after either method.
- Fetch the new database's pre-created default view and get its `view://` identifier. For a new functional spec view, use `notion-update-view` with `configure: SHOW "ID", "Name", "Summary", "Status", "Open items"; SORT BY "ID" ASC`, using the actual property names. A private draft test confirmed that `SHOW` sets the order and hides the unlisted properties. A separate draft test read back the ascending ID sort. For an existing view, read its `displayProperties` and preserve the existing configuration when adding a needed property. Fetch the view again to check changes. See the MCP resources `notion://docs/view-dsl-spec` and `notion://docs/notion-flavored-markdown-spec`.
- In the metrics schema use `"Goal" RELATION('collection://...')` with the goals data-source URL. Write `Goal` as a list of goal row URLs from that database. A private draft test read back the saved relation using the view query. Use the relationship rather than a copied text ID for the Notion property.
- Use the schema's exact write keys and the `collection://` data source when writing rows. A property named `ID` can be returned as `userDefined:ID`. For any existing last changed date, use the `corthex-record` datetime rule.

## Verify before reporting

1. Get the expected item keys from the authoritative stage source in scope, including retained removed rows. For a read-only mirror, take the original item list from the approved input or export being checked. For a shared collection use its full source, not only the changes in this run. Take the expected keys before reading back the written rows.
2. Fetch the page after writing. Use its full, untruncated `notion-fetch` JSON payload, which includes the ordered body in `text`. Fetch the database to get the exact database URL from its `<database>` tag and the `collection://` URL. Read every active row (including rows whose status is removed) from that data source. Use an unfiltered saved view with `notion-query-data-sources` in `mode: view` and `archive_status: active`, or an unfiltered rows query. Request the key property, and follow each cursor to the end. Check that a saved view uses the intended data source and has no filters or limits that omit items.
3. Run [notion-check.py](../scripts/notion-check.py) on the JSON below. Use the decoded JSON objects inside the MCP text responses. Save each row-query response in order. For rows mode, if the tool only supplies `next_cursor`, put `has_more: true` when it supplies a cursor and `has_more: false` on the final response. Keep evidence out of the repository when it contains live workspace data.

For new or adopted API views include `api_trace`. Request each row URL, Tags, Method, Path, Contract status and the parent relation as well as the ID. Derive expected values from the reviewed sources before reading back the rows. Include the ID of every active and retained row in `expected_keys`. Use the saved property names and the language of your managed tags. A key-only check cannot verify the hierarchy.

```bash
python3 '<absolute corthex skill directory>/scripts/notion-check.py' evidence.json
```

```json
{
  "database_url": "https://example.com/stage-items",
  "data_source_url": "collection://00000000-0000-4000-8000-000000000001",
  "expected_keys": ["SPEC-001"],
  "key_property": "userDefined:ID",
  "page": {
    "metadata": {"type": "page"},
    "text": "<page>\n<content>\n<database url=\"https://example.com/stage-items\" data-source-url=\"collection://00000000-0000-4000-8000-000000000001\" inline=\"true\">\nExport specification\n</database>\n\n## Checks\n\n- Export verified in QA.\n</content>\n</page>"
  },
  "row_pages": [
    {"results": [{"userDefined:ID": "SPEC-001"}], "has_more": false}
  ]
}
```

For translated headings, pass the section labels used on the page in `outline_headings`, with the English names above as keys, for example `{"Checks": "점검"}`. The script checks that the intended inline database is first, that row count and keys match, and that the remaining blocks have review-outline structure. It flags bullets led by bare item keys from the collection being checked. Read the bullets against the five allowed topics and compare them with the rows, including related collections. Check the saved links and mentions and confirm that the evidence is from this write before reporting.

For the metrics check, include the `Goal` property in the metric row query and retain `url` on every goal row. In the metrics evidence add `goal_trace` with `goals` containing the complete goals evidence object, `relation_property` naming the actual relation property and `links` mapping every metric ID to the list of goal IDs from the brief. For example, the `links` value can be `{"METRIC-001": ["GOAL-001"]}`. The script verifies both collections and matches their saved relations to those IDs. Check the brief's remaining collection separately.

Use this extension for new or adopted API views. Derive each kind from its registered source. The same row query supplies all URLs and parent relations. Use a list of row URLs for a relation and an empty list for a top-level row. A JSON string containing the same list is accepted in a saved query. The check compares active rows' parent relations and requires their targets to be active. Keep retained rows and their history in the unfiltered collection. Check the working timeline with active rows, then verify its expanded hierarchy, dates and owners.

```json
{
  "api_trace": {
    "language": "en",
    "properties": {"parent": "Parent", "tags": "Tags", "method": "Method", "path": "Path", "status": "Contract status"},
    "active": {
      "API-511": {"kind": "api", "tags": ["Asynchronous request"], "method": "POST", "path": "/recordings/{id}/exports", "status": "Reviewed", "parent": null},
      "JOB-611": {"kind": "job", "tags": ["Background job (JOB)"], "method": "", "path": "", "status": "", "parent": "API-511"}
    },
    "retained": []
  }
}
```

Report the database link, whether it is first, observed and expected row counts, the result of the outline review and, on a revision, the result of the revision-mark review. If a check fails or evidence is missing, fix and re-read the write or report exactly what remains unverified. Do not mark the Notion result complete or ask for its checkpoint as if the write had passed.
