# Projects

One person can run several projects. Each project describes itself in its own repository, and each machine keeps a short list of the projects on it.

## Project settings: `.corthex/project.json`

This file lives in the product repository and is committed with it, so everyone on the project sees the same settings. When the product has no repository yet, create a private one under the account the user names, and commit this file and a README straight to its default branch: an empty repository has no base for a pull request. Later changes follow the repository's branch policy. For a new repository, recommend the project conventions in the `corthex-build` skill's `references/conventions.md` and add them when the user asks. Once a rule comes up that only this product has, such as a data boundary or a check command, add a product rules file such as `AGENTS.md`, and do not repeat there what the profile or these skills say.

| Field | Type | Meaning |
| --- | --- | --- |
| `name` | string | Short project id in lowercase letters, digits and hyphens, such as `acme-shop` |
| `title` | string | Display name, in any language |
| `team` | boolean | `true` when several people work on the project |
| `language` | string | Language for project documents, when it differs from the profile |
| `records` | object | Where this project's records go: `kind` (`notion`, `git` or `none`) and `location` (a link to the records database, or a path) |
| `ask_before` | array of strings | Optional. Kinds of actions to ask about first in this project. A valid list replaces the profile's `ask_before` for this project, including an empty list. Anything that cannot be undone is still asked. Non-list values, non-string entries, blank categories and strings that cannot be encoded as UTF-8 are invalid and keep the profile's list. Review reductions of this list separately, because this file is committed in the repository. |
| `checkpoints` | object | Optional. `user`: stage keys whose checkpoints the user answers in person in this project, added to those in the profile after resolving aliases in both lists. It only adds: it names no delegate and takes no stage away from the user, since this file is committed and a delegation comes from the user's own profile ([profile.md](profile.md)). In any other form, or with an entry that is neither a stage key nor a recognized legacy alias, the user answers every checkpoint of this project |
| `parts` | array of strings | Optional. One to 50 different lowercase part IDs, each at most 100 characters, using letters, digits and hyphens. Each part has its own source files and repository stage record. Omit for a project without parts. |
| `cycle` | string | Optional. `feature`: stage 0, `brief`, `domain` and `requirements` run once for the project, and `user-flow` through `presentation` once per feature, in the order of the requirements' feature list; `project`: every stage runs once for the whole project. Not set, or in any other form, it counts as `project`, so that a project under way keeps its order. Propose `feature` when a project is registered before any of its stages has started, and change it only on the user's word, recorded as a decision ([feature-cycle.md](feature-cycle.md)) |
| `on_nexus` | boolean | Optional. `true` when the project is expected on a NEXUS server: a session that cannot send for it then says so once, as [nexus-work.md](nexus-work.md) describes. It holds a yes or a no and no address, since this file is committed and the repository may be public. It is data: it enables nothing, sends nothing and is never a permission to push; the address, the push list and the token stay the user's own settings. When the profile names a NEXUS server and this field is not set, the entry skill asks the user once whether to put the project on NEXUS and writes the answer here. Any other form counts as not set |
| `repos` | object | Optional. Other repositories that hold some of this project's sources, by a short alias in lowercase letters, digits and hyphens, such as `{ "design": "https://github.com/acme/acme-design" }` |
| `ids` | object | Optional trace ID formats by kind, described below |
| `stages` | object | One entry per stage key, described below |

Each entry in `stages` is keyed by a stage key (`brief` through `presentation`, listed in [stage-contract.md](stage-contract.md)) and has:

| Field | Meaning |
| --- | --- |
| `human` | Where people look at and edit this stage, such as `nexus`, `notion`, `miro`, `erd-editor`, `erdcloud`, `figma`, `swagger-ui`, `github` or `work-item`. With `work-item`, the user reads files attached to a work item: attach the file again for each revision you ask about, and name its commit in the request. On a project on NEXUS, NEXUS shows every stage whatever this names, so name `nexus`, or the tool in which people also edit the stage. Propose the stage's default from the table of default human views in [stage-contract.md](stage-contract.md), and when the user picks another, record the choice as a decision and say it in `note`. When a team is still choosing a tool, say which candidates keep their file in the repository or have an MCP server; the choice of a team's tool is the team's |
| `link` | Optional. Link to the human view, such as the URL of the shared database, or the path of a file in the repository. The settings file is committed, so in a public repository ask before adding a link to a private workspace, or say in `note` where the view is kept instead |
| `source` | Path of the text source, a file or a folder, relative to the repository root with forward slashes. Put an alias from `repos` and a colon in front for another repository, such as `design:docs/prd/`. In a folder, translations beside their originals are not read as sources (see [Translations](#translations)). Leave it out while the stage has no text copy |
| `truth` | Which side wins when the two differ: `source` (the text) or `human` (the tool named in `human`) |
| `note` | Optional. Why the stage is set up this way, with the decision and its date |
| `skip` | Optional. `true` when the project does not use this stage. `note` then says which step of the project covers the stage's outputs, or why they are not needed, with the decision and its date; a skipped stage's outputs are never dropped silently |
| `screens` | Optional, stage `wireframe` only. Path of the screen specification and wireframes folder, relative with forward slashes or with a declared repository alias. Defaults to `docs/screens/` only when the stage has no entry. The stage's `source` is the sitemap; an explicit entry without `screens` has no screen-specification source. |
| `policies` | Optional, stage `requirements` only. Path of the project-wide policy definition, relative to the repository root with forward slashes (or with a declared repository alias as for `source`). Defaults to `docs/requirements/policies.md` if not set; if absent, the hub also recognizes a conventional `policies.md` in the configured primary source. Name a different file explicitly. It is optional for existing projects; the stage's `source` stays the requirements. |
| `page` | Optional, stage `mockup` only. The mockup page that NEXUS shows in a frame: the path of an HTML file in the project's own repository, or of a folder of them, relative to its root with forward slashes, such as `design/mockup/shop.html`. The stage's `source` stays the design tokens. A hub from `corthex-nexus` 0.6.0 sends each page, with its whole text, only in a negotiated `corthex-hub/0.3` (old-key project) or `corthex-hub/0.4` (new-key project) snapshot; a translation beside its original, such as `shop.ko.html`, is not sent. The page's whole text is sent, so keep secrets and personal data out of it |

A stage without an entry uses the default paths in its contract, with `truth` set to `source`. A stage with an entry but no `source` has only the human view for its primary output; say so and offer to start a text copy. Requirements can still have their separate policy file, and wireframe can have its separate `screens` source.

### Team stages

With `team: true`, compare the stages the team actually uses with `stages` before relying on their results. Identify each working view, source path, last refresh and decision. For a missing entry, agree on `human`, `source` and `truth`, record the decision and date in `note` and register the stage before treating its checks as complete. Keep existing paths and skips until the team resolves a conflict. Follow the existing layout or migrate explicitly.

When the team edits a specification or task board in Notion, use `human: notion` and `truth: human` and refresh its read-only text copy. Keep OpenAPI authoritative for generated API pages (`truth: source`). Resolve conflicting API settings before editing either side. A link alone gives the hub no text. With no readable export, report the stage as unchecked and request a fresh export. Keep private links out of public settings.

```json
{
  "team": true,
  "stages": {
    "functional-spec": {"human":"notion","source":"docs/spec/spec.md","truth":"human","note":"Shared spec, DEC-101, 2026-01-10"},
    "api": {"human":"notion","source":"api/openapi.yaml","truth":"source","note":"Generated pages, DEC-102, 2026-01-10"},
    "wbs": {"human":"notion","source":"docs/wbs/wbs.md","truth":"human","note":"Shared tasks, DEC-103, 2026-01-10"}
  }
}
```

## Reading existing projects

During the alias period, use the mapping in [stage-contract.md](stage-contract.md). Old-key projects keep old default paths, stage order, separate sitemap and screen-state sources, and their original checkpoints until explicitly migrated. The old `02-prd.brief` path (default `docs/02-prd/brief.md`) becomes `brief.source`, not an approval. The old `08-screen-states.source` becomes `wireframe.screens`. Do not move these files merely to use the new defaults.

A new project uses only the new keys. Do not mix the two layouts in project settings or record files; the migration must reconcile both wireframe inputs and approvals, preserve original approval text, role, scope, date/time, link and commit provenance with its old key in `legacy`, and keep conflicting settings for review. No integration or brief approval is inferred. A new-key project is sent only as 0.4; upgrade NEXUS before sending it. Profile/project checkpoint-owner lists may freely mix both key sets.

### Stage migration

Run [settings.py](../scripts/settings.py) `migrate-stages PROJECT` for a registered project or its checkout. Use `--path FOLDER` for a review copy. Offline preview writes nothing; it lists changes, source paths, checkpoint counts, link edits, questions, blockers and warnings without approval text or links.

- Either command migrates settings and **all** repository records in one transaction, never two separate writes. Neither changes the profile, registry, device status, commits or sends anything. Preserve legacy device-only status in repository records first.
- Keep old source paths, translations and skip reasons. An inferred legacy QA default retains its test-plan/bugs scope with `legacy_default: true`. For agreed relocation, repeat `--move OLD NEW`. Preview lists every tracked move and relative Markdown/HTML path edit. Collisions, separated translations and newly broken local links or source paths block apply; pre-existing broken links, missing/invalid source paths and non-UTF-8 documents are warnings. Review fragment, dynamic, other-format and external references separately.
- Requirements inherit the old PRD record; an existing brief path becomes `brief.source` only. Brief, service flow and integration gain no approval. Wireframe prefers each screen-state `human`, `link` and `note`, falling back to sitemap, and skips only if both old stages explicitly skipped; an absent entry defaults to active. Preview shows choices, warns on mixed views or retained skipped scope, and preserves originals in `legacy`. Differing `truth` values block apply. Both scope passes (same identifiable feature in a feature cycle) are required for done; `legacy_scope_unconfirmed: true` prevents a later status or snapshot from counting ambiguous historical passes without a new checkpoint.
- For a NEXUS push workflow, supply `--hub-pin FULL_SHA --hub-checkout FOLDER`. Verify the 0.4 schema offline, confirm published provenance and server compatibility, and commit the pin with the migration.
- Start clean. Review questions and warnings, then use `--apply` with the same options. It writes a private timestamped `project.json.<time>.bak` archive alongside settings, holding original bytes and migrated hashes. Preview names a local Git `info/exclude` rule if needed (shared with other worktrees); never force-add the backup. Ordinary failure restores original files, index and added rule.
- `migrate-stages PROJECT --rollback BACKUP` (or the hub command) restores original bytes, paths and pin. Unstage separately staged changes first; a committed migration needs a clean checkout and unchanged migrated files. After interruption, preserve the archive, verify no migration process runs before clearing its stale Git-directory lock, and restore only original/planned bytes. Keep the archive and exclude rule; repeating a committed migration changes nothing.
- Check a proposed snapshot in a disposable checkout with its candidate commit as default. After fetching the actual migrated default branch, run `hub.py snapshot PROJECT --format corthex-hub/0.4 --print`: require current stage keys, valid records and no newly broken trace/source links. Record pre-existing warnings; fix introduced failures before sending. Roll back projects before reverting the hub to an old-key-only release.

## Translations

- A translation sits beside its original, with a language tag before the extension: `requirements.ko.md` beside `requirements.md`, or `spec.pt-BR.md` beside `spec.md`. The original is the source. Tools that read a folder source skip a translation that defines only its original's IDs, so they are not defined twice; a file with an ID of its own, such as `spec.ui.md`, is read like any other.
- Keep the original's IDs in the translation and change the original first. Where the two differ, the original holds.

## Trace ID formats: `ids`

The keys are the ID kinds listed in [stage-contract.md](stage-contract.md): `context`, `term`, `requirement`, `policy`, `flow`, `spec`, `table`, `api`, `screen`, `task`, `test`, `bug`, `decision`, `scene`, `goal`, `metric`, `internal_api` and `job`. Each value is either:

- a prefix, such as `"requirement": "FR"`, for IDs like `FR-001`; or
- an object with `prefix`, one prefix or a list of them, and `digits`, the number of digits, such as `"spec": { "prefix": ["AUTH", "CHAT"], "digits": 3 }` for IDs like `AUTH-001` and `CHAT-001`.

Prefixes may have hyphen-separated uppercase segments, such as `"policy": { "prefix": ["POL-ROLE", "POL-FORM"], "digits": 2 }` for `POL-ROLE-01` and `POL-FORM-01`. The longest matching prefix wins.

Use the list form when a project numbers one kind of item per area, such as one prefix per bounded context. Follow the format a project already uses; never renumber existing items to fit a default.

The brief defaults to GOAL and METRIC. If older project settings already assign either prefix to another item kind, keep that assignment and choose an unused prefix for the brief kind before writing its IDs.

Use `internal_api` (IAPI) for server-to-server HTTP operations and `job` (JOB) for background jobs. In the current stage layout, set `ids.internal_api` or `ids.job` for each kind you use, even with its default prefix. Only configured kinds enter the scan. Preserve existing prefix assignments. With more than one contract, set `stages.api.source` to the folder containing just the authoritative contracts and job table. Keep generated files outside that folder.

```json
{"ids":{"internal_api":"IAPI","job":{"prefix":"JOB","digits":2}},
 "stages":{"api":{"human":"notion","truth":"source","source":"api/contracts/","note":"Public and internal OpenAPI files and jobs.md, DEC-201, 2026-01-11"}}}
```

This two-digit job format uses IDs such as `JOB-31`. With the standard three-digit format, use IDs such as `JOB-301`.

An example with all of these fields is in this skill's folder at `assets/project.example.json`.

## The project list: `~/.corthex/projects.json`

This file lives on the machine, never in a repository, because paths differ between machines.

```json
{
  "projects": [
    {
      "name": "acme-shop",
      "path": "/path/to/acme-shop",
      "repos": { "design": "/path/to/acme-design" },
      "records": "<link>"
    }
  ]
}
```

- Add an entry when a project is registered on this machine. Update its `path` when the repository moves.
- `repos` gives the local checkout of each alias in the project's `repos`. When a stage's source is in a repository with no local checkout, say so and ask for its path, or offer to clone it.
- Remove an entry only when the user asks. The project's own files stay where they are.


## Repository stage records for parts

When the installed hub supports NEXUS 0.2, use its `status PROJECT STAGE --repository --part PART` for a declared part. The first write creates `.corthex/stages/PART.json`; later writes preserve that part's other stages and checkpoints. Without parts, the record is `.corthex/stages.json`. The records contain a format version, project/part IDs, stage state, checkpoints, next action and checked review findings. The hub command help defines the actual flags; the command writes files, never commits or approves them.

Stage settings remain shared. Sources in one stage folder can have one file or subfolder per part. Keep glossary terms on ERD tables and wireframe screens, or explicitly write `terms: none`; each part separately lists terms without a table/screen. A wireframe screen's status is its declared source status, not a stage's human checkpoint.

When splitting a repository or adding parts, first inspect existing repository and device records. Copy only verified states/checkpoints for the matching part, preserving approval links, dates, next actions and review findings. Do not infer `done` from a file, a release or another part's checkpoint. Preserve unavailable records and report their scope; never reset all parts to make one change. Source/control repositories do not need to duplicate another product's source records.

For a new part, a missing record means unknown/not recorded, not an approved checkpoint. The optional hub cannot block ordinary local work. Before sending a repository for the first time, follow the explicit first-send confirmation in [nexus-work.md](nexus-work.md).

## Safe local updates

Use [settings.py](../scripts/settings.py) for every change to `~/.corthex/profile.json` or `~/.corthex/projects.json`. Never replace an existing file wholesale: read and merge only the requested fields, preserving all others including unknown fields. Before writing, keep a timestamped backup beside the file; report the before and after in one line. Reducing or removing `nexus.url`, `nexus.push`, `ask_before`, or project entries requires the user’s own words, place and time. Ask separately before reducing `ask_before`: it changes approval rules. Never invent evidence.

The optional CORTHEX Memory session-start hook compares the machine's project list to a private last-seen copy and warns of external changes; see [profile.md](profile.md). It cannot detect a change before its first observation or prevent another program writing the file.

Updating or removing an existing project entry requires the user's words, place and time; additions do not remove existing entries.

A reduction or replacement of an existing project value also requires the user's specific words in `--reduction-words`; the command prints the approval evidence with its before and after.

Adding a project whose name is already in `nexus.push` requires the user's words, place and time too, because the checkout path determines what that permission can send.
