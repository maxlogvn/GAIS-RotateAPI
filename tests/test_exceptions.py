"""
Tests cho exceptions - custom errors voi cooldown info.
"""
from ai_engine.exceptions import (
    ProviderError,
    RateLimitError,
    QuotaError,
    InvalidKeyError,
    ContentBlockedError,
    ServerError,
    UnknownError,
    ErrorMapper,
)


class TestExceptions:
    """Tests cho custom exceptions."""
    
    def test_rate_limit_error(self):
        """Test RateLimitError co dung cooldown."""
        error = RateLimitError("Rate limited")
        assert error.cooldown == 60
        assert error.retryable is True
        assert error.permanent is False
        assert "Rate limited" in str(error)
    
    def test_quota_error(self):
        """Test QuotaError co 3h cooldown."""
        error = QuotaError("Quota exceeded")
        assert error.cooldown == 10800
        assert error.retryable is True
    
    def test_invalid_key_error(self):
        """Test InvalidKeyError co 24h cooldown."""
        error = InvalidKeyError("Invalid key")
        assert error.cooldown == 86400
        assert error.permanent is True
        assert error.retryable is False
    
    def test_content_blocked_error(self):
        """Test ContentBlockedError la permanent."""
        error = ContentBlockedError("Content blocked")
        assert error.permanent is True
    
    def test_server_error(self):
        """Test ServerError co 5min cooldown."""
        error = ServerError("Server error")
        assert error.cooldown == 300
        assert error.retryable is True
    
    def test_unknown_error(self):
        """Test UnknownError."""
        error = UnknownError("Unknown")
        assert error.cooldown == 300
    
    def test_provider_error_defaults(self):
        """Test ProviderError co default values."""
        error = ProviderError()
        assert error.cooldown == 300
        assert error.retryable is True
        assert error.permanent is False


class TestErrorMapper:
    """Tests cho ErrorMapper."""
    
    def test_map_by_exception_type(self):
        """Test map theo exception type."""
        mappings = {
            ValueError: (RateLimitError, None),
        }
        mapper = ErrorMapper(mappings)
        
        result = mapper.map(ValueError("test"))
        assert isinstance(result, RateLimitError)
    
    def test_map_by_message_pattern(self):
        """Test map theo message pattern."""
        mappings = {
            "rate limit": (RateLimitError, None),
            "quota": (QuotaError, None),
        }
        mapper = ErrorMapper(mappings)
        
        result = mapper.map(Exception("rate limit exceeded"))
        assert isinstance(result, RateLimitError)
        
        result = mapper.map(Exception("quota exceeded"))
        assert isinstance(result, QuotaError)
    
    def test_map_unknown_returns_unknown_error(self):
        """Test exception khong biet tra ve UnknownError."""
        mappings = {}
        mapper = ErrorMapper(mappings)
        
        result = mapper.map(Exception("random error"))
        assert isinstance(result, UnknownError)
    
    def test_map_with_override_cooldown(self):
        """Test override cooldown."""
        mappings = {
            ValueError: (RateLimitError, 120),
        }
        mapper = ErrorMapper(mappings)
        
        result = mapper.map(ValueError("test"))
        assert result.cooldown == 120
    
    def test_priority_exact_type_over_pattern(self):
        """Test exact type uu tien hon pattern."""
        class CustomError(Exception):
            pass
        
        mappings = {
            CustomError: (QuotaError, None),
            "custom": (RateLimitError, None),
        }
        mapper = ErrorMapper(mappings)
        
        result = mapper.map(CustomError("custom message"))
        assert isinstance(result, QuotaError)