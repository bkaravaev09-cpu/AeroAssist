"""Camera discovery and opening shared by the worker and the setup screens."""

import logging
import threading

import cv2

logger = logging.getLogger(__name__)
MAX_CAMERAS = 6


def open_camera(index, stop_event=None):
    """Open camera ``index`` with DirectShow, then with the default backend.

    Returns an opened capture or None when ``stop_event`` is set meanwhile;
    raises RuntimeError when the camera cannot be opened at all.
    """
    for backend in (cv2.CAP_DSHOW, None):
        if stop_event is not None and stop_event.is_set():
            return None
        cap = None
        try:
            cap = (
                cv2.VideoCapture(index, backend) if backend is not None else cv2.VideoCapture(index)
            )
            if cap.isOpened():
                return cap
            logger.warning("Camera %s did not open with backend %s", index, backend)
        except Exception:
            logger.exception("Camera %s initialization failed with backend %s", index, backend)
        if cap is not None:
            try:
                cap.release()
            except Exception:
                logger.exception("Camera release failed")
    if stop_event is not None and stop_event.is_set():
        return None
    raise RuntimeError(f"Camera {index} unavailable with DirectShow and default backend")


def probe_cameras(max_index=MAX_CAMERAS, opener=None, reader=None):
    """Indices of cameras that deliver a frame. Slow (opens each one): run off the GUI thread.

    Must not be called while tracking runs: a busy camera cannot be opened twice.
    """
    working = []
    for index in range(max_index):
        cap = None
        try:
            cap = (opener or open_camera)(index)
            if cap is None:
                continue
            ok, frame = (reader or (lambda c: c.read()))(cap)
            if ok and frame is not None:
                working.append(index)
        except Exception:
            logger.debug("Camera %s is not available", index, exc_info=True)
        finally:
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    logger.exception("Camera release failed")
    return working


class CameraProbe:
    """Runs ``probe_cameras`` in a thread; the GUI polls ``result`` with ``after``."""

    def __init__(self, probe=probe_cameras):
        self._probe = probe
        self.result = None
        self.done = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()
        return self

    def _run(self):
        try:
            self.result = self._probe()
        except Exception:
            logger.exception("Camera probe failed")
            self.result = []
        finally:
            self.done.set()
