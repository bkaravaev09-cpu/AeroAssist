"""Tiny translation layer: ``t("key", name=value)`` in the selected UI language."""

import ctypes
import logging

from core.translations import TRANSLATIONS

logger = logging.getLogger(__name__)

LANGUAGES = {"pl": "Polski", "ru": "Русский", "uk": "Українська", "en": "English"}
DEFAULT_LANGUAGE = "pl"
# Recognition language codes for speech_recognition / Google Web Speech.
SPEECH_LOCALES = {"pl": "pl-PL", "ru": "ru-RU", "uk": "uk-UA", "en": "en-US"}

_current = DEFAULT_LANGUAGE


def set_language(code):
    """Select the UI language; unknown codes fall back to the default."""
    global _current
    _current = code if code in LANGUAGES else DEFAULT_LANGUAGE
    return _current


def get_language():
    return _current


def language_name(code):
    return LANGUAGES.get(code, LANGUAGES[DEFAULT_LANGUAGE])


def language_code(name):
    """Reverse lookup of the language picker's display name."""
    for code, label in LANGUAGES.items():
        if label == name:
            return code
    return None


def t(key, lang=None, **values):
    table = TRANSLATIONS.get(lang or _current, TRANSLATIONS[DEFAULT_LANGUAGE])
    text = table.get(key)
    if text is None:
        text = TRANSLATIONS["en"].get(key, key)
    if values:
        try:
            return text.format(**values)
        except (KeyError, IndexError, ValueError):
            logger.exception("Bad translation placeholders for %r", key)
    return text


def detect_system_language():
    """Best match for the Windows display language; Polish when unsupported."""
    try:
        lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
    except Exception:
        return DEFAULT_LANGUAGE
    primary = lang_id & 0x3FF  # LANGID primary language
    return {0x15: "pl", 0x19: "ru", 0x22: "uk", 0x09: "en"}.get(primary, DEFAULT_LANGUAGE)
