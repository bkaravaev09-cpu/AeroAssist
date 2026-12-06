"""Per-user application settings stored as JSON next to the calibration files."""

import json
import logging
import math
import os
import re
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from core.i18n import LANGUAGES

logger = logging.getLogger(__name__)
MAX_FILE_SIZE = 8192
MAX_COORDINATE = 20000
MONITOR_SPEC = re.compile(r"^(primary|all|[1-9]\d?)$")

# Allowed ranges of the numeric fields; the settings window uses the same limits.
RANGES = {
    "camera_index": (0, 9),
    "blink_threshold": (0.03, 0.5),
    "double_click_hold": (0.4, 2.0),
    "assistant_hold": (0.8, 4.0),
    "scroll_speed": (0.5, 4.0),
    "dwell_seconds": (0.5, 4.0),
    "dwell_radius": (8, 80),
}
BOOLEANS = ("eye_gestures", "dwell_enabled", "close_to_tray", "first_run_done")


@dataclass(frozen=True)
class AppSettings:
    # None = never chosen: the first run picks the Windows display language.
    language: str | None = None
    keyboard_x: int | None = None
    keyboard_y: int | None = None
    camera_index: int = 0
    monitor: str = "primary"  # "primary", "all" or a 1-based monitor number
    blink_threshold: float | None = None  # None = measured automatically at start
    double_click_hold: float = 0.8  # seconds the left eye is held for a double click
    assistant_hold: float = 1.5  # seconds both eyes are closed to start the assistant
    scroll_speed: float = 1.0
    eye_gestures: bool = True  # clicks, scrolling, assistant and pause by eye
    dwell_enabled: bool = False
    dwell_seconds: float = 1.2
    dwell_radius: int = 25
    close_to_tray: bool = False
    first_run_done: bool = False

    def __post_init__(self):
        if self.language is not None and self.language not in LANGUAGES:
            raise ValueError("Unsupported language")
        for value in (self.keyboard_x, self.keyboard_y):
            if value is not None and not (
                isinstance(value, int)
                and not isinstance(value, bool)
                and -MAX_COORDINATE <= value <= MAX_COORDINATE
            ):
                raise ValueError("Invalid keyboard position")
        if not isinstance(self.monitor, str) or not MONITOR_SPEC.match(self.monitor):
            raise ValueError("Invalid monitor")
        for name, (low, high) in RANGES.items():
            value = getattr(self, name)
            if value is None and name == "blink_threshold":
                continue
            integral = name in ("camera_index", "dwell_radius")
            if (
                isinstance(value, bool)
                or not isinstance(value, int if integral else (int, float))
                or not math.isfinite(value)
                or not low <= value <= high
            ):
                raise ValueError(f"{name} must be between {low} and {high}")
        for name in BOOLEANS:
            if not isinstance(getattr(self, name), bool):
                raise ValueError(f"{name} must be true or false")

    @property
    def keyboard_position(self):
        if self.keyboard_x is None or self.keyboard_y is None:
            return None
        return (self.keyboard_x, self.keyboard_y)


def default_settings_path():
    return (
        Path(os.environ.get("LOCALAPPDATA", Path.home() / ".config"))
        / "AeroAssist"
        / "settings.json"
    )


def _valid_fields(values):
    """Keep every field that validates on its own: one bad value must not reset the rest."""
    known = {field.name for field in fields(AppSettings)}
    kept = {}
    for name, value in values.items():
        if name not in known:
            continue
        try:
            AppSettings(**{name: value})
        except (ValueError, TypeError):
            logger.warning("Ignoring invalid setting %r", name)
            continue
        kept[name] = value
    return kept


class SettingsStore:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else default_settings_path()

    def load(self):
        try:
            if self.path.stat().st_size > MAX_FILE_SIZE:
                raise ValueError("Settings file exceeds size limit")
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("version") != 1:
                raise ValueError("Unsupported settings schema")
            values = data.get("settings")
            if not isinstance(values, dict):
                raise ValueError("Unsupported settings schema")
            return AppSettings(**_valid_fields(values))
        except FileNotFoundError:
            return AppSettings()
        except (OSError, ValueError, TypeError):
            logger.warning("Unable to load settings; using defaults", exc_info=True)
            return AppSettings()

    def save(self, settings):
        payload = json.dumps(
            {"version": 1, "settings": asdict(settings)}, allow_nan=False, indent=2
        )
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".json.tmp")
        try:
            temporary.write_text(payload, encoding="utf-8")
            temporary.replace(self.path)
        finally:
            temporary.unlink(missing_ok=True)
