# Checks, publishing and records

## Checks

Before the page goes out:

- Every number in the text, the tables and the figures comes from a named output or source. Rebuild the tables from the saved results and compare them. Check the numbers in sentences too; they drift the most.
- Read the page as the learner: no production commentary, incidental fictional-story or data disclaimers, or extraneous operating instructions for the page; retain useful control labels and accessible text. Preserve the source or basis of illustrative values alongside the explanation; never present invented numbers as real measurements. Keep needed production or operating notes in the study record instead.
- Every link opens and says what the page claims it says. Every code block runs on the stated versions.
- No coined word stands in for a standard term. On a Korean page, run the `corthex` skill's `scripts/term-check.py`, by its absolute path in that skill's folder and with every path in single quotes, on the HTML file and on the record's text; replace each word it finds with the standard term it names, or keep one that is right in its sentence and say why in the study log.
- Look at the page itself, in light and dark, at 1440, 390 and 320 pixels wide: no sideways scrolling of the page, no cut-off controls, no overlapping labels, and wide tables and figures scrolling inside their own box.
- Interactive parts respond, and the page shows no script errors.
- A screenshot or a check script is evidence only of what it saw. Report the widths, themes and states you actually looked at.

## The page

- One self-contained HTML file: styles, scripts and data inline, figures as inline SVG, and libraries only from sources the host allows.
- Colours as theme tokens, with a dark theme. Running text about 65 characters wide. Korean text with `word-break: keep-all` and `overflow-wrap: break-word`.
- Code and long tables behind toggles or in their own scroll box.
- Publish with the host's page tool when it keeps pages private until they are shared, and keep the same address for revisions, with a short label for each version. Otherwise, deliver the file.
- A private page is one link away from anyone once it is shared. On the page, cite the learner's files by paths relative to their material, never by home paths, and leave out other people's names and contact details. Keep course captures, an instructor's own words, the learner's personal questions, names, email addresses, local paths and private links out of anything meant to be shared. When the learner wants a public version, make it separately, with new examples and the real API names, and ask before publishing it.

## Records

The record makes the study document findable later. Write it where the profile's `records.study` points, else `records.hub`, else ask once. Keep one row per study document, and reuse the row for the same question.

- Attach the page as a standalone HTML file. When the host wraps the published page in its own document, add what the wrapper adds: `<!doctype html>`, `<meta charset="utf-8">`, the viewport tag and the host's base styles. Open the file in a browser before attaching it.
- After each content change, update what changed and uncheck read where the record has a read mark; for non-Notion records, also update last changed. Formatting fixes or moves alone are not a new version. In Notion, last changed is the row-write timestamp, not the version marker.
- If a write fails, tell the user that the record is missing and what is needed to write it.

### Notion

- If the page is also a CORTHEX stage result, use the `corthex` skill's `references/notion-database.md`: create the inline database as the first body block, store one item per row, keep only the review outline below it and run the read-back check before reporting. Sort new views by row ID when present and omit the number column. The ordinary study-record format follows below.
- Read the database's schema before writing, and use its properties as they are. Do not add or rename properties without asking.
- Common properties: title, date, last changed (with the time), what changed, a one-line summary, a one-line lesson, tags, the related project and a read checkbox. Fill them from the page, in the document's language. Follow the last changed datetime rule in `corthex-record` (Records in Notion) on every row write, including formatting-only writes.
- The body mirrors the page in native blocks and in the page's order: a callout that links the published page, the summary, each section with its tables as inline databases in their place, as `corthex-record` makes them, formulas as equation blocks, figures as uploaded images at twice their size, flows as Mermaid code blocks, code as code blocks, the source list and the study log in toggles, and the check question in a callout.
- Upload the standalone HTML file and embed it in a toggle at the end, named for the original, so that the page itself stays with the record.
- Escape `~` and `*` that should stay literal, write math only in equation blocks, and use backticks for code.
- Before you replace the body, look for blocks and comments the learner added, and keep them or ask first. Keep the existing image and file blocks' sources instead of uploading them again. A search-and-replace edit may not find media blocks; to swap one, replace the body.
- Delete temporary upload files after use. Keep a file that holds an upload header or token in the session's scratch folder, readable by its owner only. Never print it, and delete it right after the upload.

### A folder

When the record goes to a folder, save the HTML with the date and a short name, such as `<date>-<slug>.html`, the figures beside it, and a short text summary with the same name.
