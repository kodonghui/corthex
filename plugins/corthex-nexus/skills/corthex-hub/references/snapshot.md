# Hub files and formats

The hub's generated files are under `~/.corthex/hub/` (on Windows, `%USERPROFILE%\.corthex\hub\`). From 0.2, `status` can also write repository stage records, as described below:

| File | Written by | Holds |
| --- | --- | --- |
| `snapshots/<project>.json` | `snapshot`, `build` | what the project's stage sources define and link, and the checks |
| `status/<project>.json` | `status` | each stage's recorded state, checkpoint, next action and review findings |
| `status/<project>.json.bak` | `status` | the status file as it was before the last write |
| `index.html` | `build` | the hub page |
| `outbox/<project>/<time>.<write>.json` | agent writes | one redacted write awaiting a retry |
| `outbox/<project>.lock`, `<project>.guard` | commands that drain the outbox | the renewable lease and short operating-system guard, with no text or token |
| `outbox/<project>.order` | agent writes | write IDs in admission order, to break equal-millisecond ties without changing their creation times |

Files are written through a temporary file, so a failed write keeps the old one. Rebuilding regenerates snapshots and the page. Preserve stage records and unsent writes: rebuilding cannot recover either.

## Snapshot `corthex-hub/0.2`

For an old-key project, `snapshot`, `build`, a dry run and a push to a server that does not list 0.3 make 0.2. It keeps the legacy fields below and adds:

| Field | Meaning |
| --- | --- |
| `project.parts` | Optional, 1 to 50 distinct lowercase names joined by hyphens, each at most 100 characters; their order is the display order |
| `repos.".".url` | Canonical origin: HTTPS, lowercase host, no credentials, final `.git` or slash; SSH transports are converted to the same repository address |
| `repos.".".default` | `branch`, full `commit` and zoned commit `time` from `refs/remotes/origin/HEAD`, as last fetched |
| `records` | `from: repository` with its `commit` and `time`, or explicit `from: status-file` fallback |
| `stages.<stage>.checkpoints` | Repository checkpoint list for a project without parts; legacy `checkpoint`/`checkpoint_date` keep the last approval |
| `stages.<stage>.parts.<part>` | That part's `state`, `checkpoints`, `next`, `updated`; an absent record remains unknown |
| `pictures` | Each has `part`, pictured `stage`, full default `commit`, `time` and format-1 `source` |
| `left_out` | Picture omissions with `part`, `stage`, `why: size` or `other-repository`, and in 0.3 the `key` of a file |
| `ask_before` | Up to 30 `entries`, their `source: project/profile/default`, and the inherited entries a project override leaves out, `left_out`. A project entry keeps an inherited one when it repeats it, ignoring case, alone or followed by a space or `(`: `deletions (data)` keeps `deletions` |
| `replaces` | Added only by a sending push when replacing the server's held commit |

Only pictures and repository stage records come from the fetched default commit. `ls-tree` and `cat-file` read regular blobs without a checkout, filters, hooks, submodules or the working branch's text. Replacement refs and automatic object fetches are disabled, so a local replacement or missing partial-clone blob cannot silently change the reported bytes or turn a local command into a network request. Missing Git, origin or origin HEAD gives no pictures and `pictures-not-sent`, with the command to record the head. Sources in another repository are omitted explicitly. A document starts a part name followed by `/`, `.` or `-`; the longest matching name wins. An unmatched document is pictured for the whole project with `part-unknown`.

Picture formats are described in [reading.md](reading.md). A 0.2 snapshot carries interpreted picture data, never arbitrary source files. Limits remain 3,000 items, 2,000 checks and 1,000,000 compact UTF-8 bytes: remove whole pictures, largest first, before trimming items and checks. Each omitted picture is named in `left_out` and a check. All strings are redacted, including the actual service-token components and the user's home folder. A sensitive link is omitted whole.

## Snapshot `corthex-hub/0.3`

0.3 is 0.2 with the sources of stages 03, 08 and 09 added to `pictures`, since NEXUS parses those itself. Each user flow, screen definition and mockup page of the default commit is one picture:

| Field | Meaning |
| --- | --- |
| `part`, `stage`, `commit`, `time` | As in 0.2; `stage` is `03-user-flow`, `08-screen-states` or `09-mockup` |
| `key` | The file's path in the repository, at most 300 characters; NEXUS keeps the picture by it |
| `source.text` | The file's whole text, redacted as every other string, at most 1,048,576 characters |

Which files are sent, and the mockup page that stage 09's `page` setting names, are in [reading.md](reading.md). A translation beside its original is not sent. A file over 1 MiB is left out with `why: size` and its `key`. A snapshot holds at most 1,000 pictures and 1,000 `left_out` entries; files are not read past 1,000 pictures, or once the texts read pass the budget. The budget is 8,000,000 compact UTF-8 bytes, under the 8 MiB that a server taking 0.3 accepts; whole pictures of every stage go first, largest first, before items and checks. `hub.py snapshot --format corthex-hub/0.3 --print` prints the 0.3 snapshot that a push would send.

## Snapshot `corthex-hub/0.4`

0.4 is the current layout, not a lossy conversion of 0.2/0.3. The `stages` object holds all fifteen keys in this order: `brief`, `domain`, `requirements`, `user-flow`, `service-flow`, `wireframe`, `functional-spec`, `erd`, `api`, `integration`, `wbs`, `mockup`, `development`, `qa`, `presentation`. Each stage has numeric `order` (1–15). Every structured stage reference in an item, check, picture or omission uses those keys. The existing state, item, check, ID and repository shapes and 0.3 limits remain.

| Addition or change | Meaning |
| --- | --- |
| `stages.wireframe.source` | Sitemap path, with the regular source metadata |
| `stages.wireframe.screens` | The separate screen-specification source path, absent when none is set |
| `stages.wireframe.screen_source` | Separate source metadata: `source_state`, optional `source`, `repo`, `default_source`, `files`, `read`, `skipped`, `items` (number of screen definitions). The stage counts unique SCR IDs |
| `stages.<stage>.order` | Display order, irrespective of object property order |
| `checkpoints[].legacy` | Optional original legacy key; must map to this stage. Keep approval, role, date, NEXUS ID and link. Applies also to part records |
| `pictures` | Unkeyed interpreted `domain`, `erd`, `wireframe`; keyed whole text of `user-flow` (including map.md), `service-flow`, `wireframe`, `integration`, `mockup` (see reading.md) |

A wireframe record whose only approvals have legacy keys counts as done only when both `07-sitemap` and `08-screen-states` have evidence; otherwise it stays in progress with a warning. A new pass on the whole wireframe is sufficient. The old PRD approval maps only to requirements, never to brief; service-flow and integration have no old approval. The alias table is the core stage contract.

An old-key project still produces precisely the older table, paths, approvals and 0.2/0.3 data. Its project and records are not automatically migrated. A new registration uses current keys explicitly. The layout is identified from stage settings and repository records (or device status when there are none), then distinct default source paths if unconfigured; ambiguous unversioned projects without such evidence stay old. Conflicting old/new layouts are refused with a migration diagnostic. No key or approval is silently discarded to fit another format.

A sending push chooses 0.4 only if the server's held answer explicitly lists `corthex-hub/0.4` in `formats`. For a first push of a new-key project, the `project_not_found` Problem Details response must also list it in `formats`; this is a capability advertisement, not first-push authorization. Without that evidence the hub refuses to send and asks to upgrade NEXUS. An old project keeps its existing choice of 0.3 or 0.2; old first pushes remain 0.2. The same rules apply to `push --job`, which never makes a first push. `snapshot --format corthex-hub/0.4 --print` previews the current project format without contacting the server; asking for an older format of a new project is refused.

## Repository stage records

`status --repository` creates the first `.corthex/stages/<part>.json` (`--part` required when the project declares parts), or `.corthex/stages.json` without parts. Once repository records exist, `status` writes there automatically. It writes ordered two-space JSON with a final LF through a unique temporary file and atomic replacement; it preserves other stages and part files. It never commits, pushes or opens a pull request.

The format is `{"format":1,"project":"acme-shop","part":"orders","stages":{...}}`; `part` is absent for a project without parts. A stage has `state`, a `checkpoints` list, `next`, optional `checks` and zoned `updated`. A checkpoint has `approved`, `by` (a role), calendar `date`, optional safe HTTPS `where` and optional NEXUS `nexus` ID. In the current layout it may have a migration-preserved `legacy` key. Status accepts one-to-one old CLI aliases but writes only current keys; for the merged wireframe record use the explicit `wireframe` key. It refuses to change a file or project still using old keys. Add one with `--checkpoint TEXT --by ROLE --date YYYY-MM-DD [--where LINK] [--nexus ID]`. Without `--where`, a NEXUS checkpoint's link comes from this device's last read of `nexus.url` by `push`, `push --job` or `todo`, offline: NEXUS v3's stage page, `<nexus.url>/p/<project>/<part or _>/<stage>`, or an older server's stage overview, as before; without a record of that server, the checkpoint has no link until `--where` gives one. `done` needs a dated checkpoint.

The snapshot reads these records from the fetched default commit, not from this write's working tree. Invalid records show unknown with `records-invalid`; they do not restore an old device approval. Only when no repository records exist does it use the legacy status file, with `records-in-status-file`. It retains legacy approval text without inventing a role or NEXUS ID. A legacy `done` without a checkpoint and valid date becomes `in_progress` with a warning.

## Outbox and command results

Eight request names can wait: `comment`, `reply`, `answered`, `decision`, `proposal`, `withdraw-proposal`, `report-edit`, `report-checkpoint`. Each format-1 file holds `write`, `project`, `request`, generated API `path`, `session`, UTC `made`, already redacted `body`, `tries` and optional `failure`. It contains no token. Each retry uses the same quoted `Idempotency-Key` and session. `outbox` lists metadata only; `--send` drains it oldest first, stopping at the first retryable failure.

Every fresh agent write is queued before HTTP, then sent through that same drain. A separate ID-only ordering file breaks equal-time ties; older creation times still come first. A lost lease cannot discard the current write or overwrite a newer holder's metadata; a checkpoint request that went as a reply is recovered or reported by the reply's ID, never sent again as a request. A waiting checkpoint request goes after a read of the to-do, once per command with its session and kept for no session: with `look_first` to a server whose answer names `read_at`, otherwise as the text's last line. A read with no answer keeps it, and a refused read drops it with that reason. If persistence fails completely, only that failed command's optional `recovery` gives the calling agent one copy of the original redacted file, including its ID/body. Keep it in the session, never a log; normal output and queue listings contain no recovery text.

No network, no answer within 30 seconds, missing/refused token, HTTP 429/500/502/503/504 or `access_missing`/`access_other_app` keeps a write. Other refusals and seven-day expiry drop it with its reason, never its text. An exclusive-create per-project lease renews after sends, is stale after 120 seconds and fences former owners. A short OS lock serializes lease operations; a busy second writer can append a unique unsent file for a later drain. Claims, pushes and removals never wait in the outbox.

`--json` gives one line per project: `command`, `project`, `outcome`, `answer`, `problem`, `failure`, `outbox` counts (`sent`, `dropped`, `waiting`), with optional drop `notices`. Exit 0 means done, 1 refused/failed, 2 invalid command line, 3 a write kept. Without it, the same result is readable text. URLs come from `--url`, environment, then profile; only configured HTTPS (or loopback HTTP) is contacted, never a redirect. Tokens come only from environment variables.

## Legacy snapshot: `corthex-hub/0.1`

```json
{
  "schema": "corthex-hub/0.1",
  "generator": "corthex-nexus 0.1.0",
  "generated_at": "2026-01-12T10:00:00+09:00",
  "project": {
    "name": "acme-shop", "title": "Acme Shop", "team": true, "language": "en",
    "records": { "kind": "notion", "link": "https://example.com/records" }
  },
  "ids": { "REQ": "requirement", "SPEC": "spec" },
  "repos": {
    ".": { "commit": "<full commit id>", "branch": "main", "dirty": false, "web": "https://github.com/example/acme-shop" },
    "design": { "checkout": false, "url": "https://github.com/example/acme-shop-design", "web": "https://github.com/example/acme-shop-design" }
  },
  "stages": {
    "02-prd": {
      "name": "PRD", "human": "notion", "link": "https://example.com/prd", "truth": "human",
      "source": "design:prd/", "repo": "design", "source_state": "found", "read": true, "files": 3, "items": 12,
      "copied": { "oldest": "2026-01-11T09:00", "newest": "2026-01-11T09:00" },
      "state": "done", "checkpoint": "PRD approved in the kickoff review", "checkpoint_date": "2026-01-12",
      "next": "Write the user flows", "updated": "2026-01-12T10:00:00+09:00"
    }
  },
  "items": [
    {
      "id": "REQ-001", "kind": "requirement", "stage": "02-prd", "where": "design:prd/requirements.md:3",
      "title": "Send an order confirmation", "status": "active", "type": "functional", "priority": "Must",
      "links": ["CTX-001"]
    }
  ],
  "checks": [
    {
      "rule": "unknown-ref", "level": "warn", "by": "scan", "stage": "02-prd",
      "message": "REQ-009 is mentioned but not defined in 02-prd: …", "refs": ["REQ-009"],
      "args": { "id": "REQ-009", "stage": "02-prd", "places": ["design:prd/flows.md:7"] }
    }
  ],
  "summary": { "items": 12, "kinds": { "requirement": 12 }, "checks": { "error": 0, "warn": 1, "info": 0 }, "states": { "done": 1, "unknown": 12 } },
  "truncated": false
}
```

- `ids` maps each prefix to its kind. Current snapshots include brief prefixes once the project defines goal or metric IDs or configures either kind. Only configured server kinds enter `ids` in the current layout. Both use stage `api`.
- `repos` has `.` for the project's own repository and one entry per alias in the project's `repos`. `checkout: false` means this machine has no local copy. `web` is set for GitHub repositories and lets the page link each `where` to the file at that commit. `dirty` says whether the working tree has changes, not counting changes inside submodules. It is left out when a tracked file uses a clean filter, such as Git LFS, because Git would have to run the filter to tell.
- Each stage has `source_state`: `found`, `missing`, `none` (no text source), `no-checkout`, `skipped` or `invalid`. `default_source: true` marks the contract's default path. `read` and `files` are set for stages that were read, `skipped` counts the files that were not.
- `state` is `done`, `in_progress`, `not_started` or `skipped` as recorded, and `unknown` when nothing is recorded. A stage with `skip: true` and no record shows as `skipped`.
- Items are in stage order, then by ID. `where` is `file:line`, with the repository alias in front for another repository. Optional fields: `title`, `status`, `type`, `priority`, `link`, `parent`, `screen_doc`, `states` and `links`.
- Checks are ordered by level, then stage. `by` is `scan` for the rules in [reading.md](reading.md) and `review` for findings recorded with `status --check`. `args` holds the values of the message, so the page can show it in another language.

### What a snapshot leaves out

- Arbitrary file contents; 0.2 additionally carries the interpreted picture data described above, and 0.3 the whole text of the user flows, screen definitions and mockup pages it sends.
- Local paths: `where` and `source` are relative to their repository.
- Secrets and email addresses in titles and fields, which become `[redacted]`, and user names and passwords in links. A link that holds a secret or an email address, even percent-encoded, is left out whole, since it would not work with the secret taken out.

Limits: 3,000 items, 2,000 checks and 1,000,000 bytes per snapshot, 8,000,000 in 0.3. After whole-picture omission in 0.2, items are dropped from the end, then checks, and a `truncated` check gives how many of each were kept. A project whose settings alone are over the limit gets no snapshot. Titles have up to 120 characters, and an item up to 60 links.

## Status file

```json
{
  "project": "acme-shop",
  "stages": {
    "02-prd": {
      "state": "done",
      "checkpoint": "PRD approved in the kickoff review",
      "checkpoint_date": "2026-01-12",
      "next": "Write the user flows",
      "checks": [{ "level": "warn", "message": "SPEC-004 contradicts REQ-002 on refunds", "at": "2026-01-12" }],
      "updated": "2026-01-12T10:00:00+09:00"
    }
  }
}
```

Use `hub.py status` to change it. The file is kept on the machine; it is not part of any repository.

## Page data

`index.html` holds its data in `<script id="hub-data" type="application/json">`:

```json
{ "schema": "corthex-hub-page/0.3", "generated_at": "…", "lang": "en", "origin": "local", "projects": [], "missing": [] }
```

`projects` holds the snapshots, old (13 stages in their original order) or current (15 stages with numeric order). The template also reads page/0.2 for old server pages. `lang` is `ko` when the profile's `language` starts with `ko`, otherwise `en`. A NEXUS server serves the same page with `origin` set to `server`. The page loads nothing from the network: its Content Security Policy allows no requests, and it shows text only as text.

## NEXUS push

Settings in `~/.corthex/profile.json`:

```json
{ "nexus": { "url": "https://nexus.example.com", "push": ["acme-shop"] } }
```

- `url`: the server. `--url` and the environment variable `CORTHEX_NEXUS_URL` take precedence. It must use `https`; `http` works only for `localhost`, `127.0.0.1` and `::1`, for testing.
- `push`: the projects that may be sent. `hub.py push` with no names sends these; a name that is not listed is refused.
- `hub.py push --job` is a repository's push job. It needs neither a profile nor names: it pushes the checkout's own project to `CORTHEX_NEXUS_URL` with the token's two variables, sends only a commit newer than the held one, or the held one once more in a newer format that the server lists, never a first push or a replacement, and sends no outbox. With the address or a variable of the token not set it sends nothing and exits 0, naming what is missing.
- `hub.py remove` sends no removal: for each project it names, listed in `push` or not, it reads `GET /api/spaces/<project>/data` and gives the address of the project's data, `<url>/p/<project>#data`, where the user removes the project under their own sign-in.
- The service token is read from `CORTHEX_NEXUS_CLIENT_ID` and `CORTHEX_NEXUS_CLIENT_SECRET` and sent as one pair: `Nexus-Agent-Client-Id` and `Nexus-Agent-Client-Secret` by default, or `CF-Access-Client-Id` and `CF-Access-Client-Secret` for a locally recorded v2 server. Set profile `nexus.auth_headers` to `cf-access` or `nexus-agent` to override the record; `CORTHEX_NEXUS_AUTH_HEADERS` overrides the profile; an empty environment value is treated as unset. Invalid values are refused. A server on this machine may be used without a token.

Each push first drains the outbox and reads `GET /api/snapshots/<project>/held`, then negotiates by layout as specified in the 0.4 section above. For old-key projects the newest compatible format is 0.3, otherwise 0.2. New-key projects require an explicit 0.4 offer; they are never downgraded. No held snapshot or the same commit needs no `replaces`; a descendant replaces the held commit. `push --job` sends the held commit again when the answer's `format` is older than the one it chose, which completes that commit's revision; the server then names the new format, so it does this once. An older or missing commit needs a fetch; divergence needs explicit user agreement before `--replace-held`. Commit times never decide ancestry. `--dry-run` sends nothing, including the outbox and held question. A server from before the design revision has no project's data, so `remove` reads its removal preview, `GET /api/snapshots/<project>/removal`, with the remark `server-older`. `remove` keeps the local queue; a write for a removed project is dropped with its `404` at the next contact.

`POST <url>/api/snapshots` sends compact JSON and returns the revision and the server's counts of what it stored or drew. Redirects are not followed. A phase-1 held endpoint without a Problem code requires a server upgrade. The hub reports the server's Problem Details and retains only retryable agent writes, never pushes.

## NEXUS server

The server in `nexus/` answers only requests whose Access signature, issuer and audience it verifies. Agent commands use the service role. Human actions use the signed-in user role and same-origin protections. Refusals use `application/problem+json` with `type`, `title`, `status`, `detail`, `instance`, stable `code`, `traceId` and applicable extra fields; they never expose tokens or author identities. Page refusals have an HTML explanation.

| Request | Reply |
| --- | --- |
| `POST /api/snapshots` | The revision and, for 0.2, resulting space/picture/discrepancy/checkpoint counts; a 0.1 snapshot retains its legacy name/revision answer |
| `GET /api/snapshots` | `{"projects": [...]}`, with each project's `name`, `revision`, `generated_at`, `received_at` and `bytes` |
| `GET /api/snapshots/<project>` | the stored snapshot |
| `GET /api/spaces/<project>/data` | the project's data: its stored snapshot, the agent's last read and what a removal deletes, with the open entries by ID. `hub.py remove` reads this. |
| `DELETE /api/snapshots/<project>` | `{"name": "acme-shop", "removed": true}`, or `404` when the server does not hold the project. A server of the design revision takes it only under the user's own sign-in; `hub.py remove` never sends it. |
| `GET /` | the hub page, with `origin` set to `server` |

The server refuses a request with:

- `400` for an invalid/unknown snapshot format (0.1 and 0.2 are supported), or a snapshot dated more than 10 minutes ahead;
- `403` when Access did not check the request, when an Access application other than the ones in `ACCESS_AUD` checked it, or when a browser sent a change from another site;
- `409` for stale/incorrectly replaced commits, a mismatched repository or a space's quota; same-commit and commitless snapshots keep the generation-time guard;
- `413` when the snapshot is larger than 1 MiB, and `415` when it is not sent as `application/json`.
