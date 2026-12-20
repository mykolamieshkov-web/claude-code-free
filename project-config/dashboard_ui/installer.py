"""Install the OpenRouter dashboard for Claude Code."""

import datetime as dt
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from . import ALIASES
from .components import bar
from .utils import reset_countdown


HOME = Path.home()
CLAUDE = HOME / ".claude"

SETTINGS = CLAUDE / "settings.json"
DASHBOARD = CLAUDE / "openrouter-dashboard.py"
OLD_STATUSLINE = CLAUDE / "openrouter-statusline.sh"
LAUNCHER = HOME / ".local/bin/claude-free"
LAUNCHER_EXPECT = HOME / ".local/bin/claude-free.exp"

CACHE_DIR = (
    HOME
    / "Library/Caches/claude-openrouter-statusline"
)

PACKAGE_SOURCE = Path(__file__).resolve().parent
SOURCE_SCRIPT = PACKAGE_SOURCE.parent / "openrouter-dashboard.py"
LAUNCHER_SOURCE = PACKAGE_SOURCE.parent / "claude-free"
LAUNCHER_EXPECT_SOURCE = PACKAGE_SOURCE.parent / "claude-free.exp"
PACKAGE_DEST = CLAUDE / "dashboard_ui"


def backup(path, dest):
    """Create a backup of an existing file."""
    if path.exists():
        shutil.copy2(path, dest / (path.name + ".bak"))


def backup_package(source, dest):
    """Back up the currently installed dashboard package."""
    if not source.exists():
        return

    target = dest / "dashboard_ui"

    if source.is_dir():
        shutil.copytree(source, target)
    else:
        shutil.copy2(source, target)


def install():
    """Install the dashboard while preserving existing settings."""
    if sys.platform != "darwin":
        raise RuntimeError(
            "This installer is intended for macOS."
        )

    if not SETTINGS.is_file():
        raise RuntimeError(
            f"Existing settings file not found: {SETTINGS}"
        )

    settings = json.loads(SETTINGS.read_text())

    if not isinstance(settings, dict):
        raise RuntimeError(
            "settings.json must contain a JSON object."
        )

    # Offline assertions before touching user files.
    assert ALIASES["particle-ai/particle-1:free"] == "coder-1:free"
    assert isinstance(bar(50), str)
    assert len(bar(50)) > 0
    assert reset_countdown()

    if not SOURCE_SCRIPT.is_file():
        raise RuntimeError(
            f"Dashboard entrypoint not found: {SOURCE_SCRIPT}"
        )

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")

    backup_dir = (
        CLAUDE
        / "backups"
        / f"openrouter-dashboard-{stamp}"
    )

    backup_dir.mkdir(parents=True, exist_ok=False)

    for path in (
        SETTINGS,
        LAUNCHER,
        LAUNCHER_EXPECT,
        OLD_STATUSLINE,
        DASHBOARD,
    ):
        backup(path, backup_dir)

    # Preserve the currently installed package before replacing it.
    backup_package(PACKAGE_DEST, backup_dir)

    # Stage the new entrypoint.
    tmp_dashboard = DASHBOARD.with_suffix(".py.tmp")
    shutil.copy2(SOURCE_SCRIPT, tmp_dashboard)
    os.replace(tmp_dashboard, DASHBOARD)
    DASHBOARD.chmod(0o700)

    # Stage the complete Python package.
    tmp_package = CLAUDE / "dashboard_ui.tmp"

    if tmp_package.exists():
        if tmp_package.is_dir():
            shutil.rmtree(tmp_package)
        else:
            tmp_package.unlink()

    shutil.copytree(PACKAGE_SOURCE, tmp_package)

    # Replace the old package only after staging succeeds.
    if PACKAGE_DEST.exists():
        if PACKAGE_DEST.is_dir():
            shutil.rmtree(PACKAGE_DEST)
        else:
            PACKAGE_DEST.unlink()

    os.replace(tmp_package, PACKAGE_DEST)

    # Install the tracked launcher after backing up the existing one.
    if not LAUNCHER_SOURCE.is_file() or not LAUNCHER_EXPECT_SOURCE.is_file():
        raise RuntimeError("Launcher source files are missing.")

    LAUNCHER.parent.mkdir(parents=True, exist_ok=True)

    for source, target in (
        (LAUNCHER_SOURCE, LAUNCHER),
        (LAUNCHER_EXPECT_SOURCE, LAUNCHER_EXPECT),
    ):
        staged = target.with_name(target.name + ".tmp")
        shutil.copy2(source, staged)
        staged.chmod(0o700)
        os.replace(staged, target)

    # Only statusLine is changed; existing hooks and settings are preserved.
    settings["statusLine"] = {
        "type": "command",
        "command": f'/usr/bin/python3 "{DASHBOARD}" --statusline',
        "padding": 1,
        "refreshInterval": 1,
    }

    fd, tmp_name = tempfile.mkstemp(
        prefix="settings-",
        suffix=".tmp",
        dir=CLAUDE,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(
                settings,
                handle,
                indent=2,
                ensure_ascii=False,
            )
            handle.write("\n")

        json.loads(
            Path(tmp_name).read_text(encoding="utf-8")
        )

        os.chmod(
            tmp_name,
            SETTINGS.stat().st_mode & 0o777,
        )

        os.replace(tmp_name, SETTINGS)

    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    print("Dashboard installed.")
    print(f"Backup: {backup_dir}")
    print(f"Statusline: {DASHBOARD}")
    print(f"Modules: {PACKAGE_DEST}")
    print(
        "Installed launcher; backed up the previous launcher. "
        "Preserved Keychain credential, hooks, and other settings."
    )
    print(
        "Refresh: dashboard 1s; OpenRouter quota "
        "request no more than once per 60s."
    )
    print("Restart Claude Code to load the updated dashboard.")