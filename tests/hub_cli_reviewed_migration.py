"""Migration CLI additions to the pinned hub; no wire format change."""

REVIEWED_MIGRATION = {
    "hub.py": (
        (b'"ci", "publication_v2", "stage_migration"}:',
         b'"ci", "publication_v2"}:'),
        (b'    companion("stage_migration").configure(commands.add_parser("migrate-records", help="preview, apply or roll back a project stage migration"))\n',
         b''),
        (b'        if args.command == "migrate-records":\n'
         b'            return companion("stage_migration").main(args, home)\n',
         b''),
        (b'if __name__ == "__main__":\n    sys.dont_write_bytecode = True\n',
         b'if __name__ == "__main__":\n'),
        (b'        qa_default = key == layout.qa and (given is None or\n'
         b'                     (not layout.legacy and given.get("legacy") == "12-qa" and given.get("legacy_default") is True))\n'
         b'        files = source_files(target, root, skipped, qa_default=qa_default, extensions=extensions)\n',
         b'        files = source_files(target, root, skipped, qa_default=key == layout.qa and given is None, extensions=extensions)\n'),
    ),
    "records.py": (
        (b'def wireframe_pass(checkpoints, legacy_scope_unconfirmed=False):\n'
         b'    """A legacy sitemap pass alone is not an approval of the merged scope."""\n'
         b'    return (any("legacy" not in cp for cp in checkpoints) or\n'
         b'            (not legacy_scope_unconfirmed and\n'
         b'             {"07-sitemap", "08-screen-states"} <= {cp["legacy"] for cp in checkpoints if "legacy" in cp}))\n',
         b'def wireframe_pass(checkpoints):\n'
         b'    """A legacy sitemap pass alone is not an approval of the merged scope."""\n'
         b'    return (any("legacy" not in cp for cp in checkpoints) or\n'
         b'            {"07-sitemap", "08-screen-states"} <= {cp["legacy"] for cp in checkpoints if "legacy" in cp})\n'),
        (b'        if state == "done" and args.stage == "wireframe" and not wireframe_pass(checkpoints, old.get("legacy_scope_unconfirmed") is True):\n',
         b'        if state == "done" and args.stage == "wireframe" and not wireframe_pass(checkpoints):\n'),
        (b'        # Migration evidence is already present in the repository, and must\n'
         b'        # not be dropped or rewritten by an ordinary progress update.\n'
         b'        if "legacy" in old:\n'
         b'            entry["legacy"] = old["legacy"]\n'
         b'        for index, previous in enumerate(old.get("checkpoints", [])):\n'
         b'            if "legacy" in previous:\n'
         b'                entry["checkpoints"][index] = previous\n'
         b'        if old.get("legacy_scope_unconfirmed") is True:\n'
         b'            entry["legacy_scope_unconfirmed"] = True\n',
         b''),
    ),
    "snapshot02.py": (
        (b'        if state == "done" and stage == "wireframe" and not h.companion("records").wireframe_pass(checkpoints, raw.get("legacy_scope_unconfirmed") is True):\n',
         b'        if state == "done" and stage == "wireframe" and not h.companion("records").wireframe_pass(checkpoints):\n'),
    ),
}

MIGRATION_RUNTIME = {
    "stage_migration.py": "f27fb74de6ce2472d2253492bad1eb8660be3252f208d0a4cec3ac81a2174d84",
}
