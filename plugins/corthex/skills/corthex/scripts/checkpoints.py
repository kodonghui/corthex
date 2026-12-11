#!/usr/bin/env python3
"""Read checkpoint-owner lists without changing them or revealing delegation details."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

STAGE_KEYS = ("brief", "domain", "requirements", "user-flow", "service-flow", "wireframe", "functional-spec", "erd", "api", "integration", "wbs", "mockup", "development", "qa", "presentation")
ALIASES = {
    "01-domain": "domain",
    "02-prd": "requirements",
    "03-user-flow": "user-flow",
    "04-functional-spec": "functional-spec",
    "05-erd": "erd",
    "06-api": "api",
    "07-sitemap": "wireframe",
    "08-screen-states": "wireframe",
    "09-mockup": "mockup",
    "10-wbs": "wbs",
    "11-development": "development",
    "12-qa": "qa",
    "13-presentation": "presentation",
}


def canonical(stage):
    if not isinstance(stage, str):
        return None
    key = ALIASES.get(stage, stage)
    return key if key in STAGE_KEYS else None


def user_stages(value):
    """Return a set of canonical keys, or None for any malformed list."""
    if not isinstance(value, list):
        return None
    keys = {canonical(stage) for stage in value}
    return keys if None not in keys else None


def nonempty(value):
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        value.encode("utf-8")
    except UnicodeError:
        return False
    return True


def decision_reference(value):
    """Check the reference's form offline, not the authority of its content."""
    if not nonempty(value):
        return False
    value = value.strip()
    if re.search(r"(?:^|[ \t])[a-z0-9]+(?:-[a-z0-9]+)*[ \t]+DEC-(?:[A-Z0-9]+-)*[0-9]{3,}\Z", value):
        return not any(ord(c) < 32 or ord(c) == 127 for c in value)
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value):
        return False
    try:
        parts = urlsplit(value)
        return (parts.scheme in ("https", "http") and bool(parts.hostname) and
                parts.username is None and parts.password is None and
                (parts.port is None or parts.port > 0))
    except ValueError:
        return False


def owners(profile, project):
    """This is membership, not permission to act or proof of a delegate's answer."""
    user = set(STAGE_KEYS)
    reason = "no delegation"
    if not isinstance(profile, dict) or not isinstance(project, dict):
        reason = "settings unavailable or invalid"
    elif "checkpoints" in profile:
        setting = profile["checkpoints"]
        kept = user_stages(setting.get("user")) if isinstance(setting, dict) else None
        delegate = setting.get("delegate") if isinstance(setting, dict) else None
        if (kept is None or not isinstance(delegate, dict) or not nonempty(delegate.get("role")) or
                ("reach" in delegate and not nonempty(delegate["reach"])) or not decision_reference(setting.get("decision"))):
            reason = "invalid profile checkpoints"
        else:
            extra = project.get("checkpoints", {"user": []})
            added = user_stages(extra.get("user")) if isinstance(extra, dict) and set(extra) == {"user"} else None
            if added is None:
                reason = "invalid project checkpoints"
            else:
                user = kept | added | {"qa"}
                reason = "delegation configured"
    return {"reason": reason, "user": [key for key in STAGE_KEYS if key in user],
            "delegate": [key for key in STAGE_KEYS if key not in user]}


def read(path):
    try:
        def unique(pairs):
            value = {}
            for key, item in pairs:
                if key in value:
                    raise ValueError("duplicate key")
                value[key] = item
            return value
        return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    except (OSError, ValueError, RecursionError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, help="path of the profile JSON")
    parser.add_argument("--project", required=True, help="path of the project JSON")
    args = parser.parse_args()
    print(json.dumps(owners(read(args.profile), read(args.project))))


if __name__ == "__main__":
    main()
