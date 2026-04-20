"""
Base provider ABC cho các AI providers.
"""
from abc import ABC, abstractmethod


class BaseProvider(ABC):
    """Abstract base class cho AI providers."""

    def __init__(self, model: str, api_key: str):
        self.model = model
        self.api_key = api_key

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """
        Generate text từ prompt.
        
        Raises:
            ProviderError: Khi co loi (rate limit, quota, invalid key, etc.)
        """
        pass

    def validate_key(self) -> bool:
        """
        Validate API key.
        
        Returns:
            True neu key hop le, False neu khong.
        """
        return True
