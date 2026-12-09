#!/usr/bin/env python3
"""Start a demo skill folder for an AX engagement.

    new_demo_skill.py NAME --title TITLE --description TEXT --out FOLDER
                      [--case-id ID] [--python 3.10] [--modules openpyxl]

Writes FOLDER/NAME/ with SKILL.md (from the package's demo-skill template, with
the scope, prohibition and preparation sections every demo skill needs; the
description is written as a double-quoted YAML value, so a colon or quote in it
stays text),
requirements.txt, config/, templates/ and scripts/verify.py, a gate that fails
until it is written. Refuses to touch an existing folder. Python 3.8+, standard
library only; writes only under FOLDER.
"""

import argparse
import json
import re
import sys
from pathlib import Path

NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "demo-skill-template.md"

VERIFY_STUB = '''#!/usr/bin/env python3
"""Gate for {name}: compare the outputs with the inputs and exit non-zero on any difference.

Fill in the checks before the first rehearsal: source total, item IDs, quantities,
VAT, no cost price in files for the client. Until then this gate fails on purpose.
"""
import sys

print("verify.py for {name} has no checks yet", file=sys.stderr)
sys.exit(1)
'''


class SkillError(ValueError):
    pass


def render(name, title, description, case_id, python, modules):
    if not NAME.match(name) or len(name) > 64:
        raise SkillError("the name takes lowercase letters, digits and single hyphens, at most 64 characters")
    description = " ".join(description.split())
    if not description:
        raise SkillError("the description is empty")
    if not title.strip():
        raise SkillError("the title is empty")
    text = TEMPLATE.read_text(encoding="utf-8")
    # The description goes into the frontmatter as a double-quoted YAML scalar; JSON's
    # string escapes are a subset of YAML's, so a colon, quote or # stays text.
    text = text.replace("description: {description}", "description: " + json.dumps(description, ensure_ascii=False), 1)
    values = {
        "{name}": name,
        "{title}": title.strip(),
        "{description}": description,
        "{case ID}": case_id or "{case ID}",
        "{version}": python,
        "{modules}": ", ".join(modules) if modules else "the modules in requirements.txt",
    }
    for key, value in values.items():
        text = text.replace(key, value)
    return text


def create(name, title, description, out, case_id=None, python="3.10", modules=None):
    modules = list(modules or [])
    skill_md = render(name, title, description, case_id, python, modules)
    root = Path(out) / name
    if root.exists():
        raise SkillError("%s exists; choose a new folder" % root)
    (root / "scripts").mkdir(parents=True)
    (root / "templates").mkdir()
    (root / "config").mkdir()
    (root / "SKILL.md").write_text(skill_md, encoding="utf-8")
    (root / "requirements.txt").write_text("".join(m + "\n" for m in modules), encoding="utf-8")
    (root / "scripts" / "verify.py").write_text(VERIFY_STUB.format(name=name), encoding="utf-8")
    return root


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description="Start a demo skill folder.")
    parser.add_argument("name")
    parser.add_argument("--title", required=True)
    parser.add_argument("--description", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--case-id")
    parser.add_argument("--python", default="3.10")
    parser.add_argument("--modules", nargs="*", default=[])
    args = parser.parse_args(argv)
    try:
        root = create(args.name, args.title, args.description, args.out, args.case_id, args.python, args.modules)
    except (SkillError, OSError) as error:
        print("new_demo_skill: %s" % error, file=sys.stderr)
        return 2
    print("created %s" % root)
    print("next: fill each {…} in SKILL.md, add the scripts and templates, and write the checks in scripts/verify.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
