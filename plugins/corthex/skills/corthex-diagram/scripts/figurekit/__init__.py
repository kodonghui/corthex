"""Shared renderers for fixed SVG form figures."""
from importlib import import_module


MODULES = {
    "cards": {"erd", "class", "architecture", "deployment", "context", "data-flow"},
    "table": {"gantt", "swimlane", "wbs", "journey"},
    "sequence": {"sequence"},
    "flow": {"flowchart", "user-flow", "state", "route", "stages"},
    "tree": {"sitemap", "mindmap", "layers"},
    "board": {"event-storming", "matrix", "before-after"},
}
LEGACY_FORMS = {"context", "route", "layers", "matrix"}


def renderer(form):
    """Find a registered renderer in one of the known skeleton modules."""
    for skeleton, forms in MODULES.items():
        if form in forms:
            name = __name__ + "." + skeleton
            try:
                module = import_module(name)
            except ModuleNotFoundError as exc:
                if exc.name != name:
                    raise
                return None
            return module.FORMS.get(form)
    return None
