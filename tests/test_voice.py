from unittest.mock import MagicMock, patch

import pytest

from core import voice_assistant as voice
from core.app_settings import AppSettings
from core.voice_assistant import PolishVoiceAssistant


@pytest.fixture
def assistant():
    with patch.object(voice.sr, "Recognizer"), patch.object(voice.sr, "Microphone"):
        assistant = voice.PolishVoiceAssistant()
        assistant.speak = MagicMock()
        yield assistant


def test_polish_recognition_and_dispatch(assistant):
    heard = patch.object(voice.offline_speech, "transcribe", return_value="YOUTUBE")
    with heard, patch.object(voice.webbrowser, "open") as browser:
        assistant.listen_and_execute()
    browser.assert_called_once_with("https://youtube.com")
    assistant.recognizer.recognize_google.assert_not_called()
    assert assistant.recognizer.listen.call_args.kwargs == {"timeout": 5, "phrase_time_limit": 5}
    voice.sr.Microphone.return_value.__exit__.assert_called_once()


@pytest.mark.parametrize("error", [voice.sr.WaitTimeoutError, voice.sr.UnknownValueError, OSError])
def test_microphone_errors_are_handled(assistant, error):
    assistant.recognizer.listen.side_effect = error()
    assistant.listen_and_execute()
    assert assistant.speak.call_count == 2
    assistant.recognizer.recognize_google.assert_not_called()


@pytest.mark.parametrize(
    "command,action",
    [
        ("otwórz klawiaturę", "open"),
        ("uruchom klawiaturę", "open"),
        ("klawiatura", "open"),
        ("zamknij klawiaturę", "close"),
        ("zmień język", "language"),
    ],
)
def test_keyboard_voice_commands(assistant, command, action):
    callback = MagicMock()
    assistant.set_keyboard_callback(callback)
    assistant._dispatch(command)
    callback.assert_called_once_with(action)


def test_open_keyboard_never_closes_an_open_keyboard():
    from main import AeroAssistApp

    app = AeroAssistApp.__new__(AeroAssistApp)
    app.keyboard_window = None
    app.app_settings = AppSettings()
    with patch("main.OnScreenKeyboard") as keyboard:
        keyboard.return_value.winfo_exists.return_value = True
        app.open_keyboard_ui()
        app.open_keyboard_ui()
    keyboard.assert_called_once()
    keyboard.return_value.destroy.assert_not_called()
    keyboard.return_value.lift.assert_called_once()


def test_speech_engine_failure_is_handled():
    assistant = voice.PolishVoiceAssistant()
    with patch.object(assistant, "_get_engine", side_effect=RuntimeError("no audio")):
        assistant.speak("test")


@pytest.mark.parametrize(
    "phrase", ["zmień okna", "zmien okno", "przełęcz okna", "okna", "zmień okna zmień okna"]
)
def test_window_command_tolerates_recognition_variants(phrase):
    assert PolishVoiceAssistant().match_intent(phrase) == "window"


@pytest.mark.parametrize(
    "free,limited,expected",
    [
        ("pól pit", "pulpit", "pulpit"),  # mishearing rescued by the command list
        ("dzień dobry", "[unk]", "dzień dobry"),  # ordinary speech is not forced
        ("szukaj pogoda", "pulpit", "szukaj pogoda"),  # free text wins for search
    ],
)
def test_offline_recognition_prefers_known_commands(free, limited, expected):
    speaker = PolishVoiceAssistant()
    with patch.object(
        voice.offline_speech,
        "transcribe",
        side_effect=lambda pcm, phrases=None: limited if phrases else free,
    ):
        assert speaker.recognize(MagicMock()) == expected
