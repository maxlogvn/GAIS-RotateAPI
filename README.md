# GAIS-RotateAPI

> A Python package for rotating multiple AI API keys with automatic failover and smart cooldown based on error types.

[![Python Version](https://img.shields.io/pypi/pyversions/gais-rotateapi)](https://pypi.org/project/gais-rotateapi/)
[![License](https://img.shields.io/pypi/l/gais-rotateapi)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-44%20passed-green)](https://github.com/your-repo/GAIS-RotateAPI/actions)

## Features

- **Automatic Key Rotation** - Randomly selects available API keys to avoid rate limits
- **Smart Cooldown** - Automatically sets cooldown based on error type (rate limit, quota, invalid key...)
- **Error Mapping** - Maps provider library exceptions to custom errors with appropriate cooldown times
- **Multi-Provider Support** - Easily add new providers (Google, OpenAI, Anthropic...)
- **Persistent State** - Saves key state to YAML for recovery

## Installation

```bash
pip install gais-rotateapi
```

Or install from source:

```bash
git clone https://github.com/your-repo/GAIS-RotateAPI.git
cd GAIS-RotateAPI
pip install -e .
```

## Quick Start

```python
from ai_engine import RotateClient

# Initialize client
client = RotateClient()

# Generate response
response = client.generate("Write a short poem")
print(response)
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `AI_PROVIDER` | `google` | Provider name |
| `AI_MODEL` | `gemini-3.1-flash-lite-preview` | Model name |
| `AI_DATA_DIR` | `config` | Config directory (keys.yaml + state.yaml) |
| `AI_KEY_FILE` | `{AI_DATA_DIR}/keys.yaml` | Custom keys file path |
| `AI_STATE_FILE` | `{AI_DATA_DIR}/state.yaml` | Custom state file path |
| `AI_MAX_RETRY` | `3` | Max retry attempts |

### Setup API Keys

1. Copy the template to your config directory:
```bash
# Option 1: Use default config/ directory
cp src/ai_engine/data/keys.template.yaml config/keys.yaml

# Option 2: Use Python to copy template
python -c "from ai_engine.config import copy_template_to_config; copy_template_to_config()"

# Option 3: Create custom config directory
mkdir my-config
cp src/ai_engine/data/keys.template.yaml my-config/keys.yaml

# Set config directory
export AI_DATA_DIR=my-config
```

2. Add your API keys:
```yaml
# config/keys.yaml
providers:
  google:
    - name: production
      key: YOUR_API_KEY_HERE
    - name: backup
      key: ANOTHER_API_KEY
```

> **Note:** `config/keys.yaml` is gitignored to protect your API keys.

## Usage Examples

### Basic Usage

```python
from ai_engine import RotateClient

client = RotateClient()
response = client.generate("Your prompt here")
print(response)
```

### Custom Provider and Model

```python
from ai_engine import RotateClient

client = RotateClient(
    provider="google",
    model="gemini-3.1-flash-lite-preview"
)
response = client.generate("Hello, world!")
```

### Using Environment Variables

```bash
export AI_MODEL=gemini-3.1-flash-lite-preview"
export AI_MAX_RETRY=5
```

```python
from ai_engine import RotateClient
client = RotateClient()  # Uses env vars
```

## Error Handling

The package automatically handles these errors:

| Error Type | Cooldown | Retryable |
|------------|----------|------------|
| `RateLimitError` | 60s | Yes |
| `QuotaError` | 3h | Yes |
| `InvalidKeyError` | 24h | No |
| `ContentBlockedError` | 24h | No |
| `ServerError` | 5min | Yes |

## API Reference

### RotateClient

```python
from ai_engine import RotateClient

client = RotateClient(provider=None, model=None)
```

**Parameters:**
- `provider` (str, optional): Provider name. Defaults to `AI_PROVIDER` env var or "google".
- `model` (str, optional): Model name. Defaults to `AI_MODEL` env var.

**Methods:**
- `generate(prompt: str) -> str`: Generate response using available keys.

### KeyManager

```python
from ai_engine.key_manager import KeyManager

km = KeyManager(key_data, key_state, provider)
```

### Providers

```python
from ai_engine.providers import get_provider

provider = get_provider("google", "gemini-3.1-flash-lite-preview", api_key)
```

## Development

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/your-repo/GAIS-RotateAPI.git
cd GAIS-RotateAPI

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Install test dependencies
pip install pytest google-genai pyyaml
```

### Running Tests

```bash
# All tests
pytest tests/

# Specific test file
pytest tests/test_client.py -v

# With coverage
pytest tests/ --cov=ai_engine
```

### Adding a New Provider

```python
from ai_engine.providers.base import BaseProvider
from ai_engine.exceptions import ErrorMapper, RateLimitError, InvalidKeyError

# Define error mappings
MY_PROVIDER_ERRORS = {
    "rate_limit": (RateLimitError, None),
    "invalid_key": (InvalidKeyError, None),
}
mapper = ErrorMapper(MY_PROVIDER_ERRORS)

class MyProvider(BaseProvider):
    def __init__(self, model: str, api_key: str):
        super().__init__(model, api_key)
    
    def generate(self, prompt: str) -> str:
        try:
            # Your API logic here
            pass
        except Exception as e:
            raise mapper.map(e)

# Register provider
from ai_engine.providers import register_provider
register_provider("myprovider", MyProvider)
```

## Project Structure

```
GAIS-RotateAPI/
├── src/ai_engine/
│   ├── __init__.py
│   ├── config.py
│   ├── data/
│   │   └── keys.template.yaml   # Template for user to copy
│   ├── client.py
│   ├── exceptions.py
│   ├── key_manager/
│   │   ├── __init__.py
│   │   ├── manager.py
│   │   └── key_store.py
│   └── providers/
│       ├── __init__.py
│       ├── base.py
│       └── google.py
├── config/
│   ├── keys.yaml       # User config (gitignored)
│   └── state.yaml    # Auto-generated state
├── tests/
├── pyproject.toml
└── README.md
```
├── config/
│   ├── keys.yaml       # User config (gitignored)
│   └── state.yaml    # Auto-generated state
├── tests/
├── pyproject.toml
└── README.md
```

## Requirements

- Python 3.10+
- google-genai >= 1.0
- pyyaml >= 6.0

## License

MIT License - see [LICENSE](LICENSE) for details.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history.

## Contributing

Contributions are welcome! Please read our [contributing guidelines](CONTRIBUTING.md) first.

## Support

- Report bugs via [GitHub Issues](https://github.com/your-repo/GAIS-RotateAPI/issues)
- Ask questions via [GitHub Discussions](https://github.com/your-repo/GAIS-RotateAPI/discussions)
