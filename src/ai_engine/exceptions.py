"""
Custom exceptions với cooldown info cho key rotation.
"""
import time
from typing import Type


class ProviderError(Exception):
    """Base exception với cooldown info."""
    cooldown: int = 300
    retryable: bool = True
    permanent: bool = False

    def __init__(self, message: str = ""):
        super().__init__(message)
        self.timestamp = time.time()


class RateLimitError(ProviderError):
    """429 - Rate limit exceeded."""
    cooldown = 60
    retryable = True
    permanent = False


class QuotaError(ProviderError):
    """403 - Quota exceeded."""
    cooldown = 10800
    retryable = True
    permanent = False


class InvalidKeyError(ProviderError):
    """401 - Invalid API key."""
    cooldown = 86400
    retryable = False
    permanent = True


class ContentBlockedError(ProviderError):
    """Content blocked by safety filters."""
    cooldown = 86400
    retryable = False
    permanent = True


class ServerError(ProviderError):
    """5xx - Server error."""
    cooldown = 300
    retryable = True
    permanent = False


class UnknownError(ProviderError):
    """Unknown error."""
    cooldown = 300
    retryable = True
    permanent = False


class ErrorMapper:
    """Map exceptions từ provider library ve ProviderError."""

    def __init__(self, mappings: dict):
        self.mappings = mappings

    def map(self, error: Exception) -> ProviderError:
        error_msg = str(error).lower()

        for key, (error_class, override_cooldown) in self.mappings.items():
            if isinstance(key, str):
                if key.lower() in error_msg:
                    return self._create_error(error_class, override_cooldown, str(error))
            elif isinstance(key, type) and isinstance(error, key):
                return self._create_error(error_class, override_cooldown, str(error))

        return UnknownError(str(error))

    def _create_error(self, error_class: Type[ProviderError], override_cooldown: int | None, message: str) -> ProviderError:
        if override_cooldown is not None:
            error = error_class(message)
            error.cooldown = override_cooldown
            return error
        return error_class(message)
