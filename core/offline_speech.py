"""Offline Polish speech recognition (Vosk): no internet, no account, no request limit."""

import ctypes
import json
import threading

from core.paths import resource_path

SAMPLE_RATE = 16000
MODEL_DIR = "models/vosk-pl"

_lock = threading.Lock()
_model = None


def _ascii_path(path):
    """The Vosk C library cannot open non-ASCII paths; use the Windows short form."""
    text = str(path)
    if text.isascii():
        return text
    buffer = ctypes.create_unicode_buffer(1024)
    if ctypes.windll.kernel32.GetShortPathNameW(text, buffer, len(buffer)):
        return buffer.value
    return text


def load_model():
    """Load the bundled model once (about a second), then reuse it."""
    global _model
    with _lock:
        if _model is None:
            path = resource_path(MODEL_DIR)
            if not path.is_dir():
                raise FileNotFoundError(f"Speech model not found: {path}")
            import vosk

            vosk.SetLogLevel(-1)
            _model = vosk.Model(_ascii_path(path))
        return _model


def transcribe(pcm, phrases=None):
    """Text spoken in 16 kHz mono 16-bit ``pcm``; ``phrases`` limits what can be heard."""
    import vosk

    model = load_model()
    if phrases:
        grammar = json.dumps([*phrases, "[unk]"], ensure_ascii=False)
        recognizer = vosk.KaldiRecognizer(model, SAMPLE_RATE, grammar)
    else:
        recognizer = vosk.KaldiRecognizer(model, SAMPLE_RATE)
    recognizer.AcceptWaveform(pcm)
    return json.loads(recognizer.FinalResult()).get("text", "").strip()
