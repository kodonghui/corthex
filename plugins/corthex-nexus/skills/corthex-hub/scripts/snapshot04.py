"""CORTHEX snapshot 0.4: the fifteen current stage keys and separate wireframe sources.

Never convert a new layout to an older wire format: the approval scopes differ.
The text transport, limits, sanitization and immutable Git-object reader are
shared with snapshot03. Only the stage keys and source selection change.
"""

NEW = "corthex-hub/0.4"
PICTURE_STAGES = ("domain", "erd", "wireframe")
TEXT_STAGES = ("user-flow", "service-flow", "wireframe", "integration", "mockup")
UPGRADE = "new-key projects require corthex-hub/0.4; upgrade NEXUS first (nothing sent)"


def choose(held):
    formats = held.get("formats") if isinstance(held, dict) else None
    if not isinstance(formats, list) or any(not isinstance(value, str) for value in formats) or NEW not in formats:
        raise ValueError(UPGRADE)
    return NEW


def pictures(snapshot, project, parts, tree, default, checks, h, home=None):
    old = h.companion("snapshot03")
    settings = project.settings.get("stages")
    settings = settings if isinstance(settings, dict) else {}
    specs = []
    for key, _, default_source, _, _ in h.STAGES:
        if key not in TEXT_STAGES:
            continue
        given = settings.get(key) if isinstance(settings.get(key), dict) else None
        if given is not None and given.get("skip") is True:
            continue
        if key == "wireframe":
            source = given.get("screens") if given is not None else h.SCREEN_SOURCE
            specs.append((key, source, h.MARKDOWN, "08-screen-states", False))
            # When the source is in another repository the omission has no
            # file key; report that source once, not once per file format.
            if isinstance(source, str) and h.split_source(source.strip())[0] == ".":
                specs.append((key, source, old.PAGES, None, False))
        elif key == "mockup":
            specs.append((key, (given or {}).get("page"), old.PAGES, None, True))
        else:
            source = given.get("source") if given is not None else default_source
            specs.append((key, source, h.MARKDOWN, "03-user-flow" if key == "user-flow" else None, False))
    old.text_pictures(snapshot, parts, tree, default, checks, h, specs, home)
