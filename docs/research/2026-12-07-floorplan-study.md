# Study: a real trial of Floorplan (a codebase map plugin) and its use for CORTHEX

[한국어](2026-12-07-floorplan-study.ko.md)

Requested 2026-12-07 01:43: "Look into the thing called floor plan too." This page becomes one row of the decision table for integrating outside skills and tools. No code was changed in this study.

## Conclusion

**The recommendation is (c): rebuild the ideas only.** The shared CORTHEX takes no dependency on Floorplan. When the code map itself is wanted, (a) a marketplace install can serve as an optional tool for personal use. (b) A private fork is not worth doing.

- **Licence (fact):** MIT. It allows use, copying, modification and distribution, and its one condition is that the copyright notice and the permission notice stay in copies. All four options are allowed by the licence, so the decision rests on fit.
- **Network (observed):** eight runs (scan, build, worksheets, recent work, refresh and plan) ran inside a namespace with no network and all finished. The recorded network system calls hold no internet socket and no `connect`. Runs of the map lookup script (`query.mjs`) are not among the eight, and this document has no record of their system calls. The only outside address the code itself sends a request to is a waitlist, and it sends only when the user presses the sign-up button (not pressed in this trial). The other outside addresses in the code are links the browser opens when the user presses them (help pages, the project's GitHub pages and a prefilled GitHub issue form).
- **Accuracy (observed):** on corthex-nexus it found 40 of the 61 operations in the API contract (66%) as endpoints, and none of the 40 was wrong. It found 0 screens. The health check's "endpoint without sign-in" item came out as "not checked" on this repository.
- **Relation to CORTHEX (observed):** Floorplan draws code (files, imports, and requests matched to endpoints); the CORTHEX hub and NEXUS draw stage documents and trace IDs. The overlap is small. CORTHEX has no check that reads code, and Floorplan has no trace IDs, contract or checkpoints.
- **The five most valuable ideas:** ① a check of the contract against the code (the API contract against the real router), ② a per-screen dependency board in NEXUS (screen → API → table), ③ a check for APIs that nothing calls, ④ a list of APIs with no test, ⑤ a first-pass security list for the release gate. All 21 are in [section 7](#7-usage-ideas).
- **Not verified:** the marketplace install flow, asking the map through `claude -p` or `codex exec`, publishing to the Claude app, the waitlist service, a private repository with real secrets, and Windows and macOS. The full list is in [section 9](#9-what-was-cleaned-up-and-what-was-not-verified).

### Basis and how to read this page

- The subject is `https://github.com/haydenschmitty/floorplan` at commit `94f81b463b7617e06d873ac71323ce71644c8399`, the same commit as the tag `floorplan--v0.11.0`.
- The trial target is the public repository `kodonghui/corthex-nexus` at commit `6032f01ad69942e0e00913dc37bc25bed50ed272` (2026-12-06 18:18 KST), run on a copy cloned into a temporary folder outside this workspace. A throwaway 10-file app with planted fake secrets was also made and run.
- Floorplan file paths are relative to `skills/floorplan/`. CORTHEX file paths are relative to `plugins/`. A path that starts with a skill name (`corthex-contract/…`, `corthex-screen/…`, `corthex-diagram/…`, `corthex-build/…`) is relative to `plugins/corthex/skills/`, and a file already cited is named by its file name alone after that.
- Numbers are copied from the output of the commands that were run. A judgement without evidence is marked [estimate]. Times are Korea Standard Time.
- The plugin was not installed into this session; the Node scripts were run directly (Node 22.23.4). An installed skill becomes part of the session's instructions, so the choice was not to install before reading it.

## 1. Licence and repository state

| Item | What was confirmed | Evidence |
| --- | --- | --- |
| Licence | MIT. The copyright line names the year 2026 and one individual, the repository owner (the name is not copied into this page) | `LICENSE`; `gh api repos/haydenschmitty/floorplan/license` reports MIT |
| LICENSE commit | `d50103f3cd959842cdc905d2df748d120c3b85db`, 2026-10-27 20:52 KST, commit title "Floorplan 0.1.0". No later commit changed the file | `git log -- LICENSE` in the clone |
| What it allows | "use, copy, modify, merge, publish, distribute, sublicense, and/or sell" | The text of `LICENSE` |
| Condition | The copyright notice and the permission notice are included in "all copies or substantial portions" | The text of `LICENSE` |
| Third-party files shipped with it | The layout engine elkjs 0.9.3 (EPL-2.0) and the fonts Inter and JetBrains Mono (SIL OFL 1.1). Each licence file sits beside them in `assets/vendor/` | `assets/vendor/elkjs-LICENSE.md`, `assets/vendor/fonts/*-LICENSE.txt`, `docs/privacy-and-security.md` |
| Version | 0.11.0, the same in both manifests | `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` |
| Repository activity | Created 2026-10-27, last push 2026-11-16, 253 commits, 7,683 stars, 711 forks, 110 open issues. Eleven minor versions in about three weeks | `gh api repos/haydenschmitty/floorplan` on 2026-12-07; `git rev-list --count HEAD` in the clone |
| File integrity | All 61 files in `CHECKSUMS.txt` match | `sha256sum -c CHECKSUMS.txt` |
| Size | 26 script files, 11,849 lines. No dependencies | `wc -l scripts/*.mjs scripts/lib/*.mjs assets/*.mjs` |

A generated map file (`index.html`) contains elkjs and the fonts. Whether giving a map file to someone else carries the notice duties of EPL-2.0 and OFL was not checked. [estimate] It does not matter as long as map files are not distributed outside.

## 2. Static reading before install and run

Every place in the scripts and the browser code that could call the network or send something out was located.

**Summary:** the only modules imported are Node built-ins (`node:fs`, `node:path`, `node:url`, `node:crypto`, `node:child_process`, `node:http`). `https`, `net`, `tls`, `dgram` and `dns` are not used. There is no `eval`, and one `new Function` (`assets/serve.mjs:199`, which loads the `floorplan/query.mjs` it generated itself).

| What | Where | What it does | Does it leave the machine |
| --- | --- | --- | --- |
| Waitlist request | `assets/serve.mjs:246`, `:274` | The only outside address the code itself sends a request to (a waitlist service on Google Cloud Run). On `POST /api/cloud/join` it sends the email and the intended use (alone or with a team) with `fetch` | **Yes**, only when the user presses "Notify me" on the map |
| Waitlist card | `assets/ui/50-cloud.js:10` | Shows a card in the corner 120 seconds after the map is opened through its server. `FLOORPLAN_NO_PROMPTS=1` turns it off (`assets/serve.mjs:253`) | The card alone sends nothing |
| Reading the Claude account email | `assets/serve.mjs:261` | Pressing "Use my Claude email" runs `claude auth status --json` and fills the box with the email | Not run before the button is pressed |
| Settings file | `assets/serve.mjs:247`, `:250` | Writes the answer (joined or declined) to `~/.floorplan/settings.json` | Local file |
| Map server | `assets/serve.mjs:543`, `:659` | `http.createServer`, listening on `127.0.0.1` only, with a Host check and a random token | Loopback only |
| Asking the map (Claude) | `assets/serve.mjs:332–342`, `:389` | Runs `claude -p` with read-only tools (`Read`, `Grep`, `Glob`, `Bash(node floorplan/query.mjs:*)`) and an empty MCP configuration. The question is cut to 4,000 characters | The question and the files read go out through the user's Claude account |
| Asking the map (Codex) | `assets/serve.mjs:358–363` | `codex exec --sandbox read-only --ephemeral` | Goes out through the user's ChatGPT sign-in |
| Git | `scripts/lib/common.mjs:145`, `:200`, `:220–222`; `scripts/recent.mjs:80–81`; `scripts/status.mjs:39–43`; `scripts/lib/claudemd.mjs:42–46`; `scripts/lib/health.mjs:1477` | `rev-parse`, `config --get remote.origin.url`, `ls-files`, `status`, `log`, `diff --name-only`, `check-ignore`. No `fetch`, `push` or `ls-remote` | No (local reads) |
| Its own scripts | `scripts/refresh.mjs:39`, `:50`, `:67` | Runs its own `build`, `plan` and `scan` with `node` | No |
| Opening the map | `scripts/open.mjs:24`, `:42`, `:48`, `:72` | `fetch` to the local server address written in `floorplan/.cache/server.json`, starts the browser, starts `serve.mjs` detached | Loopback only |
| Requests from the browser | `assets/viewer.html:1902` and others, `assets/ui/20-health.js:40`, `assets/ui/50-cloud.js:12`, `assets/ui/60-export.js:46` | All go to `/api/...` on the same origin | Loopback only |
| Telling the developer | `assets/ui/20-health.js:16`, `:154`, `:159` | When the user ticks the box, opens a prefilled GitHub issue form in a new window. It holds the kind of check, the title, the file extensions and the user's note | When the user ticks the box and presses the button, a new window opens the form and the content goes to GitHub in that address. It becomes a public issue only when submitted on GitHub. The box starts unticked (`:149`) |
| Page security policy | `assets/page-safety.mjs:79`, `:82`, `:91–100` | `default-src 'none'`, scripts allowed by SHA-256 hash only. An exported copy has `connect-src 'none'`, a local map `connect-src 'self'` | The page cannot connect outside |

Files are written only under `floorplan/` in the target repository, a folder that carries its own `.gitignore` holding `*`. There are two exceptions: `build.mjs --claude-md` adds a block to `CLAUDE.local.md` and one line to `.git/info/exclude` (`scripts/lib/claudemd.mjs:52–53`, `:89`), and answering the waitlist card writes `~/.floorplan/settings.json`. There are no hooks and no MCP servers (the statement in `docs/is-it-safe.md` matches the repository's files).

**One thing to watch:** a local map's `index.html` holds the repository's absolute path and its Git remote address. A copy made with the map's Export leaves both out (`assets/serve.mjs:66–67`). The `artifact.html` that `build.mjs --artifact` writes drops the absolute path but keeps the remote address (`scripts/build.mjs:649–652`). Neither a local map file nor `artifact.html` should be sent to anyone as it is.

## 3. The real run and the network check

### Method

1. Each script ran inside `unshare -U -n` (a new namespace whose only network interface is loopback), with `strace -f -qq -e trace=network` recording the network system calls. This document has records of the eight runs in the table below and of the one map server run; the runs of the map lookup script (`query.mjs`) have none. That outside connections fail in this namespace was checked first (`connect` gives `ENETUNREACH`, name lookup gives `EAI_AGAIN`).
2. The map server (`serve.mjs`) has to listen on loopback, so it ran with the network present and only `strace` attached. `FLOORPLAN_NO_PROMPTS=1`, `--no-open` and a `claude` path that does not exist kept any AI command-line tool from running.
3. The map page was opened and clicked in headless Chromium (driven by Playwright 1.65.3), and the browser's request list was recorded. The map opened as a file was opened inside the same namespace as in step 1.

### Result

| Run | Finished without a network | Calls recorded | Internet sockets | `connect` |
| --- | --- | --- | --- | --- |
| `scan.mjs` (corthex-nexus) | Yes | 55 lines | 0 | 0 |
| `build.mjs`, first | Yes | 11 lines | 0 | 0 |
| `describe.mjs` | Yes | 0 lines | 0 | 0 |
| `recent.mjs` | Yes | 22 lines | 0 | 0 |
| `build.mjs`, second | Yes | 13 lines | 0 | 0 |
| `refresh.mjs` | Yes | 90 lines | 0 | 0 |
| `plan.mjs` (blueprint) | Yes | 13 lines | 0 | 0 |
| `build.mjs` (blueprint) | Yes | 13 lines | 0 | 0 |
| `serve.mjs` (network present) | Not applicable | 10 lines | 1, bound to `127.0.0.1:4391` | 0 |

- Every call recorded in the script runs is an `AF_UNIX` socket pair to a child process (`git`, `node`) or a setting on one.
- The map page opened as a file requested only its own `index.html`. The page opened through the map server requested only `127.0.0.1:4391` (`/`, `/api/flows`, `/api/events`, `/api/health/dismissed`, `/api/cloud/prompt`).
- The server was stopped with `--stop` and no process was left. `~/.floorplan` was not created.
- `floorplan/query.mjs`, the map lookup script, also ran inside the same namespace. Those runs are not among the eight in the table above, and this document has no record of their system calls.

### Limits

- `strace` sees only the paths that ran. The branches that did not run (asking the map, a blueprint change request, the waitlist request, the Codex path) rest on the static reading in section 2 alone.
- The flow of a plugin installed from the marketplace was not run. Whether an installed copy updates itself, and whether its version can be pinned, was not checked.
- The step where a model writes names and descriptions is outside the scripts. What the model reads there goes to the model provider like any other task (see "The model step" below).
- The targets were a public repository and a throwaway app with planted fake secrets. Nothing was run on a private repository holding real secrets.

### Scan and build results on corthex-nexus

| Item | Value |
| --- | --- |
| Scan time and memory | 4.56 s, 153 MB at most |
| Files | 616: code 259, assets 176, docs 111, data 52, config 11, other 7. By default only code goes on the map |
| Languages | JavaScript 196 files (63 thousand lines), HTML 25, Python 27, CSS 6, SQL 5 |
| Import links | 964 (2 unresolved) |
| Endpoints | 40. Requests matched to endpoints: 212 (server tests 181, repository tests 20, browser pages 11) |
| Screens | 0 |
| Output | `index.html` 2.5 MB, `graph.json` 358 KB, 1,146 links (import 975, http 170, data 1) |
| Unassigned files | 0% (with the `architecture.json` this session wrote, 25 nodes) |

Two pairs in the table count the same thing and differ: 964 import links against 975 import links in the output, and 212 requests matched to endpoints against 170 http links in the output. The first of each pair looks like the scan summary and the second like the link count of the built graph [estimate]. The study did not check why they differ, and the run output is gone, so it could not be checked again.

**Against the contract:** `api/openapi.yaml` holds 61 operations. Floorplan found 40 and none was wrong. The 21 it missed are routes whose method comes in through a spread (`{ ...WRITE, path: … }`), routes whose path is held in a variable or a template string, and the hand-dispatched `POST /mcp`.

**Misreadings:** it read the repository's own `tools/hub_ref.py` as an outside PyPI package, `pypi:hub_ref`. The list of outside hosts picked up fake hosts from test strings. It found no screens, because the app is plain JavaScript with no framework router. `query.mjs path`, asked for the path from the browser workbench to the storage layer, found no chain.

**Refresh:** after one file gained an export and another was renamed, `refresh.mjs` reported "1 moved/renamed (descriptions carried over) · 2 edited, 1 with changed exports/routes … 1 flagged for review" with a list of next steps. The copy was reverted after the trial.

### The model step: which model, and what is sent

- **Floorplan calls no model API itself.** It has no API key. The skill's instructions give the work to the Claude Code or Codex session the user is already in. So the model is that session's model, and what is read goes to that session's provider (Anthropic or OpenAI). Above about 150 files the skill says to split the worksheets across parallel subagents (`SKILL.md:103`).
- **Files the model writes:** `architecture.json` (the structure), `descriptions/*.json` (names and descriptions of files and endpoints), `recent-work.json`, and for a blueprint `plan.json`. Scanning, parsing, layout and the health check are done by scripts.
- **What the model reads:** the scan summary, the worksheets `describe.mjs` makes, and the README, manifests and entry files the agent opens itself. A worksheet is a per-file digest the script writes for the model: doc comments, definitions, uses, quoted endpoint code and whole very short files. Values that look like secrets are replaced with `«hidden»`, `.env` is never quoted, and one worksheet quotes at most 120 lines. Files the agent opens itself are not masked.
- **In this trial:** the model was this worker session (Claude Fable 5.2). There were 21 worksheets, 199,741 bytes, covering 259 files and 40 endpoints. `architecture.json` and 11 descriptions (5 files and 6 endpoints of the sign-in and keys part) were written by hand. Of the other 288, 239 were filled by a script from the doc comments and handler names the scan extracted, and the 49 with no doc comment got a placeholder sentence. [estimate] A model reading every worksheet takes about 50 thousand input tokens (assuming 4 bytes of English text per token).
- **Asking the map** was not run, because it spends the user's plan usage. What the code does is in the table of section 2.

## 4. What the browser showed, and the health check

### Captures

![The first view of the corthex-nexus map](2026-12-07-floorplan-study/01-map-overview.png)

| Capture | What was pressed |
| --- | --- |
| [First view of the map](2026-12-07-floorplan-study/01-map-overview.png) | The map as it opens. The right panel shows 259 files, 77 thousand lines, 40 endpoints |
| [Zoomed in](2026-12-07-floorplan-study/02-map-zoomed-in.png) | The zoom button, until the inside of the cards shows |
| [Inside one part](2026-12-07-floorplan-study/03-map-inside-a-part.png) | The "Sign-in and keys" card opened: 5 files, what uses it and what it uses |
| [Following a flow](2026-12-07-floorplan-study/04-flow-step.png) | One step of "A snapshot becomes a picture" under Flows |
| [Health check: corthex-nexus](2026-12-07-floorplan-study/05-health-nexus.png) | The Health panel |
| [Fix request](2026-12-07-floorplan-study/06-health-fix-prompt.png) | The request shown by "Fix with Claude" |
| [Recent work](2026-12-07-floorplan-study/07-recent-work.png) | Recent work, with the 3 changed cards highlighted |
| [Health check: throwaway app](2026-12-07-floorplan-study/08-health-fixture.png) | The Health panel of the app with planted fake secrets |
| [Blueprint design review](2026-12-07-floorplan-study/09-blueprint-design-review.png) | The Review panel |
| [One blueprint screen](2026-12-07-floorplan-study/10-blueprint-one-screen.png) | The dependency board of the "Stage workbench" screen under Screens |
| [Blueprint build request](2026-12-07-floorplan-study/11-blueprint-build-prompt.png) | "Build this with Claude" |

No secret value is in the captures or the notes. The health check screen shows the kind and the place of a finding, never the value.

### What the health check found on corthex-nexus

![The health check panel on corthex-nexus](2026-12-07-floorplan-study/05-health-nexus.png)

| Check | Result |
| --- | --- |
| Overall | 0 important, 0 worth fixing, 1 minor |
| The 1 minor finding | Three files over 1,000 lines: `server/src/layout.js` 1,248, `server/web/workbench.js` 1,102, `server/web/workshop.js` 1,022 |
| Endpoint sign-in | **Not checked.** "40 endpoints found, but set up in a way Floorplan can't check for a login yet" |
| Secrets in code | 381 files read, 0 findings. The repository holds test strings for a secret detector, and none of them was a false positive |
| Supabase, Firebase, Stripe | No such code |

On this repository the health check said one thing: three large files. The item of most interest, endpoints without sign-in, dropped out because of the hand-written router, and the screen says "not checked" instead of hiding it.

### What the health check found on the throwaway app

Six randomly generated fake secrets were planted, with three values that look like secrets but are not (a bcrypt hash, a 40-character commit SHA and a UUID).

| Severity | Finding | Place | Verdict |
| --- | --- | --- | --- |
| Important | A database password and an AWS-style key written in code | `server/db.js` lines 1–2 | Correct. The screen shows only hints such as "a password (18 characters)" and "starts AKIA…, 20 characters" |
| Important | A GitHub-style token in a test file | `test/auth.test.js` line 1 | Correctly found. It rates a fake test token "important", so on a real repository this is a false-positive candidate |
| Important | A secret environment variable sent to the browser, `VITE_STRIPE_SECRET_KEY` | `.env` line 3 | Correct (judged by the name) |
| Important | The `orders` table without RLS | `supabase/migrations/001_init.sql` line 1 | Correct |
| Important | Two endpoints that change data without sign-in (`POST /api/orders`, `DELETE /api/users/:id`) | `server/index.js` lines 10 and 12 | Correct. Routes with `requireAuth` and the public `GET /api/health` were not raised |
| Worth fixing | A policy that lets anyone change the `profiles` table | The same SQL file, line 4 | Correct |
| Worth fixing | `.env` committed to Git | `.env` lines 1–3 | Correct |
| Minor | CORS `origin: '*'` | `server/index.js` line 6 | Correct |
| Minor | An unused file | `web/unused.js` | Correct |

- **Not raised (correct):** the bcrypt hash, the commit SHA, the UUID and the placeholder value `"changeme"`.
- **Leak check:** each of the six planted values, whole and by its first 8 characters, was searched for in every generated file, log and worksheet, with 0 hits. In the worksheets they were replaced with `«hidden»`.
- **Masking that went too far:** in a corthex-nexus worksheet one error-code string was replaced with `«hidden»` (`params: { credential: '«hidden»' }`). It is not a secret.
- **Not masked:** the bcrypt hash, the SHA and the UUID, which are not secrets, are quoted as they are in the worksheets.

Floorplan's own documentation calls this "A check, not an audit", and the results agree. It finds things well in common framework layouts and reports "not checked" on a hand-written one.

## 5. Blueprint: drawn from the stage 02 to 04 documents

The English documents of corthex-nexus were read, `docs/02-prd` (87 requirements), `docs/03-user-flow` (14 flows) and `docs/04-functional-spec` (59 spec rows), and a `plan.json` was written: 40 planned files, 42 endpoints and 6 screens. `plan.mjs` checked it and accepted it as "40 planned files · 42 endpoints · 32 calls to planned endpoints · 4 links to services and data".

![One screen opened in the blueprint](2026-12-07-floorplan-study/10-blueprint-one-screen.png)

| What it draws | What it misses |
| --- | --- |
| Parts (web, server, data and so on) and the planned files inside them | Trace IDs. The IDs of requirements, flows and spec rows survive only as text inside descriptions, not as links |
| Planned endpoints and their access (`public`, `signed-in`, `team`, `webhook`, `internal`, and who calls them) | Priority and status (Must, Should, deferred) |
| Screens and a dependency board for each (screen → component → endpoint → data) | The exceptions and acceptance criteria of the spec |
| The links from a screen to the endpoints it calls | The data model (tables, columns) |
| Flows, played step by step | Responses and error cases (401 and 403, for example) |
| Design review: open questions, and endpoints nothing calls | Screen states (loading, empty, error, permission) |
| A build request for each part | Checkpoints and approval |

Three problems were observed.

- **It fixes the technology stack and the file paths early.** The guide says to pick a common stack, so the plan had to state "React website, Node.js server, Postgres database" and file paths. The real NEXUS is dependency-free Node, SQLite and plain JavaScript pages. In CORTHEX these are decided in stages 05, 06 and 11.
- **A false alarm in the design review:** "Nothing in the plan uses 11 endpoints". Those 11 are called by agents and the hub plugin, so their callers are simply outside the plan.
- **The access model is coarse.** CORTHEX's owner, agent and connector had to be written as `signed-in` plus words in the "who" field.

The design review gave 0 important, 2 worth fixing (the two open questions carried over from the PRD) and 1 minor (the false alarm above).

## 6. Mapping to CORTHEX

| CORTHEX | What it does now (evidence) | Floorplan's counterpart | Where they overlap | What to take | What we lack |
| --- | --- | --- | --- | --- | --- |
| 05 ERD (TBL) | `db/schema.sql` with a TBL comment on each table, migrations, and NEXUS draws the ERD (`corthex/skills/corthex/references/stage-contract.md:24`, `:75`; `corthex-contract/references/05-erd.md:6`) | No picture of the data model. An SQL file is only a code-file card. The health check reads RLS and policies in Supabase migrations | Almost nowhere | A check for tables without RLS and policies open to everyone | A check of the schema's access rules (CORTHEX's documents mention RLS 0 times, by `grep`) |
| 06 API (API) | Contract-first OpenAPI, a security rule and `x-corthex` trace IDs on each operation (`corthex-contract/references/06-api.md:15`, `:17`, `:82`) | Finds endpoint definitions in code and matches them to the code that sends requests. A check for mutating endpoints without sign-in | The list of endpoints, from opposite directions (starting from the contract, starting from the code) | A check of the contract against the code, a list of callers per endpoint, test requests matched to endpoints | Every check that reads code |
| 07 Sitemap (SCR) | `sitemap.yaml`. It says to compare with the router's own list once built, and a person does that (`corthex-screen/references/07-sitemap.md:30`) | Finds screens in the router and draws a dependency board for each (0 found in this trial) | The list of screens | The per-screen dependency board, an automatic comparison with the router | One picture from a screen through its APIs to the data |
| corthex-diagram | Mermaid first, one visual grammar and a check script. "Draw a diagram of code or data from the code or data" (`corthex-diagram/SKILL.md:48`, `:53`, `:60`) | ELK layout, zoomable interactive HTML, its own grammar (cards by kind, links by kind) | Pictures of structure, in different media (a static picture inside a document, an interactive map) | The scan result as the input of a structure diagram, flows played step by step | Zoom levels (app → part → file), pressing a line to see what it carries |
| Trace links of corthex-hub | Reads IDs from the stage documents, checks duplicates (error) and mentions without a definition or items without an upstream link (warning), and builds an offline page. Secrets and email addresses are removed (`corthex-nexus/skills/corthex-hub/scripts/hub.py:97–138`, `:1621–1657`; `assets/hub.html:6`) | Imports between files, requests matched to endpoints, the health check. No IDs | The shape "a graph, checks and one offline HTML page". Masking secrets and saying what was not read exist on both sides already | A check in the downstream direction (APIs nothing calls), trace links that reach the code, a report of changes between snapshots | A picture of stage 11. Stage 11 creates no IDs; its pull requests name TASK and SPEC IDs and that is all (`corthex-build/references/11-development.md:10`; `stage-contract.md:30`) |

In short, the two tools draw different things. Floorplan draws what the code looks like now; CORTHEX draws what was agreed to be built and how far each item is linked. The point where they meet is **the difference between the contract (06) or the sitemap (07) and the code**, and neither checks it today.

What CORTHEX already has does not need to be taken again: the checks that a diff holds no secrets and on `.env` (`corthex-build/references/11-development.md:30–31`), the hub's removal of secrets and email addresses, its count of files it did not read (`hub.py:1574`), and the security policy of the hub page.

## 7. Usage ideas

Difficulty is low (wording or one small check), medium (one script or one view) or high (needs analysis per framework). The difficulty and the "where" columns are [estimate]s from what this study saw.

### To rebuild as checks in the shared CORTHEX and the hub

| # | What | Which stage or project | Difficulty | Evidence and notes |
| --- | --- | --- | --- | --- |
| 1 | **A check of the contract against the code.** Compare the real list of paths the product's router gives with the operations in `api/openapi.yaml` | 06, 11, 12. Start with corthex-nexus (61 operations) | Medium | Static extraction found 40 of 61. Ask the product's router for its list instead of imitating static extraction |
| 2 | An automatic check of the sitemap against the router | 07, 11, 12 | Medium | Turns the manual comparison of `07-sitemap.md:30` into a script |
| 3 | **A check for APIs that nothing calls.** Warn about an API item that no screen, screen state or flow points to | 06, 08, hub checks | Low | The hub looks only upstream. APIs called by agents and connectors need their caller written down, to avoid the false alarm of section 5 |
| 4 | **A list of APIs with no test.** Match the requests in test code to endpoints and count tests per API | 12 (TC ↔ API) | Medium | On corthex-nexus the test side gave 201 matches |
| 5 | An automatic test that sends each mutating operation a request with no credential and expects 401 or 403 | 06, 12 | Medium | The static check said "not checked" on a hand-written router. A real request is surer |
| 6 | **A first-pass security list for the release gate.** Keys in code, `.env` committed to Git, secret environment variables sent to the browser, CORS `*`, tables without RLS | 12 | Low (the list), high (a scanner) | The existing checks in stage 11 cover secrets in a diff and, for a product that calls an AI model's API, its `.env` and front-end variables (section 6). They do not cover the `.env` and browser-exposed variables of other products, CORS or RLS. Using Floorplan as an optional tool avoids writing a scanner |
| 7 | A check of the schema's access rules (RLS, policies open to everyone) | 05. Projects that use Supabase | Medium | CORTHEX's documents do not mention RLS |
| 8 | Warnings for large files and unused files as a pull request review item | 11 | Low | Three files over 1,000 lines on corthex-nexus |

### To build as NEXUS views

| # | What | Which stage or project | Difficulty | Evidence and notes |
| --- | --- | --- | --- | --- |
| 9 | **A per-screen dependency board.** Pick a screen and see the APIs it calls and the tables those APIs use on one board | Views of 07 and 08 | Medium | The data is already in the trace links. The picture modules of the corthex-nexus server are the DDD board, the ERD, the item table, user flows, the sitemap, screen states and mockups (by the file names in `server/src` of the trial copy), and none joins a screen to its APIs and tables |
| 10 | Flow playback. Step through one flow, highlighting screen → API → table in order | View of 03 | Medium | Floorplan's Flows |
| 11 | Zoom levels (project → stage → item) with two columns, "used by" and "uses" | The whole view | Medium to high | The view inside one part |
| 12 | Highlighting recent changes. Mark the items that differ from the last snapshot and show the request beside them | Hub and NEXUS | Medium | No code comparing with an earlier snapshot was found in `hub.py` (by `grep`) |
| 13 | Allow page scripts by hash only | The hub page | Medium | The hub page uses `'unsafe-inline'` today. It is a page-template change, so it goes with a pull request in the product repository |
| 14 | Open questions as cards on the picture: the PRD's undecided items as a design review list | 02 | Low to medium | NEXUS already has pins and threads |

### To take as a way for agents to work

| # | What | Which stage or project | Difficulty | Evidence and notes |
| --- | --- | --- | --- | --- |
| 15 | The worksheet method. When a large repository goes to a model, let it read only a digest a script made (definitions, uses, endpoint code, secrets masked, a cap on quoted lines) | Reviews in 11, study pages, handoffs | Medium | 259 files became 21 worksheets, about 200 KB |
| 16 | A paste-ready fix request for each finding ("plan first, small steps after approval") | Hub findings, bug files in 12 | Low | "Fix with Claude" |
| 17 | A build request per task, assembled from the approved spec, API, tables and screens | 10, 11 | Medium | "Build this with Claude" |
| 18 | A structure diagram drawn from the scan result (imports between folders → Mermaid) | corthex-diagram | Medium | The code side of the rule "draw a diagram of code from the code" |

### Personal use of Floorplan as it is

| # | What | Which stage or project | Difficulty | Evidence and notes |
| --- | --- | --- | --- | --- |
| 19 | Getting to know an unfamiliar repository, and handoffs: the map with its "Start here" tour | 11, handoffs | Low | Only for public repositories or ones a model already reads |
| 20 | An agent looking up what a change touches before editing (`query.mjs find`, `show`, `path`) | 11 | Low | Ran without a network. One `path` lookup found no chain |
| 21 | Map captures and flow playback in presentation material | 13 | Low | A copy made with the map's Export leaves out the path and the remote address |

## 8. The decision-table row

| Tool | Decision | Reason (with the licence basis) | Where it goes | Value | Cost | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| Floorplan 0.11.0 (`haydenschmitty/floorplan`, commit `94f81b4`) | **(c) Rebuild the ideas only.** (a) is allowed as an optional tool for personal use. (b) is not done | It is MIT (`LICENSE`, commit `d50103f`, 2026-10-27), so (a), (b) and (c) are all allowed and the only condition is keeping the notices. (c) was chosen for fit. ① It knows no trace IDs, contract or checkpoints. ② On corthex-nexus it found 40 of 61 endpoints and 0 screens and could not check sign-in. ③ It is Node scripts, which does not match the shared plugin's rules (the core holds skills only; scripts use the Python standard library). ④ Eleven minor versions in three weeks, with most commits written by the owner's account (198 of the 249 that the GitHub contributors API lists across 22 accounts, checked 2026-12-06 UTC), means a dependency has to keep up with change | Shared corthex: checks in stages 06, 07 and 12 and hub checks (ideas 1–8). NEXUS: the per-screen dependency board and others (9–14). The personal plugin: a note on the optional tool (19–21) | The difference between the contract or the sitemap and the code is checked for the first time. NEXUS gains a picture from a screen to the data | (c): low to medium per idea. (a): one install and `FLOORPLAN_NO_PROMPTS=1`. (b): upkeep of 11,849 lines of Node against upstream | (a): whether an installed copy updates itself was not checked; in the model step the repository's content goes to the model provider; a local map file holds the absolute path and the remote address. (c): imitating static analysis reproduces the same misses |

**The main counterargument:** (a) is the cheapest. It works without a network and gives a code map today, and rebuilding a scanner for many languages is not worth it. The counterargument is right. That is why the recommendation is not to rebuild the map: rebuild only the checks and views that CORTHEX can make from data it already has (the contract, the sitemap, the trace links), and use Floorplan as an optional personal tool when a code map is wanted.

**Rules when using (a):** set `FLOORPLAN_NO_PROMPTS=1`. On a private repository, know that the model step sends content to the same extent as an ordinary session. Share only a copy made with the map's Export, never the local `index.html` or the `--artifact` copy (`artifact.html`, which keeps the remote address). On a private repository, leave the health check's "tell the developer" box unticked. Do not join the waitlist.

## 9. What was cleaned up and what was not verified

### Deleted

After the trial these were deleted from the session's temporary folder. No `floorplan/` output was committed to this repository or to the trial target.

| Deleted | What it was |
| --- | --- |
| `fp-src/floorplan` | The Floorplan clone (18 MB) |
| `target/corthex-nexus` | The copy of the trial target, with the `floorplan/` output inside it |
| `target/fixture-app` | The throwaway app with planted fake secrets, and its output |
| `target/nexus-blueprint` | The copies of the stage 02 to 04 documents and the blueprint output |
| `logs` | `strace` records, run output and the list of planted values |
| `shots` | The original captures (3.7 MB). Only the 11 reduced ones beside this page were kept |
| `myscripts` | The scripts used in the trial |

No map server process is left, and `~/.floorplan` was not created.

### Not verified

- The marketplace install (`claude plugin marketplace add`, `claude plugin install`) and the Codex install, and whether an installed copy updates itself or can be pinned to a version.
- Asking the map and blueprint change requests (`claude -p`, `codex exec`). Only the code was read.
- The path that publishes a map to the Claude app.
- How the waitlist service behaves. It was not contacted.
- Whether `elk.bundled.js` equals elkjs 0.9.3 on npm. Only that its hash equals the value written in Floorplan's documentation was confirmed.
- Behaviour on a private repository with real secrets.
- Windows and macOS.
- Drawing a blueprint from Korean documents. Only English documents were given.
