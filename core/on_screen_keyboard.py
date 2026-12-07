"""On-screen keyboard for accessibility.

Keys are delivered with Win32 ``SendInput`` to the window the user was working
in (never to AeroAssist itself). The keyboard window is created with
``WS_EX_NOACTIVATE`` so clicking a key does not steal focus from that window.

The keyboard can be moved in two ways, because a head-controlled cursor cannot
hold a mouse button: drag the top bar with a mouse, or *click* the bar once
(the keyboard now follows the cursor), move the cursor to the new spot and click
again to drop it. The ▲/▼ buttons jump to the top or bottom edge of the screen.
"""

import ctypes
import math
import os
import time
from ctypes import wintypes

import customtkinter as ctk

from core.i18n import t

user32 = ctypes.windll.user32
ULONG_PTR = ctypes.c_size_t


# ----------------- Win32 SendInput (Unicode) -----------------
# SendInput rejects the call (ERROR_INVALID_PARAMETER, nothing typed) unless
# cbSize equals the real sizeof(INPUT). The union must therefore contain all
# three members: MOUSEINPUT is the largest one, giving 40 bytes on 64-bit
# Windows. A union holding only KEYBDINPUT is 32 bytes and every key was lost.
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class INPUT(ctypes.Structure):
    class _INPUT_UNION(ctypes.Union):
        _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]

    _anonymous_ = ("_union",)
    _fields_ = [
        ("type", wintypes.DWORD),
        ("_union", _INPUT_UNION),
    ]


INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004

VK_BACK = 0x08
VK_RETURN = 0x0D
VK_SPACE = 0x20

GWL_EXSTYLE = -20
WS_EX_TOPMOST = 0x00000008
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
SWP_NOSIZE, SWP_NOZORDER, SWP_NOACTIVATE = 0x0001, 0x0004, 0x0010
GW_HWNDNEXT = 2
GA_ROOT = 2
TRACK_INTERVAL_MS = 200
FOLLOW_INTERVAL_MS = 16
DRAG_THRESHOLD = 6  # pixels; a shorter press-release is a click, not a drag

# ----------------- Layouts -----------------
LAYOUT_ORDER = ("PL", "RU", "UK", "EN")
MAX_UNITS = 26  # every key is `units` wide in a grid of MAX_UNITS equal columns
HANDLE_HEIGHT = 40


def _letters(chars):
    return [(char, 2) for char in chars]


def build_layout(code):
    """Rows of ``(key, width_in_units)``; tokens in capitals are special keys."""
    digits = _letters("1234567890") + [("BKSP", 4)]
    bottom = [
        ("LANG", 3),
        ("SHIFT", 3),
        (",", 2),
        ("SPACE", 9),
        (".", 2),
        ("?", 2),
        ("CLOSE", 3),
    ]
    if code == "RU":
        rows = [
            digits,
            _letters("ЁЙЦУКЕНГШЩЗХЪ"),
            _letters("ФЫВАПРОЛДЖЭ") + [("ENTER", 4)],
            _letters("ЯЧСМИТЬБЮ"),
        ]
    elif code == "UK":
        rows = [
            digits,
            _letters("ЙЦУКЕНГШЩЗХЇ"),
            _letters("ФІВАПРОЛДЖЄ") + [("ENTER", 4)],
            _letters("ЯЧСМИТЬБЮҐ"),
        ]
    elif code == "PL":
        rows = [
            digits,
            _letters("QWERTYUIOP"),
            _letters("ĄĆĘŁŃÓŚŹŻ"),
            _letters("ASDFGHJKL") + [("ENTER", 4)],
            _letters("ZXCVBNM"),
        ]
    else:
        rows = [
            digits,
            _letters("QWERTYUIOP"),
            _letters("ASDFGHJKL") + [("ENTER", 4)],
            _letters("ZXCVBNM"),
        ]
    return [*rows, bottom]


def clamp_position(x, y, width, height, screen_w, screen_h):
    """Keep the whole keyboard on the primary screen."""
    return (
        int(min(max(0, x), max(0, screen_w - width))),
        int(min(max(0, y), max(0, screen_h - height))),
    )


def _send(inputs):
    count = len(inputs)
    array = (INPUT * count)(*inputs)
    return user32.SendInput(count, ctypes.byref(array), ctypes.sizeof(INPUT))


def _key_input(vk=0, scan=0, flags=0):
    item = INPUT()
    item.type = INPUT_KEYBOARD
    item.ki.wVk = vk
    item.ki.wScan = scan
    item.ki.dwFlags = flags
    return item


def send_unicode_char(char):
    """Send a Unicode character (independent of the active keyboard layout)."""
    code = ord(char)
    return _send(
        [
            _key_input(scan=code, flags=KEYEVENTF_UNICODE),
            _key_input(scan=code, flags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP),
        ]
    )


def send_special_key(vk_code):
    """Send a virtual key (Backspace, Enter, Space)."""
    return _send([_key_input(vk=vk_code), _key_input(vk=vk_code, flags=KEYEVENTF_KEYUP)])


def is_own_window(hwnd):
    """True for windows of this process (main window, wizards, the keyboard itself)."""
    if not hwnd:
        return False
    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value == os.getpid()


def is_target_candidate(hwnd):
    """A visible, titled, normal top-level window of another application."""
    if not hwnd or is_own_window(hwnd) or not user32.IsWindowVisible(hwnd):
        return False
    if user32.GetWindowLongW(hwnd, GWL_EXSTYLE) & WS_EX_TOOLWINDOW:
        return False
    return user32.GetWindowTextLengthW(hwnd) > 0


def find_previous_window():
    """Topmost other-application window in Z-order: the one used before AeroAssist."""
    hwnd = user32.GetTopWindow(None)
    for _ in range(1000):
        if not hwnd:
            break
        if is_target_candidate(hwnd):
            return hwnd
        hwnd = user32.GetWindow(hwnd, GW_HWNDNEXT)
    return None


class OnScreenKeyboard(ctk.CTkToplevel):
    """Large-key on-screen keyboard with visual feedback for eye-tracking users."""

    KB_WIDTH, KB_HEIGHT, BOTTOM_MARGIN = 1000, 400, 40

    def __init__(self, master=None, layout="PL", position=None, on_moved=None):
        super().__init__(master)

        self.title("AeroAssist Keyboard")
        self.attributes("-topmost", True)
        self.overrideredirect(True)
        self.resizable(False, False)

        self.current_lang = layout if layout in LAYOUT_ORDER else LAYOUT_ORDER[0]
        self.on_moved = on_moved
        self.rows_frame = None
        self._track_job = None
        self._follow_job = None
        self._closed = False
        self._shift = False
        self._shift_button = None
        self._press = None
        self._press_window = None
        self._dragged = False
        self._follow = False
        self._follow_offset = (0, 0)
        self._place_window(position)

        self.configure(fg_color="#181818")

        # The OSK is usually opened from AeroAssist's own window, so the current
        # foreground window is not a useful target; use the previous application.
        foreground = user32.GetForegroundWindow()
        self._target_hwnd = foreground if is_target_candidate(foreground) else None
        if self._target_hwnd is None:
            self._target_hwnd = find_previous_window()

        self._build_handle()
        self._render_keyboard()
        self._set_no_activate()
        self._track_foreground()

    # ----------------- placement and moving -----------------
    def _place_window(self, position):
        # CustomTkinter multiplies width/height by the DPI scaling but not x/y,
        # while screen metrics are in physical pixels (the process is DPI aware).
        scale = self._get_window_scaling()
        # Tk reports the screen in scaled units (864 instead of 1080 at 125%) while
        # window coordinates are physical pixels: take the larger, physical size.
        self._screen = (
            max(self.winfo_screenwidth(), user32.GetSystemMetrics(0)),
            max(self.winfo_screenheight(), user32.GetSystemMetrics(1)),
        )
        kb_w = min(self.KB_WIDTH, int(self._screen[0] / scale) - 20)
        self._size_px = (int(kb_w * scale), int(self.KB_HEIGHT * scale))
        if position is None:
            x = (self._screen[0] - self._size_px[0]) // 2
            y = self._screen[1] - self._size_px[1] - int(self.BOTTOM_MARGIN * scale)
        else:
            x, y = position
        x, y = clamp_position(x, y, *self._size_px, *self._screen)
        self._pos = (x, y)
        self.geometry(f"{kb_w}x{self.KB_HEIGHT}+{x}+{y}")

    def _move_to(self, x, y):
        x, y = clamp_position(x, y, *self._size_px, *self._screen)
        # Remembered here: winfo_x/winfo_y still return the old place until Tk
        # has processed the move, which made the saved position one step behind.
        self._pos = (x, y)
        self.geometry(f"+{x}+{y}")

    def _report_position(self):
        if self.on_moved is not None:
            try:
                self.on_moved(*self._pos)
            except Exception:
                pass

    def _snap_to_edge(self, top):
        scale = self._get_window_scaling()
        margin = int(10 * scale)
        y = margin if top else self._screen[1] - self._size_px[1] - margin
        self._stop_follow(report=False)
        self._move_to(self._pos[0], y)
        self._report_position()

    def _build_handle(self):
        self.handle = ctk.CTkFrame(self, height=HANDLE_HEIGHT, fg_color="#2c3e50", corner_radius=6)
        self.handle.pack(fill="x", padx=6, pady=(6, 0))
        self.handle.pack_propagate(False)
        for text, top, hint in (("▼", False, "osk_to_bottom"), ("▲", True, "osk_to_top")):
            button = ctk.CTkButton(
                self.handle,
                text=text,
                width=44,
                height=HANDLE_HEIGHT - 8,
                fg_color="#34495e",
                hover_color="#4a6278",
                command=lambda top=top: self._snap_to_edge(top),
            )
            button.pack(side="right", padx=(0, 4), pady=4)
        self.handle_label = ctk.CTkLabel(
            self.handle, text=t("osk_handle"), font=("Arial", 14, "bold"), anchor="w"
        )
        self.handle_label.pack(side="left", fill="both", expand=True, padx=10)
        for widget in (self.handle, self.handle_label):
            widget.bind("<ButtonPress-1>", self._drag_start)
            widget.bind("<B1-Motion>", self._drag_move)
            widget.bind("<ButtonRelease-1>", self._drag_end)

    def _drag_start(self, event):
        self._press = (event.x_root, event.y_root)
        self._press_window = self._pos
        self._dragged = False

    def _drag_move(self, event):
        if self._press is None or self._follow:
            return
        dx, dy = event.x_root - self._press[0], event.y_root - self._press[1]
        if not self._dragged and math.hypot(dx, dy) < DRAG_THRESHOLD:
            return
        self._dragged = True
        self._move_to(self._press_window[0] + dx, self._press_window[1] + dy)

    def _drag_end(self, event):
        if self._press is None:
            return
        self._press = None
        if self._follow:
            # The second click of "pick up / drop": leave the keyboard here.
            self._stop_follow()
        elif self._dragged:
            self._report_position()
        else:
            self._start_follow(event.x_root, event.y_root)

    def _start_follow(self, pointer_x, pointer_y):
        self._follow = True
        self._follow_offset = (pointer_x - self._pos[0], pointer_y - self._pos[1])
        self.handle.configure(fg_color="#1f8a4c")
        self.handle_label.configure(text=t("osk_handle_following"))
        self._follow_tick()

    def _follow_tick(self):
        if not self._follow or self._closed:
            return
        pointer_x, pointer_y = self.winfo_pointerxy()
        x, y = clamp_position(
            pointer_x - self._follow_offset[0],
            pointer_y - self._follow_offset[1],
            *self._size_px,
            *self._screen,
        )
        # At a screen edge the keyboard stops but the pointer keeps going: pull the
        # grab point back onto the handle so the "drop" click still lands on it.
        scale = self._size_px[1] / self.KB_HEIGHT
        grab_x = min(max(pointer_x - x, 12), self._size_px[0] - 12)
        grab_y = min(max(pointer_y - y, 6), int(HANDLE_HEIGHT * scale) - 6)
        self._follow_offset = (grab_x, grab_y)
        if (x, y) != self._pos:
            self._pos = (x, y)
            # SetWindowPos only moves the window; Tk's geometry() re-lays out all keys.
            user32.SetWindowPos(
                self._osk_hwnd(), 0, x, y, 0, 0, SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE
            )
        self._follow_job = self.after(FOLLOW_INTERVAL_MS, self._follow_tick)

    def _stop_follow(self, report=True):
        was_following = self._follow
        self._follow = False
        if self._follow_job is not None:
            try:
                self.after_cancel(self._follow_job)
            except Exception:
                pass
            self._follow_job = None
        if was_following and not self._closed:
            self.geometry(f"+{self._pos[0]}+{self._pos[1]}")
            self.handle.configure(fg_color="#2c3e50")
            self.handle_label.configure(text=t("osk_handle"))
            if report:
                self._report_position()

    # ----------------- focus handling -----------------
    def _osk_hwnd(self):
        hwnd = user32.GetParent(self.winfo_id()) or self.winfo_id()
        return user32.GetAncestor(hwnd, GA_ROOT) or hwnd

    def _set_no_activate(self):
        """Keep focus on the app behind the keyboard (no window stealing)."""
        self.update_idletasks()
        hwnd = self._osk_hwnd()
        current_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, current_style | WS_EX_NOACTIVATE | WS_EX_TOPMOST)

    def _track_foreground(self):
        """Remember the last window of another application the user activated."""
        if self._closed:
            return
        try:
            foreground = user32.GetForegroundWindow()
            if is_target_candidate(foreground):
                self._target_hwnd = foreground
        finally:
            self._track_job = self.after(TRACK_INTERVAL_MS, self._track_foreground)

    def _restore_target_focus(self):
        """Make sure keystrokes go to the target app, not to AeroAssist."""
        foreground = user32.GetForegroundWindow()
        if foreground and not is_own_window(foreground):
            return
        target = self._target_hwnd
        if target and user32.IsWindow(target):
            user32.SetForegroundWindow(target)
            time.sleep(0.05)

    # ----------------- layouts and keys -----------------
    def set_layout(self, code):
        if code in LAYOUT_ORDER and code != self.current_lang:
            self.current_lang = code
            self._render_keyboard()

    def toggle_language(self):
        """Cycle PL → RU → UK → EN (the voice command "change language" uses it too)."""
        index = (LAYOUT_ORDER.index(self.current_lang) + 1) % len(LAYOUT_ORDER)
        self.current_lang = LAYOUT_ORDER[index]
        self._render_keyboard()

    def retranslate(self):
        """Apply a changed interface language to the labels."""
        self.handle_label.configure(
            text=t("osk_handle_following" if self._follow else "osk_handle")
        )
        self._render_keyboard()

    def _highlight_button(self, btn, color="#4a9eff", duration_ms=150):
        """Visual feedback: flash button when pressed."""
        original = btn.cget("fg_color")
        btn.configure(fg_color=color)

        def restore():
            try:
                btn.configure(fg_color=original)
            except Exception:
                pass

        self.after(duration_ms, restore)

    def _set_shift(self, active):
        self._shift = active
        if self._shift_button is not None:
            try:
                self._shift_button.configure(fg_color="#d68910" if active else "#2e4053")
            except Exception:
                pass

    def _handle_key_click(self, key, btn=None):
        """Handle key press with OSK focus management."""
        if key == "CLOSE":
            self.destroy()
            return
        if key == "SHIFT":
            self._set_shift(not self._shift)
            return
        if btn is not None:
            self._highlight_button(btn)
        if key == "LANG":
            self.toggle_language()
            return
        self._restore_target_focus()
        if key == "BKSP":
            send_special_key(VK_BACK)
        elif key == "ENTER":
            send_special_key(VK_RETURN)
        elif key == "SPACE":
            send_special_key(VK_SPACE)
        else:
            send_unicode_char(key.upper() if self._shift else key.lower())
            if self._shift:
                self._set_shift(False)  # one-shot, like a phone keyboard

    def _key_label(self, key):
        return {
            "LANG": self.current_lang,
            "BKSP": "←",
            "ENTER": t("key_enter"),
            "SPACE": t("key_space"),
            "CLOSE": t("key_close"),
            "SHIFT": t("key_shift"),
        }.get(key, key)

    def _render_keyboard(self):
        if self.rows_frame:
            self.rows_frame.destroy()
        self._shift_button = None

        self.rows_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.rows_frame.pack(fill="both", expand=True, padx=6, pady=6)
        self.rows_frame.grid_columnconfigure(0, weight=1)

        layout = build_layout(self.current_lang)
        for row_index, row in enumerate(layout):
            self.rows_frame.grid_rowconfigure(row_index, weight=1, uniform="row")
            row_frame = ctk.CTkFrame(self.rows_frame, fg_color="transparent")
            row_frame.grid(row=row_index, column=0, sticky="nsew")
            row_frame.grid_rowconfigure(0, weight=1)
            for column in range(MAX_UNITS):
                row_frame.grid_columnconfigure(column, weight=1, uniform="unit")

            column = (MAX_UNITS - sum(units for _, units in row)) // 2
            for key, units in row:
                color, hover = "#2a2a2a", "#3d3d3d"
                if key == "LANG":
                    color, hover = "#1f618d", "#2874a6"
                elif key in ("BKSP", "ENTER", "SHIFT"):
                    color, hover = "#2e4053", "#34495e"
                elif key == "CLOSE":
                    color, hover = "#7b241c", "#922b21"
                # Large buttons for eye-tracking precision; the grid sets their size.
                btn = ctk.CTkButton(
                    row_frame,
                    text=self._key_label(key),
                    width=10,
                    height=10,
                    font=("Arial", 18, "bold"),
                    fg_color=color,
                    hover_color=hover,
                )
                btn.configure(command=lambda k=key, b=btn: self._handle_key_click(k, b))
                btn.grid(row=0, column=column, columnspan=units, sticky="nsew", padx=2, pady=2)
                if key == "SHIFT":
                    self._shift_button = btn
                    if self._shift:
                        btn.configure(fg_color="#d68910")
                column += units

    def destroy(self):
        """Safe destroy with visual cleanup."""
        self._closed = True
        self._follow = False
        for job in (self._track_job, self._follow_job):
            if job is not None:
                try:
                    self.after_cancel(job)
                except Exception:
                    pass
        self._track_job = self._follow_job = None
        try:
            super().destroy()
        except Exception:
            pass
