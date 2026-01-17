"""Cross-platform sound playback for CodeDing."""

import platform
import subprocess
from pathlib import Path

from codeding.config import get_sound_for_type, load_config


# macOS system sounds directory
MACOS_SOUNDS_DIR = Path("/System/Library/Sounds")

# Linux freedesktop sounds directory
LINUX_SOUNDS_DIR = Path("/usr/share/sounds/freedesktop/stereo")


def get_available_sounds() -> list[str]:
    """Get list of available system sounds for the current OS."""
    system = platform.system()
    
    if system == "Darwin":
        if MACOS_SOUNDS_DIR.exists():
            return [p.stem for p in MACOS_SOUNDS_DIR.glob("*.aiff")]
        return []
    
    elif system == "Windows":
        # Windows system sounds are accessed by name
        return ["Asterisk", "Beep", "Exclamation", "Hand", "Question"]
    
    elif system == "Linux":
        if LINUX_SOUNDS_DIR.exists():
            return [p.name for p in LINUX_SOUNDS_DIR.glob("*.oga")]
        return []
    
    return []


def _play_macos(sound_name: str, volume: int) -> bool:
    """Play sound on macOS using afplay."""
    # Try with .aiff extension first
    sound_path = MACOS_SOUNDS_DIR / f"{sound_name}.aiff"
    if not sound_path.exists():
        # Try without extension (might already have it)
        sound_path = MACOS_SOUNDS_DIR / sound_name
        if not sound_path.exists():
            return False
    
    # Convert volume 0-100 to 0-1 range
    vol = volume / 100.0
    try:
        subprocess.run(
            ["afplay", "-v", str(vol), str(sound_path)],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def _play_windows(sound_name: str, _volume: int) -> bool:
    """Play sound on Windows using PowerShell."""
    # Map sound names to SystemSounds
    sound_map = {
        "Asterisk": "[System.Media.SystemSounds]::Asterisk.Play()",
        "Beep": "[System.Media.SystemSounds]::Beep.Play()",
        "Exclamation": "[System.Media.SystemSounds]::Exclamation.Play()",
        "Hand": "[System.Media.SystemSounds]::Hand.Play()",
        "Question": "[System.Media.SystemSounds]::Question.Play()",
    }
    
    cmd = sound_map.get(sound_name)
    if not cmd:
        return False
    
    try:
        subprocess.run(
            ["powershell", "-Command", cmd],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def _play_linux(sound_name: str, volume: int) -> bool:
    """Play sound on Linux using paplay or aplay."""
    # Try to find the sound file
    if sound_name.endswith(".oga"):
        sound_path = LINUX_SOUNDS_DIR / sound_name
    else:
        sound_path = LINUX_SOUNDS_DIR / f"{sound_name}.oga"
    
    if not sound_path.exists():
        return False
    
    # Try paplay first (PulseAudio)
    try:
        # Convert volume to paplay format (0-65536)
        vol = int((volume / 100.0) * 65536)
        subprocess.run(
            ["paplay", f"--volume={vol}", str(sound_path)],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    
    # Fall back to aplay (ALSA)
    try:
        subprocess.run(
            ["aplay", "-q", str(sound_path)],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def _play_terminal_bell() -> bool:
    """Fall back to terminal bell."""
    print("\a", end="", flush=True)
    return True


def play_sound(notification_type: str, volume: int | None = None) -> bool:
    """
    Play the configured sound for a notification type.
    
    Args:
        notification_type: One of 'complete', 'approval', 'error'
        volume: Optional volume override (0-100)
    
    Returns:
        True if sound played successfully, False otherwise
    """
    if volume is None:
        config = load_config()
        volume = config.get("volume", 80)
    
    sound_name = get_sound_for_type(notification_type)
    if not sound_name:
        return _play_terminal_bell()
    
    system = platform.system()
    
    if system == "Darwin":
        success = _play_macos(sound_name, volume)
    elif system == "Windows":
        success = _play_windows(sound_name, volume)
    elif system == "Linux":
        success = _play_linux(sound_name, volume)
    else:
        success = False
    
    # Fall back to terminal bell if native sound fails
    if not success:
        return _play_terminal_bell()
    
    return True


def test_sound(sound_name: str, volume: int = 80) -> bool:
    """
    Test playing a specific sound.
    
    Args:
        sound_name: Name of the sound to play
        volume: Volume level (0-100)
    
    Returns:
        True if sound played successfully
    """
    system = platform.system()
    
    if system == "Darwin":
        return _play_macos(sound_name, volume)
    elif system == "Windows":
        return _play_windows(sound_name, volume)
    elif system == "Linux":
        return _play_linux(sound_name, volume)
    
    return False
