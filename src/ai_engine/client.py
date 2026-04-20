"""
RotateClient - Main client cho rotating API keys.
"""
from . import config
from .key_manager.key_store import load_key_data, load_key_state, save_key_state
from .key_manager.manager import KeyManager
from .providers import get_provider
from .exceptions import ProviderError


class RotateClient:
    """Client voi key rotation va smart cooldown."""

    def __init__(self, provider=None, model=None):
        self.provider = provider or config.DEFAULT_PROVIDER
        self.model = model or config.DEFAULT_MODEL

        key_data = load_key_data()
        key_state = load_key_state()

        self.key_manager = KeyManager(key_data, key_state, self.provider)

    def generate(self, prompt: str):
        """Generate voi key rotation - fail ngay -> get new key."""
        last_error = None
        tried_keys = 0

        while tried_keys < config.MAX_RETRY:
            if not self.key_manager.has_available_keys():
                break

            key = self.key_manager.get_key()
            tried_keys += 1

            try:
                provider = get_provider(self.provider, self.model, key["key"])
                result = provider.generate(prompt)

                self.key_manager.mark_success(key)
                save_key_state(self.key_manager.key_state)
                return result

            except ProviderError as e:
                self.key_manager.mark_failed(key, error=e)
                save_key_state(self.key_manager.key_state)
                last_error = e

            except Exception as e:
                self.key_manager.mark_failed(key)
                save_key_state(self.key_manager.key_state)
                last_error = e

        raise Exception(f"All keys failed: {last_error}")