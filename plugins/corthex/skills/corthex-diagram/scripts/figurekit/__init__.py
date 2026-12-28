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


def form_names():
    return sorted(form for forms in MODULES.values() for form in forms)


def renderer(form):
    """Find a registered renderer in one of the known skeleton modules."""
    for skeleton, forms in MODULES.items():
        if form in forms:
            module = import_module(__name__ + "." + skeleton)
            return module.FORMS[form]
    return None
