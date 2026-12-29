#!/usr/bin/env python3
"""Draw and check fixed-position form figures. No network; only -o writes."""
import argparse
from pathlib import Path
import sys

if __name__ == "__main__":
    # Checking a spec should not create bytecode files in an installed skill.
    sys.dont_write_bytecode = True

from figurekit import form_names, renderer
from figurekit.planning import warn_slide
from figurekit.route import RouteError
from figurekit.spec import (DuplicateFieldError, LayoutError, OutputPathError, SpecReadError,
                            TextBoundsError, WidthError, checked_output, error, failed, font_style, privacy,
                            read_json, write_svg)
from figurekit.theme import THEMES


PAGED_FORMS = ("wbs", "stages")


def evaluate(data, theme="board", font="", *, pages=False):
    findings = []
    privacy(data, findings)
    form = data.get("form") if isinstance(data, dict) else None
    if not isinstance(form, str):
        error(findings, "T1", "spec.form", "use one of: "+", ".join(form_names()))
        return findings, None
    draw = renderer(form)
    if draw is None:
        error(findings, "T1", "spec.form", "use one of: "+", ".join(form_names()))
        return findings, None
    if failed(findings):
        return findings, None
    if pages and form not in PAGED_FORMS:
        error(findings, "T1", "spec.form", "--pages supports wbs and stages")
        return findings, None
    try:
        options = {"pages": True} if pages else {}
        fig = draw(data, findings, THEMES[theme], font, **options)
        if fig is not None:
            for canvas in fig if pages else (fig,):
                canvas.check_layout()
            if not pages and theme == "stage" and form in PAGED_FORMS:
                warn_slide(fig, findings)
        return findings, fig
    except RouteError as exc:
        error(findings, "T13", "layout", str(exc))
    except TextBoundsError as exc:
        error(findings, exc.code, "layout", str(exc))
    except WidthError as exc:
        error(findings, "T8", "layout", str(exc))
    except LayoutError as exc:
        error(findings, "T3", "layout", str(exc))
    return findings, None


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", help="JSON spec")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", action="store_true", help="check without writing")
    modes.add_argument("-o", "--output", help="write the checked SVG to this path")
    parser.add_argument("--theme", choices=tuple(THEMES), default="board", help="theme for supported forms")
    parser.add_argument("--font", help="embed a local WOFF2 file in themed SVGs")
    frames = parser.add_mutually_exclusive_group()
    frames.add_argument("--step", type=int, help="context only: one numbered exchange, followed by the recap")
    frames.add_argument("--steps", action="store_true", help="context only: write one SVG per exchange and the recap")
    frames.add_argument("--pages", action="store_true", help="wbs and stages only: write numbered presentation pages")
    args = parser.parse_args(argv)
    try:
        data = read_json(args.spec)
        font = font_style(args.font) if args.font is not None else ""
    except DuplicateFieldError:
        print("T1 error: duplicate JSON field; keep one value per field")
        return 1
    except SpecReadError as exc:
        print(exc)
        return 2
    try:
        findings, fig = evaluate(data, args.theme, font, pages=args.pages)
    except RecursionError:
        print("T1 error: spec is too deeply nested; use the documented fields")
        return 1
    for code, level, message in findings:
        print("{} {}: {}".format(code, level, message))
    print("{} findings".format(len(findings)))
    if failed(findings):
        return 1
    if args.step is not None or args.steps:
        if data["form"] != "context" or not args.output:
            parser.error("--step and --steps require a context spec and -o")
        if args.step is not None and not 1 <= args.step <= len(data["flows"])+1:
            parser.error("--step must be an exchange number or the final recap number")
    if args.output:
        written, total = 0, 1
        try:
            if args.steps or args.pages:
                path = Path(args.output)
                suffix = path.suffix or (".svg" if args.pages else "")
                total = len(fig) if args.pages else len(data["flows"])+1
                outputs = [path.with_name("{}-{}{}".format(path.stem, i+1, suffix)) for i in range(total)]
                checked_output(path)
                for output in outputs:
                    checked_output(output)
                figures = fig if args.pages else (fig.frame(focus) for focus in data["flows"]+[None])
                for output, canvas in zip(outputs, figures):
                    write_svg(output, canvas.svg())
                    written += 1
            elif args.step is not None and args.step <= len(data["flows"]):
                write_svg(args.output, fig.frame(data["flows"][args.step-1]).svg())
            else:
                write_svg(args.output, fig.svg())
        except OutputPathError:
            print("Cannot write the requested SVG: symbolic link or reparse point in output path ({} of {} outputs written).".format(written,total))
            return 2
        except (OSError, ValueError):
            print("Cannot write the requested SVG ({} of {} outputs written).".format(written,total))
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
