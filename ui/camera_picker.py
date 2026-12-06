"""Camera chooser shared by the settings window and the setup wizard."""

import customtkinter as ctk

from core.camera import CameraProbe
from core.i18n import t


class CameraPicker(ctk.CTkFrame):
    """Drop-down of camera numbers plus a "detect" button (probing runs off the GUI thread)."""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self._probe = None
        self._closed = False
        self._labels = {}
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x")
        self.menu = ctk.CTkOptionMenu(row, values=["-"], command=self._selected, width=150)
        self.menu.pack(side="left")
        self.detect_button = ctk.CTkButton(
            row, text=t("camera_detect"), command=self.detect, width=140
        )
        self.detect_button.pack(side="left", padx=8)
        self.status = ctk.CTkLabel(self, text="", wraplength=420, justify="left", anchor="w")
        self.status.pack(fill="x", pady=(4, 0))
        self.refresh_values()

    def _indices(self):
        found = set(self.app.detected_cameras or [])
        found.add(self.app.app_settings.camera_index)
        return sorted(found)

    def refresh_values(self):
        self._labels = {t("camera_item", index=i): i for i in self._indices()}
        self.menu.configure(values=list(self._labels))
        current = t("camera_item", index=self.app.app_settings.camera_index)
        self.menu.set(current)

    def _selected(self, label):
        index = self._labels.get(label)
        if index is None:
            return
        self.app.update_settings(camera_index=index)
        if self.app.tracking_active():
            self.status.configure(text=t("camera_restart_hint"))

    def detect(self):
        if self.app.tracking_active():
            self.status.configure(text=t("camera_stop_first"))
            return
        self.status.configure(text=t("camera_detecting"))
        self.detect_button.configure(state="disabled")
        self._probe = CameraProbe().start()
        self.after(200, self._poll)

    def _poll(self):
        if self._closed:
            return
        if not self._probe.done.is_set():
            self.after(200, self._poll)
            return
        found = self._probe.result or []
        self.app.detected_cameras = found
        self.detect_button.configure(state="normal")
        self.refresh_values()
        self.status.configure(text="" if found else t("camera_none_found"))

    def destroy(self):
        self._closed = True
        super().destroy()
