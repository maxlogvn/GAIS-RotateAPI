"""
Key Store - Doc/luu API keys tu file YAML.
"""
import yaml
import os
from .. import config


def load_key_data():
    """Load API keys (chi provider va api_keys)."""
    key_file = config.get_key_file()
    if not os.path.exists(key_file):
        raise FileNotFoundError(f"Key file not found: {key_file}")

    with open(key_file, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_key_data(data):
    """Luu key data."""
    key_file = config.get_key_file()
    with open(key_file, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)


def load_key_state():
    """Load key state (cooldown, error, etc.)."""
    state_file = config.get_state_file()
    if not os.path.exists(state_file):
        return _create_empty_state()

    with open(state_file, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_key_state(data):
    """Luu key state."""
    state_file = config.get_state_file()
    os.makedirs(os.path.dirname(state_file), exist_ok=True)
    with open(state_file, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)


def _create_empty_state():
    """Tao state rong tu key.yaml."""
    key_data = load_key_data()
    state = {}

    for provider, keys in key_data.get("providers", {}).items():
        state[provider] = {}
        for key in keys:
            name = key.get("name", key.get("key", ""))
            state[provider][name] = {
                "cooldown_until": 0,
                "failed_count": 0,
                "last_picked": 0,
                "last_error": "",
                "error_type": "",
            }

    return state