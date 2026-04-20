"""
Test integration - chạy thật với API (cần API key hợp lệ).
"""
import pytest
from unittest.mock import patch

from ai_engine import config


@pytest.mark.integration
def test_google_provider_with_real_key():
    """Test thực tế với Google API - can thiet API key."""
    import os
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        pytest.skip("Need GOOGLE_API_KEY env var")

    from ai_engine.providers.google import GoogleProvider

    provider = GoogleProvider(config.DEFAULT_MODEL, api_key)
    result = provider.generate("Say 'OK' if you receive this")
    assert result is not None
    assert "OK" in result


@pytest.mark.integration
def test_client_with_real_key():
    """Test client với API key that."""
    import os
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        pytest.skip("Need GOOGLE_API_KEY env var")

    from ai_engine import RotateClient

    with patch("ai_engine.key_manager.key_store.load_key_data", return_value={
        "providers": {
            "google": {
                "api_keys": [
                    {"name": "test-key", "key": api_key, "cooldown_until": 0}
                ]
            }
        }
    }):
        client = RotateClient()
        result = client.generate("Say 'OK'")
        assert result is not None
    assert "OK" in result


@pytest.mark.integration
def test_client_with_real_key():
    """Test client với API key that."""
    import os
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        pytest.skip("Need GOOGLE_API_KEY env var")
    
    from ai_engine import RotateClient
    
    with patch("ai_engine.key_manager.key_store.load_key_data", return_value={
        "providers": {
            "google": {
                "api_keys": [
                    {"name": "test-key", "key": api_key, "cooldown_until": 0}
                ]
            }
        }
    }):
        client = RotateClient()
        result = client.generate("Say 'OK'")
        assert result is not None