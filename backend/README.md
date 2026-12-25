# Backend foundation

This is the first read-only repository-aware agent milestone.

Run from the repository root:

```bash
python -m backend.main scan .
python -m backend.main ask "Where is the OpenRouter integration implemented?"
```

The `ask` command needs an OpenRouter key, supplied through
`OPENROUTER_API_KEY` or macOS Keychain service `claude-free-openrouter`.

No source files are modified and no shell commands are executed by the agent.
