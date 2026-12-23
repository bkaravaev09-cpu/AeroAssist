from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from core import vision_tracker as vision


@pytest.fixture
def tracker():
    tracker = vision.VisionTracker()
    tracker.face_mesh = MagicMock()
    tracker.face_mesh.process.return_value = SimpleNamespace(
        multi_face_landmarks=[SimpleNamespace(landmark=[SimpleNamespace(x=0.5, y=0.55)] * 468)]
    )
    tracker.is_calibrated = True
    tracker.calculate_ear = MagicMock(return_value=0.3)
    return tracker


def frame(tracker, now, left, right, assistant=None, pause=None):
    tracker.calculate_ear.side_effect = [left, right]
    with patch.object(vision.time, "time", return_value=now):
        tracker.process_frame(object(), assistant, pause)


def test_long_eye_closure_triggers_once_until_reopened(tracker):
    callback = MagicMock()
    for now in (10, 12, 13):
        frame(tracker, now, 0.05, 0.05, assistant=callback)
    callback.assert_called_once()
    frame(tracker, 14, 0.3, 0.3)
    frame(tracker, 15, 0.05, 0.05, assistant=callback)
    frame(tracker, 17, 0.05, 0.05, assistant=callback)
    assert callback.call_count == 2


def test_four_fast_blinks_pause_tracking(tracker):
    callback = MagicMock()
    for now in (10, 10.5, 11, 11.5):
        frame(tracker, now, 0.05, 0.05, pause=callback)
        frame(tracker, now + 0.25, 0.3, 0.3, pause=callback)
    callback.assert_called_once()


def test_four_blinks_stop_camera_session_and_allow_restart(tracker, app):
    app._stop_event.clear()
    app._tracking_state = "running"
    app.camera_thread = MagicMock()
    app.camera_thread.is_alive.return_value = False
    for now in (10, 10.5, 11, 11.5):
        frame(tracker, now, 0.05, 0.05, pause=app.pause_tracking_from_gesture)
        frame(tracker, now + 0.25, 0.3, 0.3, pause=app.pause_tracking_from_gesture)
    assert app._stop_event.is_set()
    app.label_status.configure.assert_not_called()
    app._worker_events.put((app._session_id, "stopped", None))
    app._poll_worker_events()
    assert app._tracking_state == "stopped"
    with patch("main.threading.Thread") as thread:
        app.toggle_system()
    thread.return_value.start.assert_called_once()
    assert not app._stop_event.is_set()


def test_slow_blinks_do_not_pause(tracker):
    callback = MagicMock()
    for now in (10, 14, 18, 22):
        frame(tracker, now, 0.05, 0.05, pause=callback)
        frame(tracker, now + 0.1, 0.3, 0.3)
    callback.assert_not_called()


def test_reflex_blinks_and_threshold_jitter_do_not_pause(tracker):
    callback = MagicMock()
    for now in (10, 10.5, 11, 11.5):  # reflex blinks: too short to count
        frame(tracker, now, 0.05, 0.05, pause=callback)
        frame(tracker, now + 0.1, 0.3, 0.3, pause=callback)
    callback.assert_not_called()
    tracker.blink_threshold = 0.2
    for step in range(20):  # values hovering around the threshold are one closure
        value = 0.19 if step % 2 else 0.21
        frame(tracker, 20 + step * 0.2, value, value, pause=callback)
    callback.assert_not_called()


def test_left_wink_click_is_debounced(tracker):
    with patch.object(vision, "win32_click") as click:
        # Left eye closes then opens quickly → single click #1
        frame(tracker, 10, 0.05, 0.3)
        frame(tracker, 10.1, 0.3, 0.3)
        # Left eye closes then opens again → single click #2
        frame(tracker, 11, 0.05, 0.3)
        frame(tracker, 11.1, 0.3, 0.3)
        assert click.call_count == 2


def test_no_face_produces_no_cursor_action(tracker):
    tracker.process_frame(object())
    assert len(tracker.get_preview_landmarks()) == 468
    tracker.face_mesh.process.reset_mock()
    tracker.face_mesh.process.return_value.multi_face_landmarks = None
    with patch.object(vision, "win32_move") as move:
        tracker.process_frame(object())
        move.assert_not_called()
    assert tracker.get_preview_landmarks() == ()
    tracker.face_mesh.process.assert_called_once()


def test_calibration_uses_25_frames(tracker):
    tracker.is_calibrated = False
    for _ in range(25):
        tracker.process_frame(object())
    assert tracker.is_calibrated
    assert tracker.blink_threshold == pytest.approx(0.195)
    assert tracker.center_x == 0.5


def test_vision_routes_head_position_to_cursor_controller(tracker):
    with (
        patch.object(
            tracker.cursor_controller, "update_head", return_value=(120.4, 180.7)
        ) as update,
        patch.object(vision, "win32_move") as move,
    ):
        tracker.process_frame(object())
    update.assert_called_once_with(0.5, 0.55, 0.5, 0.55)
    move.assert_called_once_with(120, 181)


def test_sensitivity_property_controls_actual_movement(tracker):
    nose = SimpleNamespace(x=0.5, y=0.55)
    tracker.face_mesh.process.return_value.multi_face_landmarks[0].landmark = [nose] * 468
    tracker.sensitivity = 1.0
    tracker.process_frame(object())
    nose.x = 0.53
    tracker.process_frame(object())
    low_distance = tracker.cursor_controller.position[0] - 960
    from core.cursor_controller import CursorController

    tracker.cursor_controller = CursorController(1920, 1080)
    tracker.sensitivity = 3.0
    nose.x = 0.5
    tracker.process_frame(object())
    nose.x = 0.53
    tracker.process_frame(object())
    high_distance = tracker.cursor_controller.position[0] - 960
    assert high_distance == pytest.approx(low_distance * 3)


def test_no_face_holds_position_and_reacquisition_does_not_jump(tracker):
    results = tracker.face_mesh.process.return_value
    detected = results.multi_face_landmarks
    tracker.process_frame(object())
    detected[0].landmark = [SimpleNamespace(x=0.55, y=0.55)] * 468
    tracker.process_frame(object())
    position = tracker.cursor_controller.position
    results.multi_face_landmarks = None
    with patch.object(vision, "win32_move") as move:
        tracker.process_frame(object())
        move.assert_not_called()
    assert tracker.cursor_controller.position == position
    detected[0].landmark = [SimpleNamespace(x=0.4, y=0.55)] * 468
    results.multi_face_landmarks = detected
    tracker.process_frame(object())
    assert tracker.cursor_controller.position == position


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), -0.1, 1.1, None])
def test_invalid_nose_does_not_move_or_poison_calibration(tracker, invalid):
    tracker.is_calibrated = False
    tracker.face_mesh.process.return_value.multi_face_landmarks[0].landmark = [
        SimpleNamespace(x=invalid, y=0.55)
    ] * 468
    with patch.object(vision, "win32_move") as move:
        tracker.process_frame(object())
        move.assert_not_called()
    assert tracker.calibration_nose_x == []


def test_calibration_collection_freezes_movement_but_preserves_eye_gestures(tracker):
    tracker.set_calibration_collecting(True)
    assistant, pause = MagicMock(), MagicMock()
    with patch.object(vision, "win32_move") as move, patch.object(vision, "win32_click") as click:
        # Left-eye click fires on release (short wink), so open the eye again.
        frame(tracker, 10, 0.05, 0.3)
        frame(tracker, 10.1, 0.3, 0.3)
        click.assert_called_once()
        frame(tracker, 11, 0.05, 0.05, assistant=assistant)
        frame(tracker, 13, 0.05, 0.05, assistant=assistant)
        assistant.assert_called_once()
        frame(tracker, 14, 0.3, 0.3)
        for now in (20, 20.5, 21, 21.5):
            frame(tracker, now, 0.05, 0.05, pause=pause)
            frame(tracker, now + 0.25, 0.3, 0.3, pause=pause)
        pause.assert_called_once()
        move.assert_not_called()
    assert tracker.get_head_position() == (0.5, 0.55)
    tracker.set_calibration_collecting(False)
    with patch.object(vision, "win32_move") as move:
        frame(tracker, 30, 0.3, 0.3)
    move.assert_called_once()


def test_head_sample_clears_on_missing_face(tracker):
    tracker.process_frame(object())
    assert tracker.get_head_position() is not None
    tracker.face_mesh.process.return_value.multi_face_landmarks = None
    tracker.process_frame(object())
    assert tracker.get_head_position() is None


def head_frame(tracker, now, left, right, nose_y, assistant=None):
    points = [SimpleNamespace(x=0.5, y=0.55) for _ in range(468)]
    points[4] = SimpleNamespace(x=0.5, y=nose_y)
    tracker.face_mesh.process.return_value = SimpleNamespace(
        multi_face_landmarks=[SimpleNamespace(landmark=points)]
    )
    frame(tracker, now, left, right, assistant=assistant)


@pytest.mark.parametrize("nose_y,sign", [(0.50, 1), (0.60, -1)])
def test_right_eye_hold_with_head_tilt_scrolls_continuously(tracker, nose_y, sign):
    tracker.center_y = 0.55
    with (
        patch.object(vision, "win32_scroll") as scroll,
        patch.object(vision, "win32_move") as move,
        patch.object(vision, "win32_right_click") as right_click,
    ):
        for step in range(10):
            head_frame(tracker, 10 + step * 0.2, 0.3, 0.05, nose_y)
        head_frame(tracker, 12.5, 0.3, 0.3, 0.55)
    # Head raised -> wheel up (positive), lowered -> wheel down; repeats while held.
    # The first frame (0 s) and the one at 0.2 s are inside the 0.3 s scroll delay.
    assert scroll.call_count == 8
    assert all(call.args[0] == sign * vision.WHEEL_DELTA for call in scroll.call_args_list)
    # The cursor stays over the page while scrolling; no right click on release.
    assert move.call_count <= 1
    right_click.assert_not_called()


def test_small_head_offset_with_right_eye_does_not_scroll(tracker):
    tracker.center_y = 0.55
    with patch.object(vision, "win32_scroll") as scroll:
        for step in range(5):
            head_frame(tracker, 10 + step * 0.2, 0.3, 0.05, 0.57)
    scroll.assert_not_called()


def test_scroll_threshold_follows_five_point_calibration(tracker):
    from core.calibration import CalibrationParameters

    tracker.apply_calibration(CalibrationParameters(0.5, 0.5, 0.4, 0.6, 0.45, 0.55))
    # Calibrated up range is only 0.05, so a 0.03 lift is already a scroll.
    assert tracker.scroll_direction(0.47) == 1
    assert tracker.scroll_direction(0.53) == -1
    assert tracker.scroll_direction(0.505) == 0


def test_squinting_left_eye_during_right_wink_is_not_both_eyes_closed(tracker):
    # Left eye squints below the blink threshold (0.15) but is still far more open.
    assistant = MagicMock()
    with patch.object(vision, "win32_scroll") as scroll:
        for step in range(12):
            head_frame(tracker, 10 + step * 0.2, 0.13, 0.04, 0.60, assistant=assistant)
    assistant.assert_not_called()
    assert scroll.called


def make_face(center_x, center_y, size):
    """A fake face: corner points spanning ``size`` and the nose at the centre."""
    points = [SimpleNamespace(x=center_x, y=center_y)] * 468
    points[0] = SimpleNamespace(x=center_x - size / 2, y=center_y - size / 2)
    points[1] = SimpleNamespace(x=center_x + size / 2, y=center_y + size / 2)
    return SimpleNamespace(landmark=points[:4] + [SimpleNamespace(x=center_x, y=center_y)])


def test_biggest_face_is_the_user(tracker):
    user, bystander = make_face(0.5, 0.5, 0.4), make_face(0.8, 0.3, 0.15)
    assert tracker.select_face([bystander, user]) is user


def test_tracked_face_is_not_stolen_by_a_slightly_bigger_one(tracker):
    user = make_face(0.4, 0.5, 0.30)
    tracker._last_nose = (0.4, 0.5)
    slightly_bigger = make_face(0.75, 0.5, 0.36)
    assert tracker.select_face([slightly_bigger, user]) is user


def test_much_bigger_face_takes_over(tracker):
    tracker._last_nose = (0.4, 0.5)
    small = make_face(0.4, 0.5, 0.1)
    big = make_face(0.75, 0.5, 0.5)
    assert tracker.select_face([small, big]) is big


def test_practice_mode_reports_gestures_without_acting(tracker):
    tracker.practice_mode = True
    assistant, pause = MagicMock(), MagicMock()
    with (
        patch.object(vision, "win32_click") as click,
        patch.object(vision, "win32_right_click") as right_click,
    ):
        frame(tracker, 10, 0.05, 0.3)
        frame(tracker, 10.1, 0.3, 0.3)
        frame(tracker, 11, 0.3, 0.05)
        frame(tracker, 11.1, 0.3, 0.3)
        for now in (20, 22, 23):
            frame(tracker, now, 0.05, 0.05, assistant=assistant, pause=pause)
        click.assert_called_once()  # left clicks stay real: they press the window buttons
        right_click.assert_not_called()
    assistant.assert_not_called()
    events = tracker.take_gesture_events()
    assert "left_click" in events and "right_click" in events and "voice" in events
    assert tracker.take_gesture_events() == []


def test_short_right_wink_clicks_even_with_head_tilted(tracker):
    tracker.center_y = 0.3  # nose at 0.55 is far below the neutral height
    with (
        patch.object(vision, "win32_right_click") as right_click,
        patch.object(vision, "win32_scroll") as scroll,
    ):
        frame(tracker, 10, 0.3, 0.05)
        frame(tracker, 10.15, 0.3, 0.05)
        frame(tracker, 10.2, 0.3, 0.3)
        right_click.assert_called_once()
        scroll.assert_not_called()
