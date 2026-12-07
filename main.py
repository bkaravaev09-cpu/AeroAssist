import argparse
import logging
import queue
import threading
import time
import winsound
from dataclasses import replace

import customtkinter as ctk
import cv2

from core.app_settings import SettingsStore
from core.calibration import CalibrationManager, HeadSample
from core.calibration_wizard import CalibrationWizard
from core.camera import open_camera
from core.cursor_clip import CursorClip, window_rect
from core.cursor_controller import DEFAULT_CURSOR_SETTINGS
from core.cursor_profile import CursorProfileStore
from core.hotkey import GlobalHotkey
from core.i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGES,
    detect_system_language,
    get_language,
    language_code,
    language_name,
    set_language,
    t,
)
from core.logging_setup import setup_logging
from core.monitors import resolve_monitor
from core.on_screen_keyboard import OnScreenKeyboard
from core.single_instance import SingleInstance, show_already_running_message
from core.tray import TrayIcon
from core.vision_tracker import VisionTracker
from core.voice_assistant import PolishVoiceAssistant
from ui.calibration_window import CalibrationWindow
from ui.camera_preview import CameraPreview, LatestFrameBuffer, PreviewFrame
from ui.dwell_overlay import DwellOverlay
from ui.eye_calibration_window import EyeCalibrationWindow
from ui.icon import apply_icon
from ui.settings_window import SettingsWindow
from ui.setup_wizard import SetupWizard
from ui.tutorial_window import TutorialWindow

logger = logging.getLogger(__name__)


class AeroAssistApp(ctk.CTk):
    def __init__(self, start_minimized=False):
        super().__init__()
        self.settings_store = SettingsStore()
        self.app_settings = self.settings_store.load()
        set_language(self.app_settings.language or DEFAULT_LANGUAGE)
        self.title(t("app_title"))
        available_height = int(self.winfo_screenheight() / self._get_window_scaling()) - 80
        self.geometry(f"580x{max(480, min(780, available_height))}")
        self.minsize(360, 480)
        self.resizable(True, True)
        ctk.set_appearance_mode("dark")

        self.keyboard_window = None
        self.tracker = VisionTracker()
        self.assistant = PolishVoiceAssistant()
        self.assistant.set_language(get_language())
        self.assistant.set_keyboard_callback(self._keyboard_action_from_voice)
        self.calibration_manager = CalibrationManager()
        self.tracker.apply_calibration(self.calibration_manager.load())
        self.calibration_window = None
        self.stability_window = None
        self.eye_window = None
        self.tutorial_window = None
        self.cursor_clip = CursorClip()
        self._setup_started = False
        self._setup_area = None
        self.settings_window = None
        self.setup_window = None
        self.detected_cameras = []
        self._ui_commands = queue.Queue()
        self.cursor_profile_store = CursorProfileStore()
        self._apply_cursor_profile(self.cursor_profile_store.load())
        self._calibration_open = threading.Event()
        self._calibration_samples = LatestFrameBuffer()

        self._stop_event = threading.Event()
        self._stop_event.set()
        self._worker_events = queue.Queue()
        self._preview_frames = LatestFrameBuffer()
        self._session_id = 0
        self._tracking_state = "stopped"
        self._tracking_error = None
        self._worker_finished = False
        self.camera_thread = None
        self.assistant_thread = None
        self._closing = False
        self._closed = False
        self._assistant_lock = threading.Lock()
        self._content = None
        # Texts that change at runtime are kept as keys, so a language switch can
        # redraw them: (translation key, format values, literal text, color).
        self._status_spec = ("status_stopped", {}, None, "gray")
        self._calib_label_key = "calib_active" if self.calibration_manager.active else "calib_none"
        self.protocol("WM_DELETE_WINDOW", self._on_window_close)
        apply_icon(self)

        self._build_ui()
        self._apply_runtime_settings()
        self.dwell_overlay = DwellOverlay(self)
        self.hotkey = GlobalHotkey(lambda: self._ui_commands.put("hotkey"))
        self.hotkey.start()
        self.tray = TrayIcon(self._ui_commands.put, lambda: self._tracking_state != "stopped")
        self.tray.start()
        if start_minimized and self.tray.active:
            self.withdraw()
        self.after(50, self._poll_worker_events)
        if not self.app_settings.first_run_done:
            self.after(600, self.open_setup_wizard)

    # --- application settings --------------------------------------------
    def _apply_runtime_settings(self):
        """Push saved settings into the tracker (also used after every change)."""
        cfg = self.app_settings
        try:
            monitor = resolve_monitor(cfg.monitor)
            self.tracker.set_monitor(monitor.rect)
            self.cursor_monitor = monitor
        except Exception:
            logger.exception("Unable to apply the monitor setting")
        self.tracker.set_blink_threshold(cfg.blink_threshold)
        self.tracker.configure_gestures(
            enabled=cfg.eye_gestures,
            double_click_hold=cfg.double_click_hold,
            assistant_hold=cfg.assistant_hold,
            scroll_speed=cfg.scroll_speed,
        )
        self.tracker.configure_dwell(
            enabled=cfg.dwell_enabled, seconds=cfg.dwell_seconds, radius=cfg.dwell_radius
        )

    def update_settings(self, **changes):
        try:
            self.app_settings = replace(self.app_settings, **changes)
        except (TypeError, ValueError):
            logger.warning("Rejected settings %s", changes, exc_info=True)
            return
        self._save_settings()
        self._apply_runtime_settings()
        if "monitor" in changes and self._keyboard_is_open():
            self.keyboard_window.destroy()
            self.keyboard_window = None

    def tracking_active(self):
        return self._tracking_state != "stopped"

    def hotkey_registered(self):
        return bool(getattr(self, "hotkey", None) and self.hotkey.registered)

    def open_settings(self):
        if self.settings_window is not None:
            self.settings_window.lift()
            return
        self.settings_window = SettingsWindow(self, self, self._settings_closed)

    def _settings_closed(self):
        self.settings_window = None

    def open_setup_wizard(self, page=0):
        if self.setup_window is not None:
            self.setup_window.lift()
            return
        self.setup_window = SetupWizard(self, self, self._setup_closed, page=page)

    def _setup_closed(self):
        self.setup_window = None
        if not self.app_settings.first_run_done:
            self.update_settings(first_run_done=True)

    # --- setup flow: confinement and automatic stop --------------------------
    def _start_for_setup(self):
        """Start tracking for a setup window; it is stopped again when setup ends."""
        if self._tracking_state == "stopped":
            self.toggle_system()
            self._setup_started = True

    def _setup_windows(self):
        """Open setup windows, the one the user is working in first."""
        windows = (
            self.calibration_window,
            self.stability_window,
            self.eye_window,
            self.tutorial_window,
            self.setup_window,
        )
        return [window for window in windows if window is not None]

    def _update_setup_state(self):
        windows = self._setup_windows()
        tracking = self._tracking_state in ("starting", "running")
        if self._closing or not windows or not tracking:
            self.cursor_clip.release()
            self._restore_cursor_area()
        else:
            for window in windows:
                rect = window_rect(window)
                if rect is not None:
                    # The head cursor must not wander off while setting up: it is
                    # confined to the window and the head range is mapped onto it,
                    # so the whole window is reachable (not just its edges).
                    self.cursor_clip.confine(rect)
                    self._map_cursor_to(rect)
                    break
        # Looking up/down narrows the eyes: a "blink" would pause tracking or
        # scroll mid-calibration. Dangerous gestures stay off while calibrating.
        if not self.tutorial_window:
            self.tracker.practice_mode = bool(
                self.calibration_window or self.stability_window or self.eye_window
            )
        # The wizard pages themselves need no camera: stop as soon as the last
        # window that does (calibration, eye test, tutorial) is gone.
        needs_tracking = (
            self.calibration_window
            or self.stability_window
            or self.eye_window
            or self.tutorial_window
        )
        if self._setup_started and not needs_tracking:
            self._setup_started = False
            if tracking:
                self._request_stop()

    def _close_setup_windows(self):
        for window in (
            self.calibration_window,
            self.stability_window,
            self.eye_window,
            self.tutorial_window,
        ):
            if window is not None:
                window.cancel()
        if self.setup_window is not None:
            self.setup_window.finish()

    def _map_cursor_to(self, rect):
        left, top, right, bottom = rect
        area = (left, top, right - left, bottom - top)
        if area != self._setup_area:
            self._setup_area = area
            self.tracker.set_monitor(area)

    def _restore_cursor_area(self):
        if self._setup_area is not None:
            self._setup_area = None
            self._apply_runtime_settings()

    def open_tutorial(self):
        if self._closing or self._lift_open_calibration_window():
            return
        self.tutorial_window = TutorialWindow(
            self,
            on_begin=self._begin_tutorial,
            get_events=self.tracker.take_gesture_events,
            get_head=self.tracker.get_head_position,
            on_practice=self._set_practice_mode,
            on_close=self._end_tutorial,
        )

    def _begin_tutorial(self):
        if self._closing or self._tracking_state == "stopping":
            return False
        self._start_for_setup()
        return self._tracking_state in ("starting", "running")

    def _set_practice_mode(self, enabled):
        self.tracker.practice_mode = bool(enabled)

    def _end_tutorial(self):
        self.tutorial_window = None
        self.tracker.practice_mode = False
        self._refresh_helper_windows()

    # --- eye calibration -----------------------------------------------------
    def open_eye_calibration(self):
        if self._closing or self._lift_open_calibration_window():
            return
        self._calibration_open.set()
        self._calibration_samples.clear()
        self.eye_window = EyeCalibrationWindow(
            self,
            on_begin=self._begin_stability_test,
            on_collect=self.tracker.set_calibration_collecting,
            on_save=self._save_eye_threshold,
            on_close=self._end_eye_calibration,
        )

    def _save_eye_threshold(self, threshold):
        self.update_settings(blink_threshold=round(float(threshold), 4))
        if self.settings_window is not None:
            self.settings_window.refresh_threshold()

    def _end_eye_calibration(self):
        self.eye_window = None
        self._calibration_open.clear()
        self._calibration_samples.clear()
        self.tracker.set_calibration_collecting(False)
        self._refresh_helper_windows()

    def _refresh_helper_windows(self):
        if self.setup_window is not None:
            self.setup_window.refresh()
        if self.settings_window is not None:
            self.settings_window.refresh_threshold()

    # --- tray, hotkey and window visibility ----------------------------------
    def show_window(self):
        self.deiconify()
        self.lift()
        try:
            self.focus_force()
        except Exception:
            pass

    def _on_window_close(self):
        if self.app_settings.close_to_tray and self.tray.active and not self._closing:
            self.withdraw()
        else:
            self.close()

    def _handle_ui_command(self, command):
        if command == "show":
            self.show_window()
        elif command == "hotkey" and self._setup_windows():
            # Emergency exit from setup: close every setup window and stop tracking.
            self._close_setup_windows()
            if self._tracking_state in ("starting", "running"):
                self._request_stop()
        elif command in ("toggle", "hotkey"):
            self.toggle_system()
            if command == "hotkey":
                try:
                    winsound.Beep(900 if self._tracking_state == "starting" else 500, 150)
                except Exception:
                    logger.debug("Hotkey sound unavailable", exc_info=True)
        elif command == "voice":
            self._start_assistant()
        elif command == "keyboard":
            self.open_keyboard_ui()
        elif command == "exit":
            self.close()

    def _poll_ui_commands(self):
        for _ in range(20):
            try:
                self._handle_ui_command(self._ui_commands.get_nowait())
            except queue.Empty:
                break
            except Exception:
                logger.exception("UI command failed")
        self.dwell_overlay.update(self.tracker.get_dwell_ring() if not self._closing else None)

    # --- runtime texts -------------------------------------------------
    def _set_status(self, key=None, color="gray", *, text=None, **values):
        self._status_spec = (key, values, text, color)
        self._render_status()

    def _render_status(self):
        key, values, text, color = self._status_spec
        self.label_status.configure(text=t(key, **values) if key else text, text_color=color)

    def _set_calibration_label(self, key):
        self._calib_label_key = key
        self.label_calibration.configure(text=t(key))

    def _restore_ui_state(self):
        """Redraw state-dependent widgets after (re)building the interface."""
        state = self._tracking_state
        if state == "stopping":
            self.btn_toggle.configure(text=t("stopping_button"), state="disabled")
        elif state in ("starting", "running"):
            self.btn_toggle.configure(text=t("stop_tracking"))
            if state == "running":
                self.btn_toggle.configure(fg_color="#C0392B", hover_color="#962D22")
        if state == "starting":
            self.preview.reset(t("camera_starting"))
        elif state not in ("running", "stopping"):
            self.preview.reset(self._tracking_error or t("camera_inactive"))
        self._render_status()
        self.label_calibration.configure(text=t(self._calib_label_key))

    def _build_ui(self):
        content = ctk.CTkScrollableFrame(self)
        content.pack(fill="both", expand=True)
        self._content = content

        language_bar = ctk.CTkFrame(content, fg_color="transparent")
        language_bar.pack(fill="x", padx=12, pady=(8, 0))
        ctk.CTkLabel(language_bar, text=t("language_label")).pack(side="left")
        self.language_menu = ctk.CTkOptionMenu(
            language_bar, values=list(LANGUAGES.values()), command=self.change_language, width=150
        )
        self.language_menu.set(language_name(get_language()))
        self.language_menu.pack(side="right")

        self.label_title = ctk.CTkLabel(
            content, text="AeroAssist System", font=("Arial", 22, "bold")
        )
        self.label_title.pack(pady=12)
        self.preview = CameraPreview(content)
        self.preview.pack(padx=12, pady=(0, 8), fill="x")

        self.btn_toggle = ctk.CTkButton(
            content,
            text=t("start_tracking"),
            command=self.toggle_system,
            height=45,
            font=("Arial", 14, "bold"),
        )
        self.btn_toggle.pack(pady=10, padx=40, fill="x")

        self.btn_keyboard = ctk.CTkButton(
            content,
            text=t("keyboard_button"),
            command=self.toggle_keyboard_ui,
            height=38,
            fg_color="#2e4053",
            hover_color="#34495e",
            font=("Arial", 13, "bold"),
        )
        self.btn_keyboard.pack(pady=5, padx=40, fill="x")
        ctk.CTkButton(
            content, text=t("settings_button"), command=self.open_settings, height=34
        ).pack(pady=5, padx=40, fill="x")
        ctk.CTkButton(
            content, text=t("tutorial_button"), command=self.open_tutorial, height=34
        ).pack(pady=5, padx=40, fill="x")

        self.label_status = ctk.CTkLabel(
            content,
            text=t("status_stopped"),
            text_color="gray",
            font=("Arial", 13),
            wraplength=300,
        )
        self.label_status.pack(pady=5)

        self.label_sens = ctk.CTkLabel(content, text=t("sensitivity"))
        self.label_sens.pack(pady=(15, 0))

        self.slider_sens = ctk.CTkSlider(
            content, from_=1.0, to=3.0, command=self.change_sensitivity
        )
        settings = self.tracker.cursor_controller.settings
        self.slider_sens.set(settings.sensitivity)
        self.slider_sens.pack(pady=8, padx=40, fill="x")

        ctk.CTkLabel(content, text=t("smoothing")).pack(pady=(8, 0))
        self.slider_smoothing = ctk.CTkSlider(
            content, from_=0.0, to=0.95, command=self.change_smoothing
        )
        self.slider_smoothing.set(settings.smoothing)
        self.slider_smoothing.pack(pady=8, padx=40, fill="x")
        ctk.CTkLabel(content, text=t("dead_zone")).pack(pady=(8, 0))
        self.slider_dead_zone = ctk.CTkSlider(
            content, from_=0.0, to=10.0, command=self.change_dead_zone
        )
        self.slider_dead_zone.set(settings.dead_zone)
        self.slider_dead_zone.pack(pady=8, padx=40, fill="x")
        ctk.CTkButton(content, text=t("reset_cursor"), command=self.reset_cursor_settings).pack(
            pady=8, padx=40, fill="x"
        )

        self.info_box = ctk.CTkTextbox(content, height=360, wrap="word")
        self.info_box.pack(pady=15, padx=30, fill="x")
        # Keep the voice section in sync with the phrases in core/voice_assistant.py.
        self.info_box.insert("0.0", t("help_text"))
        self.info_box.configure(state="disabled")

        ctk.CTkLabel(content, text=t("calib_title"), font=("Arial", 16, "bold")).pack(pady=(12, 4))
        self.label_calibration = ctk.CTkLabel(content, text=t(self._calib_label_key))
        self.label_calibration.pack(pady=4)
        ctk.CTkButton(content, text=t("calib_start"), command=self.open_calibration).pack(pady=4)
        ctk.CTkButton(content, text=t("calib_repeat"), command=self.open_calibration).pack(pady=4)
        ctk.CTkButton(
            content,
            text=t("stability_button"),
            command=self.open_stability_test,
            fg_color="#27ae60",
            hover_color="#2ecc71",
        ).pack(pady=4)
        ctk.CTkButton(
            content, text=t("restore_default"), command=self.restore_default_calibration
        ).pack(pady=(4, 16))
        self._restore_ui_state()

    # --- interface language ---------------------------------------------
    def change_language(self, display_name):
        code = language_code(display_name)
        if code is None or code == get_language():
            return
        # Rebuilding destroys the menu that is running this callback: defer it.
        self.after(0, lambda: self._apply_language(code))

    def _apply_language(self, code):
        if self._closing or code == get_language():
            return
        # Open wizards hold already translated texts; close them before switching.
        for window in (
            self.calibration_window,
            self.stability_window,
            self.eye_window,
            self.tutorial_window,
        ):
            if window is not None:
                window.cancel()
        wizard_page = None
        if self.setup_window is not None:
            wizard_page = self.setup_window.page
            self.setup_window.finish()
        set_language(code)
        self.assistant.set_language(code)
        self.app_settings = replace(self.app_settings, language=code)
        self._save_settings()
        self.title(t("app_title"))
        self._retranslate_tray()
        if self._content is not None:
            self._content.destroy()
        self._build_ui()
        if self._keyboard_is_open():
            self.keyboard_window.set_layout(code.upper())
            self.keyboard_window.retranslate()
        if self.settings_window is not None:
            self.settings_window.rebuild()
        if wizard_page is not None:
            self.open_setup_wizard(page=wizard_page)

    def _retranslate_tray(self):
        icon = getattr(self.tray, "_icon", None)
        if icon is not None:
            try:
                icon.update_menu()
            except Exception:
                logger.debug("Tray menu refresh failed", exc_info=True)

    def _save_settings(self):
        try:
            self.settings_store.save(self.app_settings)
        except OSError:
            logger.exception("Unable to save application settings")

    # --- on-screen keyboard ---------------------------------------------
    def _keyboard_is_open(self):
        try:
            return self.keyboard_window is not None and bool(self.keyboard_window.winfo_exists())
        except Exception:
            return False

    def _create_keyboard(self):
        self.keyboard_window = OnScreenKeyboard(
            self,
            layout=get_language().upper(),
            position=self.app_settings.keyboard_position,
            on_moved=self._keyboard_moved,
        )

    def _keyboard_moved(self, x, y):
        """Remember where the user put the keyboard for the next start."""
        try:
            self.app_settings = replace(self.app_settings, keyboard_x=int(x), keyboard_y=int(y))
        except ValueError:
            return
        self._save_settings()

    def open_keyboard_ui(self):
        """Open the keyboard, or just bring it to front if it is already open."""
        if self._keyboard_is_open():
            try:
                self.keyboard_window.lift()
            except Exception:
                pass
        else:
            self._create_keyboard()

    def toggle_keyboard_ui(self):
        if not self._keyboard_is_open():
            self._create_keyboard()
        else:
            try:
                self.keyboard_window.destroy()
            except Exception:
                pass
            self.keyboard_window = None

    def _lift_open_calibration_window(self):
        for window in (
            self.calibration_window,
            self.stability_window,
            self.eye_window,
            self.tutorial_window,
        ):
            if window is not None:
                window.lift()
                return True
        return False

    def open_calibration(self):
        if self._closing or self._lift_open_calibration_window():
            return
        self._calibration_open.set()
        self.calibration_window = CalibrationWindow(
            self,
            self.calibration_manager,
            on_begin=self._begin_calibration,
            on_preview=self._preview_calibration,
            on_save=self._save_calibration,
            on_cancel=self._cancel_calibration,
            on_reset=self._restore_calibration,
            on_collect=self.tracker.set_calibration_collecting,
        )

    def _begin_calibration(self):
        if self._closing or self._tracking_state == "stopping":
            return False
        self.tracker.apply_calibration(self.calibration_manager.active)
        # Freezing is owned by the wizard (on_collect); unfreezing here would let
        # the cursor jump between hands-free points.
        self._calibration_samples.clear()
        self._start_for_setup()
        return self._tracking_state in ("starting", "running")

    def _preview_calibration(self, parameters):
        self.tracker.apply_calibration(parameters)
        self.tracker.set_calibration_collecting(False)
        self._set_calibration_label("calib_preview" if parameters else "calib_none")

    def _end_calibration(self):
        self.calibration_manager.begin()
        self._calibration_open.clear()
        self._calibration_samples.clear()
        self.tracker.set_calibration_collecting(False)
        self.tracker.apply_calibration(self.calibration_manager.active)
        self.calibration_window = None
        self._set_calibration_label(
            "calib_active" if self.calibration_manager.active else "calib_none"
        )

    def _cancel_calibration(self):
        self._end_calibration()

    def _save_calibration(self, parameters):
        self.calibration_manager.save(parameters)
        self._drop_profile_sensitivity()
        self._end_calibration()
        self._set_calibration_label("calib_saved")

    def _restore_calibration(self):
        try:
            self.calibration_manager.restore_defaults()
        except OSError:
            logger.exception("Unable to remove saved calibration")
            self._set_calibration_label("calib_restore_failed")
            return False
        self._end_calibration()
        return True

    def restore_default_calibration(self):
        if self.calibration_window is not None:
            self.calibration_window.cancel()
        if self.stability_window is not None:
            self.stability_window.cancel()
        self.reset_cursor_settings()
        return self._restore_calibration()

    # --- Stability test (cursor smoothing / dead zone) ---
    def _apply_cursor_profile(self, profile):
        if profile is None:
            return
        changes = profile.cursor_changes()
        if self.calibration_manager.active is not None:
            # A five-point mapping already spans the screen; extra gain would overshoot.
            changes.pop("sensitivity", None)
        try:
            self.tracker.configure_cursor(**changes)
        except ValueError:
            logger.warning("Ignoring invalid cursor profile", exc_info=True)

    def _sync_cursor_sliders(self):
        settings = self.tracker.cursor_controller.settings
        self.slider_sens.set(settings.sensitivity)
        self.slider_smoothing.set(settings.smoothing)
        self.slider_dead_zone.set(settings.dead_zone)

    def _drop_profile_sensitivity(self):
        """Sensitivity tuned for uncalibrated mode must not scale a five-point mapping."""
        profile = self.cursor_profile_store.load()
        if profile is None or profile.sensitivity is None:
            return
        try:
            self.cursor_profile_store.save(replace(profile, sensitivity=None))
        except OSError:
            logger.exception("Unable to update cursor profile")
        self.tracker.configure_cursor(sensitivity=DEFAULT_CURSOR_SETTINGS.sensitivity)
        self.slider_sens.set(DEFAULT_CURSOR_SETTINGS.sensitivity)

    def open_stability_test(self):
        if self._closing or self._lift_open_calibration_window():
            return
        self._calibration_open.set()
        self._calibration_samples.clear()
        self.stability_window = CalibrationWizard(
            self,
            calibrated=self.calibration_manager.active is not None,
            on_begin=self._begin_stability_test,
            on_finish=self._finish_stability_test,
            on_close=self._end_stability_test,
        )

    def _begin_stability_test(self):
        if self._closing or self._tracking_state == "stopping":
            return False
        # Freeze cursor movement while measuring; eye gestures stay active.
        self.tracker.set_calibration_collecting(True)
        self._start_for_setup()
        return self._tracking_state in ("starting", "running")

    def _finish_stability_test(self, profile, center):
        self._apply_cursor_profile(profile)
        if center is not None:
            self.tracker.center_x, self.tracker.center_y = center
        saved = ""
        try:
            self.cursor_profile_store.save(profile)
        except OSError:
            logger.exception("Unable to save cursor profile")
            saved = t("not_saved")
        self._sync_cursor_sliders()
        settings = self.tracker.cursor_controller.settings
        self._set_status(
            "stability_done",
            "green",
            saved=saved,
            sensitivity=settings.sensitivity,
            smoothing=settings.smoothing,
            dead_zone=settings.dead_zone,
        )

    def _end_stability_test(self):
        self.stability_window = None
        self._calibration_open.clear()
        self._calibration_samples.clear()
        self.tracker.set_calibration_collecting(False)

    def change_sensitivity(self, val):
        self.tracker.sensitivity = float(val)

    def change_smoothing(self, val):
        self.tracker.configure_cursor(smoothing=float(val))

    def change_dead_zone(self, val):
        self.tracker.configure_cursor(dead_zone=float(val))

    def reset_cursor_settings(self):
        defaults = DEFAULT_CURSOR_SETTINGS
        self.tracker.configure_cursor(
            sensitivity=defaults.sensitivity,
            smoothing=defaults.smoothing,
            dead_zone=defaults.dead_zone,
        )
        self.slider_sens.set(defaults.sensitivity)
        self.slider_smoothing.set(defaults.smoothing)
        self.slider_dead_zone.set(defaults.dead_zone)
        try:
            self.cursor_profile_store.clear()
        except OSError:
            logger.exception("Unable to remove cursor profile")

    def trigger_assistant(self):
        """Called by the camera worker; never call Tk from this boundary."""
        self._worker_events.put((self._session_id, "assistant", None))

    def _start_assistant(self):
        if self._closing or not self._assistant_lock.acquire(blocking=False):
            return
        try:
            self.assistant_thread = threading.Thread(target=self._run_assistant, daemon=True)
            self.assistant_thread.start()
        except Exception:
            self._assistant_lock.release()
            logger.exception("Unable to start voice assistant worker")
            self._set_status("voice_start_failed", "orange")

    def _run_assistant(self):
        try:
            try:
                winsound.Beep(1200, 200)
            except Exception:
                logger.debug("Voice notification sound unavailable", exc_info=True)
            self.assistant.listen_and_execute()
        except Exception:
            logger.exception("Voice assistant failed")
            self._worker_events.put((self._session_id, "voice_error", None))
        finally:
            self._assistant_lock.release()

    def pause_tracking_from_gesture(self):
        """Stop immediately; queue the visual update for the GUI thread."""
        self._stop_event.set()
        self._worker_events.put((self._session_id, "paused", None))
        try:
            winsound.Beep(700, 250)
        except Exception:
            logger.debug("Pause notification sound unavailable", exc_info=True)

    def _set_stopped_state(self):
        self._preview_frames.clear()
        self.preview.reset(self._tracking_error or t("camera_inactive"))
        self._tracking_state = "stopped"
        self.btn_toggle.configure(
            text=t("start_tracking"),
            state="normal",
            fg_color=["#3a7ebf", "#1f538d"],
            hover_color=["#325882", "#14375e"],
        )
        if self._tracking_error:
            self._set_status(text=self._tracking_error, color="orange")
        else:
            self._set_status("status_paused", "orange")

    def _request_stop(self):
        self._stop_event.set()
        self._preview_frames.clear()
        self.preview.reset()
        self._tracking_state = "stopping"
        self.btn_toggle.configure(text=t("stopping_button"), state="disabled")
        self._set_status("status_stopping", "orange")

    def toggle_system(self):
        # This method and all lifecycle state transitions run on the GUI thread.
        if self._closing:
            return
        self._setup_started = False  # a manual start/stop takes over from setup
        if self._tracking_state in ("starting", "running"):
            self._request_stop()
            return
        if self._tracking_state == "stopping" or self.camera_thread is not None:
            return
        self._session_id += 1
        self._preview_frames.clear()
        self.preview.reset(t("camera_starting"))
        self._stop_event = threading.Event()
        self._tracking_error = None
        self._worker_finished = False
        self._tracking_state = "starting"
        self.btn_toggle.configure(text=t("stop_tracking"), state="normal")
        self._set_status("status_starting", "orange")
        try:
            self.camera_thread = threading.Thread(
                target=self._worker_loop, args=(self._session_id, self._stop_event), daemon=True
            )
            self.camera_thread.start()
        except Exception:
            logger.exception("Unable to start camera worker")
            self.camera_thread = None
            self._stop_event.set()
            self._tracking_error = t("thread_failed")
            self._set_stopped_state()

    @staticmethod
    def _release_camera(cap):
        try:
            cap.release()
        except Exception:
            logger.exception("Camera release failed")

    def _worker_loop(self, session_id, stop_event):
        # Only this worker opens, reads, processes, and releases its capture.
        cap = None
        error_message = t("camera_open_failed")
        try:
            self.tracker.reset_cursor()
            cap = open_camera(self.app_settings.camera_index, stop_event)
            if cap is None or stop_event.is_set():
                return
            self._worker_events.put((session_id, "started", None))
            failures = 0
            last_preview = 0.0
            fps_started = time.monotonic()
            frame_count = 0
            fps = 0.0
            while not stop_event.is_set():
                error_message = t("camera_lost")
                ret, frame = cap.read()
                if stop_event.is_set():
                    break
                if not ret or frame is None:
                    failures += 1
                    if failures >= 3:
                        raise RuntimeError("Three consecutive camera frame read failures")
                    stop_event.wait(0.05)
                    continue
                failures = 0
                error_message = t("processing_error")
                frame = cv2.flip(frame, 1)
                self.tracker.process_frame(
                    frame,
                    on_assistant_trigger=self.trigger_assistant,
                    on_shutdown_trigger=self.pause_tracking_from_gesture,
                )
                frame_count += 1
                now = time.monotonic()
                if self._calibration_open.is_set():
                    self._calibration_samples.publish(
                        HeadSample(
                            session_id,
                            self.tracker.get_head_position(),
                            now,
                            self.tracker.get_ear(),
                        )
                    )
                elapsed = now - fps_started
                if elapsed >= 0.5:
                    fps = frame_count / elapsed
                    fps_started, frame_count = now, 0
                if not stop_event.is_set() and now - last_preview >= 1 / 15:
                    last_preview = now
                    try:
                        self._publish_preview(session_id, frame, fps, now)
                    except Exception:
                        # Preview failures must not disable gesture recognition.
                        logger.exception("Unable to prepare preview frame")
        except Exception:
            logger.exception("Camera session %s failed", session_id)
            if not stop_event.is_set():
                self._worker_events.put((session_id, "error", error_message))
        finally:
            if cap is not None:
                self._release_camera(cap)
            try:
                self.tracker.reset_cursor()
            except Exception:
                logger.exception("Unable to reset cursor after tracking")
            stop_event.set()
            self._worker_events.put((session_id, "stopped", None))

    def _publish_preview(self, session_id, frame, fps, captured_at):
        height, width = frame.shape[:2]
        scale = min(1.0, 640 / width, 360 / height)
        small = cv2.resize(frame, (max(1, int(width * scale)), max(1, int(height * scale))))
        self._preview_frames.publish(
            PreviewFrame(session_id, small, self.tracker.get_preview_landmarks(), fps, captured_at)
        )

    def _keyboard_action_from_voice(self, action, *args):
        """Safe callback from voice thread to execute keyboard actions on GUI thread."""

        def run_action():
            if action == "open":
                self.open_keyboard_ui()
            elif action == "toggle":
                self.toggle_keyboard_ui()
            elif action == "close":
                if hasattr(self, "keyboard_window") and self.keyboard_window is not None:
                    try:
                        if self.keyboard_window.winfo_exists():
                            self.keyboard_window.destroy()
                    except Exception:
                        pass
                    self.keyboard_window = None
            elif action == "language":
                if hasattr(self, "keyboard_window") and self.keyboard_window is not None:
                    try:
                        self.keyboard_window.toggle_language()
                    except Exception:
                        pass

        self.after(0, run_action)

    def _poll_worker_events(self):
        """Tk schedules this poll; workers use Queue.put and never Tk.after."""
        if self._closed:
            return
        for _ in range(100):
            try:
                session_id, kind, message = self._worker_events.get_nowait()
            except queue.Empty:
                break
            if session_id != self._session_id:
                continue
            if kind == "stopped":
                self._worker_finished = True
            if self._closing:
                continue
            if kind == "started" and not self._stop_event.is_set():
                self._tracking_state = "running"
                self.btn_toggle.configure(fg_color="#C0392B", hover_color="#962D22")
                self._set_status("status_active", "#2ECC71")
            elif kind == "paused":
                self._request_stop()
            elif kind == "error":
                self._tracking_error = message
                self._preview_frames.clear()
                self.preview.reset(message)
                self._set_status(text=message, color="orange")
            elif kind == "assistant" and not self._stop_event.is_set():
                self._start_assistant()
            elif kind == "voice_error":
                self._set_status("voice_error", "orange")
        # The completion event can arrive just before Thread.run returns.
        # Retain the worker reference until both conditions are true.
        if (
            self._worker_finished
            and self.camera_thread is not None
            and not self.camera_thread.is_alive()
        ):
            self.camera_thread = None
            self._worker_finished = False
            if not self._closing:
                self._set_stopped_state()
        if self._closing:
            self._finish_close()
        active_window = self.calibration_window or self.stability_window or self.eye_window
        if not self._closing:
            self._poll_ui_commands()
        self._update_setup_state()
        if active_window is not None and not self._closing:
            sample = self._calibration_samples.take()
            if self._stop_event.is_set():
                active_window.tracking_unavailable(self._tracking_error or t("tracking_paused"))
            elif (
                sample is not None
                and sample.session_id == self._session_id
                and time.monotonic() - sample.captured_at <= 1
            ):
                active_window.receive_sample(sample)
        if not self._closing:
            packet = self._preview_frames.take()
            if (
                packet is not None
                and packet.session_id == self._session_id
                and not self._stop_event.is_set()
                and time.monotonic() - packet.captured_at <= 1.0
            ):
                try:
                    self.preview.show_frame(packet)
                except Exception:
                    logger.exception("Unable to display preview frame")
                    self.preview.reset(t("preview_failed"))
            self.preview.expire()
        if not self._closed:
            self.after(50, self._poll_worker_events)

    def close(self):
        if self._closing:
            return
        if self.calibration_window is not None:
            self.calibration_window.cancel()
        if self.stability_window is not None:
            self.stability_window.cancel()
        if self.eye_window is not None:
            self.eye_window.cancel()
        if self.tutorial_window is not None:
            self.tutorial_window.cancel()
        self.cursor_clip.release()
        for window in (self.settings_window, self.setup_window):
            if window is not None:
                (getattr(window, "close", None) or window.finish)()
        self._closing = True
        if (
            hasattr(self, "keyboard_window")
            and self.keyboard_window
            and self.keyboard_window.winfo_exists()
        ):
            try:
                self.keyboard_window.destroy()
            except Exception:
                pass
        self._request_stop()
        self._finish_close()

    def _finish_close(self):
        # Safe keyboard cleanup before destroying main window
        if hasattr(self, "keyboard_window") and self.keyboard_window is not None:
            try:
                if (
                    hasattr(self.keyboard_window, "winfo_exists")
                    and self.keyboard_window.winfo_exists()
                ):
                    self.keyboard_window.destroy()
            except Exception:
                pass
            self.keyboard_window = None
        if self._closed:
            return
        workers = (self.camera_thread, self.assistant_thread)
        if any(worker is not None and worker.is_alive() for worker in workers):
            return
        self._closed = True
        self.hotkey.stop()
        self.tray.stop()
        self.dwell_overlay.destroy()
        self._preview_frames.clear()
        self.preview.reset()
        try:
            self.tracker.face_mesh.close()
        except Exception:
            logger.exception("FaceMesh cleanup failed")
        finally:
            self.destroy()


def parse_args(argv=None):
    parser = argparse.ArgumentParser(prog="AeroAssist")
    parser.add_argument("--minimized", action="store_true", help="start in the tray")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    setup_logging()
    instance = SingleInstance()
    if not instance.acquire():
        # Settings may not exist yet; the message follows the system language.
        set_language(SettingsStore().load().language or detect_system_language())
        show_already_running_message(t("already_running"))
        return 1
    try:
        # First run: start in the Windows display language (Polish if unsupported).
        store = SettingsStore()
        settings = store.load()
        if settings.language is None:
            try:
                store.save(replace(settings, language=detect_system_language()))
            except OSError:
                logger.exception("Unable to store the initial language")
        logger.info("Starting AeroAssist")
        app = AeroAssistApp(start_minimized=args.minimized)
        app.mainloop()
    finally:
        instance.release()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
