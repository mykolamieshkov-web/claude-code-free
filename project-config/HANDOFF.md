# Handoff: Claude Code Free Dashboard

Updated: 2026-12-13

## Project objective

Complete `claude-code-free`, a Python terminal dashboard/statusline for Claude Code and OpenRouter. Target: stable statusline with mascot, context/quota information when available, safe fallbacks, and an installer that preserves existing Claude Code configuration.

## Local project path

Previously reported by the user:

`/Users/mykola_mieshkov/01_INBOX/01_01__projects-in-work/claude-code-free/claude-code-free/project-config`

Work from `project-config` unless repository layout is deliberately changed.

The outer and inner directories were reported as separate Git repositories; the outer repository tracks the inner project as a gitlink. Do not restructure repositories or perform Git mutations without explicit permission.

## Project structure

```text
project-config/
├── openrouter-dashboard.py
└── dashboard_ui/
    ├── __init__.py
    ├── api.py
    ├── components.py
    ├── installer.py
    ├── render.py
    ├── theme.py
    ├── utils.py
    ├── mascot.py
    └── assets/
        └── mascot.png
```

## Module responsibilities

- `openrouter-dashboard.py`: command-line entry point.
- `dashboard_ui/__init__.py`: shared package definitions, including `ALIASES`.
- `api.py`: OpenRouter usage/quota retrieval and cache/fallback behavior.
- `components.py`: reusable terminal components, including progress bars and mascot interface.
- `installer.py`: installation/update logic, backups, and Claude Code settings integration.
- `render.py`: parses Claude Code statusline JSON, derives display values, selects layout, and prints MODEL/CTX/REQ rows.
- `theme.py`: terminal color/style helper (`paint`).
- `utils.py`: token formatting, integer conversion, terminal width, visible string length, reset countdown.
- `mascot.py`: PNG-to-terminal rendering with text fallback.
- `assets/mascot.png`: mascot artwork.

These responsibilities are based on the project structure and previously inspected imports/interfaces. Verify source before assuming unlisted behavior.

## Decisions and constraints

- Use PEP 8: 4-space indentation, no tabs, readable line lengths, standard import grouping.
- Keep changes minimal and preserve existing behavior, credentials, hooks, settings, and installer behavior.
- Do not invent test results or claim access to the user's local filesystem.
- Avoid repeating checks unless a relevant change justifies it.
- Do not commit, push, or perform destructive Git operations without explicit permission.
- The user prefers exact, limited edits and clear separation between terminal commands and file contents.
- Keep collaboration concise and implementation-focused. Avoid speculative patches and unnecessary rewrites.

## Previously completed or reported

- The modular package structure was created from a monolithic dashboard script. Exact feature parity against the original monolith has not been fully audited.
- `dashboard_ui/assets/mascot.png` was previously reported as a 1536 × 1024 PNG with alpha.
- `mascot.py` was introduced with a PNG renderer and text fallback.
- A `DASHBOARD_MASCOT=text` fallback test previously printed the three-line text mascot.
- A previous default mascot test produced a very small/poorly recognizable terminal rendering. Mascot dimensions and visual quality remain unresolved.
- The installer was previously run successfully and reported preserving the launcher, Keychain credential, hooks, and other settings. This was a prior reported run, not freshly verified here.
- Earlier syntax/import/CLI checks were reported as passing before the recent `render.py` edits.

## Current state

`render.py` had been malformed by a misplaced mascot/panel-centering block and inconsistent indentation. A complete replacement was then supplied and pasted by the user.

The user ran:

```bash
python3 -m py_compile dashboard_ui/render.py
```

The command produced no output. This is consistent with successful syntax compilation, but the exit status was not explicitly shown. It is not a full project build or runtime test.

The replacement restores the intended layout structure:
- `if width >= 80` renders the mascot beside the three-line CTX panel.
- Its `else` branch renders the compact one-line CTX display.
- `for line in ctx_lines: print(line)` runs after the context-layout branch.
- Quota rendering follows afterward.

## Next actions

1. Run the broader syntax check from `project-config`:

   ```bash
   python3 -m py_compile openrouter-dashboard.py dashboard_ui/*.py
   ```

2. Run existing offline assertions/import checks if present and relevant. Do not invent test names or assume their location.
3. Run a controlled sample JSON through `--statusline` to verify runtime output for MODEL/CTX/REQ. Avoid assuming live API availability.
4. Verify mascot size and appearance. The earlier 9 × 6 terminal target was too small; a larger rendering was proposed but not verified.
5. Verify real Claude Code statusline input and investigate missing context data if it persists. The earlier model-recognition warning was emitted by Claude Code and may be separate from dashboard behavior.
6. Test the statusline in VS Code Integrated Terminal and macOS Terminal.
7. Recheck installer preservation after relevant installer changes or before release.
8. Audit modular behavior against the original monolithic source before declaring feature parity.
9. Complete installation/configuration documentation and release checks.

## Context7 protocol

Use Context7 before coding against unfamiliar third-party libraries, version-specific APIs, or when debugging library/API errors. Search first, then fetch docs for the returned library ID. Python standard-library usage does not require Context7. Verify that `scripts/context7.sh` exists before using it. Run its commands individually, not combined with other shell commands. If lookup fails, do not guess API details.

## Definition of done

- Mascot renders correctly in VS Code Integrated Terminal and macOS Terminal, with a reliable text fallback.
- Context and OpenRouter quota information display when available.
- Missing data, API errors, and unavailable assets degrade gracefully.
- Installer preserves existing settings, credentials, hooks, and launcher configuration.
- Core syntax, offline, and runtime checks pass.
- Documentation accurately describes installation, configuration, architecture, and limitations.
- No unverified claims of completion.

## 11. Trust-folder default investigation (2026-12-20)

### Outcome

The requested default-highlight behavior is not implemented. Investigation found no supported Claude Code CLI flag or documented settings key that sets the initial selection in the interactive folder-trust dialog.

The documented launch surface includes normal interactive launch, session/resume options and `--settings` overrides. These do not expose a dialog-selection parameter. Claude Code stores per-project trust decisions in `~/.claude.json`; its settings documentation says this file is written by Claude Code and should not be edited manually. The changelog documents `projects["<path>"].hasTrustDialogAccepted` for skipping trust prompts in demo mode and background sessions. That key represents an accepted trust state, not a default selection, so setting it from the launcher would bypass the user's confirmation and violate this feature's security requirements.

The repository contains the dashboard entry point and installer, but no tracked `claude-free` launcher implementation. The README describes the launcher, while the tracked configuration only installs the statusline. Consequently, there is no repository-owned invocation point to modify for the trust-dialog selection behavior.

### Decision

Do not add code that writes `hasTrustDialogAccepted`, simulates key presses, changes Claude Code internal files, or otherwise suppresses the trust dialog. Do not claim the requested behavior is implemented.

The closest safe behavior remains Claude Code's native trust dialog, with the user explicitly choosing and confirming an option. The exact requested default selection requires a supported Claude Code API or launcher interface that exposes the initial dialog choice; none was found in the current official CLI/settings documentation as of 2026-12-20.

### Evidence and verification

- Official CLI reference documents launch commands and flags, including `--settings`, but no trust-dialog default-selection option.
- Official settings documentation identifies `~/.claude.json` as Claude Code-managed state containing per-project trust decisions and says it need not be edited.
- Claude Code changelog documents `hasTrustDialogAccepted` only as a way to skip trust prompts for demo mode and background sessions; this is an accepted state, not UI preselection.
- Repository tree inspection found no `claude-free` launcher source. The tracked `project-config/openrouter-dashboard.py` only installs the statusline or renders statusline input.

No implementation code or runtime behavior was changed. No local macOS/Claude Code runtime was available through the GitHub connector, so interactive behavior was not tested.
