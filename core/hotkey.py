"""Global emergency hotkey: pauses/resumes head control without using the mouse.

If the cursor runs away, the user may have no working pointer at all, so this
works from any application. Ctrl+Shift+F9 avoids Ctrl+Alt (= AltGr on Polish and
Ukrainian layouts, which types letters).
"""

import ctypes
import logging
import threading
from ctypes import wintypes

logger = logging.getLogger(__name__)

MOD_CONTROL, MOD_SHIFT, MOD_NOREPEAT = 0x0002, 0x0004, 0x4000
VK_F9 = 0x78
WM_HOTKEY, WM_QUIT = 0x0312, 0x0012
HOTKEY_ID = 0xA770
HOTKEY_LABEL = "Ctrl+Shift+F9"


class GlobalHotkey:
    def __init__(self, callback, modifiers=MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, vk=VK_F9):
        self._callback = callback
        self._modifiers, self._vk = modifiers, vk
        self._thread = None
        self._thread_id = None
        self._ready = threading.Event()
        self.registered = False

    def start(self):
        """Register in a dedicated message-loop thread; True when the hotkey is active."""
        self._thread = threading.Thread(target=self._run, name="hotkey", daemon=True)
        self._thread.start()
        self._ready.wait(2.0)
        return self.registered

    def _run(self):
        user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
        self._thread_id = kernel32.GetCurrentThreadId()
        self.registered = bool(user32.RegisterHotKey(None, HOTKEY_ID, self._modifiers, self._vk))
        if not self.registered:
            logger.warning("Hotkey %s is already used by another program", HOTKEY_LABEL)
        self._ready.set()
        if not self.registered:
            return
        message = wintypes.MSG()
        try:
            while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
                if message.message == WM_HOTKEY and message.wParam == HOTKEY_ID:
                    try:
                        self._callback()
                    except Exception:
                        logger.exception("Hotkey callback failed")
        finally:
            user32.UnregisterHotKey(None, HOTKEY_ID)

    def stop(self):
        if self._thread_id and self.registered:
            ctypes.windll.user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
        if self._thread is not None:
            self._thread.join(1.0)
        self.registered = False
