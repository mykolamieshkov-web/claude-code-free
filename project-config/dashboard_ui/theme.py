"""Terminal color palette and ANSI styling utilities."""

import os


# Atom One Dark Pro semantic tokens.
PALETTE = {
    "fg": (171, 178, 191),
    "muted": (92, 99, 112),
    "gutter": (75, 82, 99),
    "red": (224, 108, 117),
    "orange": (209, 154, 102),
    "yellow": (229, 192, 123),
    "green": (152, 195, 121),
    "cyan": (86, 182, 194),
    "blue": (97, 175, 239),
    "purple": (198, 120, 221),
}

ESC = "\x1b"
RESET = f"{ESC}[0m"
BOLD = f"{ESC}[1m"


def color_mode():
    """Detect the terminal's supported color mode."""
    if (
        os.environ.get("NO_COLOR") is not None
        or os.environ.get("TERM") == "dumb"
    ):
        return "none"

    override = os.environ.get(
        "CLAUDE_DASHBOARD_COLOR",
        "auto",
    ).lower()

    if override == "never":
        return "none"

    if override == "always":
        return "truecolor"

    if os.environ.get("COLORTERM", "").lower() in (
        "truecolor",
        "24bit",
    ):
        return "truecolor"

    if "256color" in os.environ.get("TERM", ""):
        return "256"

    return "16"


def paint(token, text, bold=False):
    """Apply a semantic palette token to text using ANSI colors."""
    text = str(text)
    mode = color_mode()

    if mode == "none" or token not in PALETTE:
        return text

    r, g, b = PALETTE[token]

    if mode == "truecolor":
        code = f"38;2;{r};{g};{b}"

    elif mode == "256":
        levels = (0, 95, 135, 175, 215, 255)
        candidates = [
            (index, value)
            for index, value in enumerate(levels)
        ]

        def nearest(value):
            return min(
                candidates,
                key=lambda item: abs(item[1] - value),
            )[0]

        ri, gi, bi = nearest(r), nearest(g), nearest(b)
        cube = 16 + 36 * ri + 6 * gi + bi

        gray = max(
            0,
            min(23, round((r + g + b) / 3 - 8) // 10),
        )

        cube_rgb = (levels[ri], levels[gi], levels[bi])
        gray_value = 8 + gray * 10

        cube_dist = sum(
            (a - b_) ** 2
            for a, b_ in zip((r, g, b), cube_rgb)
        )

        gray_dist = sum(
            (value - gray_value) ** 2
            for value in (r, g, b)
        )

        color_index = (
            cube
            if cube_dist <= gray_dist
            else 232 + gray
        )

        code = f"38;5;{color_index}"

    else:
        fallback = {
            "red": 31,
            "orange": 33,
            "yellow": 93,
            "green": 32,
            "cyan": 36,
            "blue": 34,
            "purple": 35,
            "muted": 90,
            "gutter": 90,
            "fg": 39,
        }

        code = str(fallback[token])

    prefix = f"{ESC}[{code}m"

    if bold:
        prefix += BOLD

    return f"{prefix}{text}{RESET}"