import json
import logging
import os


def default_config() -> dict:
    return {
        "app_aliases": {
            "vscode": "C:/Users/CHANGE_ME/AppData/Local/Programs/Microsoft VS Code/Code.exe",
            "cursor": "C:/Users/CHANGE_ME/AppData/Local/Programs/cursor/Cursor.exe",
        },
        "voice": {
            "enabled": True,
            "engine": "xtts",
            "language": "en",
            "reference_audio_dir": "data/voice/melina",
            "cache_dir": "data/voice/cache",
        },
    }


def load_config(file_path: str) -> dict:
    if not os.path.exists(file_path):
        config = default_config()
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
        return config

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
    except json.JSONDecodeError as e:
        logging.error(f"Invalid config JSON in {file_path}: {e}")
        return default_config()

    config = default_config()
    if isinstance(loaded, dict):
        config.update(loaded)
    return config
