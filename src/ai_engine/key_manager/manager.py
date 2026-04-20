"""
Key Manager - Quan ly API keys voi cooldown.
"""
from __future__ import annotations
import random
import time
from typing import Optional

from ..exceptions import ProviderError


class KeyManager:
    """Manager API keys voi xoay vong va cooldown."""

    def __init__(self, key_data, key_state, provider):
        self.provider = provider
        self.key_data = key_data  # API keys (key, name)
        self.key_state = key_state  # State (cooldown, failed_count, etc.)

        keys = key_data.get("providers", {}).get(provider, [])
        if not keys:
            raise ValueError(f"No keys for provider: {provider}")

    def get_available_keys(self):
        """Lay danh sach cac key khong cooldown."""
        now = time.time()
        available = []
        for key in self.key_data.get("providers", {}).get(self.provider, []):
            name = key.get("name", key.get("key", ""))
            state = self.key_state.get(self.provider, {}).get(name, {})
            if state.get("cooldown_until", 0) <= now:
                available.append({"name": name, "key": key.get("key", "")})
        return available

    def get_key(self):
        """Random lay mot key khong cooldown."""
        available = self.get_available_keys()

        if not available:
            raise Exception("No available key (all in cooldown)")

        key = random.choice(available)
        name = key["name"]

        self.key_state.setdefault(self.provider, {}).setdefault(name, {})
        self.key_state[self.provider][name]["last_picked"] = time.time()
        key["_index"] = name
        return key

    def mark_success(self, key):
        """Danh dau key thanh cong."""
        name = key.get("_index") or key.get("name")
        if name:
            state = self.key_state.setdefault(self.provider, {}).setdefault(name, {})
            state["last_used"] = time.time()
            state["failed_count"] = 0
            state["last_error"] = ""
            state["error_type"] = ""

    def mark_failed(self, key, error: Optional[ProviderError] = None):
        """Danh dau key that bai - set cooldown."""
        name = key.get("_index") or key.get("name")
        if not name:
            return

        state = self.key_state.setdefault(self.provider, {}).setdefault(name, {})
        state["failed_count"] = state.get("failed_count", 0) + 1

        if error is not None:
            state["cooldown_until"] = time.time() + error.cooldown
            state["last_error"] = str(error)[:200]
            state["error_type"] = type(error).__name__
        else:
            state["cooldown_until"] = time.time() + 300

    def has_available_keys(self) -> bool:
        """Kiem tra co key khong cooldown hay khong."""
        return len(self.get_available_keys()) > 0