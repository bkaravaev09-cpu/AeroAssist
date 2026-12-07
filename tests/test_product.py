"""Tests for the product-readiness modules: logging, autostart, monitors, camera, eye/dwell."""

import logging
import sys
import threading
from unittest.mock import MagicMock, patch

import pytest

from core import autostart, camera, paths
from core.app_settings import AppSettings, SettingsStore
from core.dwell import DwellClicker
from core.eye_calibration import EyeCalibrationError, EyeCalibrator
from core.logging_setup import LOG_NAME, setup_logging
from core.monitors import Monitor, resolve_monitor
from core.single_instance import SingleInstance
from core.version import __version__

MONITORS = [Monitor(0, 0, 1920, 1080, True), Monitor(1920, 0, 1280, 1024)]


def test_version_is_semver():
    assert len(__version__.split(".")) == 3


def test_resource_path_points_to_bundle(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert paths.resource_path("assets/x.ico") == tmp_path / "assets/x.ico"


def test_logging_writes_file_and_restores(tmp_path, monkeypatch):
    hook, out, err = sys.excepthook, sys.stdout, sys.stderr
    root = logging.getLogger()
    before = list(root.handlers)
    try:
        log_file = setup_logging(tmp_path, capture_streams=False)
        logging.getLogger("t").warning("hello log")
        for handler in root.handlers:
            handler.flush()
        assert log_file == tmp_path / LOG_NAME
        assert "hello log" in log_file.read_text(encoding="utf-8")
    finally:
        sys.excepthook, sys.stdout, sys.stderr = hook, out, err
        for handler in list(root.handlers):
            if handler not in before:
                root.removeHandler(handler)
                handler.close()


def test_logging_survives_unwritable_directory(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    hook = sys.excepthook
    try:
        setup_logging(blocker / "logs", capture_streams=False)  # must not raise
    finally:
        sys.excepthook = hook


def test_single_instance(monkeypatch):
    kernel = MagicMock()
    kernel.GetLastError.return_value = 0
    kernel.CreateMutexW.return_value = 5
    monkeypatch.setattr("core.single_instance.ctypes.windll", MagicMock(kernel32=kernel))
    first = SingleInstance()
    assert first.acquire() is True
    kernel.GetLastError.return_value = 183
    second = SingleInstance()
    assert second.acquire() is False and second.already_running
    first.release()
    kernel.CloseHandle.assert_called()


class FakeRegistry:
    HKEY_CURRENT_USER = 1
    KEY_READ = KEY_SET_VALUE = 0
    REG_SZ = 1

    def __init__(self):
        self.values = {}

    def _key(self):
        ctx = MagicMock()
        ctx.__enter__.return_value = ctx
        return ctx

    def OpenKey(self, *args):
        return self._key()

    CreateKeyEx = OpenKey

    def QueryValueEx(self, key, name):
        if name not in self.values:
            raise FileNotFoundError
        return self.values[name], 1

    def SetValueEx(self, key, name, _reserved, _kind, value):
        self.values[name] = value

    def DeleteValue(self, key, name):
        if name not in self.values:
            raise FileNotFoundError
        del self.values[name]


def test_autostart_round_trip(monkeypatch):
    registry = FakeRegistry()
    monkeypatch.setattr(autostart, "_winreg", lambda: registry)
    assert autostart.is_enabled() is False
    assert autostart.set_enabled(True) is True
    assert autostart.is_enabled() is True
    assert "--minimized" in registry.values["AeroAssist"]
    assert autostart.set_enabled(False) is True
    assert autostart.set_enabled(False) is True  # already removed is fine
    assert autostart.is_enabled() is False


@pytest.mark.parametrize(
    ("spec", "expected"),
    [("primary", MONITORS[0]), ("2", MONITORS[1]), ("9", MONITORS[0]), ("junk", MONITORS[0])],
)
def test_resolve_monitor(spec, expected):
    assert resolve_monitor(spec, MONITORS) == expected


def test_resolve_all_monitors_spans_virtual_screen():
    area = resolve_monitor("all", MONITORS)
    assert (area.left, area.top, area.width, area.height) == (0, 0, 3200, 1080)


def test_probe_cameras_lists_working_ones():
    def opener(index):
        return MagicMock(index=index) if index in (0, 2) else None

    assert camera.probe_cameras(4, opener=opener, reader=lambda cap: (True, object())) == [0, 2]
    assert camera.probe_cameras(2, opener=opener, reader=lambda cap: (False, None)) == []


def test_camera_probe_runs_in_thread():
    probe = camera.CameraProbe(lambda: [1]).start()
    assert probe.done.wait(2) and probe.result == [1]
    failing = camera.CameraProbe(MagicMock(side_effect=RuntimeError)).start()
    assert failing.done.wait(2) and failing.result == []


def test_open_camera_respects_stop_event():
    stop = threading.Event()
    stop.set()
    assert camera.open_camera(0, stop) is None


def feed(calibrator, phase, value, count=20):
    for _ in range(count):
        calibrator.add(phase, (value, value))


def test_eye_calibration_threshold():
    calibrator = EyeCalibrator()
    feed(calibrator, "open", 0.30)
    feed(calibrator, "closed", 0.10)
    result = calibrator.result()
    assert result.threshold == pytest.approx(0.19)


def test_eye_calibration_rejects_bad_data():
    calibrator = EyeCalibrator()
    assert not calibrator.add("open", (float("nan"), 0.2))
    assert not calibrator.add("open", None)
    with pytest.raises(EyeCalibrationError):
        calibrator.result()
    feed(calibrator, "open", 0.25)
    feed(calibrator, "closed", 0.24)
    with pytest.raises(EyeCalibrationError):
        calibrator.result()


def test_dwell_fires_once_then_rearms_after_moving():
    dwell = DwellClicker(seconds=1.0, radius=10)
    assert not dwell.update((100, 100), 0.0)
    assert dwell.update((103, 101), 1.1) is True
    assert not dwell.update((103, 101), 3.0)  # held still: no repeat
    assert not dwell.update((300, 300), 3.1)  # moved away: re-armed
    assert dwell.update((301, 300), 4.2) is True


def test_dwell_reset_on_lost_face():
    dwell = DwellClicker(seconds=1.0, radius=10)
    dwell.update((5, 5), 0.0)
    assert dwell.update(None, 0.5) is False
    assert not dwell.update((5, 5), 1.2)  # timer restarted


def test_new_settings_validated(tmp_path):
    store = SettingsStore(tmp_path / "s.json")
    store.save(AppSettings(camera_index=2, monitor="2", blink_threshold=0.19, dwell_enabled=True))
    loaded = store.load()
    assert (loaded.camera_index, loaded.monitor, loaded.blink_threshold) == (2, "2", 0.19)
    for bad in (
        {"camera_index": 99},
        {"monitor": "left"},
        {"scroll_speed": 50.0},
        {"blink_threshold": 0.9},
    ):
        with pytest.raises(ValueError):
            AppSettings(**bad)


def test_app_update_settings_applies_and_persists(app):
    app.tracker = MagicMock()
    app.update_settings(dwell_enabled=True, scroll_speed=2.0, blink_threshold=0.2)
    app.tracker.configure_dwell.assert_called_with(enabled=True, seconds=1.2, radius=25)
    app.tracker.set_blink_threshold.assert_called_with(0.2)
    assert app.settings_store.load().scroll_speed == 2.0
    app.update_settings(camera_index=99)  # invalid: ignored, nothing saved
    assert app.app_settings.camera_index == 0


def test_hotkey_command_toggles_tracking(app):
    app.toggle_system = MagicMock()
    app._handle_ui_command("hotkey")
    app.toggle_system.assert_called_once()


def test_close_to_tray_hides_instead_of_closing(app):
    app.withdraw = MagicMock()
    app.close = MagicMock()
    app.tray = MagicMock(active=True)
    app.update_settings(close_to_tray=True)
    app._on_window_close()
    app.withdraw.assert_called_once()
    app.close.assert_not_called()
    app.tray.active = False
    app._on_window_close()
    app.close.assert_called_once()


def test_setup_wizard_close_marks_first_run_done(app):
    assert app.app_settings.first_run_done is False
    app.setup_window = MagicMock()
    app._setup_closed()
    assert app.app_settings.first_run_done is True and app.setup_window is None


def test_setup_start_is_stopped_again_when_windows_close(app):
    app.toggle_system = MagicMock()
    app._tracking_state = "stopped"
    app._start_for_setup()
    app.toggle_system.assert_called_once()
    assert app._setup_started is True
    app._tracking_state = "running"
    app._request_stop = MagicMock()
    app.tutorial_window = MagicMock()
    app.cursor_clip = MagicMock()
    with patch("main.window_rect", return_value=(10, 20, 300, 400)):
        app._update_setup_state()
    app.cursor_clip.confine.assert_called_with((10, 20, 300, 400))
    app._request_stop.assert_not_called()
    app.tutorial_window = None
    app._update_setup_state()
    app.cursor_clip.release.assert_called()
    app._request_stop.assert_called_once()
    assert app._setup_started is False


def test_manual_tracking_survives_setup_windows(app):
    app._tracking_state = "running"
    app._start_for_setup()  # already running: not started by setup
    app._request_stop = MagicMock()
    app.cursor_clip = MagicMock()
    app._update_setup_state()
    app._request_stop.assert_not_called()


def test_cursor_is_free_while_tracking_is_stopped(app):
    app.eye_window = MagicMock()
    app._tracking_state = "stopped"
    app.cursor_clip = MagicMock()
    app._update_setup_state()
    app.cursor_clip.confine.assert_not_called()
    app.cursor_clip.release.assert_called()


def test_cursor_clip_skips_repeats_and_releases(monkeypatch):
    from core.cursor_clip import CursorClip

    user32 = MagicMock()
    user32.ClipCursor.return_value = 1
    monkeypatch.setattr("core.cursor_clip.ctypes.windll", MagicMock(user32=user32))
    clip = CursorClip()
    clip.confine((0, 0, 100, 100))
    clip.confine((0, 0, 100, 100))
    clip.confine((5, 5, 5, 5))  # empty: ignored
    assert user32.ClipCursor.call_count == 1
    clip.release()
    clip.release()
    assert user32.ClipCursor.call_count == 2


def test_tracking_stops_when_calibration_ends_even_if_wizard_is_open(app):
    app._tracking_state = "running"
    app._setup_started = True
    app.setup_window = MagicMock()
    app.calibration_window = None
    app._request_stop = MagicMock()
    app.cursor_clip = MagicMock()
    with patch("main.window_rect", return_value=(0, 0, 10, 10)):
        app._update_setup_state()
    app._request_stop.assert_called_once()


def test_hotkey_closes_setup_windows_and_stops_tracking(app):
    app.eye_window = MagicMock()
    app.setup_window = MagicMock()
    app._tracking_state = "running"
    app._request_stop = MagicMock()
    app.toggle_system = MagicMock()
    eye, wizard = app.eye_window, app.setup_window
    app._handle_ui_command("hotkey")
    eye.cancel.assert_called_once()
    wizard.finish.assert_called_once()
    app._request_stop.assert_called_once()
    app.toggle_system.assert_not_called()


def test_head_range_is_mapped_onto_the_setup_window_and_restored(app):
    app.tracker = MagicMock()
    app._tracking_state = "running"
    app.tutorial_window = MagicMock()
    app.cursor_clip = MagicMock()
    with patch("main.window_rect", return_value=(100, 50, 700, 450)):
        app._update_setup_state()
        app._update_setup_state()
    app.tracker.set_monitor.assert_called_once_with((100, 50, 600, 400))
    app.tutorial_window = None
    app._update_setup_state()
    assert app._setup_area is None
    assert app.tracker.set_monitor.call_count == 2  # restored from the saved settings
