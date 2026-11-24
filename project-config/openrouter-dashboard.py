#!/usr/bin/env python3
"""Install and render the OpenRouter statusline for Claude Code on macOS.

Run: python3 openrouter-dashboard.py
Claude Code invokes this file with --statusline and supplies session JSON on stdin.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

HOME = Path.home()
CLAUDE = HOME / ".claude"
SETTINGS = CLAUDE / "settings.json"
DASHBOARD = CLAUDE / "openrouter-dashboard.py"
OLD_STATUSLINE = CLAUDE / "openrouter-statusline.sh"
LAUNCHER = HOME / ".local/bin/claude-free"
CACHE_DIR = HOME / "Library/Caches/claude-openrouter-statusline"
CACHE = CACHE_DIR / "usage.json"
KEYCHAIN_SERVICE = "claude-free-openrouter"
USAGE_URL = "https://openrouter.ai/api/v1/key"

ALIASES = {
    "particle-ai/particle-1:free": "coder-1:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free": "nemotron-3-ultra:free",
}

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
    if os.environ.get("NO_COLOR") is not None or os.environ.get("TERM") == "dumb":
        return "none"
    override = os.environ.get("CLAUDE_DASHBOARD_COLOR", "auto").lower()
    if override == "never":
        return "none"
    if override == "always":
        return "truecolor"
    if os.environ.get("COLORTERM", "").lower() in ("truecolor", "24bit"):
        return "truecolor"
    if "256color" in os.environ.get("TERM", ""):
        return "256"
    return "16"


def paint(token, text, bold=False):
    """Apply one semantic palette token; all ANSI output is centralized here."""
    text = str(text)
    mode = color_mode()
    if mode == "none" or token not in PALETTE:
        return text
    r, g, b = PALETTE[token]
    if mode == "truecolor":
        code = f"38;2;{r};{g};{b}"
    elif mode == "256":
        # Nearest xterm-256 color by RGB distance.
        levels = (0, 95, 135, 175, 215, 255)
        candidates = [(i, v) for i, v in enumerate(levels)]
        def nearest(value):
            return min(candidates, key=lambda item: abs(item[1] - value))[0]
        ri, gi, bi = nearest(r), nearest(g), nearest(b)
        cube = 16 + 36 * ri + 6 * gi + bi
        gray = max(0, min(23, round((r + g + b) / 3 - 8) // 10))
        cube_rgb = (levels[ri], levels[gi], levels[bi])
        gray_value = 8 + gray * 10
        cube_dist = sum((a - b_) ** 2 for a, b_ in zip((r, g, b), cube_rgb))
        gray_dist = sum((v - gray_value) ** 2 for v in (r, g, b))
        code = f"38;5;{cube if cube_dist <= gray_dist else 232 + gray}"
    else:
        fallback = {
            "red": 31, "orange": 33, "yellow": 93, "green": 32,
            "cyan": 36, "blue": 34, "purple": 35, "muted": 90,
            "gutter": 90, "fg": 39,
        }
        code = str(fallback[token])
    prefix = f"{ESC}[{code}m"
    if bold:
        prefix += BOLD
    return f"{prefix}{text}{RESET}"


def terminal_width():
    try:
        value = int(os.environ.get("COLUMNS", ""))
        if value > 0:
            return value
    except ValueError:
        pass
    try:
        return shutil.get_terminal_size(fallback=(80, 24)).columns
    except OSError:
        return 80


def visible_len(value):
    import re
    return len(re.sub(r"\x1b\[[0-9;]*m", "", value))


def integer(v):
    return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 else None


def format_tokens(value):
    if value is None:
        return None
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}k"
    return str(value)


def get_key():
    try:
        p = subprocess.run(
            ["/usr/bin/security", "find-generic-password", "-a",
             os.environ.get("USER", ""), "-s", KEYCHAIN_SERVICE, "-w"],
            capture_output=True, text=True, timeout=3, check=True)
        return p.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def read_cache():
    try:
        obj = json.loads(CACHE.read_text())
        if isinstance(obj.get("data"), dict):
            return obj
    except (OSError, ValueError, AttributeError):
        pass
    return None


def fetch_usage():
    key = get_key()
    if not key:
        return None, "OpenRouter Keychain credential unavailable"
    req = urllib.request.Request(
        USAGE_URL, headers={"Authorization": "Bearer " + key,
                            "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=4) as response:
            obj = json.loads(response.read().decode())
        quota = obj.get("data", {}).get("free_model_daily_requests")
        if not isinstance(quota, dict) or any(
            not isinstance(quota.get(k), (int, float))
            for k in ("used", "limit", "remaining")
        ):
            return None, "OpenRouter quota data not reported"
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = CACHE.with_name(CACHE.name + ".tmp")
        tmp.write_text(json.dumps(obj))
        os.replace(tmp, CACHE)
        return obj, None
    except urllib.error.HTTPError as e:
        return None, f"OpenRouter returned HTTP {e.code}"
    except (OSError, urllib.error.URLError, TimeoutError, ValueError):
        return None, "OpenRouter usage endpoint unavailable"
    finally:
        key = None


def usage_data():
    cached = read_cache()
    try:
        age = time.time() - CACHE.stat().st_mtime
    except OSError:
        age = 10**9
    if cached and age < 60:
        return cached, None
    fresh, error = fetch_usage()
    if fresh:
        return fresh, None
    if cached:
        return cached, "Showing cached quota; refresh failed"
    return None, error


def reset_countdown():
    # OpenRouter free-model daily quota resets at 00:00 UTC.
    now = dt.datetime.now(dt.timezone.utc)
    next_reset = dt.datetime.combine(
        (now + dt.timedelta(days=1)).date(), dt.time.min,
        tzinfo=dt.timezone.utc)
    seconds = max(0, int((next_reset - now).total_seconds()))
    hours, remainder = divmod(seconds, 3600)
    minutes = remainder // 60
    if hours:
        return f"{hours}h {minutes:02d}m"
    if minutes:
        return f"{minutes}m"
    return "<1m"


def bar(pct, width=12):
    # Retained for installer compatibility and the original offline assertion.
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


def mascot(ascii_mode=False):
    """Tiny three-line pixel mascot, kept adjacent to the CTX tile."""
    if ascii_mode:
        return [" /#\\", "(o.o)", " /#\\"]
    return [" ▄██▄", " ████", " ▀██▀"]


def render(raw):
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError()
    except (ValueError, TypeError):
        print(paint("red", "ERR", True) + "  Invalid Claude Code session data")
        return

    width = max(40, terminal_width())
    compact = width < 100
    narrow = width < 80
    locale_name = os.environ.get("LC_ALL") or os.environ.get("LC_CTYPE") or os.environ.get("LANG", "")
    ascii_mode = (
        os.environ.get("TERM") in ("dumb", "linux")
        or ("UTF-8" not in locale_name.upper() and "UTF8" not in locale_name.upper())
    )

    model = data.get("model") or {}
    model_id = str(model.get("id") or "")
    model_label = ALIASES.get(
        model_id, str(model.get("display_name") or model_id or "Unknown model"))
    model_label = ALIASES.get(model_label, model_label)
    if len(model_label) > max(12, width - 28):
        model_label = model_label[:max(9, width - 31)] + "..."

    context = data.get("context_window") or {}
    context_pct = integer(context.get("used_percentage"))
    context_pct = min(100, context_pct) if context_pct is not None else None
    context_capacity = integer(context.get("context_window_size"))
    context_used = integer(context.get("total_input_tokens"))
    context_left = (
        max(0, context_capacity - context_used)
        if context_capacity is not None and context_used is not None else None
    )

    obj, note = usage_data()
    quota = (obj or {}).get("data", {}).get("free_model_daily_requests", {})
    used, limit, remaining = (
        integer(quota.get(key)) for key in ("used", "limit", "remaining")
    )
    valid_quota = used is not None and limit not in (None, 0) and remaining is not None
    quota_pct = min(100, round(used * 100 / limit)) if valid_quota else None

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
        paint("muted", "MODEL", True) + "  "
        + paint("green", model_label, True)
        + (" " * (2 if not narrow else 1))
        + connection
    )
    print(header)

    # Compact CTX tile. The mascot is directly to the left of the tile.
    if context_pct is None:
        ctx_lines = [paint("muted", "CTX  n/a  waiting for context data")]
    else:
        used_text = format_tokens(context_used)
        left_text = format_tokens(context_left)
        capacity_text = format_tokens(context_capacity)
        # Context warning/critical thresholds remain undefined; do not invent them.
        pct_color = "fg"

        if width >= 80:
            tile_width = min(width - 10, 66 if width >= 100 else 50)
            bar_width = 16 if width >= 100 else 10
            details = [paint(pct_color, f"{context_pct:>3}%", True)]
            details.append(progress_bar(context_pct, bar_width, "cyan", ascii_mode))
            if used_text and left_text:
                details.append(paint("fg", used_text + "/" + left_text))
            elif used_text:
                details.append(paint("fg", used_text) + paint("muted", " used"))
            if not compact and capacity_text:
                details.append(paint("muted", f"window {capacity_text}"))
            detail_text = "  ".join(details)
            inner_width = max(1, tile_width - 4)
            if visible_len(detail_text) > inner_width:
                # Keep the core percentage/bar and the used/left values.
                details = [paint(pct_color, f"{context_pct:>3}%", True),
                           progress_bar(context_pct, min(bar_width, 10), "cyan", ascii_mode)]
                if used_text and left_text:
                    details.append(paint("fg", used_text + "/" + left_text))
                detail_text = "  ".join(details)
            pad = max(0, inner_width - visible_len(detail_text))
            if ascii_mode:
                top = "+- CTX " + "-" * max(0, tile_width - 8) + "+"
                middle = "| " + detail_text + " " * pad + " |"
                bottom = "+" + "-" * (tile_width - 2) + "+"
            else:
                top = "┌─ CTX " + "─" * max(0, tile_width - 8) + "┐"
                middle = "│ " + detail_text + " " * pad + " │"
                bottom = "└" + "─" * (tile_width - 2) + "┘"
            art = mascot(ascii_mode)
            ctx_lines = [
                art[0] + "  " + top,
                art[1] + "  " + middle,
                art[2] + "  " + bottom,
            ]
        else:
            bar_width = 8 if width >= 60 else 0
            details = [paint(pct_color, f"{context_pct:>3}%", True)]
            if bar_width:
                details.append(progress_bar(context_pct, bar_width, "cyan", ascii_mode))
            if used_text:
                details.append(paint("fg", used_text))
            if left_text:
                details.append(paint("fg", left_text) + paint("muted", " left"))
            ctx_lines = [paint("fg", "CTX", True) + "  " + "  ".join(details)]
    for line in ctx_lines:
        print(line)

    # Row: provider request quota. Kept separate from context consumption.
    if valid_quota:
        qwidth = 20 if width >= 100 else 12 if width >= 80 else 6 if width >= 60 else 0
        qbar = progress_bar(quota_pct, qwidth, quota_color, ascii_mode) if qwidth else ""
        fields = [paint("fg", f"{used}/{limit}", True)]
        if qbar:
            fields.append(qbar)
        fields.append(paint("fg", f"{remaining} left", True))
        if width >= 60:
            fields.append(paint("muted", "resets " + reset_countdown()))
        if quota_state:
            fields.append(quota_state)
        req_line = paint("fg", "REQ", True) + "  " + "  ".join(fields)
    else:
        unavailable = note or "quota data not reported"
        req_line = (
            paint("fg", "REQ", True) + "  "
            + paint("yellow", "n/a") + "  "
            + paint("muted", unavailable)
        )
    print(req_line)

    # Preserve a useful warning if the quota refresh failed while cached data exists.
    if note and obj is not None:
        print(paint("yellow", "WARN", True) + "  " + paint("muted", note))


def backup(path, dest):
    if path.exists():
        shutil.copy2(path, dest / (path.name + ".bak"))


def install():
    if sys.platform != "darwin":
        raise RuntimeError("This installer is intended for macOS.")
    if not SETTINGS.is_file():
        raise RuntimeError(f"Existing settings file not found: {SETTINGS}")
    settings = json.loads(SETTINGS.read_text())
    if not isinstance(settings, dict):
        raise RuntimeError("settings.json must contain a JSON object.")

    # Offline assertions before touching user files.
    assert ALIASES["particle-ai/particle-1:free"] == "coder-1:free"
    assert bar(50).count("━") == 6
    assert reset_countdown()

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = CLAUDE / "backups" / f"openrouter-dashboard-{stamp}"
    backup_dir.mkdir(parents=True, exist_ok=False)
    for path in (SETTINGS, LAUNCHER, OLD_STATUSLINE, DASHBOARD):
        backup(path, backup_dir)

    source = Path(__file__).resolve()
    tmp_dashboard = DASHBOARD.with_suffix(".py.tmp")
    shutil.copy2(source, tmp_dashboard)
    os.replace(tmp_dashboard, DASHBOARD)
    DASHBOARD.chmod(0o700)

    # Only statusLine is changed; existing hooks and other settings are preserved.
    settings["statusLine"] = {
        "type": "command",
        "command": f'/usr/bin/python3 "{DASHBOARD}" --statusline',
        "padding": 1,
        "refreshInterval": 1,
    }
    fd, tmp_name = tempfile.mkstemp(prefix="settings-", suffix=".tmp", dir=CLAUDE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(settings, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        json.loads(Path(tmp_name).read_text(encoding="utf-8"))
        os.chmod(tmp_name, SETTINGS.stat().st_mode & 0o777)
        os.replace(tmp_name, SETTINGS)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    print("Dashboard installed.")
    print(f"Backup: {backup_dir}")
    print(f"Statusline: {DASHBOARD}")
    print("Preserved: launcher, Keychain credential, hooks, and all other settings.")
    print("Refresh: dashboard 1s; OpenRouter quota request no more than once per 60s.")
    print("Restart Claude Code to load the updated dashboard.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--statusline", action="store_true")
    args = parser.parse_args()
    if args.statusline:
        render(sys.stdin.read())
    else:
        install()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
