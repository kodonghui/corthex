# Notion database

Use the `corthex` skill's `references/notion-database.md` first for all definition outputs written to Notion. The shared procedure covers setup, default views and the read-back check. The stage's `truth` says which side wins.

For a new version, follow its revision-mark rules. Mark the changed place in the row's wording, diagram, exceptions or cases, and mark the changed review bullet itself when it changes.

## Set up definition results

- Create the inline database first and place it as the first body block on each result page. Write one row per item. Below the database, keep only the review outline. Apply this to the [brief](brief.md), requirements, [policies](policies.md), both flow stages, the functional spec and any integration result written to Notion. Record the source link for each collection. Use the owning stage's database for a completed spec, screen definition or QA case updated during integration.
- If a project keeps its policies on a single existing page, keep the page as the destination for the policy database. Before removing duplicate prose, verify that each policy and listed role has a row with its full detail.
- For the brief, put goals (GOAL) and success metrics (METRIC) in separate databases, each first on its own page. Connect each metric to its goals with a Notion relation. Check both databases and the saved relations before reporting. Omit a number column wherever rows have IDs.
- In a new database, use a readable title, such as "Place an order", and keep the exact trace ID in a separate ID property. If an existing title property is the ID field, preserve the exact ID there and describe the item in the body or summary. If a title already combines an ID and a name, extract the exact ID when syncing to the source. Match by that ID and follow the direction of sync and its approvals for title changes. Use the stable source path for service flows.
- One property per column of the stage's output template, with the same names, such as Type, Priority and Status as selects. Add a `Last edited time` property, so each row shows when it last changed. If the database also has a last changed date property, follow the datetime rule in `corthex-record` (Records in Notion) on every row write, in either direction of sync. Keep `API` as text in the full SPEC schema. Preserve roles on export. A flat list of API IDs carries no roles. Keep CRUD explanations with their SPEC row and export them below the table.
- For `user-flow` and `service-flow`, each row holds its Mermaid code. Keep the overall user-flow map in the source and link to it from the review outline when relevant (see [user-flow.md](user-flow.md) and [service-flow.md](service-flow.md)).
- Put the primary database's link in the stage's `link` where the project's rules allow it. For policies, keep the database link with the policy source where permitted, or record where to find it in the requirements notes.
- Never renumber or delete a row. Mark a removed item as removed in its Status, with the date, and keep its ID.
- A database in another language than the source is a translation: it keeps the source's IDs, and the original holds where the two differ.

## Database to source

With `truth: human`, people edit the database and the repository holds a read-only copy.

1. Fetch the database to find its data source and its properties.
2. Read every row through an unfiltered saved view, page by page. If the plan stops the queries, say how many rows you read and ask a person for a CSV export of the database to finish from.
3. Write the copy in the stage's output template, sorted by ID. Start it with the database's link, the newest `Last edited time` among its rows, the refresh time and a line saying the copy is read-only.
4. Report what changed since the last copy, item by item, giving a readable name and its exact ID in parentheses: added, changed with the properties that changed, and removed. A row that went away is marked removed in the copy, with the date; its ID is never reused.
5. List the rows without an ID, or with an ID used twice, and propose the fix. Change the database only after the user agrees.

## Source to database

With `truth: source`, the text changes first and the database follows.

1. Read the database first. If people changed rows since the last sync, list the differences and ask before you overwrite them.
2. Create a row for each new item, with the data source as the parent, and update the properties that changed. Mark removed items as removed; never delete a row.
3. Read the rows back and compare them with the source. Run the shared Notion check before reporting or asking for a checkpoint. Describe what changed, link the affected rows by their titles, and put each exact ID in parentheses.

## Comments

People review the stage by commenting on its rows.

- Before each checkpoint, read the open discussions on the rows, including those on a block or a piece of text. In a large database, start with the rows edited since the last sync and the rows the user names.
- Answer each discussion in its thread. The sign-in identifies the account, so prefix AI-written comments with "AI:". Carry the answer into the source, or with `truth: human` into a change people apply, and say in the thread where it went, for example "AI: clarified when a reset link expires ([Password reset requirement](https://example.com/reset), REQ-003, commit abc1234)".
- A comment is the commenter's words, with where and when they wrote it: a request, a question or an answer. It is approval only when it says so; an edit, a reaction or a resolved thread is not.
- Resolve a discussion only when its change is in. When the plan does not let the AI resolve discussions, list the ones a person can resolve.
