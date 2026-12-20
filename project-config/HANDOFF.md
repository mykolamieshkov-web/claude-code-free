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

## 12. Launcher-path and upstream trust-dialog investigation (2026-12-20)

### Actual launcher path traced

The tracked `project-config/dashboard_ui/installer.py` defines:

```python
LAUNCHER = HOME / ".local/bin/claude-free"
```

The installer includes that path in its backup list, and its completion message says the launcher is preserved. However, inspection of the complete tracked branch tree found no launcher source file, no launcher template, and no code that creates, writes, or invokes this launcher. The README documents `claude-free` as the user-facing command, but does not define its implementation.

Therefore the tracked source establishes the installed launcher path and preservation behavior, but not the launch command or argument construction inside the launcher itself. The launcher file is not present in the repository or the current execution environment, so its contents and exact invocation of the Claude Code binary cannot be inspected here. Do not infer that the launcher calls `claude` with any particular arguments until its installed source is available.

### Native dialog behavior and supported configuration

The current trust dialog places the safe option first:

```text
❯ No, exit
  Yes, I trust this folder
```

The upstream Claude Code issue [anthropics/claude-code#90582](https://github.com/anthropics/claude-code/issues/90582), titled "Restore 'Yes, I trust this folder' as the first option in the trust dialog", requests the same ordering change. This confirms that dialog ordering is owned by Claude Code's native interface and is not exposed as a documented launcher preference.

The current official settings documentation describes session overrides through `--settings`, individual CLI flags, and environment variables, but does not document a trust-dialog default-selection setting. It also states that `~/.claude.json` is Claude Code-managed state and should not be edited manually. The official changelog's `hasTrustDialogAccepted` entry skips trust prompts in demo mode and background sessions; it is not a supported TUI selection default and must not be used to simulate acceptance.

### Implementation decision

No code-only change in this repository can currently meet the acceptance criteria. The launcher source is not tracked or available to inspect, and the documented Claude Code interface has no option to set the initial selection in the native trust dialog. Adding a wrapper, sending terminal key sequences, or setting internal accepted-trust state would either fail to control the native selection or violate the explicit security requirements.

Do not create a replacement launcher that silently changes the workflow, and do not substitute automatic trust persistence or prompt suppression for the requested default-selection behavior. The feature remains blocked on Claude Code exposing a supported dialog-order/default-selection interface (or an upstream change implementing the requested ordering).

### Verification performed

- Inspected the full tracked branch tree; no launcher source/template is present.
- Inspected `installer.py`; confirmed `~/.local/bin/claude-free` is backed up but not created or updated.
- Inspected README launch instructions; they document the command but not its implementation.
- Checked official settings documentation and changelog for supported trust-related configuration.
- Identified the matching upstream feature request: anthropics/claude-code#90582.
- No launcher or native TUI runtime test was possible because the installed launcher and Claude Code runtime are not present in this environment.
- No application code was changed. This is a documented technical blocker, not a completed implementation.


## 13. Trust-folder preselection implementation (2026-12-21)

The user confirmed that arrow-key navigation works in Claude Code's native trust dialog. The intended behavior is to highlight "Yes, I trust this folder" automatically while leaving Enter/Esc entirely under the user's control.

Implementation on `feat/trust-folder-default`:
- Added tracked launcher source `project-config/claude-free`, preserving the existing Keychain lookup and OpenRouter environment configuration supplied by the user.
- Added `project-config/claude-free.exp`. It waits up to 20 seconds for the native dialog's exact "Yes, I trust this folder" text, sends one Down-arrow key, then hands terminal interaction back to the user. It never sends Enter.
- Updated `dashboard_ui/installer.py` to back up the currently installed launcher and companion Expect script, then install the tracked versions into `~/.local/bin`.
- If Expect is unavailable, the launcher starts Claude Code normally without preselection.

The implementation has been committed to the feature branch. Runtime behavior is not yet verified on the user's Mac. The next check is to run the installer, open a fresh untrusted directory with `claude-free`, and confirm that the trust option is highlighted automatically while Enter remains manual. Also verify that already-trusted directories launch normally.



## 14. PTY terminal-dimension correction (2026-12-21)

The user reported that the Expect 5.45 wrapper launches Claude Code through a PTY, but VS Code Integrated Terminal displays raw ANSI escape sequences instead of rendering the native TUI. Regex matching succeeds; the native trust dialog itself works when Claude Code is launched directly.

Current change:
- Updated `project-config/claude-free.exp` to copy the parent terminal's `LINES` and `COLUMNS` environment values to the spawned PTY using Expect's `stty rows ... columns ... < $spawn_out(slave,name)`.
- Removed the extra `send_user` status line so the wrapper does not write additional text into the TUI output stream.
- The wrapper still sends only one Down-arrow after matching the native trust option. It does not send Enter or modify Claude Code trust state.
- No changes were made to `~/.claude.json`, Keychain, hooks, OpenRouter configuration, or dashboard behavior.

Commit:
- `e0e08f54ae7c85d70ce39b61161a858736e9333a` — `fix: preserve terminal dimensions in trust dialog PTY`

Verification status:
- GitHub read-back confirms the updated Expect script is committed on `feat/trust-folder-default`.
- Runtime verification has NOT been performed in this environment. The user's macOS and VS Code Integrated Terminal are not accessible here.
- The PTY-dimension fix is a targeted correction based on Expect's documented PTY sizing controls. It is not yet established that dimensions alone caused the raw-ANSI symptom.
- Required manual check: launch a fresh untrusted test directory with `claude-free` in VS Code Integrated Terminal. Confirm the TUI renders normally, `Yes, I trust this folder` is highlighted, and Enter/Esc remain manual. Then launch an already-trusted directory and confirm no trust dialog appears.

If ANSI sequences are still rendered literally after the dimension correction, the next diagnosis should inspect terminfo/TERM propagation and terminal mode restoration in Expect 5.45. Do not revert to bypassing the PTY and do not automate trust acceptance.
