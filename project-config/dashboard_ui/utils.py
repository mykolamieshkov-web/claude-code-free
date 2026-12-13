"""Terminal utilities for the OpenRouter dashboard."""

import datetime as dt
import os
import re
import shutil


def terminal_width():
    """Return the terminal width, using a safe fallback."""
    try:
        value = int(os.environ.get("COLUMNS", ""))

        if value > 0:
            return value

    except ValueError:
        pass

    try:
        return shutil.get_terminal_size(
            fallback=(80, 24)
        ).columns

    except OSError:
        return 80


def visible_len(value):
    """Return string length without ANSI escape sequences."""
    return len(re.sub(r"\x1b\[[0-9;]*m", "", value))


def integer(value):
    """Return a non-negative integer or None for invalid values."""
    return (
        int(value)
        if isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value >= 0
        else None
    )


def format_tokens(value):
    """Format token counts using compact k and M suffixes."""
    if value is None:
        return None

    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"

    if value >= 1_000:
        return f"{value / 1_000:.1f}k"

    return str(value)


def reset_countdown():
    """Return the time remaining until the next UTC quota reset."""
    # OpenRouter free-model daily quota resets at 00:00 UTC.
    now = dt.datetime.now(dt.timezone.utc)

    next_reset = dt.datetime.combine(
        (now + dt.timedelta(days=1)).date(),
        dt.time.min,
        tzinfo=dt.timezone.utc,
    )

    seconds = max(
        0,
        int((next_reset - now).total_seconds()),
    )

    hours, remainder = divmod(seconds, 3600)
    minutes = remainder // 60

    if hours:
        return f"{hours}h {minutes:02d}m"

    if minutes:
        return f"{minutes}m"

    return "<1m"