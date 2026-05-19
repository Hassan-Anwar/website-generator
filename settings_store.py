"""
Persistent settings store — reads/writes settings.json in the project root.
Used to save API keys and user preferences across sessions.
"""

import os
import json

SETTINGS_FILE = os.path.join(os.path.dirname(__file__), "settings.json")

DEFAULTS = {
    "api_keys": {
        "google_places": "",
        "anthropic": "",
        "shopify_domain": "",
        "shopify_token": "",
        "webflow_token": "",
        "wix_api_key": "",
        "wix_site_id": "",
    },
    "oauth": {
        "shopify_client_id": "",
        "shopify_client_secret": "",
        "webflow_client_id": "",
        "webflow_client_secret": "",
    },
    "oauth_tokens": {
        "shopify_shop": "",
        "shopify_token": "",
        "webflow_token": "",
    },
    "preferences": {
        "default_platform": "framer",
        "ai_model": "claude-opus-4-5",
        "theme": "dark",
        "auto_validate": True,
        "default_business_name": "",
    },
}


def load() -> dict:
    """Load settings from disk, merging with defaults for any missing keys."""
    if not os.path.exists(SETTINGS_FILE):
        return _deep_copy(DEFAULTS)

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        return _deep_merge(DEFAULTS, saved)
    except Exception:
        return _deep_copy(DEFAULTS)


def save(settings: dict) -> None:
    """Write settings to disk."""
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


def get(key_path: str, default=None):
    """
    Convenience getter using dot notation.
    e.g. get("api_keys.anthropic") returns the Anthropic key.
    """
    settings = load()
    parts = key_path.split(".")
    val = settings
    for p in parts:
        if isinstance(val, dict) and p in val:
            val = val[p]
        else:
            return default
    return val


def _deep_merge(base: dict, override: dict) -> dict:
    result = _deep_copy(base)
    for k, v in override.items():
        if k in result and isinstance(result[k], dict) and isinstance(v, dict):
            result[k] = _deep_merge(result[k], v)
        else:
            result[k] = v
    return result


def _deep_copy(d):
    return json.loads(json.dumps(d))
