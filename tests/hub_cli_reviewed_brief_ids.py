"""Exact brief trace and version changes relative to the reviewed 0.9.0 runtime."""

REVIEWED_BRIEF_IDS = {
    "hub.py": tuple((new.encode("utf-8"), old.encode("utf-8")) for new, old in (
        (
            "\n"
            "VERSION = \"0.10.0\"\n"
            "SCHEMA = \"corthex-hub/0.4\"\n",
            "\n"
            "VERSION = \"0.9.0\"\n"
            "SCHEMA = \"corthex-hub/0.4\"\n",
        ),
        (
            "STAGES = (\n"
            "    (\"brief\", \"Product brief\", \"docs/brief/brief.md\", (\"goal\", \"metric\"), True),\n"
            "    (\"domain\", \"Domain discovery\", \"docs/domain/\", (\"context\", \"term\"), True),\n",
            "STAGES = (\n"
            "    (\"brief\", \"Product brief\", \"docs/brief/brief.md\", (), True),\n"
            "    (\"domain\", \"Domain discovery\", \"docs/domain/\", (\"context\", \"term\"), True),\n",
        ),
        (
            "\n"
            "# ID kinds and their default prefixes, in the documented settings order.\n"
            "KINDS = (\n",
            "\n"
            "# ID kinds and their default prefixes, in the order of the stage contract.\n"
            "KINDS = (\n",
        ),
        (
            "    (\"task\", \"TASK\"), (\"test\", \"TC\"), (\"bug\", \"BUG\"), (\"decision\", \"DEC\"), (\"scene\", \"SCENE\"),\n"
            "    (\"goal\", \"GOAL\"), (\"metric\", \"METRIC\"),\n"
            ")\n"
            "BRIEF_KINDS = {\"goal\", \"metric\"}\n"
            "KIND_NAMES = tuple(kind for kind, _ in KINDS)\n",
            "    (\"task\", \"TASK\"), (\"test\", \"TC\"), (\"bug\", \"BUG\"), (\"decision\", \"DEC\"), (\"scene\", \"SCENE\"),\n"
            ")\n"
            "KIND_NAMES = tuple(kind for kind, _ in KINDS)\n",
        ),
        (
            "UPSTREAM = {\n"
            "    \"metric\": (\"goal\",),\n"
            "    \"flow\": (\"requirement\",),\n",
            "UPSTREAM = {\n"
            "    \"flow\": (\"requirement\",),\n",
        ),
        (
            "COPY_TIMES = {\"exported_at\", \"refreshed_at\", \"copied_at\", \"synced_at\", \"refreshed\", \"exported\"}\n"
            "ID_HEADERS = {\"id\", \"key\", \"아이디\", \"키\"}\n"
            "\n",
            "COPY_TIMES = {\"exported_at\", \"refreshed_at\", \"copied_at\", \"synced_at\", \"refreshed\", \"exported\"}\n"
            "ID_HEADERS = {\"id\", \"key\", \"아이디\", \"번호\", \"키\"}\n"
            "\n",
        ),
        (
            "\n"
            "    def __init__(self, ids, include_policy=True, include_brief=False):\n"
            "        ids = ids if isinstance(ids, dict) else {}\n",
            "\n"
            "    def __init__(self, ids, include_policy=True):\n"
            "        ids = ids if isinstance(ids, dict) else {}\n",
        ),
        (
            "                continue\n"
            "            if kind in BRIEF_KINDS and not include_brief:\n"
            "                continue\n"
            "            prefixes, digits = id_format(ids.get(kind), default)\n",
            "                continue\n"
            "            prefixes, digits = id_format(ids.get(kind), default)\n",
        ),
        (
            "                if prefix in self.kind_of:\n"
            "                    # A new default must not take a prefix from an existing custom kind.\n"
            "                    if kind in BRIEF_KINDS and kind not in ids:\n"
            "                        continue\n"
            "                    self.clashes.append((prefix, self.kind_of[prefix], kind))\n",
            "                if prefix in self.kind_of:\n"
            "                    self.clashes.append((prefix, self.kind_of[prefix], kind))\n",
        ),
        (
            "    \"\"\"The index of a table's ID column, from its header, or None.\"\"\"\n"
            "    header = header or ()\n"
            "    for index, name in enumerate(header):\n"
            "        if name in ID_HEADERS:\n"
            "            return index\n"
            "    if \"번호\" in header:\n"
            "        return header.index(\"번호\")\n"
            "    return next((index for index, name in enumerate(header) if name.endswith(\" id\")), None)\n"
            "\n",
            "    \"\"\"The index of a table's ID column, from its header, or None.\"\"\"\n"
            "    for index, name in enumerate(header or ()):\n"
            "        if name in ID_HEADERS or name.endswith(\" id\"):\n"
            "            return index\n"
            "    return None\n"
            "\n",
        ),
        (
            "            found.append(check(\"screen-not-in-sitemap\", \"warn\", \"%s has a screen definition but is not in the sitemap\" % ident, [ident], scan.layout.screen_docs, {\"id\": ident}))\n"
            "        wanted = [k for k in UPSTREAM.get(kind, ()) if k in kinds_with_items or kind == \"metric\"]\n"
            "        related = scan.links.get(ident, ()) if kind == \"metric\" else near.get(ident, ())\n"
            "        linked = {scan.ids.kind(other) for other in related if not (other in items and is_inactive(items[other]))}\n"
            "        if wanted and not linked.intersection(UPSTREAM[kind]):\n",
            "            found.append(check(\"screen-not-in-sitemap\", \"warn\", \"%s has a screen definition but is not in the sitemap\" % ident, [ident], scan.layout.screen_docs, {\"id\": ident}))\n"
            "        wanted = [k for k in UPSTREAM.get(kind, ()) if k in kinds_with_items]\n"
            "        linked = {scan.ids.kind(other) for other in near.get(ident, ()) if not (other in items and is_inactive(items[other]))}\n"
            "        if wanted and not linked.intersection(UPSTREAM[kind]):\n",
        ),
        (
            "    ids = IdFormat(configured, include_policy=policy is not None or\n"
            "                   (isinstance(configured, dict) and \"policy\" in configured), include_brief=not layout.legacy)\n"
            "    scan = Scan(ids, layout)\n",
            "    ids = IdFormat(configured, include_policy=policy is not None or\n"
            "                   (isinstance(configured, dict) and \"policy\" in configured))\n"
            "    scan = Scan(ids, layout)\n",
        ),
        (
            "    stages = read_stages(project, scan, problems, policy)\n"
            "    brief_ids_in_use = (any(ids.kind(ident) in BRIEF_KINDS for ident in scan.defs)\n"
            "                        or isinstance(configured, dict) and bool(BRIEF_KINDS & configured.keys()))\n"
            "    if not brief_ids_in_use:\n"
            "        # Existing projects can mention external goal labels without adopting brief IDs.\n"
            "        external_labels = {ident for ident in scan.mentions if ids.kind(ident) in BRIEF_KINDS}\n"
            "        if external_labels:\n"
            "            for ident in external_labels:\n"
            "                del scan.mentions[ident]\n"
            "            for links in scan.links.values():\n"
            "                links.difference_update(external_labels)\n"
            "    items = build_items(scan)\n",
            "    stages = read_stages(project, scan, problems, policy)\n"
            "    items = build_items(scan)\n",
        ),
        (
            "        },\n"
            "        \"ids\": {prefix: kind for prefix, kind in sorted(ids.kind_of.items())\n"
            "                if kind not in BRIEF_KINDS or brief_ids_in_use},\n"
            "        \"repos\": repos,\n",
            "        },\n"
            "        \"ids\": dict(sorted(ids.kind_of.items())),\n"
            "        \"repos\": repos,\n",
        ),
    )),
    "snapshot02.py": tuple((new.encode("utf-8"), old.encode("utf-8")) for new, old in (
        (
            "    # Use the same policy activation as the item scan.\n"
            "    snapshot_kinds = set(snapshot[\"ids\"].values())\n"
            "    h.picture_ids = h.IdFormat(project.settings.get(\"ids\"), include_policy=\"policy\" in snapshot_kinds,\n"
            "                               include_brief=bool({\"goal\", \"metric\"} & snapshot_kinds))\n"
            "    checks = []\n",
            "    # Use the same policy activation as the item scan.\n"
            "    h.picture_ids = h.IdFormat(project.settings.get(\"ids\"), include_policy=\"policy\" in snapshot[\"ids\"].values())\n"
            "    checks = []\n",
        ),
    )),
    "transport.py": tuple((new.encode("utf-8"), old.encode("utf-8")) for new, old in (
        (
            "class Client:\n"
            "    def __init__(self, base, env, version=\"0.10.0\", timeout=30, publisher=None):\n"
            "        parsed = urllib.parse.urlsplit(base)\n",
            "class Client:\n"
            "    def __init__(self, base, env, version=\"0.9.0\", timeout=30, publisher=None):\n"
            "        parsed = urllib.parse.urlsplit(base)\n",
        ),
    )),
}
