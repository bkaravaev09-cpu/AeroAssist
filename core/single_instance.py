"""Allow only one running copy: two copies would fight over the camera and cursor."""

import ctypes

from core.version import APP_NAME

ERROR_ALREADY_EXISTS = 183
MUTEX_NAME = f"Local\\{APP_NAME}.SingleInstance"


class SingleInstance:
    """Holds a named mutex for the lifetime of the process."""

    def __init__(self, name=MUTEX_NAME):
        self.name = name
        self._handle = None
        self.already_running = False

    def acquire(self):
        """True for the first instance; False when another copy already runs."""
        kernel32 = ctypes.windll.kernel32
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        handle = kernel32.CreateMutexW(None, False, self.name)
        already = kernel32.GetLastError() == ERROR_ALREADY_EXISTS
        if already:
            if handle:
                kernel32.CloseHandle(ctypes.c_void_p(handle))
            self.already_running = True
            return False
        self._handle = handle
        return True

    def release(self):
        if self._handle:
            ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(self._handle))
            self._handle = None


def show_already_running_message(text, title=APP_NAME):
    MB_OK_ICONINFORMATION = 0x40
    ctypes.windll.user32.MessageBoxW(None, text, title, MB_OK_ICONINFORMATION)
