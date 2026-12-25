# Claude Code Free — Architecture foundation

## Product direction

A repository-aware AI coding environment with CLI and desktop interfaces.
Both interfaces must use the same backend services. The first milestone is
read-only repository understanding. File writes and terminal execution are
not part of this foundation.

## Existing legacy integration

`project-config/` remains the legacy dashboard/installer integration layer.
Do not move or rewrite it as part of this foundation.

Known reusable pieces:
- `project-config/dashboard_ui/api.py`: OpenRouter API-key retrieval from
  macOS Keychain and quota retrieval/cache.
- `project-config/dashboard_ui/render.py`: terminal statusline renderer.
- `project-config/dashboard_ui/installer.py`: installer/configuration workflow.
- `project-config/openrouter-dashboard.py`: legacy CLI entry point.
- `project-config/settings.json`: legacy Claude Code statusline settings.

These are reused by integration, not imported directly by the new agent
core. The new OpenRouter chat client uses the same Keychain service name
(`claude-free-openrouter`) but a separate chat-completions endpoint.

## Backend boundaries

- `core`: configuration and shared application errors/events.
- `intelligence`: safe repository discovery and file classification.
- `agent`: context construction and read-only task orchestration.
- `llm`: provider transport.
- `security`: explicit approval primitives for future write/execute tools.
- `tools`: narrowly scoped repository operations.
- `interfaces`: future CLI/desktop adapters.

## Safety contract

1. Repository scanning is read-only.
2. Symlinks are not followed by the scanner.
3. Common generated/vendor directories are excluded.
4. Binary and unknown-extension files are skipped.
5. File content is bounded before entering the model context.
6. The agent prompt forbids claiming changes were applied.
7. No file-writing or shell-execution tool is exposed by the initial CLI.
8. Future mutations must show a diff and require explicit approval.

## Initial commands

From repository root:

```bash
python -m backend.main scan .
python -m backend.main ask "Explain the project architecture"
```

Configure the model with `OPENROUTER_MODEL`. Configure credentials with
`OPENROUTER_API_KEY` or macOS Keychain service `claude-free-openrouter`.

Default model: `openai/gpt-4.1-mini`. Change it to a model enabled in the
user's OpenRouter account.

## Next milestones

1. Integrate this backend with the existing terminal launcher/statusline.
2. Add structured repository metadata and language-aware symbol indexing.
3. Add a desktop API adapter (FastAPI) over the same agent services.
4. Add proposal objects and patch previews.
5. Add approval-gated patch application and command execution.
6. Add persistent task/session state.
7. Add packaging, observability and release documentation.
