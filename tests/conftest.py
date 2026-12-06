"""Replace hardware boundaries before importing any application modules."""

import ctypes
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

import cv2 as opencv
import pytest

for name in ("customtkinter", "cv2", "mediapipe", "winsound", "pyautogui", "pyttsx3"):
    sys.modules[name] = MagicMock(name=name)
sys.modules["customtkinter"].CTk = type("HeadlessWindow", (), {})
sys.modules["customtkinter"].CTkFrame = type("HeadlessFrame", (), {})
sys.modules["customtkinter"].CTkToplevel = type("HeadlessToplevel", (), {})
ctypes.windll = SimpleNamespace(user32=MagicMock())
ctypes.windll.user32.GetSystemMetrics.side_effect = lambda axis: (1920, 1080)[axis]

import main  # noqa: E402


@pytest.fixture(autouse=True)
def polish_interface():
    """The suite asserts the Polish reference texts; never leak a language switch."""
    from core import i18n

    i18n.set_language("pl")
    yield
    i18n.set_language("pl")


@pytest.fixture
def real_cv2():
    """Pure image operations are safe; capture access remains mocked."""
    return opencv


@pytest.fixture
def app(tmp_path, monkeypatch):
    from core.calibration import CalibrationManager

    manager = CalibrationManager(tmp_path / "calibration.json")
    monkeypatch.setattr(main, "CalibrationManager", lambda: manager)
    from core.cursor_profile import CursorProfileStore

    store = CursorProfileStore(tmp_path / "cursor_profile.json")
    monkeypatch.setattr(main, "CursorProfileStore", lambda: store)
    from core.app_settings import SettingsStore

    settings_store = SettingsStore(tmp_path / "settings.json")
    monkeypatch.setattr(main, "SettingsStore", lambda: settings_store)
    monkeypatch.setattr(main, "DwellOverlay", lambda master: MagicMock())
    monkeypatch.setattr(main, "GlobalHotkey", lambda callback: MagicMock(registered=True))
    monkeypatch.setattr(main, "TrayIcon", lambda on_command, is_running: MagicMock(active=False))
    monkeypatch.setattr(main, "apply_icon", lambda window: None)
    instance = main.AeroAssistApp.__new__(main.AeroAssistApp)
    instance.title = MagicMock()
    instance.geometry = MagicMock()
    instance.winfo_screenheight = MagicMock(return_value=1080)
    instance._get_window_scaling = MagicMock(return_value=1.0)
    instance.minsize = MagicMock()
    instance.resizable = MagicMock()
    instance.protocol = MagicMock()
    instance._build_ui = MagicMock()
    instance.after = MagicMock()
    instance.__init__()
    instance.btn_toggle = MagicMock()
    instance.label_status = MagicMock()
    instance.label_calibration = MagicMock()
    instance.preview = MagicMock()
    instance.slider_sens = MagicMock()
    instance.slider_smoothing = MagicMock()
    instance.slider_dead_zone = MagicMock()
    instance.tracker = MagicMock()
    instance.assistant = MagicMock()
    instance.after.reset_mock()
    instance.destroy = MagicMock()
    return instance
