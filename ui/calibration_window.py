"""Five-point wizard: all widget access and sample aggregation run on the GUI thread."""

import logging
import time
import tkinter as tk

import customtkinter as ctk

from core.calibration import MIN_SAMPLES, POINTS, CalibrationError
from core.i18n import t

logger = logging.getLogger(__name__)
LOCATIONS = ((0.5, 0.5), (0.1, 0.5), (0.9, 0.5), (0.5, 0.15), (0.5, 0.85))
# With head control the head points at the "collect" button when it is
# activated, so samples are ignored briefly while the user moves into the pose.
SETTLE_SECONDS = 2.5
CAPTURE_TIMEOUT = 15.0
# The cursor follows the nose, so the user cannot hold a pose and click a button
# at the same time. After "start" the points run hands-free with the cursor
# frozen; it is released only for the preview (save) or when a point fails.
AUTO_NEXT_MS = 1200
LIVE_GAIN = 4.0


class CalibrationWindow(ctk.CTkToplevel):
    def __init__(
        self, master, manager, *, on_begin, on_preview, on_save, on_cancel, on_reset, on_collect
    ):
        super().__init__(master)
        self.manager = manager
        self.on_begin, self.on_preview, self.on_save = on_begin, on_preview, on_save
        self.on_cancel, self.on_reset = on_cancel, on_reset
        self.on_collect = on_collect
        self.stage = "intro"
        self.step = 0
        self.capturing = False
        self._closed = False
        self._last_sample = None
        self._capture_started = None
        self._settle_until = None
        self._live_position = None
        self.settle_seconds = SETTLE_SECONDS
        self._auto_job = None
        self._focus_index = 0
        self.title(t("calib_window_title"))
        scale = self._get_window_scaling()
        self.geometry(
            f"{min(1000, int(self.winfo_screenwidth() / scale) - 80)}x"
            f"{max(480, min(720, int(self.winfo_screenheight() / scale) - 100))}"
        )
        self.minsize(460, 480)
        self.transient(master)
        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.heading = ctk.CTkLabel(self, text=t("calib_title"), font=("Arial", 22, "bold"))
        self.heading.grid(row=0, column=0, padx=16, pady=(16, 8))
        self.instructions = ctk.CTkLabel(
            self,
            text=t("calib_intro"),
            wraplength=420,
        )
        self.instructions.grid(row=1, column=0, padx=16, pady=8)
        self.target = tk.Canvas(self, background="#202a36", highlightthickness=0, height=180)
        self.target.grid(row=2, column=0, padx=16, pady=8, sticky="nsew")
        self.target.bind("<Configure>", self._draw_target)
        self.status = ctk.CTkLabel(
            self,
            text=t("calib_intro_status"),
            wraplength=420,
        )
        self.status.grid(row=3, column=0, padx=16, pady=4)
        self.progress = ctk.CTkProgressBar(self)
        self.progress.set(0)
        self.progress.grid(row=4, column=0, padx=16, pady=8, sticky="ew")
        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.grid(row=5, column=0, padx=16, pady=(0, 16), sticky="ew")
        controls.grid_columnconfigure((0, 1), weight=1)
        self.primary = ctk.CTkButton(controls, text=t("calib_start"), command=self.start)
        self.next_button = ctk.CTkButton(controls, text=t("btn_next"), command=self._next_clicked)
        self.previous = ctk.CTkButton(controls, text=t("btn_previous"), command=self.go_back)
        self.repeat = ctk.CTkButton(controls, text=t("btn_repeat_point"), command=self.capture)
        self.save_button = ctk.CTkButton(
            controls, text=t("btn_save_calibration"), command=self.save
        )
        self.defaults = ctk.CTkButton(controls, text=t("restore_default"), command=self.restore)
        self.cancel_button = ctk.CTkButton(controls, text=t("btn_cancel"), command=self.cancel)
        self.buttons = [
            self.primary,
            self.next_button,
            self.previous,
            self.repeat,
            self.save_button,
            self.defaults,
            self.cancel_button,
        ]
        for index, button in enumerate(self.buttons):
            button.grid(row=index // 2, column=index % 2, padx=4, pady=4, sticky="ew")
        self._update_buttons()
        self.bind("<Escape>", lambda event: self.cancel())
        self.bind("<Tab>", self._cycle_focus)
        self.bind("<Shift-Tab>", lambda event: self._cycle_focus(event, -1))
        self.bind("<Return>", self._activate_focused)
        self.bind("<space>", self._activate_focused)
        self._tick_id = self.after(100, self._tick)
        self.primary.focus_set()

    def _update_buttons(self):
        collecting = self.stage == "collecting"
        self.primary.configure(
            text=t("btn_collect")
            if collecting
            else (t("calib_repeat") if self.stage == "preview" else t("calib_start")),
            command=self.capture if collecting else self.start,
            # Disabled while hands-free collection runs: a blink-click at the frozen
            # cursor must not restart the point.
            state="disabled" if self.capturing or self._auto_job is not None else "normal",
        )
        self.next_button.configure(
            state="normal"
            if collecting and POINTS[self.step] in self.manager.points and not self.capturing
            else "disabled"
        )
        self.previous.configure(state="normal" if collecting and self.step > 0 else "disabled")
        self.repeat.configure(state="normal" if collecting else "disabled")
        self.save_button.configure(state="normal" if self.stage == "preview" else "disabled")
        for button in (self.next_button, self.previous, self.repeat):
            (button.grid if collecting else button.grid_remove)()
        for button in (self.save_button, self.defaults):
            (button.grid if self.stage == "preview" else button.grid_remove)()

    def _cycle_focus(self, event=None, direction=1):
        enabled = [
            button
            for button in self.buttons
            if button.winfo_ismapped() and button.cget("state") != "disabled"
        ]
        if enabled:
            self._focus_index = (self._focus_index + direction) % len(enabled)
            enabled[self._focus_index].focus_set()
        return "break"

    def _activate_focused(self, event=None):
        focused = self.focus_get()
        for button in self.buttons:
            if focused == button or str(focused).startswith(str(button) + "."):
                button.invoke()
                break
        return "break"

    def _draw_target(self, event=None):
        self.target.delete("all")
        width, height = self.target.winfo_width(), self.target.winfo_height()
        for index, (nx, ny) in enumerate(LOCATIONS):
            x, y = nx * width, ny * height
            active = self.stage == "collecting" and index == self.step
            radius = 22 if active else 7
            self.target.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill="#ffd166" if active else "#526174",
                outline="white" if active else "",
            )
            if active:
                self.target.create_text(
                    x, y + 34, text=t(f"name_{index}"), fill="white", font=("Arial", 14)
                )
        self._draw_live()

    def _draw_live(self):
        """Show where the head currently is, so the user sees the effect of moving."""
        self.target.delete("live")
        position = self._live_position
        if position is None:
            return
        width, height = self.target.winfo_width(), self.target.winfo_height()
        center = self.manager.points.get("center")
        if center is None:
            nx, ny = position
        else:
            # Head offsets are small; amplify them relative to the measured center.
            nx = 0.5 + (position[0] - center[0]) * LIVE_GAIN
            ny = 0.5 + (position[1] - center[1]) * LIVE_GAIN
        x = min(1.0, max(0.0, nx)) * width
        y = min(1.0, max(0.0, ny)) * height
        self.target.create_oval(
            x - 9, y - 9, x + 9, y + 9, fill="#06d6a0", outline="white", tags="live"
        )

    def start(self):
        if not self.on_begin():
            self.status.configure(text=t("wait_for_camera_stop"))
            return
        self.manager.begin()
        self.stage, self.step, self.capturing = "collecting", 0, False
        self._show_step()
        self.capture()

    def _cancel_auto(self):
        if self._auto_job is not None:
            try:
                self.after_cancel(self._auto_job)
            except Exception:
                pass
            self._auto_job = None

    def _next_clicked(self):
        self._cancel_auto()
        self._auto_next()

    def _auto_next(self):
        self._auto_job = None
        if self._closed or self.stage != "collecting" or self.capturing:
            return
        if POINTS[self.step] not in self.manager.points:
            return
        self.advance()
        if self.stage != "collecting":
            return
        if POINTS[self.step] in self.manager.points:
            # Already measured (after repeating an earlier point): keep going.
            self._auto_next()
        else:
            self.capture()

    def _show_step(self):
        self.heading.configure(
            text=t("point_heading", number=self.step + 1, name=t(f"name_{self.step}"))
        )
        self.instructions.configure(text=t(f"instr_{self.step}") + t("auto_collect_hint"))
        self.status.configure(text=t("head_not_eyes"))
        self.progress.set(0)
        self._update_buttons()
        self._draw_target()

    def capture(self):
        if self.stage != "collecting":
            return
        self._cancel_auto()
        if not self.on_begin():
            self.tracking_unavailable(t("camera_not_ready"))
            return
        self.manager.begin_step(POINTS[self.step])
        self.on_collect(True)
        self.capturing = True
        self._last_sample = None
        self._settle_until = None
        self._capture_started = time.monotonic()
        self.status.configure(text=t("take_pose"))
        self._update_buttons()

    def receive_sample(self, sample):
        if self.stage == "collecting" and sample.position is not None:
            self._live_position = sample.position
            self._draw_live()
        if not self.capturing or self.stage != "collecting":
            return
        if self._last_sample is not None and sample.captured_at <= self._last_sample:
            return
        if self._last_sample is not None and sample.captured_at - self._last_sample > 1.0:
            self.manager.interrupt_step()
        self._last_sample = sample.captured_at
        if self._settle_until is None:
            # Count from the first live frame: the camera may still be starting.
            self._settle_until = sample.captured_at + self.settle_seconds
        if sample.captured_at < self._settle_until:
            remaining = self._settle_until - sample.captured_at
            self.status.configure(
                text=t(
                    "collect_countdown",
                    instruction=t(f"instr_{self.step}"),
                    seconds=remaining,
                )
            )
            return
        complete = self.manager.add_sample(sample.position)
        self.progress.set(len(self.manager.samples) / MIN_SAMPLES)
        if sample.position is None:
            self.status.configure(text=t("no_face_head"))
        elif self.manager.last_rejection == "direction":
            self.status.configure(text=t(f"hint_{self.step}") + t("then_hold"))
        elif complete:
            # The cursor stays frozen: the next point starts by itself.
            self.capturing = False
            self.progress.set(1)
            last = self.step == len(POINTS) - 1
            self.status.configure(
                text=t("point_saved") + (t("computing") if last else t("next_soon"))
            )
            self._auto_job = self.after(AUTO_NEXT_MS, self._auto_next)
            self._update_buttons()
        else:
            self.status.configure(
                text=t("samples_progress", count=len(self.manager.samples), total=MIN_SAMPLES)
            )

    def advance(self):
        if self.capturing or POINTS[self.step] not in self.manager.points:
            return
        if self.step < 4:
            self.step += 1
            self._show_step()
            return
        try:
            parameters = self.manager.calculate()
        except CalibrationError as exc:
            # Release the cursor so the user can choose which point to repeat.
            self.on_collect(False)
            self.status.configure(text=str(exc))
            self._update_buttons()
            return
        self.on_collect(False)
        self.on_preview(parameters)
        self.stage = "preview"
        self.heading.configure(text=t("calib_done_heading"))
        self.instructions.configure(text=t("calib_done_text"))
        self.status.configure(text=t("calib_done_status"))
        self._update_buttons()
        self._draw_target()

    def go_back(self):
        if self.stage == "collecting" and self.step > 0:
            self._cancel_auto()
            self.capturing = False
            self.on_collect(False)
            self.manager.interrupt_step()
            self.step -= 1
            self._show_step()

    def tracking_unavailable(self, message):
        if self.stage == "collecting":
            was_running = self.capturing or self._auto_job is not None
            self._cancel_auto()
            self.capturing = False
            self.on_collect(False)
            self.manager.interrupt_step()
            self.progress.set(0)
            if was_running:
                message += t("cursor_released")
            self.status.configure(text=message)
            self._update_buttons()

    def _tick(self):
        if self._closed:
            return
        if self.capturing:
            now = time.monotonic()
            if now - self._capture_started > CAPTURE_TIMEOUT:
                self.tracking_unavailable(t("no_stable"))
            elif self._last_sample is not None and now - self._last_sample > 1:
                self.manager.interrupt_step()
                self.progress.set(0)
                self.status.configure(text=t("no_frames"))
        self._tick_id = self.after(100, self._tick)

    def save(self):
        if self.stage != "preview":
            return
        try:
            self.on_save(self.manager.candidate)
        except (OSError, CalibrationError):
            logger.exception("Unable to save calibration")
            self.on_preview(self.manager.active)
            self.status.configure(text=t("save_failed"))
            return
        self._finish()

    def restore(self):
        if self.on_reset():
            self._finish()
        else:
            self.status.configure(text=t("restore_failed"))

    def cancel(self):
        if not self._closed:
            self.on_cancel()
            self._finish()

    def _finish(self):
        self._closed = True
        self._cancel_auto()
        if self._tick_id is not None:
            self.after_cancel(self._tick_id)
            self._tick_id = None
        self.destroy()
