# Public configuration notes

- `settings.json` is a sanitized template, not a replacement for an existing
  personal Claude Code settings file.
- Local HTTP hooks were excluded because their server implementation is not
  included in this repository snapshot. The original hook URLs contained a
  local endpoint identifier and are not required to run the statusline.
- The statusline command uses `$HOME` instead of a machine-specific username.
- The dashboard reads the OpenRouter credential from macOS Keychain. No API
  key is included in these files.
- `openrouter-statusline.sh` is an older alternative; the Python dashboard is
  the active statusline in the supplied settings.
