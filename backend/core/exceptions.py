class ClaudeFreeError(Exception):
    """Base exception for application errors."""


class ConfigurationError(ClaudeFreeError):
    """Required configuration is missing."""


class ProviderError(ClaudeFreeError):
    """An LLM provider request failed."""
