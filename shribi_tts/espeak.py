"""Thread-safe access to the espeak-ng that ships inside piper-tts."""
from __future__ import annotations

import threading
import unicodedata
from functools import lru_cache

_lock = threading.Lock()       # espeak keeps global state
_engine = None


def phonemes(text: str, voice: str, clusters: set | None = None) -> list[list[str]]:
    """Sentences of IPA symbols, the form Piper voices were trained on."""
    global _engine
    with _lock:
        if _engine is None:
            from piper_tts.phonemize_espeak import EspeakPhonemizer
            _engine = EspeakPhonemizer()
        return _engine.phonemize(voice, text, clusters or None)


@lru_cache(8192)
def ipa(text: str, voice: str) -> str:
    return unicodedata.normalize("NFC", "".join("".join(s) for s in phonemes(text, voice)))
