"""Log to a rotating file; a windowed exe has no console to show errors in."""

import logging
import sys
import threading
from logging.handlers import RotatingFileHandler

from core.paths import logs_dir
from core.version import APP_NAME, __version__

LOG_NAME = "aeroassist.log"
_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


class _StreamToLogger:
    """Route ``print`` output (the gesture/voice code prints) into the log file."""

    def __init__(self, logger, level):
        self._logger, self._level, self._buffer = logger, level, ""

    def write(self, text):
        self._buffer += text
        while "\n" in self._buffer:
            line, self._buffer = self._buffer.split("\n", 1)
            if line.strip():
                self._logger.log(self._level, line.rstrip())
        return len(text)

    def flush(self):
        if self._buffer.strip():
            self._logger.log(self._level, self._buffer.rstrip())
        self._buffer = ""

    def isatty(self):
        return False


def setup_logging(directory=None, level=logging.INFO, capture_streams=True):
    """Install the file handler, an uncaught-exception hook and stdout capture."""
    directory = directory or logs_dir()
    root = logging.getLogger()
    root.setLevel(level)
    for handler in list(root.handlers):
        if getattr(handler, "_aeroassist", False):
            root.removeHandler(handler)
            handler.close()
    try:
        directory.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            directory / LOG_NAME, maxBytes=512 * 1024, backupCount=3, encoding="utf-8"
        )
        handler.setFormatter(logging.Formatter(_FORMAT))
        handler._aeroassist = True
        root.addHandler(handler)
    except OSError:
        # Logging must never stop the application from starting.
        pass

    def log_uncaught(exc_type, exc, tb):
        logging.getLogger("uncaught").critical("Uncaught exception", exc_info=(exc_type, exc, tb))

    sys.excepthook = log_uncaught
    threading.excepthook = lambda args: log_uncaught(
        args.exc_type, args.exc_value, args.exc_traceback
    )
    if capture_streams:
        # Without a console (windowed exe) both streams are None.
        if sys.stdout is None or not getattr(sys.stdout, "isatty", lambda: False)():
            sys.stdout = _StreamToLogger(logging.getLogger("stdout"), logging.INFO)
        if sys.stderr is None or not getattr(sys.stderr, "isatty", lambda: False)():
            sys.stderr = _StreamToLogger(logging.getLogger("stderr"), logging.WARNING)
    logging.getLogger(APP_NAME).info("%s %s started", APP_NAME, __version__)
    return directory / LOG_NAME
