import os
import shutil
from pathlib import Path

PACKAGE_NAME = "ai_engine"

DEFAULT_PROVIDER = os.getenv("AI_PROVIDER", "google")

DEFAULT_MODEL = os.getenv("AI_MODEL", "gemini-3.1-flash-lite-preview")

DATA_DIR = os.getenv("AI_DATA_DIR", "config")

KEY_FILE = os.getenv("AI_KEY_FILE", None)

STATE_FILE = os.getenv("AI_STATE_FILE", None)

MAX_RETRY = int(os.getenv("AI_MAX_RETRY", 3))


def get_template_path():
    return Path(__file__).parent / "data" / "keys.template.yaml"


def copy_template_to_config(config_dir=None):
    template_path = get_template_path()
    target_dir = Path(config_dir) if config_dir else Path(DATA_DIR)
    target_path = target_dir / "keys.yaml"

    target_dir.mkdir(parents=True, exist_ok=True)

    if target_path.exists():
        raise FileExistsError(f"Config file already exists: {target_path}")

    shutil.copy2(template_path, target_path)
    return target_path


def get_key_file():
    if KEY_FILE:
        return KEY_FILE
    return os.path.join(DATA_DIR, "keys.yaml")


def get_state_file():
    if STATE_FILE:
        return STATE_FILE
    return os.path.join(DATA_DIR, "state.yaml")


def get_config_dir():
    return Path(DATA_DIR)