"""Canvas widths and presentation sizes for work plans and project stages."""
from .spec import WidthError, error, localized


DOCUMENT_WIDTH = 720
SLIDE_WIDTH, SLIDE_HEIGHT = 1920, 1080
PAGE_NAME_SIZE = 20


def fit_plan(build, theme, *, name_size):
    """Try the document width first, then widen for an unbreakable field."""
    for width in (840, 960):
        # Keep the document's minimum reading size when the larger canvas is used.
        minimum = 12 if width == 840 else 12.7
        sized = dict(theme, source_size=max(theme["source_size"], minimum),
                     legend_size=max(theme["legend_size"], minimum),
                     detail_size=max(12.5, minimum), chip_size=minimum,
                     name_size=max(name_size, 12*width/DOCUMENT_WIDTH))
        try:
            return build(width, sized)
        except WidthError:
            if width == 960:
                raise


def page_height(name_size):
    return int(SLIDE_HEIGHT*name_size/PAGE_NAME_SIZE)


def page_number(canvas, number, total):
    t = canvas.theme
    stage = t["name"] == "stage"
    canvas.text(canvas.width/2 if stage else canvas.width-t["margin"], 23 if stage else 41,
                "{} / {}".format(number, total), size=t["detail_size"], weight=600,
                fill=t["on_background"], anchor="middle" if stage else "end", layer="labels")


def warn_slide(canvas, findings):
    """Suggest pagination when scaling a single figure to a full slide."""
    scale = min(SLIDE_WIDTH/canvas.width, SLIDE_HEIGHT/canvas.height)
    if scale*canvas.theme["name_size"] < 18:
        message = localized(canvas.data, "Use --pages to keep names readable on a 1920 × 1080 slide.",
                            "1920 × 1080 장표에서 이름이 읽히도록 --pages를 사용하세요.")
        error(findings, "T15", "layout", message, level="Warning")
