"""Settings: camera, monitor, eye gestures, dwell click and system options."""

import logging

import customtkinter as ctk

from core import autostart
from core.hotkey import HOTKEY_LABEL
from core.i18n import t
from core.monitors import describe_monitor, list_monitors
from core.version import __version__
from ui.camera_picker import CameraPicker
from ui.icon import apply_icon

logger = logging.getLogger(__name__)


class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, master, app, on_close):
        super().__init__(master)
        self.app = app
        self._on_close = on_close
        self._closed = False
        self.title(t("settings_title"))
        self.geometry("560x720")
        self.minsize(420, 480)
        self.protocol("WM_DELETE_WINDOW", self.close)
        apply_icon(self)
        self._build()

    # --- helpers --------------------------------------------------------
    def _section(self, parent, key):
        ctk.CTkLabel(parent, text=t(key), font=("Arial", 16, "bold")).pack(
            anchor="w", padx=12, pady=(14, 4)
        )

    def _switch(self, parent, key, value, command):
        switch = ctk.CTkSwitch(parent, text=t(key), command=lambda: command(bool(switch.get())))
        if value:
            switch.select()
        switch.pack(anchor="w", padx=16, pady=4)
        return switch

    def _slider(self, parent, key, low, high, value, field, steps=None):
        label = ctk.CTkLabel(parent, text=t(key, value=value), anchor="w")
        label.pack(fill="x", padx=16, pady=(6, 0))

        def changed(raw):
            number = round(float(raw), 2)
            label.configure(text=t(key, value=number))
            self.app.update_settings(**{field: number})

        slider = ctk.CTkSlider(parent, from_=low, to=high, number_of_steps=steps, command=changed)
        slider.set(value)
        slider.pack(fill="x", padx=16, pady=(0, 4))
        return slider

    def _build(self):
        settings = self.app.app_settings
        body = ctk.CTkScrollableFrame(self)
        body.pack(fill="both", expand=True)
        self._body = body

        self._section(body, "sec_camera")
        CameraPicker(body, self.app).pack(fill="x", padx=16)
        ctk.CTkLabel(body, text=t("monitor_label"), anchor="w").pack(
            fill="x", padx=16, pady=(10, 2)
        )
        self._monitor_values = self._monitor_choices()
        self.monitor_menu = ctk.CTkOptionMenu(
            body, values=list(self._monitor_values), command=self._monitor_selected, width=260
        )
        current = next(
            (label for label, spec in self._monitor_values.items() if spec == settings.monitor),
            t("monitor_primary"),
        )
        self.monitor_menu.set(current)
        self.monitor_menu.pack(anchor="w", padx=16)

        self._section(body, "sec_gestures")
        self._switch(
            body,
            "eye_gestures",
            settings.eye_gestures,
            lambda value: self.app.update_settings(eye_gestures=value),
        )
        self._slider(
            body, "double_click_hold", 0.4, 2.0, settings.double_click_hold, "double_click_hold", 16
        )
        self._slider(
            body, "assistant_hold", 0.8, 4.0, settings.assistant_hold, "assistant_hold", 32
        )
        self._slider(body, "scroll_speed", 0.5, 4.0, settings.scroll_speed, "scroll_speed", 35)
        ctk.CTkButton(
            body, text=t("eye_calibration_button"), command=self.app.open_eye_calibration
        ).pack(anchor="w", padx=16, pady=(10, 2))
        self.threshold_label = ctk.CTkLabel(body, text="", anchor="w")
        self.threshold_label.pack(fill="x", padx=16)
        ctk.CTkButton(
            body, text=t("eye_threshold_reset"), command=self._reset_threshold, width=200
        ).pack(anchor="w", padx=16, pady=(2, 4))
        self.refresh_threshold()

        self._section(body, "sec_dwell")
        self._switch(
            body,
            "dwell_enabled",
            settings.dwell_enabled,
            lambda value: self.app.update_settings(dwell_enabled=value),
        )
        self._slider(body, "dwell_seconds", 0.5, 4.0, settings.dwell_seconds, "dwell_seconds", 35)
        self._slider(body, "dwell_radius", 8, 80, settings.dwell_radius, "dwell_radius", 72)

        self._section(body, "sec_system")
        self._switch(body, "autostart", autostart.is_enabled(), self._autostart_changed)
        self._switch(
            body,
            "close_to_tray",
            settings.close_to_tray,
            lambda value: self.app.update_settings(close_to_tray=value),
        )
        self.message = ctk.CTkLabel(body, text="", text_color="orange", anchor="w", wraplength=480)
        self.message.pack(fill="x", padx=16)
        if self.app.hotkey_registered():
            hotkey_text = t("hotkey_info", hotkey=HOTKEY_LABEL)
        else:
            hotkey_text = t("hotkey_failed", hotkey=HOTKEY_LABEL)
        ctk.CTkLabel(body, text=hotkey_text, anchor="w", wraplength=480, justify="left").pack(
            fill="x", padx=16, pady=(8, 2)
        )
        ctk.CTkButton(body, text=t("run_setup"), command=self.app.open_setup_wizard).pack(
            anchor="w", padx=16, pady=8
        )
        ctk.CTkLabel(body, text=t("version_info", version=__version__), anchor="w").pack(
            fill="x", padx=16, pady=(4, 8)
        )
        ctk.CTkButton(body, text=t("btn_close"), command=self.close).pack(pady=(4, 16))

    def _monitor_choices(self):
        choices = {t("monitor_primary"): "primary"}
        try:
            monitors = list_monitors()
        except Exception:
            logger.exception("Unable to list monitors")
            monitors = []
        if len(monitors) > 1:
            for number, monitor in enumerate(monitors, start=1):
                label = t("monitor_item", description=describe_monitor(number, monitor))
                choices[label] = str(number)
            choices[t("monitor_all")] = "all"
        return choices

    def _monitor_selected(self, label):
        spec = self._monitor_values.get(label)
        if spec is not None:
            self.app.update_settings(monitor=spec)

    def refresh_threshold(self):
        value = self.app.app_settings.blink_threshold
        key = "eye_threshold_auto" if value is None else "eye_threshold_value"
        self.threshold_label.configure(text=t(key, value=value or 0.0))

    def _reset_threshold(self):
        self.app.update_settings(blink_threshold=None)
        self.refresh_threshold()

    def _autostart_changed(self, enabled):
        if autostart.set_enabled(enabled):
            self.message.configure(text="")
        else:
            self.message.configure(text=t("autostart_failed"))

    def rebuild(self):
        """Redraw after a language switch."""
        self.title(t("settings_title"))
        self._body.destroy()
        self._build()

    def close(self):
        if self._closed:
            return
        self._closed = True
        self._on_close()
        try:
            self.destroy()
        except Exception:
            pass
