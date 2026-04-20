"""
Tests cho BaseProvider - abstract base class cho providers.
"""
from abc import ABC

from ai_engine import config
from ai_engine.providers.base import BaseProvider


class DummyProvider(BaseProvider):
    """Dummy provider de test."""
    
    def __init__(self, model: str, api_key: str):
        super().__init__(model, api_key)
        self.call_count = 0
    
    def generate(self, prompt: str) -> str:
        self.call_count += 1
        return f"Response to: {prompt}"


def test_base_provider_init():
    """
    Test khoi tao provider.

    Mong doi: Model va api_key duoc luu tru.
    """
    provider = DummyProvider(config.DEFAULT_MODEL, "sk-test")
    assert provider.model == config.DEFAULT_MODEL
    assert provider.api_key == "sk-test"


def test_base_provider_generate():
    """
    Test generate method.

    Mong doi: Tra ve response.
    """
    provider = DummyProvider(config.DEFAULT_MODEL, "sk-test")
    result = provider.generate("Hello")
    assert "Hello" in result
    assert provider.call_count == 1


def test_base_provider_validate_key():
    """
    Test validate_key mac dinh.

    Mong doi: Tra ve True (mac dinh).
    """
    provider = DummyProvider(config.DEFAULT_MODEL, "sk-test")
    assert provider.validate_key() is True


def test_base_provider_is_abc():
    """
    Test BaseProvider la ABC.
    
    Mong doi: BaseProvider ton tai trong abc module.
    """
    assert issubclass(BaseProvider, ABC)