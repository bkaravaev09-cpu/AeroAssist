import ctypes
import subprocess
import unicodedata
import webbrowser
from urllib.parse import quote_plus

import pyttsx3
import speech_recognition as sr

from core import offline_speech
from core.i18n import DEFAULT_LANGUAGE, SPEECH_LOCALES, t

# Voice commands per language. An intent matches when any phrase occurs in the
# recognized text; intents are checked in this order (the first match wins).
# Stems such as "klawiatur" match every inflected form ("klawiaturę", ...).
INTENTS = (
    (
        "search",
        {
            "pl": ("szukaj w google", "szukaj", "znajdź"),
            "ru": ("поищи в гугле", "поищи", "ищи", "найди", "поиск"),
            "uk": ("шукай у гуглі", "шукай", "знайди", "пошук"),
            "en": ("search for", "search", "look up", "find"),
        },
    ),
    (
        "youtube",
        {
            "pl": ("youtube", "jutub"),
            "ru": ("youtube", "ютуб", "ютьюб"),
            "uk": ("youtube", "ютуб", "ютюб"),
            "en": ("youtube",),
        },
    ),
    (
        "browser",
        {
            "pl": ("przeglądark", "internet"),
            "ru": ("браузер", "интернет"),
            "uk": ("браузер", "інтернет"),
            "en": ("browser", "internet"),
        },
    ),
    (
        "keyboard_close",
        {
            "pl": ("zamknij klawiatur", "schowaj klawiatur", "wyłącz klawiatur"),
            "ru": ("закрой клавиатур", "скрой клавиатур", "выключи клавиатур"),
            "uk": ("закрий клавіатур", "сховай клавіатур", "вимкни клавіатур"),
            "en": ("close keyboard", "hide keyboard", "close the keyboard"),
        },
    ),
    (
        "keyboard_language",
        {
            "pl": ("zmień język", "language"),
            "ru": ("смени язык", "поменяй язык", "измени язык", "сменить язык"),
            "uk": ("зміни мову", "змінити мову", "поміняй мову"),
            "en": ("change language", "switch language", "language"),
        },
    ),
    (
        "keyboard_open",
        {
            "pl": ("klawiatur",),
            "ru": ("клавиатур",),
            "uk": ("клавіатур",),
            "en": ("keyboard",),
        },
    ),
    (
        "window",
        {
            "pl": ("przełącz", "przełęcz", "zmień okn", "zmiana okn", "następne", "okno", "okna"),
            "ru": ("переключи", "смени окно", "следующее окно", "следующее"),
            "uk": ("перемкни", "зміни вікно", "наступне вікно", "наступне"),
            "en": ("switch window", "next window", "alt tab"),
        },
    ),
    (
        "desktop",
        {
            "pl": ("pulpit", "zminimalizuj", "minimalizuj"),
            "ru": ("рабочий стол", "сверни"),
            "uk": ("робочий стіл", "згорни"),
            "en": ("desktop", "minimize"),
        },
    ),
    (
        "notepad",
        {
            "pl": ("notatnik",),
            "ru": ("блокнот",),
            "uk": ("блокнот",),
            "en": ("notepad",),
        },
    ),
    (
        "calculator",
        {
            "pl": ("kalkulator",),
            "ru": ("калькулятор",),
            "uk": ("калькулятор",),
            "en": ("calculator",),
        },
    ),
)

# Whole commands the offline model may pick from when free dictation mishears one.
GRAMMAR = (
    "otwórz klawiaturę",
    "pokaż klawiaturę",
    "klawiatura",
    "zamknij klawiaturę",
    "schowaj klawiaturę",
    "wyłącz klawiaturę",
    "zmień język",
    "zmień okno",
    "przełącz okno",
    "następne okno",
    "przełącz",
    "pulpit",
    "pokaż pulpit",
    "zminimalizuj",
    "notatnik",
    "otwórz notatnik",
    "kalkulator",
    "otwórz kalkulator",
    "przeglądarka",
    "otwórz przeglądarkę",
    "internet",
    "youtube",
)

# Substrings identifying an installed Windows TTS voice for each language.
VOICE_HINTS = {
    "pl": ("polish", "paulina", "pl-pl", "pl_pl"),
    "ru": ("russian", "irina", "pavel", "ru-ru", "ru_ru"),
    "uk": ("ukrainian", "uk-ua", "uk_ua"),
    "en": ("english", "zira", "david", "en-us", "en_us", "en-gb"),
}


def normalize(text):
    """Lower case without diacritics: recognition often drops or changes them."""
    text = unicodedata.normalize("NFKD", text.lower().replace("ł", "l"))
    return "".join(char for char in text if not unicodedata.combining(char))


def show_desktop():
    """Minimise all windows by asking the taskbar; Win+D as a fallback."""
    user32 = ctypes.windll.user32
    taskbar = user32.FindWindowW("Shell_TrayWnd", None)
    if taskbar and user32.PostMessageW(taskbar, 0x0111, 419, 0):  # WM_COMMAND, MIN_ALL
        return
    import pyautogui

    pyautogui.hotkey("win", "d")


class PolishVoiceAssistant:
    """Voice assistant; the name is historical, it speaks all supported languages."""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.language = DEFAULT_LANGUAGE
        self._keyboard_callback = None  # Set by main.py for GUI integration

    def set_language(self, code):
        self.language = code if code in SPEECH_LOCALES else DEFAULT_LANGUAGE

    def _say(self, key, **values):
        self.speak(t(key, lang=self.language, **values))

    def set_keyboard_callback(self, callback):
        """Allow main.py to wire keyboard actions from the voice thread."""
        self._keyboard_callback = callback

    def _run_keyboard_action(self, action, *args):
        """Invoke the keyboard callback safely from the voice thread."""
        if self._keyboard_callback is None:
            print(f"[Keyboard] No callback set, skipping action: {action}")
            return
        try:
            self._keyboard_callback(action, *args)
        except Exception as e:
            print(f"[Keyboard] Callback error: {e}")

    def _get_engine(self):
        engine = pyttsx3.init()
        hints = VOICE_HINTS.get(self.language, ())
        for voice in engine.getProperty("voices"):
            haystack = f"{voice.name} {voice.id}".lower()
            if any(hint in haystack for hint in hints):
                engine.setProperty("voice", voice.id)
                break
        engine.setProperty("rate", 155)
        return engine

    def speak(self, text):
        try:
            print(f"[Assistant]: {text}")
            engine = self._get_engine()
            engine.say(text)
            engine.runAndWait()
            del engine
        except Exception as e:
            print(f"[TTS Error]: {e}")

    def listen_and_execute(self):
        """Start voice command loop (called by main.py assistant thread)."""
        self._say("v_listening")

        try:
            with sr.Microphone() as source:
                print("[Microphone]: Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("[Microphone]: Listening...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)

                print("[Recognition]: Processing speech...")
                command = self.recognize(audio)
                print(f"[Recognized]: '{command}'")
                self._dispatch(command)
        except sr.WaitTimeoutError:
            print("[Microphone]: Timeout waiting for phrase")
            self._say("v_timeout")
        except sr.UnknownValueError:
            print("[Recognition]: Could not understand audio")
            self._say("v_not_understood")
        except Exception as e:
            print(f"[Microphone Error]: {e}")
            self._say("v_mic_problem")

    def recognize(self, audio):
        """Recognise a recorded command on this computer (no server, no limits).

        Free dictation comes first (needed for search queries). When it matches no
        command, the model is asked again with only the known commands to choose from.
        """
        pcm = audio.get_raw_data(convert_rate=offline_speech.SAMPLE_RATE, convert_width=2)
        text = offline_speech.transcribe(pcm).lower()
        if self.match_intent(text) is None:
            guess = offline_speech.transcribe(pcm, GRAMMAR).lower()
            if "[unk]" not in guess and self.match_intent(guess) is not None:
                return guess
        if not text:
            raise sr.UnknownValueError()
        return text

    def match_intent(self, cmd):
        """Name of the first intent whose phrase occurs in ``cmd`` (or None)."""
        plain = normalize(cmd)
        for intent, phrases in INTENTS:
            if any(normalize(phrase) in plain for phrase in phrases.get(self.language, ())):
                return intent
        return None

    def _search_query(self, cmd):
        query = cmd
        phrases = dict(INTENTS)["search"].get(self.language, ())
        for phrase in sorted(phrases, key=len, reverse=True):
            query = query.replace(phrase, " ")
        return " ".join(query.split())

    def _dispatch(self, cmd):
        intent = self.match_intent(cmd)
        if intent == "search":
            query = self._search_query(cmd)
            self._say("v_search", query=query)
            # Encoded: "&", "#" or "+" in the spoken text must not break the URL.
            webbrowser.open(f"https://www.google.com/search?q={quote_plus(query)}")
        elif intent == "youtube":
            self._say("v_youtube")
            webbrowser.open("https://youtube.com")
        elif intent == "browser":
            self._say("v_browser")
            webbrowser.open("https://google.pl")
        elif intent == "keyboard_close":
            self._say("v_kb_close")
            self._run_keyboard_action("close")
        elif intent == "keyboard_language":
            self._say("v_kb_language")
            self._run_keyboard_action("language")
        elif intent == "keyboard_open":
            self._say("v_kb_open")
            # "open", not "toggle": saying it again must not close the keyboard.
            self._run_keyboard_action("open")
        elif intent == "window":
            self._say("v_window")
            import pyautogui

            pyautogui.hotkey("alt", "tab")
        elif intent == "desktop":
            self._say("v_desktop")
            show_desktop()
        elif intent == "notepad":
            self._say("v_notepad")
            subprocess.Popen(["notepad.exe"])
        elif intent == "calculator":
            self._say("v_calculator")
            subprocess.Popen(["calc.exe"])
        else:
            self._say("v_recognized", command=cmd)
