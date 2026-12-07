"""First-run wizard: language, camera, eye calibration and cursor calibration."""

import customtkinter as ctk

from core.hotkey import HOTKEY_LABEL
from core.i18n import LANGUAGES, get_language, language_code, language_name, t
from ui.camera_picker import CameraPicker
from ui.icon import apply_icon

PAGES = ("welcome", "camera", "eyes", "cursor", "tutorial", "done")


class SetupWizard(ctk.CTkToplevel):
    def __init__(self, master, app, on_close, page=0):
        super().__init__(master)
        self.app = app
        self._on_close = on_close
        self.page = page
        self._closed = False
        self.title(t("wiz_title"))
        self.geometry("560x430")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.finish)
        self.bind("<Escape>", lambda event: self.finish())
        apply_icon(self)
        self._content = None
        self._render()

    def _render(self):
        if self._content is not None:
            self._content.destroy()
        self.title(t("wiz_title"))
        name = PAGES[self.page]
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=16)
        self._content = frame
        ctk.CTkLabel(
            frame, text=t("wiz_step", number=self.page + 1, total=len(PAGES)), text_color="gray"
        ).pack(anchor="w")
        ctk.CTkLabel(frame, text=t(f"wiz_{name}_title"), font=("Arial", 22, "bold")).pack(
            anchor="w", pady=(4, 8)
        )
        text = t("wiz_done_text", hotkey=HOTKEY_LABEL) if name == "done" else t(f"wiz_{name}_text")
        ctk.CTkLabel(frame, text=text, wraplength=500, justify="left", anchor="w").pack(
            fill="x", pady=(0, 12)
        )
        self.status = ctk.CTkLabel(frame, text="", wraplength=500, justify="left", anchor="w")
        ctk.CTkLabel(
            frame, text=t("escape_hint"), text_color="gray", wraplength=500, justify="left"
        ).pack(side="bottom", anchor="w", pady=(0, 6))
        getattr(self, f"_page_{name}")(frame)
        self.status.pack(fill="x", pady=6)
        self._refresh_status()
        nav = ctk.CTkFrame(frame, fg_color="transparent")
        nav.pack(side="bottom", fill="x")
        if self.page > 0:
            ctk.CTkButton(nav, text=t("wiz_back"), command=self.back, width=110).pack(side="left")
        last = self.page == len(PAGES) - 1
        ctk.CTkButton(
            nav,
            text=t("btn_finish" if last else "btn_next"),
            command=self.finish if last else self.next,
            width=130,
        ).pack(side="right")

    # --- pages ----------------------------------------------------------
    def _page_welcome(self, frame):
        menu = ctk.CTkOptionMenu(
            frame, values=list(LANGUAGES.values()), command=self._language_selected, width=200
        )
        menu.set(language_name(get_language()))
        menu.pack(anchor="w")

    def _page_camera(self, frame):
        CameraPicker(frame, self.app).pack(fill="x")

    def _page_eyes(self, frame):
        ctk.CTkButton(
            frame, text=t("eye_calibration_button"), command=self.app.open_eye_calibration
        ).pack(anchor="w")

    def _page_cursor(self, frame):
        ctk.CTkButton(frame, text=t("calib_start"), command=self.app.open_calibration).pack(
            anchor="w"
        )

    def _page_tutorial(self, frame):
        ctk.CTkButton(frame, text=t("tutorial_button"), command=self.app.open_tutorial).pack(
            anchor="w"
        )

    def _page_done(self, frame):
        pass

    def _refresh_status(self):
        """Show whether the calibration steps are done; refreshed when windows close."""
        name = PAGES[self.page]
        if name == "eyes":
            done = self.app.app_settings.blink_threshold is not None
        elif name == "cursor":
            done = self.app.calibration_manager.active is not None
        else:
            return
        self.status.configure(
            text=t(f"wiz_{name}_done" if done else f"wiz_{name}_todo"),
            text_color="#2ECC71" if done else "gray",
        )

    def refresh(self):
        if not self._closed:
            self._refresh_status()

    # --- navigation -----------------------------------------------------
    def _language_selected(self, display_name):
        code = language_code(display_name)
        if code is not None and code != get_language():
            self.app.change_language(display_name)  # app re-opens the wizard on this page

    def next(self):
        if self.page < len(PAGES) - 1:
            self.page += 1
            self._render()

    def back(self):
        if self.page > 0:
            self.page -= 1
            self._render()

    def finish(self):
        if self._closed:
            return
        self._closed = True
        self._on_close()
        try:
            self.destroy()
        except Exception:
            pass
