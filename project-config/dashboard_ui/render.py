import json
import os

from . import ALIASES
from .api import usage_data
from .components import mascot, progress_bar
from .theme import paint
from .utils import (
    format_tokens,
    integer,
    reset_countdown,
    terminal_width,
    visible_len,
)


def render(raw):
    try:
        data = json.loads(raw)

        if not isinstance(data, dict):
            raise ValueError()

    except (ValueError, TypeError):
        print(
            paint("red", "ERR", True)
            + "  Invalid Claude Code session data"
        )
        return

    width = min(79, max(40, terminal_width()))
    compact = width < 100
    narrow = width < 80

    locale_name = (
        os.environ.get("LC_ALL")
        or os.environ.get("LC_CTYPE")
        or os.environ.get("LANG", "")
    )

    ascii_mode = (
        os.environ.get("TERM") in ("dumb", "linux")
        or (
            "UTF-8" not in locale_name.upper()
            and "UTF8" not in locale_name.upper()
        )
    )

    model = data.get("model") or {}
    model_id = str(model.get("id") or "")

    model_label = ALIASES.get(
        model_id,
        str(model.get("display_name") or model_id or "Unknown model"),
    )
    model_label = ALIASES.get(model_label, model_label)

    if len(model_label) > max(12, width - 28):
        model_label = model_label[:max(9, width - 31)] + "..."

    context = data.get("context_window") or {}

    context_pct = integer(context.get("used_percentage"))
    context_pct = (
        min(100, context_pct)
        if context_pct is not None
        else None
    )

    context_capacity = integer(context.get("context_window_size"))
    context_used = integer(context.get("total_input_tokens"))

    context_left = (
        max(0, context_capacity - context_used)
        if context_capacity is not None and context_used is not None
        else None
    )

    obj, note = usage_data()

    quota = (
        (obj or {})
        .get("data", {})
        .get("free_model_daily_requests", {})
    )

    used, limit, remaining = (
        integer(quota.get(key))
        for key in ("used", "limit", "remaining")
    )

    valid_quota = (
        used is not None
        and limit not in (None, 0)
        and remaining is not None
    )

    quota_pct = (
        min(100, round(used * 100 / limit))
        if valid_quota
        else None
    )

    # Connection state is based only on the existing usage-data result.
    if obj is not None and note is None:
        connection = paint("green", "● Connected", True)
    elif obj is not None:
        connection = paint("yellow", "● Stale data", True)
    else:
        connection = paint("red", "● Disconnected", True)

    if valid_quota and remaining == 0:
        quota_state = paint("red", "CRIT", True)
        quota_color = "red"

    elif valid_quota and remaining <= 5:
        quota_state = paint("orange", "WARN", True)
        quota_color = "orange"

    else:
        quota_state = ""
        quota_color = "blue"

    # Row 1: model identity and live provider connection.
    header = (
        paint("muted", "MODEL", True)
        + "  "
        + paint("green", model_label, True)
        + (" " * (2 if not narrow else 1))
        + connection
    )

    print(header)

    # Compact CTX tile. The mascot is directly to the left of the tile.
        # Compact CTX tile. The mascot is independent of context availability.
    if context_pct is None:
        message = paint(
            "muted",
            "CTX  n/a  waiting for context data",
        )

        if width >= 80:
            art = mascot(ascii_mode)
            mascot_middle = (len(art) - 1) // 2

            ctx_lines = [
                art_line + ("  " + message if index == mascot_middle else "")
                for index, art_line in enumerate(art)
            ]
        else:
            ctx_lines = [message]
        

    else:
        used_text = format_tokens(context_used)
        left_text = format_tokens(context_left)
        capacity_text = format_tokens(context_capacity)

        # Context warning/critical thresholds remain undefined.
        pct_color = "fg"

        if width >= 80:
            tile_width = min(
                width - 10,
                66 if width >= 100 else 50,
            )

            bar_width = 16 if width >= 100 else 10

            details = [
                paint(pct_color, f"{context_pct:>3}%", True)
            ]

            details.append(
                progress_bar(
                    context_pct,
                    bar_width,
                    "cyan",
                    ascii_mode,
                )
            )

            if used_text and left_text:
                details.append(
                    paint("fg", used_text + "/" + left_text)
                )

            elif used_text:
                details.append(
                    paint("fg", used_text)
                    + paint("muted", " used")
                )

            if not compact and capacity_text:
                details.append(
                    paint("muted", f"window {capacity_text}")
                )

            detail_text = "  ".join(details)
            inner_width = max(1, tile_width - 4)

            if visible_len(detail_text) > inner_width:
                # Keep the core percentage/bar and used/left values.
                details = [
                    paint(pct_color, f"{context_pct:>3}%", True),
                    progress_bar(
                        context_pct,
                        min(bar_width, 10),
                        "cyan",
                        ascii_mode,
                    ),
                ]

                if used_text and left_text:
                    details.append(
                        paint("fg", used_text + "/" + left_text)
                    )

                detail_text = "  ".join(details)

            pad = max(
                0,
                inner_width - visible_len(detail_text),
            )

            if ascii_mode:
                top = (
                    "+- CTX "
                    + "-" * max(0, tile_width - 8)
                    + "+"
                )
                middle = "| " + detail_text + " " * pad + " |"
                bottom = "+" + "-" * (tile_width - 2) + "+"

            else:
                top = (
                    "┌─ CTX "
                    + "─" * max(0, tile_width - 8)
                    + "┐"
                )
                middle = "│ " + detail_text + " " * pad + " │"
                bottom = "└" + "─" * (tile_width - 2) + "┘"

            art = mascot(ascii_mode)

            panel = [top, middle, bottom]
            panel_start = (len(art) - len(panel)) // 2

            ctx_lines = []

            for index, art_line in enumerate(art):
                if panel_start <= index < panel_start + len(panel):
                    panel_line = panel[index - panel_start]
                    ctx_lines.append(art_line + "  " + panel_line)
                else:
                    ctx_lines.append(art_line)

        else:
            bar_width = 8 if width >= 60 else 0

            details = [
                paint(pct_color, f"{context_pct:>3}%", True)
            ]

            if bar_width:
                details.append(
                    progress_bar(
                        context_pct,
                        bar_width,
                        "cyan",
                        ascii_mode,
                    )
                )

            if used_text:
                details.append(paint("fg", used_text))

            if left_text:
                details.append(
                    paint("fg", left_text)
                    + paint("muted", " left")
                )

            ctx_lines = [
                paint("fg", "CTX", True)
                + "  "
                + "  ".join(details)
            ]

    for line in ctx_lines:
        print(line)

    # Row: provider request quota.
    if valid_quota:
        qwidth = (
            20 if width >= 100
            else 12 if width >= 80
            else 6 if width >= 60
            else 0
        )

        qbar = (
            progress_bar(
                quota_pct,
                qwidth,
                quota_color,
                ascii_mode,
            )
            if qwidth
            else ""
        )

        fields = [
            paint("fg", f"{used}/{limit}", True)
        ]

        if qbar:
            fields.append(qbar)

        fields.append(
            paint("fg", f"{remaining} left", True)
        )

        if width >= 60:
            fields.append(
                paint("muted", "resets " + reset_countdown())
            )

        if quota_state:
            fields.append(quota_state)

        req_line = (
            paint("fg", "REQ", True)
            + "  "
            + "  ".join(fields)
        )

    else:
        unavailable = note or "quota data not reported"

        req_line = (
            paint("fg", "REQ", True)
            + "  "
            + paint("yellow", "n/a")
            + "  "
            + paint("muted", unavailable)
        )

    print(req_line)

    # Preserve a warning if refresh failed while cached data exists.
    if note and obj is not None:
        print(
            paint("yellow", "WARN", True)
            + "  "
            + paint("muted", note)
        )