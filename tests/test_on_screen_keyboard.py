import ctypes
import os
from unittest.mock import MagicMock, patch

import pytest

from core import on_screen_keyboard as osk


def test_input_struct_matches_win32_size():
    # SendInput fails (and types nothing) unless cbSize == sizeof(INPUT):
    # 40 bytes on 64-bit Windows, 28 on 32-bit.
    expected = 40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28
    assert ctypes.sizeof(osk.INPUT) == expected


def test_send_unicode_char_passes_two_events_with_correct_size():
    user32 = MagicMock()
    with patch.object(osk, "user32", user32):
        osk.send_unicode_char("ж")
    count, _, size = user32.SendInput.call_args.args
    assert count == 2 and size == ctypes.sizeof(osk.INPUT)


def _fake_user32(foreground, pids):
    user32 = MagicMock()
    user32.GetForegroundWindow.return_value = foreground

    def thread_pid(hwnd, pid_ref):
        pid_ref._obj.value = pids[hwnd]
        return 1

    user32.GetWindowThreadProcessId.side_effect = thread_pid
    user32.IsWindowVisible.return_value = True
    user32.GetWindowLongW.return_value = 0
    user32.GetWindowTextLengthW.return_value = 5
    user32.IsWindow.return_value = True
    return user32


def test_restores_target_when_aeroassist_window_is_foreground():
    user32 = _fake_user32(foreground=1, pids={1: os.getpid(), 2: os.getpid() + 1})
    keyboard = osk.OnScreenKeyboard.__new__(osk.OnScreenKeyboard)
    keyboard._target_hwnd = 2
    with patch.object(osk, "user32", user32), patch.object(osk.time, "sleep"):
        keyboard._restore_target_focus()
    user32.SetForegroundWindow.assert_called_once_with(2)


def test_keeps_focus_when_other_application_is_foreground():
    user32 = _fake_user32(foreground=3, pids={3: os.getpid() + 1})
    keyboard = osk.OnScreenKeyboard.__new__(osk.OnScreenKeyboard)
    keyboard._target_hwnd = 2
    with patch.object(osk, "user32", user32):
        keyboard._restore_target_focus()
    user32.SetForegroundWindow.assert_not_called()


def test_own_windows_are_never_typing_targets():
    user32 = _fake_user32(foreground=1, pids={1: os.getpid(), 2: os.getpid() + 1})
    with patch.object(osk, "user32", user32):
        assert not osk.is_target_candidate(1)
        assert osk.is_target_candidate(2)


def test_layouts_fit_the_grid_and_have_expected_keys():
    for code in osk.LAYOUT_ORDER:
        layout = osk.build_layout(code)
        for row in layout:
            assert sum(units for _, units in row) <= osk.MAX_UNITS, (code, row)
        keys = [key for row in layout for key, _ in row]
        assert {"BKSP", "ENTER", "SPACE", "CLOSE", "LANG", "SHIFT", ".", ","} <= set(keys)
        assert all(len(key) == 1 or key.isupper() for key in keys)
    polish = {key for row in osk.build_layout("PL") for key, _ in row}
    assert set("ĄĆĘŁŃÓŚŹŻ") <= polish
    assert {"Ї", "Є", "Ґ", "І"} <= {key for row in osk.build_layout("UK") for key, _ in row}
    assert {"Ё", "Ъ", "Э"} <= {key for row in osk.build_layout("RU") for key, _ in row}


@pytest.mark.parametrize(
    "x,y,expected",
    [(100, 100, (100, 100)), (-50, -9, (0, 0)), (5000, 5000, (920, 680)), (919, 680, (919, 680))],
)
def test_clamp_keeps_keyboard_on_screen(x, y, expected):
    assert osk.clamp_position(x, y, 1000, 400, 1920, 1080) == expected


def make_movable():
    keyboard = osk.OnScreenKeyboard.__new__(osk.OnScreenKeyboard)
    keyboard._closed = False
    keyboard._follow = False
    keyboard._follow_job = None
    keyboard._press = None
    keyboard._dragged = False
    keyboard.on_moved = MagicMock()
    keyboard._size_px = (1000, 400)
    keyboard._screen = (1920, 1080)
    keyboard._pos = (400, 600)
    # Tk reports the old place until it processes the move: must never be used.
    keyboard.winfo_x = MagicMock(return_value=-1)
    keyboard.winfo_y = MagicMock(return_value=-1)
    keyboard.geometry = MagicMock()
    keyboard._osk_hwnd = MagicMock(return_value=1)
    keyboard.handle = MagicMock()
    keyboard.handle_label = MagicMock()
    keyboard.after = MagicMock(return_value="job")
    keyboard.after_cancel = MagicMock()
    keyboard.winfo_pointerxy = MagicMock(return_value=(700, 650))
    return keyboard


def event(x, y):
    return MagicMock(x_root=x, y_root=y)


def test_mouse_drag_moves_and_reports_once():
    keyboard = make_movable()
    keyboard._drag_start(event(500, 620))
    keyboard._drag_move(event(502, 621))  # below the threshold: still a click
    keyboard.geometry.assert_not_called()
    keyboard._drag_move(event(560, 580))
    keyboard.geometry.assert_called_with("+460+560")
    keyboard._drag_end(event(560, 580))
    keyboard.on_moved.assert_called_once_with(460, 560)
    assert not keyboard._follow


def test_click_picks_up_and_second_click_drops_for_head_control():
    keyboard = make_movable()
    keyboard._drag_start(event(500, 620))
    keyboard._drag_end(event(500, 620))  # a plain click on the bar
    assert keyboard._follow and keyboard._follow_offset == (100, 20)
    keyboard._follow_tick()  # the keyboard follows the cursor, keeping the grab point
    assert keyboard._pos == (600, 630)
    keyboard.on_moved.assert_not_called()
    keyboard._drag_start(event(700, 650))
    keyboard._drag_end(event(700, 650))  # second click: drop
    assert not keyboard._follow
    keyboard.on_moved.assert_called_once()
    keyboard.after_cancel.assert_called_with("job")


def test_edge_buttons_snap_to_top_and_bottom():
    keyboard = make_movable()
    keyboard._get_window_scaling = MagicMock(return_value=1.0)
    keyboard._snap_to_edge(top=True)
    keyboard.geometry.assert_called_with("+400+10")
    keyboard._snap_to_edge(top=False)
    keyboard.geometry.assert_called_with("+400+670")


def test_shift_applies_to_one_character_only():
    keyboard = osk.OnScreenKeyboard.__new__(osk.OnScreenKeyboard)
    keyboard._shift = False
    keyboard._shift_button = MagicMock()
    keyboard._restore_target_focus = MagicMock()
    keyboard._highlight_button = MagicMock()
    with patch.object(osk, "send_unicode_char") as send:
        keyboard._handle_key_click("SHIFT")
        keyboard._handle_key_click("Ж", MagicMock())
        keyboard._handle_key_click("Ж", MagicMock())
    assert [call.args[0] for call in send.call_args_list] == ["Ж", "ж"]


def test_language_button_cycles_through_all_layouts():
    keyboard = osk.OnScreenKeyboard.__new__(osk.OnScreenKeyboard)
    keyboard.current_lang = "PL"
    keyboard._render_keyboard = MagicMock()
    seen = []
    for _ in range(4):
        keyboard.toggle_language()
        seen.append(keyboard.current_lang)
    assert seen == ["RU", "UK", "EN", "PL"]
