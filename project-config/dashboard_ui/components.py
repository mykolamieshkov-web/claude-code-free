
"""Terminal dashboard UI components."""

from .theme import paint


def bar(pct, width=12):
    """Return a basic Unicode progress bar.

    Retained for installer compatibility and offline assertions.
    """
    filled = max(0, min(width, round(pct * width / 100)))
    return "━" * filled + "─" * (width - filled)


def progress_bar(pct, width, token, ascii_mode=False):
    """Render a colored progress bar."""
    if pct is None:
        return ""

    filled = max(0, min(width, round(pct * width / 100)))

    if pct > 0 and filled == 0:
        filled = 1

    if ascii_mode:
        fill_glyph = "#"
        empty_glyph = "-"
    else:
        fill_glyph = "█"
        empty_glyph = "░"

    return (
        paint(token, fill_glyph * filled)
        + paint("gutter", empty_glyph * (width - filled))
    )


def mascot(ascii_mode=False):
    """Return the three-line pixel mascot."""
    if ascii_mode:
        return [
            " /#\\",
            "(o.o)",
            " /#\\",
        ]

    return [
        " ▄██▄",
        " ████",
        " ▀██▀",
    ]
