"""Eye calibration: measure open and closed eyes to set a personal blink threshold.

Hands-free like the cursor wizards: the cursor is frozen while measuring and two
beeps mark the "close your eyes" phase, because closed eyes cannot read the screen.
"""

import logging
import threading
import time

import customtkinter as ctk

from core.eye_calibration import EyeCalibrationError, EyeCalibrator
from core.i18n import t
from ui.icon import apply_icon

logger = logging.getLogger(__name__)
# Generous times: closed eyes cannot watch a countdown, so the user gets a few
# seconds to react to each beep before samples are taken.
WAIT_SECONDS = 8.0
OPEN_SETTLE, OPEN_COLLECT = 2.0, 5.0
CLOSED_SETTLE, CLOSED_COLLECT = 3.0, 5.0


def default_beep(frequency):
    def play():
        try:
            import winsound

            winsound.Beep(frequency, 220)
        except Exception:
            logger.debug("Beep unavailable", exc_info=True)

    threading.Thread(target=play, daemon=True).start()


class EyeCalibrationWindow(ctk.CTkToplevel):
    def __init__(self, master, on_begin, on_collect, on_save, on_close, beep=default_beep):
        super().__init__(master)
        self.on_begin, self.on_collect = on_begin, on_collect
        self.on_save, self.on_close = on_save, on_close
        self.beep = beep
        self.calibrator = EyeCalibrator()
        self.result = None
        self.phase = "wait"
        self.phase_started = time.monotonic()
        self._closed = False
        self._tick_id = None
        self.title(t("eye_title"))
        self.geometry("520x330")
        self.attributes("-topmost", True)
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.bind("<Escape>", lambda event: self.cancel())
        apply_icon(self)
        self.heading = ctk.CTkLabel(self, text=t("eye_title"), font=("Arial", 20, "bold"))
        self.heading.pack(pady=(16, 8))
        self.status = ctk.CTkLabel(self, text="", wraplength=470, justify="left")
        self.status.pack(padx=16, pady=8, fill="x")
        ctk.CTkLabel(self, text=t("escape_hint"), text_color="gray", wraplength=470).pack(
            side="bottom", pady=(0, 10)
        )
        self.progress = ctk.CTkProgressBar(self)
        self.progress.set(0)
        self.progress.pack(padx=24, pady=8, fill="x")
        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(pady=12)
        self.start_button = ctk.CTkButton(
            buttons, text=t("eye_btn_start"), command=self.start_now, width=140
        )
        self.retry_button = ctk.CTkButton(
            buttons, text=t("eye_btn_retry"), command=self.retry, width=120
        )
        self.save_button = ctk.CTkButton(
            buttons, text=t("eye_btn_save"), command=self.save, width=120
        )
        self.cancel_button = ctk.CTkButton(
            buttons, text=t("btn_cancel"), command=self.cancel, fg_color="#7b241c", width=120
        )
        self._show_buttons()
        if not self.on_begin():
            self.status.configure(text=t("stab_start_failed"))
        else:
            self._enter("wait")
        self._tick_id = self.after(100, self._tick)

    # --- phases -------------------------------------------------------
    def _show_buttons(self):
        for button in (self.start_button, self.retry_button, self.save_button, self.cancel_button):
            button.pack_forget()
        if self.phase == "result":
            if self.result is not None:
                self.save_button.pack(side="left", padx=4)
            self.retry_button.pack(side="left", padx=4)
        elif self.phase == "wait":
            self.start_button.pack(side="left", padx=4)
        self.cancel_button.pack(side="left", padx=4)

    def _enter(self, phase):
        self.phase = phase
        self.phase_started = time.monotonic()
        self.progress.set(0)
        if phase == "result":
            self.on_collect(False)  # release the cursor so Save can be clicked
            try:
                self.result = self.calibrator.result()
            except EyeCalibrationError as exc:
                self.result = None
                self.status.configure(text=str(exc))
            else:
                self.status.configure(
                    text=t(
                        "eye_result",
                        open=self.result.open_ear,
                        closed=self.result.closed_ear,
                        threshold=self.result.threshold,
                    )
                )
        self._show_buttons()

    def _phase_length(self):
        return {
            "wait": WAIT_SECONDS,
            "open": OPEN_SETTLE + OPEN_COLLECT,
            "closed": CLOSED_SETTLE + CLOSED_COLLECT,
        }.get(self.phase)

    def _tick(self):
        if self._closed:
            return
        length = self._phase_length()
        if length is not None:
            elapsed = time.monotonic() - self.phase_started
            remaining = max(0.0, length - elapsed)
            self.progress.set(min(1.0, elapsed / length))
            key = {"wait": "eye_wait_text", "open": "eye_phase_open", "closed": "eye_phase_closed"}[
                self.phase
            ]
            self.status.configure(text=t(key, seconds=remaining))
            if remaining <= 0:
                self._advance()
        self._tick_id = self.after(100, self._tick)

    def _advance(self):
        if self.phase == "wait":
            self.calibrator.reset()
            self._enter("open")
            self.beep(1000)
        elif self.phase == "open":
            self.beep(1000)  # start of the closed-eyes phase
            self._enter("closed")
        elif self.phase == "closed":
            self.beep(1500)
            self._enter("result")

    def start_now(self):
        if self.phase == "wait":
            self._advance()

    def retry(self):
        self.calibrator.reset()
        self.result = None
        if not self.on_begin():
            self.status.configure(text=t("stab_start_failed"))
            return
        self.on_collect(True)
        self._enter("wait")

    # --- samples --------------------------------------------------------
    def receive_sample(self, sample):
        """Called on the GUI thread with a fresh HeadSample from the tracking session."""
        if self._closed or self.phase not in ("open", "closed"):
            return
        elapsed = time.monotonic() - self.phase_started
        settle = OPEN_SETTLE if self.phase == "open" else CLOSED_SETTLE
        if elapsed < settle:
            return
        if sample.ear is None:
            if self.phase == "open":
                self.status.configure(text=t("eye_no_face"))
            return
        self.calibrator.add(self.phase, sample.ear)

    def tracking_unavailable(self, message):
        """Tracking stopped: pause the countdown and start over once it is back."""
        if self._closed:
            return
        if self.phase in ("open", "closed", "wait"):
            self.calibrator.reset()
            self.phase = "wait"
            self.phase_started = time.monotonic()
            self.status.configure(text=message)
            self._show_buttons()

    # --- finishing ------------------------------------------------------
    def save(self):
        if self.phase != "result" or self.result is None:
            return
        try:
            self.on_save(self.result.threshold)
        except Exception:
            logger.exception("Unable to save the eye calibration")
        self._finish()

    def cancel(self):
        self._finish()

    def _finish(self):
        if self._closed:
            return
        self._closed = True
        if self._tick_id is not None:
            try:
                self.after_cancel(self._tick_id)
            except Exception:
                pass
            self._tick_id = None
        self.on_close()
        try:
            self.destroy()
        except Exception:
            pass
