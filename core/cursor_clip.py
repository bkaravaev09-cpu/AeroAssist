"""Keep the mouse inside a screen rectangle (ClipCursor) while the setup windows are open."""

import atexit
import ctypes
import logging
from ctypes import wintypes

logger = logging.getLogger(__name__)


class CursorClip:
    """Confines the cursor to a rectangle; ``release`` always gives the mouse back."""

    def __init__(self):
        self.rect = None
        atexit.register(self.release)

    def confine(self, rect):
        """``rect`` is (left, top, right, bottom) in screen pixels; unchanged rects are skipped."""
        rect = tuple(int(v) for v in rect)
        if rect == self.rect or rect[2] <= rect[0] or rect[3] <= rect[1]:
            return
        area = wintypes.RECT(*rect)
        try:
            if ctypes.windll.user32.ClipCursor(ctypes.byref(area)):
                self.rect = rect
        except Exception:
            logger.exception("Unable to confine the cursor")

    def release(self):
        if self.rect is None:
            return
        self.rect = None
        try:
            ctypes.windll.user32.ClipCursor(None)
        except Exception:
            logger.exception("Unable to release the cursor")


def window_rect(window):
    """Outer rectangle (with title bar) of a Tk window, or None while it is not visible."""
    try:
        if not window.winfo_exists() or not window.winfo_viewable():
            return None
        user32 = ctypes.windll.user32
        handle = user32.GetParent(window.winfo_id()) or window.winfo_id()
        box = wintypes.RECT()
        if not user32.GetWindowRect(handle, ctypes.byref(box)):
            return None
        return (box.left, box.top, box.right, box.bottom)
    except Exception:
        return None
