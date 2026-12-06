# Interface language and movable keyboard

## Languages

The picker at the top of the main window switches the whole interface between
**Polski, Русский, Українська and English** immediately, without a restart. The
choice is stored in `%LOCALAPPDATA%\AeroAssist\settings.json`
(`version`, `settings.language`, `settings.keyboard_x/keyboard_y`). On the very
first start the language follows the Windows display language; Polish is used when
that language is not supported. Open calibration windows are closed when the
language changes, because they hold already translated texts.

All texts live in `core/translations.py`; `core/i18n.py` provides `t("key", **values)`.
`tests/test_i18n.py` fails when a language misses a key or changes a `{placeholder}`.
To add a language, add a table to `TRANSLATIONS`, an entry to `i18n.LANGUAGES` /
`SPEECH_LOCALES` and phrases to `INTENTS` in `core/voice_assistant.py`.

## Voice assistant

Recognition language, spoken answers and the command phrases follow the interface
language (`pl-PL`, `ru-RU`, `uk-UA`, `en-US`). The phrases are listed per language in
the in-app instructions. Speech output uses an installed Windows voice for the
language when there is one (Ukrainian voices are often missing and then the default
voice is used). Recognition uses Google Web Speech and needs an internet connection.

## On-screen keyboard

* Layouts: PL (with Ą Ć Ę Ł Ń Ó Ś Ź Ż), RU, UK, EN; the **language key** cycles them,
  and a language change in the interface selects the matching layout. Keys scale with
  the window, so nothing is clipped. `Aa` capitalises the next letter only.
* Moving: drag the top bar with a mouse, **or click the bar once** (the keyboard now
  follows the cursor), move the cursor to the new spot and click again — this works
  with head control, which cannot hold a mouse button. ▲/▼ jump to the top/bottom
  edge. The position is remembered between starts and is always kept on screen.
