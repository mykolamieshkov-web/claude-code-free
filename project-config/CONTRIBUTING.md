# Contributing

## Python style

This project uses PEP 8 as its Python style baseline.

- Use 4 spaces per indentation level. Do not use tabs.
- Keep lines at or below 79 characters where practical.
- Use `snake_case` for functions and variables, and `PascalCase` for classes.
- Use two blank lines between top-level functions and classes.
- Use one blank line between methods.
- Group imports: standard library, third-party packages, then local modules.
- Prefer explicit, readable code over compressed expressions.
- Preserve existing output, environment behavior, settings, credentials, hooks, and installer behavior unless a change explicitly requires otherwise.

Do not add formatter or linter dependencies solely to enforce style. If one is introduced, document its version and configuration.

## Module architecture

The application consists of a launcher and the `dashboard_ui` package.

- `openrouter-dashboard.py`: command-line entry point and launcher.
- `dashboard_ui/__init__.py`: package-level shared definitions, including `ALIASES`.
- `dashboard_ui/render.py`: presentation orchestration. Parses Claude Code session JSON, derives model/context/quota display values, selects the responsive layout, and prints the statusline.
- `dashboard_ui/api.py`: OpenRouter usage/quota retrieval and cache/fallback behavior. The renderer consumes `usage_data()` rather than implementing network access.
- `dashboard_ui/components.py`: reusable terminal UI components, including progress bars and the mascot interface.
- `dashboard_ui/mascot.py`: PNG decoding/terminal rendering and text fallback.
- `dashboard_ui/assets/mascot.png`: mascot image asset.
- `dashboard_ui/theme.py`: terminal colors and styling through `paint()`.
- `dashboard_ui/utils.py`: shared formatting and terminal helpers, including token formatting, integer conversion, terminal width, visible string length, and reset countdown.
- `dashboard_ui/installer.py`: installation/update logic, backups, and Claude Code settings integration.

Keep responsibilities separated:
- API/network and cache logic belongs in `api.py`, not `render.py`.
- Terminal styling belongs in `theme.py`.
- Reusable visual elements belong in `components.py` or `mascot.py`.
- Formatting and terminal helpers belong in `utils.py`.
- Installation and configuration mutation belong in `installer.py`.
- `render.py` coordinates these modules and converts input data into terminal output.

This architecture summary reflects the current structure and observed interfaces. Verify the source before changing module responsibilities.

## Validation

Run checks from the `project-config` directory.

Syntax compilation:

```bash
python3 -m py_compile openrouter-dashboard.py dashboard_ui/*.py
```

A successful `py_compile` run normally prints nothing and exits with status 0. It checks syntax only. It does not run the application, test API connectivity, verify terminal rendering, or build a distributable package.

After changing a module, run the narrowest relevant check. Before release, run project-level offline checks and manually verify the statusline in VS Code Integrated Terminal and macOS Terminal.

Do not claim a test passed unless its result or exit status was observed.

## Context7 documentation lookup

The core dashboard currently uses Python standard-library functionality; standard-library APIs do not require Context7 lookup.

Before implementing or debugging an unfamiliar third-party library/API, use the repository's Context7 helper if it exists:

1. Search for the library and task:

   ```bash
   scripts/context7.sh search "<library>" "<specific intent>"
   ```

2. Fetch documentation for the returned library ID:

   ```bash
   scripts/context7.sh docs "<library-id>" "<specific question>"
   ```

3. Base implementation on the returned version-appropriate documentation.

Use specific queries and include the version when known. If the helper is absent, search fails, or no matching library is returned, do not invent API details. Report the blocker and ask for clarification if the library identity or intended API is ambiguous.

Run each Context7 command by itself, not combined with other shell commands. Do not assume `scripts/context7.sh` exists; verify it before use. Do not add tooling or dependencies without checking the existing project setup.

## Change discipline

- Make the smallest coherent change that solves the identified problem.
- Preserve existing behavior unless the task explicitly changes it.
- Do not modify credentials, user settings, hooks, or production configuration as part of unrelated work.
- Do not run destructive Git operations, commits, or pushes without explicit authorization.
- Report what changed, which checks were run, and what remains unverified.
