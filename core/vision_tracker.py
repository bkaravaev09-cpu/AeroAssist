import collections
import ctypes
import math
import threading
import time
from ctypes import wintypes

import cv2
import mediapipe as mp
import numpy as np

from core.cursor_controller import CursorController
from core.dwell import DwellClicker

# ----------------- Win32 API & SendInput -----------------
user32 = ctypes.windll.user32


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.POINTER(wintypes.ULONG)),
    ]


class INPUT(ctypes.Structure):
    class _INPUT_UNION(ctypes.Union):
        _fields_ = [("mi", MOUSEINPUT)]

    _anonymous_ = ("_union",)
    _fields_ = [("type", wintypes.DWORD), ("_union", _INPUT_UNION)]


INPUT_MOUSE = 0
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_WHEEL = 0x0800
WHEEL_DELTA = 120


def win32_move(x, y):
    user32.SetCursorPos(int(x), int(y))


def win32_click():
    """Left click via SendInput."""
    _send_mouse(MOUSEEVENTF_LEFTDOWN)
    time.sleep(0.06)
    _send_mouse(MOUSEEVENTF_LEFTUP)


def win32_double_click():
    """Double left click via SendInput."""
    _send_mouse(MOUSEEVENTF_LEFTDOWN)
    time.sleep(0.04)
    _send_mouse(MOUSEEVENTF_LEFTUP)
    time.sleep(0.04)
    _send_mouse(MOUSEEVENTF_LEFTDOWN)
    time.sleep(0.04)
    _send_mouse(MOUSEEVENTF_LEFTUP)


def win32_right_click():
    """Right click via SendInput."""
    _send_mouse(MOUSEEVENTF_RIGHTDOWN)
    time.sleep(0.06)
    _send_mouse(MOUSEEVENTF_RIGHTUP)


def win32_scroll(delta):
    """Vertical scroll via SendInput."""
    inp = INPUT()
    inp.type = INPUT_MOUSE
    inp.mi.dwFlags = MOUSEEVENTF_WHEEL
    # mouseData is a DWORD; negative wheel deltas are passed as two's complement.
    inp.mi.mouseData = delta & 0xFFFFFFFF
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def _send_mouse(flag):
    inp = INPUT()
    inp.type = INPUT_MOUSE
    inp.mi.dwFlags = flag
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


# One face, like before: with more, MediaPipe runs its face detector on every frame
# (a second model per frame) and the cursor loses smoothness. It then follows the
# first face it locked on to, so a bystander does not take over the cursor.
MAX_FACES = 1
# A face that was tracked before keeps control unless another face is clearly bigger.
KEEP_FACE_AREA_RATIO = 0.6
FACE_JUMP_LIMIT = 0.2


def face_area(landmarks):
    xs = [point.x for point in landmarks]
    ys = [point.y for point in landmarks]
    return (max(xs) - min(xs)) * (max(ys) - min(ys))


# ----------------- VisionTracker -----------------
class VisionTracker:
    def __init__(self):
        self.screen_w = user32.GetSystemMetrics(0)
        self.screen_h = user32.GetSystemMetrics(1)

        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=MAX_FACES,
            refine_landmarks=True,
            min_detection_confidence=0.45,
            min_tracking_confidence=0.45,
        )

        # (left, top, width, height) of the area the head-controlled cursor covers.
        self.monitor = (0, 0, self.screen_w, self.screen_h)
        self.cursor_controller = CursorController(self.screen_w, self.screen_h)
        self._calibration_collecting = threading.Event()
        self._head_position = None
        self._last_ear = None
        self._last_nose = None
        # Practice mode (tutorial): gestures are only reported, never performed.
        self.practice_mode = False
        self._gesture_events = collections.deque(maxlen=64)

        # Eye gestures can be switched off (dwell click only) and tuned in settings.
        self.eye_gestures_enabled = True
        self.ASSISTANT_HOLD = 1.5
        self.BASE_SCROLL_INTERVAL = 0.12
        self._eye_threshold_fixed = False
        self.dwell = DwellClicker()
        self.dwell_enabled = False
        self._dwell_ring = None

        self.calibration_ear = []
        self.calibration_nose_x = []
        self.calibration_nose_y = []
        self.center_x = 0.5
        self.center_y = 0.55
        self.blink_threshold = 0.15
        self.is_calibrated = False

        # Левый глаз — ЛКМ (короткое моргание) / двойной клик (зажатие на LEFT_HOLD_THRESHOLD сек)
        self.LEFT_HOLD_THRESHOLD = 0.8
        self.left_eye_closed_start = None
        self.last_click_time = 0.0

        # Правый глаз — ПКМ / скролл (при удержании правого глаза + наклон головы)
        self.right_eye_closed_start = None
        self.right_scroll_triggered = False

        # Скролл при удержании правого глаза + наклон головы вверх/вниз
        # Holding the right eye with the head raised/lowered scrolls continuously
        # (one wheel notch per interval) and freezes the cursor over the page.
        self.scroll_active = False
        self.last_scroll_time = 0.0
        self.SCROLL_THRESHOLD = 0.035  # nose offset without five-point calibration
        self.SCROLL_MIN_THRESHOLD = 0.012
        self.SCROLL_RANGE_FRACTION = 0.35  # of the calibrated up/down head range
        self.SCROLL_INTERVAL = 0.12
        # A short right-eye wink is a right click even when the head is not level;
        # scrolling starts only after the eye has been held this long.
        self.SCROLL_DELAY = 0.3
        self.SCROLL_AMOUNT = WHEEL_DELTA

        # A wink squints the other eye as well, often below the blink threshold.
        # It still counts as a one-eye gesture while the other eye stays clearly
        # more open; otherwise it read as "both eyes closed".
        self.WINK_RATIO = 1.3
        self.PAUSE_MAX_RAISE = 0.03  # head raised more than this: pause blinks ignored
        self.REOPEN_FACTOR = 1.06
        self.PAUSE_BLINK_MIN = 0.18  # reflex blinks are shorter than this
        self.PAUSE_BLINK_MAX = 0.9
        self._left_down = self._right_down = False
        self._pause_blink_start = None
        self.PITCH_EAR_GAIN = 4.0  # EAR boost per unit of head raise (0.1 raise = +40%)
        self.WINK_OPEN_FACTOR = 0.8

        # Ассистент (> 1.5 сек удержания обоих глаз)
        self.eyes_closed_start = None
        self.assistant_triggered = False

        # Пауза слежения (4 моргания обоими глазами)
        self.both_eyes_was_closed = False
        self.blink_timestamps = []
        self.max_blink_window = 3.2
        self.last_blink_registered = 0.0
        self._preview_landmarks = None

    def _emit(self, name, always=False):
        """Record a recognised gesture; True when it should really be performed.

        Practice mode only suppresses gestures that could do harm. Left clicks stay
        real (``always``): with head control they are the only way to press the
        buttons of the practice window itself, e.g. to leave it.
        """
        self._gesture_events.append(name)
        return always or not self.practice_mode

    def take_gesture_events(self):
        events = []
        while True:
            try:
                events.append(self._gesture_events.popleft())
            except IndexError:
                return events

    def select_face(self, faces):
        """Pick the user among several detected faces: the biggest (closest) one.

        The face followed so far is kept while it is not much smaller than the
        biggest one, so a person walking behind does not steal the cursor.
        """
        if len(faces) == 1:
            return faces[0]
        scored = [(face_area(face.landmark), face) for face in faces]
        biggest_area, biggest = max(scored, key=lambda item: item[0])
        if self._last_nose is not None:
            last_x, last_y = self._last_nose

            def distance(item):
                nose = item[1].landmark[4]
                return math.hypot(nose.x - last_x, nose.y - last_y)

            area, face = min(scored, key=distance)
            if distance((area, face)) <= FACE_JUMP_LIMIT and area >= biggest_area * (
                KEEP_FACE_AREA_RATIO
            ):
                return face
        return biggest

    def get_preview_landmarks(self):
        """Snapshot the last detection only when the camera worker samples a preview."""
        if self._preview_landmarks is None:
            return ()
        return tuple((point.x, point.y) for point in self._preview_landmarks)

    def calculate_ear(self, landmarks, top_idx, bot_idx, left_idx, right_idx):
        top = np.array([landmarks[top_idx].x, landmarks[top_idx].y])
        bot = np.array([landmarks[bot_idx].x, landmarks[bot_idx].y])
        left = np.array([landmarks[left_idx].x, landmarks[left_idx].y])
        right = np.array([landmarks[right_idx].x, landmarks[right_idx].y])

        v = np.linalg.norm(top - bot)
        h = np.linalg.norm(left - right)
        return v / (h + 1e-6)

    @property
    def sensitivity(self):
        return self.cursor_controller.settings.sensitivity

    @sensitivity.setter
    def sensitivity(self, value):
        self.cursor_controller.configure(sensitivity=value)

    def configure_cursor(self, **changes):
        self.cursor_controller.configure(**changes)

    def reset_cursor(self):
        self.cursor_controller.reset()

    def apply_calibration(self, parameters):
        self.cursor_controller.set_calibration(parameters)

    def set_calibration_collecting(self, collecting):
        if collecting:
            self._calibration_collecting.set()
        else:
            self._calibration_collecting.clear()
        self.reset_cursor()

    def _update_dwell(self, position, now):
        if not self.dwell_enabled:
            return
        if self.dwell.update(position, now):
            if self._emit("dwell_click", always=True):
                win32_click()
            self.last_click_time = now
            print("[КЛИК] Клик по зависанию курсора")
        progress = self.dwell.progress
        self._dwell_ring = (
            (progress, (position[0] + self.monitor[0], position[1] + self.monitor[1]))
            if progress > 0
            else None
        )

    def get_head_position(self):
        return self._head_position

    def get_ear(self):
        """``(left, right)`` eye aspect ratios of the last frame, or None without a face."""
        return self._last_ear

    def set_monitor(self, rect):
        """Cover another screen area; ``rect`` is (left, top, width, height) in pixels."""
        left, top, width, height = (int(v) for v in rect)
        self.monitor = (left, top, width, height)
        self.screen_w, self.screen_h = width, height
        self.cursor_controller.set_screen(width, height)
        self.dwell.reset()

    def set_blink_threshold(self, value):
        """Use a measured threshold; None goes back to the automatic start-up estimate."""
        if value is None:
            self._eye_threshold_fixed = False
            return
        self.blink_threshold = float(value)
        self._eye_threshold_fixed = True

    def configure_gestures(
        self, enabled=None, double_click_hold=None, assistant_hold=None, scroll_speed=None
    ):
        if enabled is not None:
            self.eye_gestures_enabled = bool(enabled)
        if double_click_hold is not None:
            self.LEFT_HOLD_THRESHOLD = float(double_click_hold)
        if assistant_hold is not None:
            self.ASSISTANT_HOLD = float(assistant_hold)
        if scroll_speed is not None:
            self.SCROLL_INTERVAL = self.BASE_SCROLL_INTERVAL / float(scroll_speed)

    def configure_dwell(self, enabled=None, seconds=None, radius=None):
        if enabled is not None:
            self.dwell_enabled = bool(enabled)
            self._dwell_ring = None
        self.dwell.configure(seconds=seconds, radius=radius)

    def get_dwell_ring(self):
        """``(progress, (x, y))`` in screen pixels while a dwell click is charging."""
        return self._dwell_ring

    def scroll_direction(self, nose_y):
        """+1 = scroll up (head raised), -1 = scroll down, 0 = inside the neutral band."""
        calibration = self.cursor_controller.calibration
        if calibration is not None:
            offset = nose_y - calibration.center_y
            reach = (
                calibration.center_y - calibration.top_y
                if offset < 0
                else calibration.bottom_y - calibration.center_y
            )
            threshold = max(self.SCROLL_MIN_THRESHOLD, reach * self.SCROLL_RANGE_FRACTION)
        else:
            offset = nose_y - self.center_y
            threshold = self.SCROLL_THRESHOLD
        if abs(offset) <= threshold:
            return 0
        return 1 if offset < 0 else -1

    def process_frame(self, frame, on_assistant_trigger=None, on_shutdown_trigger=None):
        self._head_position = None
        self._last_ear = None
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(frame_rgb)
        self._preview_landmarks = None

        if not results.multi_face_landmarks:
            self._last_nose = None
            self.reset_cursor()
            self.dwell.reset()
            self._dwell_ring = None
            return

        landmarks = self.select_face(results.multi_face_landmarks).landmark
        self._preview_landmarks = landmarks
        now = time.time()

        nose = landmarks[4]
        if not all(
            isinstance(value, (int, float)) and math.isfinite(value) and 0.0 <= value <= 1.0
            for value in (nose.x, nose.y)
        ):
            self.reset_cursor()
            return
        left_ear = self.calculate_ear(landmarks, 159, 145, 33, 133)
        self._head_position = (nose.x, nose.y)
        self._last_nose = (nose.x, nose.y)
        right_ear = self.calculate_ear(landmarks, 386, 374, 362, 263)
        self._last_ear = (float(left_ear), float(right_ear))
        avg_ear = (left_ear + right_ear) / 2.0

        # 1. Автокалибровка посадки и разреза глаз (первые 25 кадров)
        if not self.is_calibrated:
            self.calibration_ear.append(avg_ear)
            self.calibration_nose_x.append(nose.x)
            self.calibration_nose_y.append(nose.y)

            if len(self.calibration_ear) >= 25:
                normal_open_ear = float(np.median(self.calibration_ear))
                if not self._eye_threshold_fixed:
                    self.blink_threshold = normal_open_ear * 0.65
                self.center_x = float(np.median(self.calibration_nose_x))
                self.center_y = float(np.median(self.calibration_nose_y))
                self.is_calibrated = True
                print(
                    f"[КАЛИБРОВКА] Центр лица: ({self.center_x:.3f}, {self.center_y:.3f}) | Порог глаз: {self.blink_threshold:.4f}"
                )
            return

        # Raising the head makes the eyes look narrower to the camera, so the lids
        # seem half closed: compensate in proportion to how far the head is raised.
        raised = max(0.0, self.center_y - nose.y)
        pitch_factor = 1.0 + self.PITCH_EAR_GAIN * raised
        left_ear *= pitch_factor
        right_ear *= pitch_factor
        # Hysteresis: a closed eye must open clearly before it counts as open again,
        # otherwise a value hovering at the threshold "blinks" many times a second.
        reopen = self.blink_threshold * self.REOPEN_FACTOR
        left_closed = left_ear < (reopen if self._left_down else self.blink_threshold)
        right_closed = right_ear < (reopen if self._right_down else self.blink_threshold)
        self._left_down, self._right_down = left_closed, right_closed
        open_floor = self.blink_threshold * self.WINK_OPEN_FACTOR
        left_wink = left_closed and (
            not right_closed or right_ear >= max(open_floor, left_ear * self.WINK_RATIO)
        )
        right_wink = right_closed and (
            not left_closed or left_ear >= max(open_floor, right_ear * self.WINK_RATIO)
        )
        both_closed = left_closed and right_closed and not (left_wink or right_wink)
        if not self.eye_gestures_enabled:
            # Head/dwell control only: blinking must never click, scroll or pause.
            left_wink = right_wink = both_closed = False

        # 2. Пауза отслеживания (4 осознанных моргания обоими глазами)
        # Counted when the eyes reopen: only closures longer than a reflex blink count.
        if both_closed:
            if self._pause_blink_start is None:
                self._pause_blink_start = now
        elif self._pause_blink_start is not None:
            held = now - self._pause_blink_start
            self._pause_blink_start = None
            # Aiming at the top of the screen squints the eyes: never a pause blink.
            if (
                self.PAUSE_BLINK_MIN <= held <= self.PAUSE_BLINK_MAX
                and raised <= self.PAUSE_MAX_RAISE
            ):
                self.blink_timestamps.append(now)
                self.blink_timestamps = [
                    t for t in self.blink_timestamps if now - t <= self.max_blink_window
                ]
                print(f"[ДЕТЕКТОР] Моргание: {len(self.blink_timestamps)}/4 ({held:.2f} с)")
                if len(self.blink_timestamps) >= 4:
                    print("[СИСТЕМА] Пауза слежения по 4 морганиям!")
                    self.blink_timestamps.clear()
                    if self._emit("pause") and on_shutdown_trigger:
                        on_shutdown_trigger()
                    return

        # 3. Голосовой ассистент (> 1.5 сек закрытия обоих глаз)
        if both_closed:
            if self.eyes_closed_start is None:
                self.eyes_closed_start = now
            elif (
                now - self.eyes_closed_start > self.ASSISTANT_HOLD
            ) and not self.assistant_triggered:
                self.assistant_triggered = True
                print("[ГОЛОС] Запуск ассистента...")
                if self._emit("voice") and on_assistant_trigger:
                    on_assistant_trigger()
        else:
            self.eyes_closed_start = None
            self.assistant_triggered = False

        # 4. Движение курсора
        # The cursor stays put while the right eye is held, so tilting the head to
        # scroll does not drag it off the page (also steadies right clicks).
        if not self._calibration_collecting.is_set() and not right_wink:
            position = self.cursor_controller.update_head(
                nose.x, nose.y, self.center_x, self.center_y
            )
            if position is not None:
                win32_move(
                    round(position[0]) + self.monitor[0], round(position[1]) + self.monitor[1]
                )
                self._update_dwell(position, now)
            else:
                self.dwell.reset()
                self._dwell_ring = None
        else:
            # Frozen cursor (wizards, scrolling): a dwell click must not fire meanwhile.
            self.dwell.reset()
            self._dwell_ring = None

        # 5. Клики глазом: левый — ЛКМ (короткое моргание) / двойной клик (зажатие левого глаза)
        if left_wink:
            if self.left_eye_closed_start is None:
                self.left_eye_closed_start = now
        else:
            if self.left_eye_closed_start is not None:
                hold_duration = now - self.left_eye_closed_start
                self.left_eye_closed_start = None
                if (now - self.last_click_time) > 0.35:
                    if hold_duration >= self.LEFT_HOLD_THRESHOLD:
                        if self._emit("double_click", always=True):
                            win32_double_click()
                        self.dwell.reset()
                        self.last_click_time = now
                        print("[КЛИК] Двойной левый клик (зажатие)")
                    else:
                        if self._emit("left_click", always=True):
                            win32_click()
                        self.dwell.reset()
                        self.last_click_time = now
                        print("[КЛИК] Левый клик по окну")

        # 6. Правый глаз — ПКМ или скролл (при удержании правого глаза + наклон головы)
        if right_wink:
            if self.right_eye_closed_start is None:
                self.right_eye_closed_start = now
                self.right_scroll_triggered = False
            # Скролл, пока правый глаз зажат и голова наклонена
            direction = None
            if now - self.right_eye_closed_start >= self.SCROLL_DELAY:
                direction = self.scroll_direction(nose.y)
            if direction and now - self.last_scroll_time >= self.SCROLL_INTERVAL:
                # Positive wheel delta scrolls up (head raised), negative scrolls down.
                if self._emit("scroll"):
                    win32_scroll(direction * self.SCROLL_AMOUNT)
                self.last_scroll_time = now
                if not self.right_scroll_triggered:
                    print(f"[СКРОЛЛ] {'вверх' if direction > 0 else 'вниз'}")
                self.right_scroll_triggered = True
        else:
            if self.right_eye_closed_start is not None and not self.right_scroll_triggered:
                hold_duration = now - self.right_eye_closed_start
                if hold_duration < 0.6:
                    if self._emit("right_click"):
                        win32_right_click()
                    print("[КЛИК] Правый клик")
            self.right_eye_closed_start = None
            self.right_scroll_triggered = False


# Phase 2: Double-click, right-click, drag, scroll gestures — ready for physical camera test
# Synthetic verification: tests/test_synthetic_gestures.py
