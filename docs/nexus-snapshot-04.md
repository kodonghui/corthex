# NEXUS snapshot 0.4 API contract

[한국어](nexus-snapshot-04.ko.md)

The hub in `corthex-nexus` 0.9.0 adds a wire format for the fifteen-stage layout. This contract extends [0.2/0.3](../plugins/corthex-nexus/skills/corthex-hub/references/snapshot.md); the old formats remain accepted throughout per-project migration.

## Format and negotiation

The authenticated `GET /api/snapshots/{project}/held` reply advertises supported formats, in a `formats` array of strings. `format` is the format of the held revision, not a capability advertisement. For example:

```json
{
  "project": "library-loans",
  "revision": 4,
  "default_commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "format": "corthex-hub/0.3",
  "formats": ["corthex-hub/0.2", "corthex-hub/0.3", "corthex-hub/0.4"]
}
```

| Project layout | Held reply advertises | Format to send |
| --- | --- | --- |
| Old 13 keys | 0.3 (with or without 0.4) | 0.3 |
| Old 13 keys | No 0.3 | 0.2 |
| Current 15 keys | 0.4 | 0.4 |
| Current 15 keys | No 0.4, absent or malformed formats | Refuse, no POST; upgrade NEXUS first |

A first push still requires the owner's authorization (`--first` for exactly that project). The authenticated held endpoint returns the usual `404` Problem Details with code `project_not_found`. To support a new-key first push, include a `formats` extension in that error, e.g.:

```json
{
  "type": "https://example.com/problems/project-not-found",
  "title": "Project not found",
  "status": 404,
  "detail": "No snapshot for this project",
  "instance": "/api/snapshots/library-loans/held",
  "code": "project_not_found",
  "traceId": "example",
  "formats": ["corthex-hub/0.2", "corthex-hub/0.3", "corthex-hub/0.4"]
}
```

Without this extension a first push of a current-layout project is refused even with `--first`. An old-layout first push still uses 0.2. Do not infer support from a version string or probe by trying a POST. `push --job` never creates a project or replaces a divergent commit; it applies the same negotiation and may send an already-held commit once in a newer supported format. An authorized session's push retains the existing ancestry, first-send, replace and outbox rules. A dry run contacts no server. A new-layout snapshot cannot be encoded as 0.2/0.3, even by an explicit `--format`.

An old-layout project retains its original stage sources, table, records and wire data. The hub identifies layout from project settings and the fetched default branch's settings/records (device status when no repository records are present), then the distinct default source paths. An unversioned project with no evidence of either layout stays old; new registrations explicitly use current keys. A conflicting partial migration is refused until settings and records agree. Any write to the merged wireframe record must name `wireframe`, not one old screen scope. Invalid or duplicate record keys are reported, not silently overwritten. No project or profile is rewritten by reading or sending.

## Stage enumerations

`schema` is `corthex-hub/0.4`. All fifteen entries of `stages` are present and every entry adds integer `order`, including skipped or unknown stages. Display numbers come from this order, not the key spelling. Structured stage references in items, checks, pictures and omissions are current keys.

| Order | Key | Legacy key |
| --- | --- | --- |
| 1 | `brief` | None; the old PRD's brief was a source, not a separate pass |
| 2 | `domain` | `01-domain` |
| 3 | `requirements` | `02-prd` |
| 4 | `user-flow` | `03-user-flow` |
| 5 | `service-flow` | None |
| 6 | `wireframe` | `07-sitemap`, `08-screen-states` |
| 7 | `functional-spec` | `04-functional-spec` |
| 8 | `erd` | `05-erd` |
| 9 | `api` | `06-api` |
| 10 | `integration` | None |
| 11 | `wbs` | `10-wbs` |
| 12 | `mockup` | `09-mockup` |
| 13 | `development` | `11-development` |
| 14 | `qa` | `12-qa` |
| 15 | `presentation` | `13-presentation` |

A [complete synthetic 0.4 payload](../tests/fixtures/hub04/current-0.4.json) and baseline [0.3](../tests/fixtures/hub04/legacy-0.3.json), [0.2](../tests/fixtures/hub04/legacy-0.2.json) payloads are checked in for receiver tests. The regression comparison normalizes the generator version and the synthetic commit ID, not any approval or source field.

The complete key order and source defaults are in the [stage contract](../plugins/corthex/skills/corthex/references/stage-contract.md). From hub 0.10.0, the `brief` stage can define `goal` and `metric` items.

The default prefixes are GOAL and METRIC. The `ids` map includes the brief prefixes when the project defines an item of either kind or configures either kind. Each metric names its goal IDs in its own source row, which produces links to the goals. A metric with no goal link can trigger the existing `missing-upstream` check. Receivers read this content through the ordinary 0.4 item, link and ID-map fields. From hub 0.12.0, `api` can define server-to-server APIs (`internal_api`, IAPI) and background jobs (`job`, JOB). Each kind enters the snapshot's `ids` only when configured in the project's `ids`. These use existing item, link and check fields.

## Snapshot fields

All 0.3 fields and limits still apply (including project/part identity, repositories, record provenance, ask-before, checks, items, summary, truncation and redaction). Changes are:

| Field | Type and meaning |
| --- | --- |
| `schema` | string, constant `corthex-hub/0.4` |
| `stages` | object, fifteen current keys; stage metadata and state as in 0.3 |
| `stages.<key>.order` | integer, 1–15, the table above |
| `stages.wireframe.screens` | optional string, relative screen-specification source path, with repository alias if applicable |
| `stages.wireframe.screen_source` | object; `source_state` (as in the stage), optional `source` (same path as `screens`), `repo`, `default_source`, `skip`, `read`, `files`, `skipped`, `items` (number of screen definitions). Main stage `source` and its read metadata describe the sitemap; main `items` counts distinct SCR IDs, not both files as definitions |
| Repository `checkpoints[].legacy` | optional string, one of the old keys that maps to the enclosing current key. Present on earlier approvals preserved by migration, including in `stages.<key>.parts.<part>.checkpoints` |
| `pictures[].stage`, `items[].stage`, `checks[].stage`, `left_out[].stage` | current keys; interpreted and keyed picture shapes below |

For example, the wireframe stage entry of a library loan application may be:

```json
{
  "name": "Wireframe",
  "order": 6,
  "truth": "source",
  "source": "docs/screens/sitemap.yaml",
  "source_state": "found",
  "read": true,
  "files": 1,
  "items": 1,
  "screens": "docs/screens/",
  "screen_source": {
    "source": "docs/screens/",
    "source_state": "found",
    "read": true,
    "files": 1,
    "items": 1
  },
  "state": "done",
  "checkpoints": [
    {"approved": "Navigation agreed", "by": "product owner", "date": "2026-01-05", "legacy": "07-sitemap"},
    {"approved": "Screen definitions agreed", "by": "product owner", "date": "2026-01-06", "legacy": "08-screen-states"}
  ],
  "checkpoint": "Screen definitions agreed",
  "checkpoint_date": "2026-01-06",
  "next": "Review the functional specification",
  "updated": "2026-01-06T10:00:00Z"
}
```

For a project with parts the checkpoints and other record fields instead live in each `parts.<part>`. Preserve `legacy`, approval text, role, date, optional `nexus` ID and `where` link exactly as received. The last approval is also in the legacy convenience fields on an unpartitioned stage. The old PRD's approval must not become a brief approval. Wireframe is done on old approvals only if both old screen stages passed; a sole old sitemap approval must not make it done. Service flow and integration have no old pass; when presenting an old layout in a fifteen-stage NEXUS view, label service flow as absent in the legacy layout, not passed or implicitly skipped. When ingesting 0.2/0.3, preserve both old sources and record provenance; conflicting old data must not be silently collapsed. An old snapshot may not expose a separate brief path, so do not fabricate it or a pass.

### Pictures and omissions

Interpreted pictures preserve the 0.2 format-1 `source` structures for `domain`, `erd` and `wireframe` (sitemap). They have `part`, `stage`, `commit`, `time` and `source`, **without `key`**.

Keyed text picture entries preserve the 0.3 shape and add the following selections:

| Stage | File selection |
| --- | --- |
| `user-flow` | Markdown files defining FL items and an overall `map.md` (also under part folders) under its source |
| `service-flow` | Markdown service-flow files under its source; FL, REQ and POL references only, no new IDs |
| `wireframe` | Markdown files defining SCR screen specifications, and HTML/HTM wireframe pages under the separate `screens` source |
| `integration` | Markdown files under its source (need not define new IDs) |
| `mockup` | HTML/HTM files named by the stage's `page` setting |

```json
{
  "part": "",
  "stage": "integration",
  "key": "docs/integration/integration.md",
  "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "time": "2026-01-06T10:00:00Z",
  "source": {"text": "# Integration\n\n[Final cases in the functional spec](https://example.invalid/library-loans/docs/spec/spec.md#final-cases)\n"}
}
```

The interpreted sitemap and keyed screen files have the **same** stage `wireframe`; distinguish their identity and validation by the presence of `key`, not the stage alone. Keys are repository paths (up to 300 characters), not trace IDs. The interpreted picture's slot and each keyed file's slot are distinct. The same distinction applies to `left_out` (optional key, reason `size` or `other-repository`). The file selections above define which sources contribute keyed pictures. Brief goals and metrics are items. The integration document links the final case tables in the original functional spec source; case rows use the bare `SPEC` column for references, not a second definition. A receiver can show the source path without claiming receipt of the file's text.

Source text comes from regular blobs of the fetched default commit; no translated sibling, untracked file, other-repository text, private path or secret-named file is carried. One picture's text has at most 1,048,576 characters and raw files are limited to 1 MiB. The 8,000,000 compact UTF-8 byte limit, 1,000 pictures and 1,000 omissions, 3,000 items and 2,000 checks apply as in 0.3; whole pictures are omitted before items/checks are trimmed, with warnings. All strings use the existing redaction rules. Do not render carried HTML as trusted application code.

## Page and rollout

The hub page embeds `corthex-hub-page/0.3` data in the existing JSON script block (same `projects`, `spaces`, `missing`, `origin`, `lang`, `generated_at` fields). It displays fifteen current stages or thirteen original stages for an unmigrated snapshot and labels old approval evidence. The new template can also read page/0.2. NEXUS should accept both old wire formats, map their keys for its views without manufacturing approval, and advertise 0.4 only once its handling of this contract is ready. Keep the unkeyed and keyed wireframe sources distinct when migrating stored pictures and keep old stage addresses resolvable.

The separate `nexus.sources/1` and `nexus.publish/1` exact-byte publication contracts retain their thirteen old stage keys until their own server contract changes; this API revision does not change their digests.

Deploy NEXUS support first and verify old 0.2/0.3 and new 0.4 fixtures before enabling the hub release. Pin the hub template/runtime to the tested commit. No automatic project migration, deployment or production data rewrite belongs to this API change. Update a migrated project's Action pin in the migration commit. Do not use a pre-0.9 hub against a migrated project: old readers may not understand the new keys.
