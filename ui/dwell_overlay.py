"""Click-through ring around the cursor that fills while a dwell click is charging."""

import ctypes
import tkinter as tk

user32 = ctypes.windll.user32
GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
WS_EX_LAYERED = 0x00080000
KEY_COLOR = "#010203"


class DwellOverlay:
    SIZE = 76

    def __init__(self, master):
        self.window = tk.Toplevel(master)
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.window.configure(bg=KEY_COLOR)
        self.window.attributes("-transparentcolor", KEY_COLOR)
        self.canvas = tk.Canvas(
            self.window, width=self.SIZE, height=self.SIZE, bg=KEY_COLOR, highlightthickness=0
        )
        self.canvas.pack()
        self.window.update_idletasks()
        self._make_click_through()
        self.window.withdraw()
        self._visible = False

    def _make_click_through(self):
        """Mouse clicks go to the window below: the overlay must never block the click."""
        hwnd = user32.GetParent(self.window.winfo_id()) or self.window.winfo_id()
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(
            hwnd,
            GWL_EXSTYLE,
            style | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW,
        )

    def update(self, ring):
        """``ring`` is ``(progress, (x, y))`` in screen pixels, or None to hide it."""
        if ring is None:
            self.hide()
            return
        progress, (x, y) = ring
        half = self.SIZE // 2
        self.canvas.delete("all")
        self.canvas.create_oval(8, 8, self.SIZE - 8, self.SIZE - 8, outline="#2c3e50", width=6)
        self.canvas.create_arc(
            8,
            8,
            self.SIZE - 8,
            self.SIZE - 8,
            start=90,
            extent=-360 * min(1.0, progress),
            style="arc",
            outline="#2ecc71",
            width=6,
        )
        self.window.geometry(f"{self.SIZE}x{self.SIZE}+{int(x) - half}+{int(y) - half}")
        if not self._visible:
            self.window.deiconify()
            self._visible = True

    def hide(self):
        if self._visible:
            self.window.withdraw()
            self._visible = False

    def destroy(self):
        try:
            self.window.destroy()
        except Exception:
            pass
