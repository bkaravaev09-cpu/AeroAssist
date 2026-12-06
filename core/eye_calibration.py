"""Explicit eye calibration: measure open and closed eye aspect ratios (EAR).

The blink threshold used to be derived silently from the first 25 frames, assuming
the eyes were open and looking at the camera. People with narrow eyes, glasses or a
head turned away got a threshold that fired clicks by accident (or never). Measuring
both states puts the threshold between them for each person.
"""

import math
from dataclasses import dataclass
from statistics import median

from core.i18n import t

MIN_SAMPLES = 15
MIN_GAP = 0.04  # open and closed EAR must differ at least this much
THRESHOLD_POSITION = 0.45  # 0 = closed value, 1 = open value
THRESHOLD_LIMITS = (0.03, 0.5)


class EyeCalibrationError(ValueError):
    """A message suitable for showing in the wizard."""


@dataclass(frozen=True)
class EyeCalibrationResult:
    open_ear: float
    closed_ear: float
    threshold: float


def valid_ear(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and 0.0 <= value <= 1.0
    )


class EyeCalibrator:
    def __init__(self):
        self.samples = {"open": [], "closed": []}

    def reset(self, phase=None):
        for name in [phase] if phase else list(self.samples):
            self.samples[name] = []

    def add(self, phase, ear):
        """Add a ``(left, right)`` sample; invalid samples are ignored. Returns True if kept."""
        if phase not in self.samples or ear is None or len(ear) != 2:
            return False
        if not all(valid_ear(value) for value in ear):
            return False
        self.samples[phase].append((ear[0] + ear[1]) / 2.0)
        return True

    def result(self):
        open_values, closed_values = self.samples["open"], self.samples["closed"]
        if len(open_values) < MIN_SAMPLES:
            raise EyeCalibrationError(t("eye_err_open_samples"))
        if len(closed_values) < MIN_SAMPLES:
            raise EyeCalibrationError(t("eye_err_closed_samples"))
        open_ear, closed_ear = median(open_values), median(closed_values)
        if open_ear - closed_ear < MIN_GAP:
            raise EyeCalibrationError(t("eye_err_gap"))
        threshold = closed_ear + (open_ear - closed_ear) * THRESHOLD_POSITION
        threshold = min(THRESHOLD_LIMITS[1], max(THRESHOLD_LIMITS[0], threshold))
        return EyeCalibrationResult(open_ear, closed_ear, threshold)
