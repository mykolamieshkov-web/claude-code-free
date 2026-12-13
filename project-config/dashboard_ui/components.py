
from .theme import paint
from .mascot import mascot

def bar(pct, width=12):
    # Retained for installer compatibility and offline assertion.
    n = max(0, min(width, round(pct * width / 100)))
    return "━" * n + "─" * (width - n)


def progress_bar(pct, width, token, ascii_mode=False):
    if pct is None:
        return ""

    filled = max(0, min(width, round(pct * width / 100)))

    if pct > 0 and filled == 0:
        filled = 1

    if ascii_mode:
        fill_glyph, empty_glyph = "#", "-"
    else:
        fill_glyph, empty_glyph = "█", "░"

    return (
        paint(token, fill_glyph * filled)
        + paint("gutter", empty_glyph * (width - filled))
    )


