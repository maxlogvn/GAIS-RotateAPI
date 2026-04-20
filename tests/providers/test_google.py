"""
Tests cho GoogleProvider - google.genai provider.
"""
import pytest
from unittest.mock import patch, MagicMock

from ai_engine import config
from ai_engine.exceptions import (
    RateLimitError,
    QuotaError,
    InvalidKeyError,
    ContentBlockedError,
    ServerError,
)
from ai_engine.providers.google import GoogleProvider


def test_google_provider_init():
    """
    Test khoi tao GoogleProvider.

    Mong doi: Model va api_key duoc luu.
    """
    provider = GoogleProvider(config.DEFAULT_MODEL, "sk-test-key")
    assert provider.model == config.DEFAULT_MODEL
    assert provider.api_key == "sk-test-key"
    assert provider.client is not None


@patch("ai_engine.providers.google.genai.Client")
def test_generate_success(mock_client_class):
    """Test generate thanh cong."""
    mock_response = MagicMock()
    mock_response.text = "Generated response"
    
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response
    mock_client_class.return_value = mock_client
    
    provider = GoogleProvider(config.DEFAULT_MODEL, "sk-test")
    result = provider.generate("Hello")
    
    assert result == "Generated response"
    mock_client.models.generate_content.assert_called_once()


@patch("ai_engine.providers.google.genai.Client")
def test_generate_maps_rate_limit_error(mock_client_class):
    """Test map rate limit error."""
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception("rate limit exceeded")
    mock_client_class.return_value = mock_client
    
    provider = GoogleProvider(config.DEFAULT_MODEL, "sk-test")
    
    with pytest.raises(RateLimitError):
        provider.generate("Hello")


@patch("ai_engine.providers.google.genai.Client")
def test_generate_maps_quota_error(mock_client_class):
    """Test map quota error."""
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception("quota exceeded")
    mock_client_class.return_value = mock_client
    
    provider = GoogleProvider(config.DEFAULT_MODEL, "sk-test")
    
    with pytest.raises(QuotaError):
        provider.generate("Hello")


@patch("ai_engine.providers.google.genai.Client")
def test_generate_maps_invalid_key(mock_client_class):
    """Test map invalid key error."""
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception("API_KEY_INVALID")
    mock_client_class.return_value = mock_client
    
    provider = GoogleProvider(config.DEFAULT_MODEL, "sk-test")
    
    with pytest.raises(InvalidKeyError):
        provider.generate("Hello")


@patch("ai_engine.providers.google.genai.Client")
def test_generate_maps_blocked_content(mock_client_class):
    """Test map content blocked error."""
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception("blocked prompt")
    mock_client_class.return_value = mock_client
    
    provider = GoogleProvider(config.DEFAULT_MODEL, "sk-test")
    
    with pytest.raises(ContentBlockedError):
        provider.generate("Hello")


@patch("ai_engine.providers.google.genai.Client")
def test_generate_maps_server_error(mock_client_class):
    """Test map server error by message pattern."""
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = Exception("500 Internal Server Error")
    mock_client_class.return_value = mock_client
    
    provider = GoogleProvider(config.DEFAULT_MODEL, "sk-test")
    
    with pytest.raises(ServerError):
        provider.generate("Hello")


@patch("ai_engine.providers.google.genai.Client")
def test_generate_preserves_error_cause(mock_client_class):
    """Test error giNg nguyen cause."""
    original_error = Exception("Original error")
    
    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = original_error
    mock_client_class.return_value = mock_client
    
    provider = GoogleProvider(config.DEFAULT_MODEL, "sk-test")
    
    with pytest.raises(Exception) as exc_info:
        provider.generate("Hello")
    
    assert exc_info.value.__cause__ is original_error