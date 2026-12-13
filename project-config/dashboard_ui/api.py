
"""OpenRouter API access and usage-data caching."""

import json
import os
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path


CACHE_DIR = (
    Path.home()
    / "Library"
    / "Caches"
    / "claude-openrouter-statusline"
)
CACHE = CACHE_DIR / "usage.json"

KEYCHAIN_SERVICE = "claude-free-openrouter"
USAGE_URL = "https://openrouter.ai/api/v1/key"


def get_key():
    """Retrieve the OpenRouter API key from macOS Keychain."""
    try:
        process = subprocess.run(
            [
                "/usr/bin/security",
                "find-generic-password",
                "-a",
                os.environ.get("USER", ""),
                "-s",
                KEYCHAIN_SERVICE,
                "-w",
            ],
            capture_output=True,
            text=True,
            timeout=3,
            check=True,
        )

        return process.stdout.strip() or None

    except (OSError, subprocess.SubprocessError):
        return None


def read_cache():
    """Read cached OpenRouter usage data."""
    try:
        obj = json.loads(CACHE.read_text())

        if isinstance(obj.get("data"), dict):
            return obj

    except (OSError, ValueError, AttributeError):
        pass

    return None


def fetch_usage():
    """Fetch current OpenRouter usage data and update the cache."""
    key = get_key()

    if not key:
        return None, "OpenRouter Keychain credential unavailable"

    request = urllib.request.Request(
        USAGE_URL,
        headers={
            "Authorization": "Bearer " + key,
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=4) as response:
            obj = json.loads(response.read().decode())

        quota = obj.get("data", {}).get("free_model_daily_requests")

        if not isinstance(quota, dict) or any(
            not isinstance(quota.get(field), (int, float))
            for field in ("used", "limit", "remaining")
        ):
            return None, "OpenRouter quota data not reported"

        CACHE_DIR.mkdir(parents=True, exist_ok=True)

        tmp = CACHE.with_name(CACHE.name + ".tmp")
        tmp.write_text(json.dumps(obj))
        os.replace(tmp, CACHE)

        return obj, None

    except urllib.error.HTTPError as error:
        return None, f"OpenRouter returned HTTP {error.code}"

    except (
        OSError,
        urllib.error.URLError,
        TimeoutError,
        ValueError,
    ):
        return None, "OpenRouter usage endpoint unavailable"


def usage_data():
    """Return fresh or cached OpenRouter usage data."""
    cached = read_cache()

    try:
        age = time.time() - CACHE.stat().st_mtime
    except OSError:
        age = 10**9

    if cached and age < 60:
        return cached, None

    fresh, error = fetch_usage()

    if fresh:
        return fresh, None

    if cached:
        return cached, "Showing cached quota; refresh failed"

    return None, error
