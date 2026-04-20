"""
Google Generative AI provider (google.genai).
"""
from google import genai
from google.genai import errors as genai_errors
import httpx

from .base import BaseProvider
from ..exceptions import (
    RateLimitError,
    QuotaError,
    InvalidKeyError,
    ContentBlockedError,
    ServerError,
    ErrorMapper,
)


GOOGLE_ERROR_MAPPINGS = {
    genai_errors.APIError: (ServerError, None),
    genai_errors.ClientError: (ServerError, None),
    genai_errors.ServerError: (ServerError, None),
    httpx.HTTPStatusError: (ServerError, None),
    "rate limit": (RateLimitError, None),
    "rate_limit_exceeded": (RateLimitError, None),
    "rate_limit": (RateLimitError, None),
    "429": (RateLimitError, None),
    "500": (ServerError, None),
    "502": (ServerError, None),
    "503": (ServerError, None),
    "quota": (QuotaError, 10800),
    "RESOURCE_EXHAUSTED": (QuotaError, 10800),
    "permission": (InvalidKeyError, None),
    "PERMISSION_DENIED": (InvalidKeyError, None),
    "API_KEY_EXPIRED": (InvalidKeyError, None),
    "API_KEY_INVALID": (InvalidKeyError, None),
    "invalid": (InvalidKeyError, None),
    "blocked": (ContentBlockedError, None),
    "blocked prompt": (ContentBlockedError, None),
    "safety": (ContentBlockedError, None),
}

google_mapper = ErrorMapper(GOOGLE_ERROR_MAPPINGS)


class GoogleProvider(BaseProvider):
    """Google Generative AI provider using google.genai library."""

    def __init__(self, model: str, api_key: str):
        super().__init__(model, api_key)
        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt: str) -> str:
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            if response.text is None:
                raise ValueError("Empty response from Google API")
            return response.text

        except Exception as e:
            mapped_error = google_mapper.map(e)
            raise mapped_error from e

    def validate_key(self) -> bool:
        try:
            self.client.models.generate_content(
                model=self.model,
                contents="test"
            )
            return True
        except InvalidKeyError:
            return False
        except Exception:
            return False