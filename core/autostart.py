"""Start with Windows through the per-user Run key (no administrator rights needed)."""

import logging

from core.paths import executable_command
from core.version import APP_NAME

logger = logging.getLogger(__name__)
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
START_MINIMIZED_FLAG = "--minimized"


def _winreg():
    import winreg

    return winreg


def autostart_command():
    # Starts into the tray: a camera preview window popping up at logon is unwelcome.
    return f"{executable_command()} {START_MINIMIZED_FLAG}"


def is_enabled():
    winreg = _winreg()
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ) as key:
            value, _kind = winreg.QueryValueEx(key, APP_NAME)
    except FileNotFoundError:
        return False
    except OSError:
        logger.exception("Unable to read the autostart entry")
        return False
    return bool(value)


def set_enabled(enabled):
    """Add or remove the Run entry; returns False when the registry refuses."""
    winreg = _winreg()
    try:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, autostart_command())
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
    except OSError:
        logger.exception("Unable to update the autostart entry")
        return False
    return True
