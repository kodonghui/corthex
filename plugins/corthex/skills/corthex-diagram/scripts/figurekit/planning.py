"""Canvas widths and presentation sizes for work plans and project stages."""
from .spec import WidthError, error, localized


DOCUMENT_WIDTH = 720
SLIDE_WIDTH, SLIDE_HEIGHT = 1920, 1080
PAGE_NAME_SIZE = 20
STAGE_PAGE_WIDTH, STAGE_PAGE_HEIGHT = 1200, 675


def fit_plan(build, theme, *, name_size, pages=False):
    """Use a slide frame for stage pages and fit other plans to document width."""
    slide = pages and theme["name"] == "stage"
    widths = (STAGE_PAGE_WIDTH,) if slide else (840, 960)
    for width in widths:
        # Keep the document's minimum reading size when the larger canvas is used.
        minimum = 12.7 if width == 960 else 12
        sized = dict(theme, source_size=max(theme["source_size"], minimum),
                     legend_size=max(theme["legend_size"], minimum),
                     detail_size=max(12.5, minimum), chip_size=minimum,
                     name_size=name_size if slide else max(name_size, 12*width/DOCUMENT_WIDTH))
        if slide:
            sized["content_top"] = 200
        try:
            return build(width, sized)
        except WidthError:
            if width == widths[-1]:
                raise


def page_height(theme):
    if theme["name"] == "stage":
        return STAGE_PAGE_HEIGHT
    return int(SLIDE_HEIGHT*theme["name_size"]/PAGE_NAME_SIZE)


def warn_slide(canvas, findings):
    """Suggest pagination when scaling a single figure to a full slide."""
    scale = min(SLIDE_WIDTH/canvas.width, SLIDE_HEIGHT/canvas.height)
    if scale*canvas.theme["name_size"] < 18:
        message = localized(canvas.data, "Use --pages to keep names readable on a 1920 × 1080 slide.",
                            "1920 × 1080 장표에서 이름이 읽히도록 --pages를 사용하세요.")
        error(findings, "T15", "layout", message, level="Warning")
