# Projects

One person can run several projects. Each project describes itself in its own repository, and each machine keeps a short list of the projects on it.

## Project settings: `.corthex/project.json`

This file lives in the product repository and is committed with it, so everyone on the project sees the same settings.

| Field | Type | Meaning |
| --- | --- | --- |
| `name` | string | Short project id in lowercase letters, digits and hyphens, such as `acme-shop` |
| `title` | string | Display name, in any language |
| `team` | boolean | `true` when several people work on the project |
| `language` | string | Language for project documents, when it differs from the profile |
| `records` | object | Where this project's records go: `kind` (`notion`, `git` or `none`) and `location` (a link to the records database, or a path) |
| `ask_before` | array of strings | Optional. Kinds of actions to ask about first in this project. A valid list replaces the profile's `ask_before` for this project, including an empty list. Anything that cannot be undone is still asked. Non-list values, non-string entries, blank categories and strings that cannot be encoded as UTF-8 are invalid and keep the profile's list. Review reductions of this list separately, because this file is committed in the repository. |
| `checkpoints` | object | Optional. `user`: stage keys whose checkpoints the user answers in person in this project, added to those in the profile after resolving aliases in both lists. It only adds: it names no delegate and takes no stage away from the user, since this file is committed and a delegation comes from the user's own profile ([profile.md](profile.md)). In any other form, or with an entry that is neither a stage key nor a recognized legacy alias, the user answers every checkpoint of this project |
| `parts` | array of strings | Optional. One to50 different lowercase part IDs, each at most100 characters, using letters, digits and hyphens. Each part has its own source files and repository stage record. Omit for a project without parts. |
| `cycle` | string | Optional. `feature`: stage 0, `brief`, `domain` and `requirements` run once for the project, and `user-flow` through `presentation` once per feature, in the order of the requirements' feature list; `project`: every stage runs once for the whole project. Not set, or in any other form, it counts as `project`, so that a project under way keeps its order. Propose `feature` when a project is registered before any of its stages has started, and change it only on the user's word, recorded as a decision ([feature-cycle.md](feature-cycle.md)) |
| `on_nexus` | boolean | Optional. `true` when the project is expected on a NEXUS server: a session that cannot send for it then says so once, as [nexus-work.md](nexus-work.md) describes. It holds a yes or a no and no address, since this file is committed and the repository may be public. It is data: it enables nothing, sends nothing and is never a permission to push; the address, the push list and the token stay the user's own settings. When the profile names a NEXUS server and this field is not set, the entry skill asks the user once whether to put the project on NEXUS and writes the answer here. Any other form counts as not set |
| `repos` | object | Optional. Other repositories that hold some of this project's sources, by a short alias in lowercase letters, digits and hyphens, such as `{ "design": "https://github.com/acme/acme-design" }` |
| `ids` | object | Optional trace ID formats by kind, described below |
| `stages` | object | One entry per stage key, described below |

Each entry in `stages` is keyed by a stage key (`brief` through `presentation`, listed in [stage-contract.md](stage-contract.md)) and has:

| Field | Meaning |
| --- | --- |
| `human` | Where people look at and edit this stage, such as `nexus`, `notion`, `miro`, `erd-editor`, `erdcloud`, `figma`, `swagger-ui` or `github`. On a project on NEXUS, NEXUS shows every stage whatever this names, so name `nexus`, or the tool in which people also edit the stage. Propose the stage's default from the table of default human views in [stage-contract.md](stage-contract.md), and when the user picks another, record the choice as a decision and say it in `note`. When a team is still choosing a tool, say which candidates keep their file in the repository or have an MCP server; the choice of a team's tool is the team's |
| `link` | Optional. Link to the human view, such as the URL of the shared database, or the path of a file in the repository. The settings file is committed, so in a public repository ask before adding a link to a private workspace, or say in `note` where the view is kept instead |
| `source` | Path of the text source, a file or a folder, relative to the repository root with forward slashes. Put an alias from `repos` and a colon in front for another repository, such as `design:docs/prd/`. In a folder, translations beside their originals are not read as sources (see [Translations](#translations)). Leave it out while the stage has no text copy |
| `truth` | Which side wins when the two differ: `source` (the text) or `human` (the tool named in `human`) |
| `note` | Optional. Why the stage is set up this way, with the decision and its date |
| `skip` | Optional. `true` when the project does not use this stage. `note` then says which step of the project covers the stage's outputs, or why they are not needed, with the decision and its date; a skipped stage's outputs are never dropped silently |
| `screens` | Optional, stage `wireframe` only. Path of the screen specification and wireframes folder, relative with forward slashes or with a declared repository alias. Defaults to `docs/screens/` only when the stage has no entry. The stage's `source` is the sitemap; an explicit entry without `screens` has no screen-specification source. |
| `policies` | Optional, stage `requirements` only. Path of the project-wide policy definition, relative to the repository root with forward slashes (or with a declared repository alias as for `source`). Defaults to `docs/requirements/policies.md` if not set; if absent, the hub also recognizes a conventional `policies.md` in the configured primary source. Name a different file explicitly. It is optional for existing projects; the stage's `source` stays the requirements. |
| `page` | Optional, stage `mockup` only. The mockup page that NEXUS shows in a frame: the path of an HTML file in the project's own repository, or of a folder of them, relative to its root with forward slashes, such as `design/mockup/shop.html`. The stage's `source` stays the design tokens. A hub from `corthex-nexus` 0.6.0 sends each page, with its whole text, only in a negotiated `corthex-hub/0.3` (old-key project) or `corthex-hub/0.4` (new-key project) snapshot; a translation beside its original, such as `shop.ko.html`, is not sent. The page's whole text is sent, so keep secrets and personal data out of it |

A stage without an entry uses the default paths in its contract, with `truth` set to `source`. A stage with an entry but no `source` has only the human view for its primary output; say so and offer to start a text copy. Requirements can still have their separate policy file, and wireframe can have its separate `screens` source.

## Reading existing projects

During the alias period, use the mapping in [stage-contract.md](stage-contract.md). Old-key projects keep old default paths, stage order, separate sitemap and screen-state sources, and their original checkpoints until explicitly migrated. The old `02-prd.brief` path (default `docs/02-prd/brief.md`) becomes `brief.source`, not an approval. The old `08-screen-states.source` becomes `wireframe.screens`. Do not move these files merely to use the new defaults.

A new project uses only the new keys. Do not mix the two layouts in project settings or record files; the migration must reconcile both wireframe inputs and approvals, preserve original approval text, role, scope, date/time, link and commit provenance with its old key in `legacy`, and keep conflicting settings for review. No integration or brief approval is inferred. A new-key project is sent only as 0.4; upgrade NEXUS before sending it. Profile/project checkpoint-owner lists may freely mix both key sets.

### Stage migration

Run [settings.py](../scripts/settings.py) `migrate-stages PROJECT` for a registered project (or its own checkout). Use `--path FOLDER` for an explicit review copy. The default is an offline preview: it writes nothing, reports the file and key changes, source paths, checkpoint counts, local link edits, questions and blockers, and never prints the approval words or their links.

- Both `settings.py migrate-stages` and the hub's `migrate-records` use one transaction over the project settings and **all** repository stage records. Run either, not two successive writes: separate writes would leave a mixed layout. Neither changes the profile, the registry, the device's status file, commits, or sends anything. Legacy device-only status must first be preserved in repository records; consult the owner instead of discarding it.
- Keep existing source paths, including a default old path with files, translations, explicit skips and their reasons. An inferred legacy QA default keeps its old test-plan/bugs read scope with `legacy_default: true`. If the owner wants to relocate sources as well, add repeatable `--move OLD NEW` pairs to the preview and apply. Every tracked file move and rewritten relative Markdown/HTML path link is listed; a collision, separated translation pair or broken checked local path link blocks application. Review non-Markdown/HTML references, fragment anchors, dynamic links and other repositories separately.
- Requirements inherit the old PRD record; an existing brief path becomes `brief.source` only. No brief, service-flow or integration pass is inferred. The merged wireframe keeps both old records, and counts as done only when both scope passes are present (in the same identifiable feature for a feature cycle). An incomplete or ambiguous scope records `legacy_scope_unconfirmed: true`: subsequent status updates and snapshots require a new combined checkpoint for done, not merely both historical keys. Conflicting human view, link, truth or skip settings block application until reconciled with the owner. An incomplete pass becomes a question, not an approval.
- If the checkout contains a NEXUS push workflow, provide `--hub-pin FULL_SHA --hub-checkout FOLDER`. The command checks the immutable commit for the 0.4 schema offline and shows the old and new pin. Confirm that the pin is the published compatible hub and the server accepts 0.4 before pushing; commit the workflow and migration together.
- Start with a clean tracked and untracked worktree. Review the preview and answer its questions before adding `--apply` with the identical options. The command writes the files and a private, timestamped `project.json.<time>.bak` archive beside the project settings, holding original bytes and expected migrated hashes. If not already ignored, apply adds a rule to the repository's local Git `info/exclude` (shared by its worktrees), as preview reports, to protect retained backups from ordinary staging; never force-add them. The exclude rule is retained on rollback so the backup stays protected. An ordinary write failure restores the original files, index and added exclude rule. Stage only the files in the plan (file moves are staged by Git).
- To undo, use `migrate-stages PROJECT --rollback BACKUP` (or the same hub command), naming the archive beside project.json. This restores the original bytes, paths and workflow pin. An uncommitted migration can be undone directly; if you separately staged files, review and unstage those changes first. A committed migration must have a clean checkout and unchanged migrated files. A later edit or unrelated dirty file blocks rollback. After a process interruption, preserve the archive, verify no migration process is running before clearing its stale Git-directory migration lock, and use rollback only when the existing files still match the original or planned bytes. Keep the archive until the owner has verified the result. Repeating after a committed migration changes nothing.
- Before pushing, run hub snapshot checks in a disposable review checkout at the proposed commit, using that commit as the default-branch reference. After the migration commit reaches the actual default branch and is fetched, run `hub.py snapshot PROJECT --format corthex-hub/0.4 --print`: assert exactly the current stage keys (legacy evidence fields are deliberately retained), no invalid record, and no broken trace/source links. Resolve failures before pushing. Roll back migrated projects before rolling the hub itself back to an old-key-only release.

## Translations

- A translation sits beside its original, with a language tag before the extension: `requirements.ko.md` beside `requirements.md`, or `spec.pt-BR.md` beside `spec.md`. The original is the source. Tools that read a folder source skip a translation that defines only its original's IDs, so they are not defined twice; a file with an ID of its own, such as `spec.ui.md`, is read like any other.
- Keep the original's IDs in the translation and change the original first. Where the two differ, the original holds.

## Trace ID formats: `ids`

The keys are the ID kinds listed in [stage-contract.md](stage-contract.md): `context`, `term`, `requirement`, `policy`, `flow`, `spec`, `table`, `api`, `screen`, `task`, `test`, `bug`, `decision` and `scene`. Each value is either:

- a prefix, such as `"requirement": "FR"`, for IDs like `FR-001`; or
- an object with `prefix`, one prefix or a list of them, and `digits`, the number of digits, such as `"spec": { "prefix": ["AUTH", "CHAT"], "digits": 3 }` for IDs like `AUTH-001` and `CHAT-001`.

Prefixes may have hyphen-separated uppercase segments, such as `"policy": { "prefix": ["POL-ROLE", "POL-FORM"], "digits": 2 }` for `POL-ROLE-01` and `POL-FORM-01`. The longest matching prefix wins.

Use the list form when a project numbers one kind of item per area, such as one prefix per bounded context. Follow the format a project already uses; never renumber existing items to fit a default.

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

When the installed hub supports NEXUS0.2, use its `status PROJECT STAGE --repository --part PART` for a declared part. The first write creates `.corthex/stages/PART.json`; later writes preserve that part's other stages and checkpoints. Without parts, the record is `.corthex/stages.json`. The records contain a format version, project/part IDs, stage state, checkpoints, next action and checked review findings. The hub command help defines the actual flags; the command writes files, never commits or approves them.

Stage settings remain shared. Sources in one stage folder can have one file or subfolder per part. Keep glossary terms on ERD tables and wireframe screens, or explicitly write `terms: none`; each part separately lists terms without a table/screen. A wireframe screen's status is its declared source status, not a stage's human checkpoint.

When splitting a repository or adding parts, first inspect existing repository and device records. Copy only verified states/checkpoints for the matching part, preserving approval links, dates, next actions and review findings. Do not infer `done` from a file, a release or another part's checkpoint. Preserve unavailable records and report their scope; never reset all parts to make one change. Source/control repositories do not need to duplicate another product's source records.

For a new part, a missing record means unknown/not recorded, not an approved checkpoint. The optional hub cannot block ordinary local work. Before sending a repository for the first time, follow the explicit first-send confirmation in [nexus-work.md](nexus-work.md).

## Safe local updates

Use [settings.py](../scripts/settings.py) for every change to `~/.corthex/profile.json` or `~/.corthex/projects.json`. Never replace an existing file wholesale: read and merge only the requested fields, preserving all others including unknown fields. Before writing, keep a timestamped backup beside the file; report the before and after in one line. Reducing or removing `nexus.url`, `nexus.push`, `ask_before`, or project entries requires the user’s own words, place and time. Ask separately before reducing `ask_before`: it changes approval rules. Never invent evidence.

The optional CORTHEX Memory session-start hook compares the machine's project list to a private last-seen copy and warns of external changes; see [profile.md](profile.md). It cannot detect a change before its first observation or prevent another program writing the file.

Updating or removing an existing project entry requires the user's words, place and time; additions do not remove existing entries.

A reduction or replacement of an existing project value also requires the user's specific words in `--reduction-words`; the command prints the approval evidence with its before and after.

Adding a project whose name is already in `nexus.push` requires the user's words, place and time too, because the checkout path determines what that permission can send.
