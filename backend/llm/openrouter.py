from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request

from backend.core.config import Settings
from backend.core.exceptions import ConfigurationError, ProviderError

KEYCHAIN_SERVICE = "claude-free-openrouter"
KEYCHAIN_ACCOUNT = None
ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"


def _resolve_key(settings: Settings) -> str:
    if settings.openrouter_api_key:
        return settings.openrouter_api_key
    import os

    command = [
        "/usr/bin/security", "find-generic-password",
        "-a", os.environ.get("USER", ""),
        "-s", KEYCHAIN_SERVICE, "-w",
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True,
            timeout=4, check=True,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ConfigurationError(
            "OpenRouter key missing. Set OPENROUTER_API_KEY or store it "
            "in macOS Keychain under service claude-free-openrouter."
        ) from exc
    key = result.stdout.strip()
    if not key:
        raise ConfigurationError("OpenRouter Keychain entry is empty.")
    return key


def chat(messages: list[dict[str, str]], model: str | None = None) -> str:
    settings = Settings.from_env()
    key = _resolve_key(settings)
    payload = json.dumps({
        "model": model or settings.openrouter_model,
        "messages": messages,
        "temperature": 0.2,
         "max_tokens": 4096,
    }).encode()
    request = urllib.request.Request(
        ENDPOINT, data=payload,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/mykolamieshkov-web/claude-code-free",
            "X-Title": settings.app_name,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=settings.request_timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as exc:
        detail = exc.read(1200).decode("utf-8", errors="replace")
        raise ProviderError(f"OpenRouter HTTP {exc.code}: {detail}") from exc
    except (OSError, TimeoutError, ValueError, KeyError, IndexError) as exc:
        raise ProviderError(f"OpenRouter request failed: {exc}") from exc
