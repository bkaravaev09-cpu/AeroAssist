"""File locations that work from source and from a PyInstaller build."""

import os
import sys
from pathlib import Path

from core.version import APP_NAME


def is_frozen():
    return bool(getattr(sys, "frozen", False))


def resource_path(relative):
    """Bundled read-only resource (icon, ...), next to the sources or in the bundle."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / relative


def data_dir():
    """Per-user writable directory (settings, calibration, logs)."""
    return Path(os.environ.get("LOCALAPPDATA", Path.home() / ".config")) / APP_NAME


def logs_dir():
    return data_dir() / "logs"


def executable_command():
    """Command line that starts this application (used for autostart)."""
    if is_frozen():
        return f'"{sys.executable}"'
    interpreter = Path(sys.executable)
    windowless = interpreter.with_name("pythonw.exe")
    if windowless.exists():
        interpreter = windowless
    main_file = Path(__file__).resolve().parent.parent / "main.py"
    return f'"{interpreter}" "{main_file}"'
