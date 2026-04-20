"""
Tests cho RotateClient - client chinh de tao noi dung voi API keys luon phien.

Cac test kiem tra:
- Khoi tao client voi provider/model mac dinh va tu chinh
- Generate noi dung thanh cong
- Xu ly khi tat ca keys deu that bai
- Xu ly khi co key khong hoat dong
"""
import pytest
from unittest.mock import patch, MagicMock
from ai_engine.client import RotateClient
from ai_engine.exceptions import RateLimitError


@pytest.fixture
def mock_key_data():
    """Fixture tao du lieu keys mau de test."""
    return {
        "providers": {
            "google": [
                {"name": "key1", "key": "sk-1"},
                {"name": "key2", "key": "sk-2"},
            ]
        }
    }


@pytest.fixture
def mock_key_state():
    """Fixture tao state rong."""
    return {
        "google": {
            "key1": {"cooldown_until": 0, "failed_count": 0},
            "key2": {"cooldown_until": 0, "failed_count": 0},
        }
    }


def test_client_init_default(mock_key_data, mock_key_state):
    """Test khoi tao client voi default."""
    from ai_engine import config
    with patch("ai_engine.client.load_key_data", return_value=mock_key_data), \
         patch("ai_engine.client.load_key_state", return_value=mock_key_state):
        client = RotateClient()
        assert client.provider == "google"
        assert client.model == config.DEFAULT_MODEL


def test_client_init_custom_provider():
    """Test khoi tao client tu chinh."""
    key_data = {"providers": {"openai": [{"name": "key1", "key": "sk-1"}]}}
    key_state = {"openai": {"key1": {"cooldown_until": 0, "failed_count": 0}}}

    with patch("ai_engine.client.load_key_data", return_value=key_data), \
         patch("ai_engine.client.load_key_state", return_value=key_state):
        client = RotateClient(provider="openai", model="gpt-4")
        assert client.provider == "openai"
        assert client.model == "gpt-4"


def test_client_generate_success(mock_key_data, mock_key_state):
    """Test generate thanh cong."""
    mock_provider = MagicMock()
    mock_provider.generate.return_value = "Generated response"

    with patch("ai_engine.client.load_key_data", return_value=mock_key_data), \
         patch("ai_engine.client.load_key_state", return_value=mock_key_state), \
         patch("ai_engine.client.get_provider", return_value=mock_provider), \
         patch("ai_engine.client.save_key_state"):
        client = RotateClient()
        result = client.generate("test prompt")
        assert result == "Generated response"


def test_client_generate_with_rate_limit(mock_key_data, mock_key_state):
    """Test xu ly rate limit - lay key moi ngay."""
    call_count = [0]

    def mock_generate(  # noqa: ARG001
        prompt: str,
) -> str:
        call_count[0] += 1
        if call_count[0] == 1:
            raise RateLimitError("Rate limited")
        return "Success with key2"

    mock_provider = MagicMock()
    mock_provider.generate.side_effect = mock_generate

    with patch("ai_engine.client.load_key_data", return_value=mock_key_data), \
         patch("ai_engine.client.load_key_state", return_value=mock_key_state), \
         patch("ai_engine.client.get_provider", return_value=mock_provider), \
         patch("ai_engine.client.save_key_state"):
        client = RotateClient()
        result = client.generate("test prompt")
        assert result == "Success with key2"


def test_client_generate_all_keys_fail(mock_key_data, mock_key_state):
    """Test khi tat ca keys fail."""
    mock_provider = MagicMock()
    mock_provider.generate.side_effect = Exception("API Error")

    with patch("ai_engine.client.load_key_data", return_value=mock_key_data), \
         patch("ai_engine.client.load_key_state", return_value=mock_key_state), \
         patch("ai_engine.client.get_provider", return_value=mock_provider), \
         patch("ai_engine.client.save_key_state"):
        client = RotateClient()
        with pytest.raises(Exception) as exc_info:
            client.generate("test prompt")
        assert "All keys failed:" in str(exc_info.value)