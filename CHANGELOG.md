# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2025-04-20

### Added
- Initial release
- RotateClient with automatic key rotation
- Smart cooldown based on error types
- Error mapping for Google provider
- KeyManager with random key selection
- Persistent state storage (YAML)
- 44 unit tests
- Multi-provider support (extensible)

### Features
- Random key selection from available keys
- Automatic retry with different keys
- Cooldown management:
  - RateLimitError: 60s
  - QuotaError: 3h
  - InvalidKeyError: 24h
  - ServerError: 5min

### Supported Providers
- Google (gemini-3.1-flash-lite-preview)

### Configuration
- Environment variable support (AI_PROVIDER, AI_MODEL, AI_DATA_DIR, AI_MAX_RETRY)
- YAML-based key configuration
- Persistent state storage