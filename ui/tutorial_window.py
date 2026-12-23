"""Interactive tutorial: each gesture is tried in practice mode (nothing is really clicked)."""

import logging
import math
import time

import customtkinter as ctk

from core.i18n import t
from ui.icon import apply_icon

logger = logging.getLogger(__name__)
# (step name, gesture event that completes it)
STEPS = (
    ("cursor", None),
    ("click", "left_click"),
    ("double", "double_click"),
    ("right", "right_click"),
    ("scroll", "scroll"),
    ("voice", "voice"),
    ("pause", "pause"),
    ("done", None),
)
MOVE_DISTANCE = 0.12  # head travel (fraction of the frame) that counts as "moved"
OK_DELAY_MS = 1400
STUCK_SECONDS = 20.0  # then remind the user that a step can be skipped


class TutorialWindow(ctk.CTkToplevel):
    def __init__(self, master, on_begin, get_events, get_head, on_practice, on_close):
        super().__init__(master)
        self.get_events, self.get_head = get_events, get_head
        self.on_practice, self._on_close = on_practice, on_close
        self.index = 0
        self._closed = False
        self._passed = False
        self._origin = None
        self._travelled = 0.0
        self._after_ids = []
        self._step_started = time.monotonic()
        self.title(t("tut_title"))
        self.geometry("560x420")
        self.attributes("-topmost", True)
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.finish)
        self.bind("<Escape>", lambda event: self.finish())
        apply_icon(self)
        self.step_label = ctk.CTkLabel(self, text="", text_color="gray")
        self.step_label.pack(anchor="w", padx=20, pady=(14, 0))
        self.heading = ctk.CTkLabel(self, text="", font=("Arial", 22, "bold"))
        self.heading.pack(anchor="w", padx=20, pady=(2, 6))
        self.text = ctk.CTkLabel(self, text="", wraplength=510, justify="left", anchor="w")
        self.text.pack(fill="x", padx=20)
        self.status = ctk.CTkLabel(self, text="", wraplength=510, justify="left", anchor="w")
        self.status.pack(fill="x", padx=20, pady=12)
        ctk.CTkLabel(
            self, text=t("tut_practice_note"), text_color="gray", wraplength=510, justify="left"
        ).pack(fill="x", padx=20)
        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(side="bottom", fill="x", padx=20, pady=14)
        self.next_button = ctk.CTkButton(nav, text=t("tut_skip"), command=self.skip, width=130)
        self.next_button.pack(side="right")
        ctk.CTkButton(
            nav, text=t("btn_close"), command=self.finish, width=110, fg_color="#7b241c"
        ).pack(side="left")
        if not on_begin():
            self.status.configure(text=t("stab_start_failed"))
        self.on_practice(True)
        self._show_step()
        self._schedule(self._poll, 100)

    # --- steps ----------------------------------------------------------
    def _schedule(self, callback, delay):
        try:
            self._after_ids.append(self.after(delay, callback))
        except Exception:
            logger.debug("Unable to schedule tutorial update", exc_info=True)

    def _show_step(self):
        name, _event = STEPS[self.index]
        self._passed = False
        self._origin = None
        self._travelled = 0.0
        self._step_started = time.monotonic()
        self.get_events()  # drop gestures made before this step
        self.step_label.configure(text=t("wiz_step", number=self.index + 1, total=len(STEPS)))
        self.heading.configure(text=t(f"tut_{name}_title"))
        self.text.configure(text=t(f"tut_{name}_text"))
        last = name == "done"
        self.status.configure(text="" if last else t("tut_try"), text_color="gray")
        self.next_button.configure(text=t("btn_finish" if last else "tut_skip"))

    def skip(self):
        if STEPS[self.index][0] == "done":
            self.finish()
        else:
            self._advance()

    def _advance(self):
        if self._closed:
            return
        if self.index < len(STEPS) - 1:
            self.index += 1
            self._show_step()

    def _succeed(self):
        if self._passed:
            return
        self._passed = True
        self.status.configure(text=t("tut_ok"), text_color="#2ECC71")
        self._schedule(self._advance, OK_DELAY_MS)

    def _poll(self):
        if self._closed:
            return
        name, event = STEPS[self.index]
        if not self._passed and event is not None:
            if event in self.get_events():
                self._succeed()
        elif not self._passed and name == "cursor":
            self._check_movement()
        if (
            not self._passed
            and name != "done"
            and time.monotonic() - self._step_started > STUCK_SECONDS
        ):
            self.status.configure(text=t("tut_stuck"), text_color="orange")
        self._schedule(self._poll, 100)

    def _check_movement(self):
        head = self.get_head()
        if head is None:
            self.status.configure(text=t("tut_no_face"), text_color="orange")
            return
        if self._origin is None:
            self._origin = head
        self._travelled = max(self._travelled, math.dist(head, self._origin))
        self.status.configure(text=t("tut_try"), text_color="gray")
        if self._travelled >= MOVE_DISTANCE:
            self._succeed()

    def finish(self):
        if self._closed:
            return
        self._closed = True
        for job in self._after_ids:
            try:
                self.after_cancel(job)
            except Exception:
                pass
        self.on_practice(False)
        self._on_close()
        try:
            self.destroy()
        except Exception:
            pass

    def cancel(self):
        self.finish()
