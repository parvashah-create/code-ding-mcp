"""Cross-platform desktop toast notifications for CodeDing."""

import platform
import shutil
import subprocess


# Notification type to icon/urgency mapping
NOTIFICATION_STYLES = {
    "complete": {
        "title": "Task Complete",
        "icon": "✅",
        "urgency": "normal",
    },
    "approval": {
        "title": "Approval Needed",
        "icon": "⚠️",
        "urgency": "critical",
    },
    "error": {
        "title": "Error",
        "icon": "❌",
        "urgency": "critical",
    },
}


def is_toast_available() -> bool:
    """Check if toast notifications are available on this system."""
    system = platform.system()
    
    if system == "Darwin":
        # Check for terminal-notifier or osascript
        return shutil.which("terminal-notifier") is not None or True
    elif system == "Windows":
        try:
            result = subprocess.run(
                ["powershell", "-Command", "echo test"],
                capture_output=True,
                check=True,
            )
            return result.returncode == 0
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    elif system == "Linux":
        try:
            result = subprocess.run(
                ["which", "notify-send"],
                capture_output=True,
            )
            return result.returncode == 0
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    return False


def _show_macos_terminal_notifier(title: str, message: str) -> bool:
    """Show notification on macOS using terminal-notifier (preferred)."""
    if not shutil.which("terminal-notifier"):
        return False
    
    try:
        result = subprocess.run(
            [
                "terminal-notifier",
                "-title", title,
                "-message", message,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return True
    except subprocess.CalledProcessError as e:
        # Print error for debugging
        print(f"terminal-notifier error: {e.stderr}", flush=True)
        return False
    except FileNotFoundError:
        return False


def _show_macos_osascript(title: str, message: str) -> bool:
    """Show notification on macOS using osascript (fallback)."""
    message = message.replace('"', '\\"')
    title = title.replace('"', '\\"')
    
    script = f'display notification "{message}" with title "{title}"'
    
    try:
        subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def _show_windows(title: str, message: str) -> bool:
    """Show notification on Windows using PowerShell."""
    message = message.replace('"', '`"')
    title = title.replace('"', '`"')
    
    ps_script = f'''
    $ErrorActionPreference = 'SilentlyContinue'
    
    if (Get-Command New-BurntToastNotification -ErrorAction SilentlyContinue) {{
        New-BurntToastNotification -Text "{title}", "{message}"
    }} else {{
        Add-Type -AssemblyName System.Windows.Forms
        $notify = New-Object System.Windows.Forms.NotifyIcon
        $notify.Icon = [System.Drawing.SystemIcons]::Information
        $notify.Visible = $true
        $notify.ShowBalloonTip(5000, "{title}", "{message}", [System.Windows.Forms.ToolTipIcon]::Info)
        Start-Sleep -Seconds 1
        $notify.Dispose()
    }}
    '''
    
    try:
        subprocess.run(
            ["powershell", "-Command", ps_script],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def _show_linux(title: str, message: str, urgency: str = "normal") -> bool:
    """Show notification on Linux using notify-send."""
    try:
        subprocess.run(
            [
                "notify-send",
                f"--urgency={urgency}",
                "--app-name=CodeDing",
                title,
                message,
            ],
            check=True,
            capture_output=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def show_toast(
    notification_type: str,
    message: str = "",
) -> bool:
    """
    Show a desktop notification.
    
    Args:
        notification_type: One of 'complete', 'approval', 'error'
        message: Optional message to display
    
    Returns:
        True if notification shown successfully
    """
    style = NOTIFICATION_STYLES.get(notification_type, NOTIFICATION_STYLES["complete"])
    
    title = f"CodeDing: {style['title']} {style['icon']}"
    if not message:
        message = style["title"]
    
    system = platform.system()
    
    if system == "Darwin":
        # Try terminal-notifier first (most reliable on macOS)
        if _show_macos_terminal_notifier(title, message):
            return True
        # Fall back to osascript
        return _show_macos_osascript(title, message)
    elif system == "Windows":
        return _show_windows(title, message)
    elif system == "Linux":
        return _show_linux(title, message, style["urgency"])
    
    return False
