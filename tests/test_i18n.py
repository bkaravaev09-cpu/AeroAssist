import re
from unittest.mock import MagicMock, patch

import pytest

import main
from core import i18n
from core.translations import TRANSLATIONS
from core.voice_assistant import INTENTS, PolishVoiceAssistant

PLACEHOLDER = re.compile(r"\{(\w+)(?::[^}]*)?\}")


def test_every_language_has_the_same_keys_and_placeholders():
    reference = TRANSLATIONS["pl"]
    assert set(TRANSLATIONS) == set(i18n.LANGUAGES) == {"pl", "ru", "uk", "en"}
    for code, table in TRANSLATIONS.items():
        assert set(table) == set(reference), (code, set(table) ^ set(reference))
        for key, text in table.items():
            assert text.strip(), (code, key)
            assert set(PLACEHOLDER.findall(text)) == set(PLACEHOLDER.findall(reference[key])), (
                code,
                key,
            )


def test_every_translation_formats_with_its_placeholders():
    for code in TRANSLATIONS:
        for key, text in TRANSLATIONS[code].items():
            names = set(PLACEHOLDER.findall(text))
            values = {name: 1.5 if name != "saved" else "" for name in names}
            i18n.t(key, lang=code, **values)


def test_switching_language_and_fallbacks():
    assert i18n.t("start_tracking") == "Uruchom sterowanie"
    i18n.set_language("ru")
    assert i18n.t("start_tracking") == "Запустить управление"
    assert i18n.t("start_tracking", lang="en") == "Start control"
    assert i18n.set_language("xx") == "pl"
    assert i18n.t("no_such_key") == "no_such_key"
    assert i18n.language_code("Українська") == "uk"
    assert i18n.language_code("nope") is None


@pytest.mark.parametrize(
    "ui_language,expected",
    [(0x0415, "pl"), (0x0419, "ru"), (0x0422, "uk"), (0x0409, "en"), (0x040C, "pl")],
)
def test_detects_windows_display_language(ui_language, expected):
    kernel32 = MagicMock()
    kernel32.GetUserDefaultUILanguage.return_value = ui_language
    with patch.object(i18n.ctypes, "windll", MagicMock(kernel32=kernel32)):
        assert i18n.detect_system_language() == expected


def test_language_switch_rebuilds_interface_and_persists(app):
    app._content = MagicMock()
    app._build_ui = MagicMock()
    app.title = MagicMock()
    app.change_language("Русский")
    app.after.assert_called_once()
    app._apply_language("ru")
    assert i18n.get_language() == "ru"
    app.assistant.set_language.assert_called_with("ru")
    app._content.destroy.assert_called_once()
    app._build_ui.assert_called_once()
    app.title.assert_called_with(i18n.t("app_title"))
    assert main.SettingsStore().load().language == "ru"


def test_language_switch_cancels_open_wizards_and_retranslates_keyboard(app):
    app._content = MagicMock()
    app._build_ui = MagicMock()
    app.calibration_window = MagicMock()
    app.keyboard_window = MagicMock()
    app._apply_language("uk")
    app.calibration_window.cancel.assert_called_once()
    app.keyboard_window.set_layout.assert_called_with("UK")
    app.keyboard_window.retranslate.assert_called_once()


def test_status_text_follows_language_switch(app):
    app._set_status("status_stopped", "gray")
    i18n.set_language("en")
    app._render_status()
    assert app.label_status.configure.call_args.kwargs["text"] == "Status: Stopped"
    # A literal message (e.g. a camera error) is kept as it was.
    app._set_status(text="boom", color="orange")
    app._render_status()
    assert app.label_status.configure.call_args.kwargs["text"] == "boom"


def test_keyboard_opens_with_interface_language_and_saved_position(app):
    app.app_settings = main.replace(app.app_settings, keyboard_x=120, keyboard_y=340)
    i18n.set_language("uk")
    with patch("main.OnScreenKeyboard") as keyboard:
        app._create_keyboard()
    kwargs = keyboard.call_args.kwargs
    assert kwargs["layout"] == "UK" and kwargs["position"] == (120, 340)
    kwargs["on_moved"](50, 60)
    assert main.SettingsStore().load().keyboard_position == (50, 60)


# --- voice assistant in every language ---------------------------------
@pytest.fixture
def speaker():
    with patch("core.voice_assistant.sr.Recognizer"):
        assistant = PolishVoiceAssistant()
    assistant.speak = MagicMock()
    assistant._run_keyboard_action = MagicMock()
    return assistant


@pytest.mark.parametrize(
    "language,phrase,intent",
    [
        ("pl", "otwórz klawiaturę", "keyboard_open"),
        ("pl", "zmień język klawiatury", "keyboard_language"),
        ("ru", "открой клавиатуру", "keyboard_open"),
        ("ru", "закрой клавиатуру", "keyboard_close"),
        ("ru", "смени язык", "keyboard_language"),
        ("uk", "відкрий клавіатуру", "keyboard_open"),
        ("uk", "сховай клавіатуру", "keyboard_close"),
        ("uk", "зміни мову", "keyboard_language"),
        ("en", "open keyboard", "keyboard_open"),
        ("en", "close keyboard", "keyboard_close"),
        ("ru", "блокнот", "notepad"),
        ("uk", "калькулятор", "calculator"),
        ("en", "show desktop", "desktop"),
        ("ru", "рабочий стол", "desktop"),
        ("uk", "ютуб", "youtube"),
        ("en", "weather tomorrow", None),
    ],
)
def test_voice_intents_per_language(speaker, language, phrase, intent):
    speaker.set_language(language)
    assert speaker.match_intent(phrase) == intent


def test_every_intent_has_phrases_in_every_language():
    for name, phrases in INTENTS:
        assert set(phrases) == {"pl", "ru", "uk", "en"}, name
        assert all(phrases[code] for code in phrases), name


def test_voice_uses_recognition_locale_and_speaks_in_selected_language(speaker):
    speaker.set_language("uk")
    speaker.recognizer.recognize_google.return_value = "Відкрий клавіатуру"
    with patch("core.voice_assistant.sr.Microphone"):
        speaker.listen_and_execute()
    assert speaker.recognizer.recognize_google.call_args.kwargs == {"language": "uk-UA"}
    spoken = [call.args[0] for call in speaker.speak.call_args_list]
    assert spoken == ["Слухаю команду", "Відкриваю екранну клавіатуру"]
    speaker._run_keyboard_action.assert_called_once_with("open")


def test_search_query_is_cleaned_and_url_encoded(speaker):
    speaker.set_language("ru")
    with patch("core.voice_assistant.webbrowser.open") as browser:
        speaker._dispatch("найди рецепт борща & пирожки #1")
    browser.assert_called_once_with(
        "https://www.google.com/search?q=%D1%80%D0%B5%D1%86%D0%B5%D0%BF%D1%82+%D0%B1%D0%BE%D1%80%D1%89%D0%B0+%26+%D0%BF%D0%B8%D1%80%D0%BE%D0%B6%D0%BA%D0%B8+%231"
    )
