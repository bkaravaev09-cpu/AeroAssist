"""Monitor layout: which screen area the head-controlled cursor covers."""

import ctypes
import re
from ctypes import wintypes
from dataclasses import dataclass

SM_XVIRTUALSCREEN, SM_YVIRTUALSCREEN, SM_CXVIRTUALSCREEN, SM_CYVIRTUALSCREEN = 76, 77, 78, 79
MONITORINFOF_PRIMARY = 1
MONITOR_SPEC = re.compile(r"^(primary|all|[1-9]\d?)$")


@dataclass(frozen=True)
class Monitor:
    left: int
    top: int
    width: int
    height: int
    primary: bool = False

    @property
    def rect(self):
        return (self.left, self.top, self.width, self.height)


class _MONITORINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", wintypes.RECT),
        ("rcWork", wintypes.RECT),
        ("dwFlags", wintypes.DWORD),
    ]


def list_monitors():
    """Physical monitors, primary first. Falls back to the primary screen alone."""
    user32 = ctypes.windll.user32
    found = []
    callback_type = ctypes.WINFUNCTYPE(
        wintypes.BOOL, wintypes.HANDLE, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM
    )

    def callback(handle, _hdc, _rect, _lparam):
        info = _MONITORINFO()
        info.cbSize = ctypes.sizeof(_MONITORINFO)
        if user32.GetMonitorInfoW(handle, ctypes.byref(info)):
            box = info.rcMonitor
            found.append(
                Monitor(
                    box.left,
                    box.top,
                    box.right - box.left,
                    box.bottom - box.top,
                    bool(info.dwFlags & MONITORINFOF_PRIMARY),
                )
            )
        return True

    try:
        user32.EnumDisplayMonitors(None, None, callback_type(callback), 0)
    except Exception:
        found = []
    if not found:
        found = [Monitor(0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1), True)]
    return sorted(found, key=lambda m: (not m.primary, m.left, m.top))


def virtual_screen():
    user32 = ctypes.windll.user32
    return Monitor(
        user32.GetSystemMetrics(SM_XVIRTUALSCREEN),
        user32.GetSystemMetrics(SM_YVIRTUALSCREEN),
        user32.GetSystemMetrics(SM_CXVIRTUALSCREEN),
        user32.GetSystemMetrics(SM_CYVIRTUALSCREEN),
    )


def resolve_monitor(spec, monitors=None):
    """Area for a setting value: ``primary``, ``all`` or a 1-based monitor number.

    An unknown or disconnected monitor falls back to the primary one, so a saved
    choice can never leave the cursor without a screen.
    """
    monitors = monitors or list_monitors()
    primary = next((m for m in monitors if m.primary), monitors[0])
    if spec == "all":
        left = min(m.left for m in monitors)
        top = min(m.top for m in monitors)
        right = max(m.left + m.width for m in monitors)
        bottom = max(m.top + m.height for m in monitors)
        return Monitor(left, top, right - left, bottom - top)
    if isinstance(spec, str) and spec.isdigit() and 1 <= int(spec) <= len(monitors):
        return monitors[int(spec) - 1]
    return primary


def describe_monitor(index, monitor):
    suffix = " ★" if monitor.primary else ""
    return f"{index}: {monitor.width}×{monitor.height}{suffix}"
