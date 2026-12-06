"""Dwell click: clicking by holding the cursor still, for people who cannot blink."""

import math


class DwellClicker:
    """Fires once after the cursor stays within ``radius`` pixels for ``seconds``.

    After a click it waits until the cursor leaves the area, so holding still does
    not click repeatedly.
    """

    def __init__(self, seconds=1.2, radius=25.0):
        self.seconds = seconds
        self.radius = radius
        self.reset()

    def configure(self, seconds=None, radius=None):
        if seconds is not None:
            self.seconds = float(seconds)
        if radius is not None:
            self.radius = float(radius)
        self.reset()

    def reset(self):
        self._anchor = None
        self._since = None
        self._armed = True
        self.progress = 0.0

    def update(self, position, now):
        """Feed the current cursor position; True exactly when a click is due."""
        if position is None:
            self.reset()
            return False
        if self._anchor is None or math.dist(position, self._anchor) > self.radius:
            self._anchor, self._since, self._armed, self.progress = position, now, True, 0.0
            return False
        if not self._armed:
            return False
        elapsed = now - self._since
        self.progress = min(1.0, max(0.0, elapsed / self.seconds))
        if elapsed >= self.seconds:
            self._armed = False
            self.progress = 0.0
            return True
        return False
