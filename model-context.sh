# Claude Code model context overrides for verified OpenRouter model IDs.
# Source this file from claude-free AFTER ANTHROPIC_MODEL is assigned
# and BEFORE Claude Code is launched.

case "${ANTHROPIC_MODEL:-}" in
    "nvidia/nemotron-3.5-super-vl:free")
        # OpenRouter lists this model with a 1,048,576-token context window.
        # Preserve an explicit user override if one was already configured.
        export CLAUDE_CODE_MAX_CONTEXT_TOKENS="${CLAUDE_CODE_MAX_CONTEXT_TOKENS:-1048576}"
        ;;
esac
