"""Configuration management for CodeDing."""

import json
import platform
from pathlib import Path
from typing import Any

import platformdirs


# Default configuration
DEFAULT_CONFIG = {
    "sounds": {
        "complete": None,  # Will be set to OS-specific defaults
        "approval": None,
        "error": None,
    },
    "volume": 80,
    "showToast": True,
    "muted": False,
}

# OS-specific default sounds
DEFAULT_SOUNDS = {
    "Darwin": {  # macOS
        "complete": "Tink",
        "approval": "Glass",
        "error": "Basso",
    },
    "Windows": {
        "complete": "Asterisk",
        "approval": "Exclamation",
        "error": "Hand",
    },
    "Linux": {
        "complete": "complete.oga",
        "approval": "dialog-warning.oga",
        "error": "dialog-error.oga",
    },
}


def get_config_dir() -> Path:
    """Get the configuration directory path."""
    return Path(platformdirs.user_config_dir("codeding"))


def get_config_path() -> Path:
    """Get the configuration file path."""
    return get_config_dir() / "config.json"


def get_log_path() -> Path:
    """Get the log file path."""
    return get_config_dir() / "codeding.log"


def get_backups_dir() -> Path:
    """Get the backups directory path."""
    return get_config_dir() / "backups"


def get_default_sounds() -> dict[str, str]:
    """Get default sounds for the current OS."""
    system = platform.system()
    return DEFAULT_SOUNDS.get(system, DEFAULT_SOUNDS["Linux"])


def load_config() -> dict[str, Any]:
    """Load configuration from file, creating defaults if needed."""
    config_path = get_config_path()
    
    if config_path.exists():
        try:
            with open(config_path) as f:
                config = json.load(f)
            # Merge with defaults for any missing keys
            merged = {**DEFAULT_CONFIG, **config}
            # Ensure sounds has all required keys
            default_sounds = get_default_sounds()
            if "sounds" not in merged or not merged["sounds"]:
                merged["sounds"] = default_sounds
            else:
                for key in default_sounds:
                    if key not in merged["sounds"] or merged["sounds"][key] is None:
                        merged["sounds"][key] = default_sounds[key]
            return merged
        except (json.JSONDecodeError, OSError):
            # Config corrupted, reset to defaults
            return reset_to_defaults()
    else:
        return reset_to_defaults()


def save_config(config: dict[str, Any]) -> None:
    """Save configuration to file."""
    config_path = get_config_path()
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)


def reset_to_defaults() -> dict[str, Any]:
    """Reset configuration to defaults and save."""
    config = {**DEFAULT_CONFIG}
    config["sounds"] = get_default_sounds()
    save_config(config)
    return config


def update_config(key: str, value: Any) -> dict[str, Any]:
    """Update a specific configuration key and save."""
    config = load_config()
    config[key] = value
    save_config(config)
    return config


def get_sound_for_type(notification_type: str) -> str:
    """Get the configured sound for a notification type."""
    config = load_config()
    sounds = config.get("sounds", {})
    default_sounds = get_default_sounds()
    return sounds.get(notification_type, default_sounds.get(notification_type, ""))


def is_muted() -> bool:
    """Check if notifications are muted."""
    config = load_config()
    return config.get("muted", False)


def set_muted(muted: bool) -> None:
    """Set the muted state."""
    update_config("muted", muted)
