"""
Tests cho KeyManager - quan ly API keys voi xoay vong ngau nhien va cooldown.

Cac test kiem tra:
- Khoi tao KeyManager voi du lieu hop le
- Xu ly khi khong co keys hoac provider khong ton tai
- Lay key ngau nhien tu available keys
- Bo qua key dang cooldown
- Xu ly khi tat ca keys deu dang cooldown
- Danh dau key thanh cong/that bai
"""
import pytest
import time
from ai_engine.key_manager.manager import KeyManager
from ai_engine.exceptions import RateLimitError


@pytest.fixture
def mock_key_data():
    """Fixture tao du lieu keys mau."""
    return {
        "providers": {
            "google": [
                {"name": "key1", "key": "sk-1"},
                {"name": "key2", "key": "sk-2"},
                {"name": "key3", "key": "sk-3"},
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
            "key3": {"cooldown_until": 0, "failed_count": 0},
        }
    }


def test_init_success(mock_key_data, mock_key_state):
    """Test khoi tao thanh cong."""
    km = KeyManager(mock_key_data, mock_key_state, "google")
    assert km.provider == "google"


def test_init_no_keys():
    """Test khoi tao khi khong co keys."""
    empty_data = {"providers": {"google": []}}
    empty_state = {"google": {}}
    with pytest.raises(ValueError, match="No keys for provider"):
        KeyManager(empty_data, empty_state, "google")


def test_init_no_provider(mock_key_data, mock_key_state):
    """Test khoi tao khi provider khong ton tai."""
    with pytest.raises(ValueError, match="No keys for provider"):
        KeyManager(mock_key_data, mock_key_state, "unknown")


def test_get_key_basic(mock_key_data, mock_key_state):
    """Test lay key co ban."""
    km = KeyManager(mock_key_data, mock_key_state, "google")
    key = km.get_key()
    assert key is not None
    assert "key" in key
    assert key["key"].startswith("sk-")


def test_get_key_returns_available(mock_key_data, mock_key_state):
    """Test chi tra ve available keys."""
    km = KeyManager(mock_key_data, mock_key_state, "google")
    key = km.get_key()
    assert key is not None


def test_get_key_cooldown(mock_key_data, mock_key_state):
    """Test bo qua key dang cooldown."""
    mock_key_state["google"]["key1"]["cooldown_until"] = time.time() + 60
    km = KeyManager(mock_key_data, mock_key_state, "google")
    key = km.get_key()
    assert key["name"] != "key1"


def test_get_key_all_cooldown(mock_key_data, mock_key_state):
    """Test tat ca cooldown."""
    for key_state in mock_key_state["google"].values():
        key_state["cooldown_until"] = time.time() + 60
    km = KeyManager(mock_key_data, mock_key_state, "google")
    with pytest.raises(Exception, match="No available key"):
        km.get_key()


def test_mark_success(mock_key_data, mock_key_state):
    """Test danh dau thanh cong."""
    km = KeyManager(mock_key_data, mock_key_state, "google")
    key = {"name": "key1", "key": "sk-1", "_index": "key1"}
    km.mark_success(key)
    assert "last_used" in mock_key_state["google"]["key1"]


def test_mark_failed(mock_key_data, mock_key_state):
    """Test danh dau that bai."""
    km = KeyManager(mock_key_data, mock_key_state, "google")
    key = {"name": "key1", "key": "sk-1", "_index": "key1"}
    km.mark_failed(key)
    assert mock_key_state["google"]["key1"]["failed_count"] == 1


def test_mark_failed_with_error(mock_key_data, mock_key_state):
    """Test that bai voi error."""
    km = KeyManager(mock_key_data, mock_key_state, "google")
    key = {"name": "key1", "key": "sk-1", "_index": "key1"}
    error = RateLimitError("Rate limited")
    km.mark_failed(key, error=error)
    assert mock_key_state["google"]["key1"]["cooldown_until"] > time.time()


def test_has_available_keys(mock_key_data, mock_key_state):
    """Test kiem tra available keys."""
    km = KeyManager(mock_key_data, mock_key_state, "google")
    assert km.has_available_keys() is True
    
    for key_state in mock_key_state["google"].values():
        key_state["cooldown_until"] = time.time() + 60
    assert km.has_available_keys() is False