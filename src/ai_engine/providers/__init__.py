"""
Provider registry va factory.
"""
from .base import BaseProvider
from .google import GoogleProvider


PROVIDERS = {
    "google": GoogleProvider,
}


def get_provider(name: str, model: str, api_key: str) -> BaseProvider:
    """
    Get provider instance by name.
    """
    if name not in PROVIDERS:
        raise ValueError(f"Unknown provider: {name}. Available: {list(PROVIDERS.keys())}")
    
    return PROVIDERS[name](model, api_key)


def register_provider(name: str, provider_class):
    """Register a new provider."""
    PROVIDERS[name] = provider_class


__all__ = ["BaseProvider", "GoogleProvider", "get_provider", "register_provider"]
