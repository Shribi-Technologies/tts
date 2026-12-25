"""The synthesis engine: text -> normalised sentences -> ONNX voice -> audio."""
from __future__ import annotations

import json
import os
import re
import threading
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import onnxruntime as ort

from . import audio, espeak
from .langdata import LANGS
from .normalize import detect_language, normalize, split_sentences

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VOICE_DIR = Path(os.environ.get("SHRIBI_TTS_VOICES", ROOT / "voices"))
# silence after a sentence, by its last character (seconds)
PAUSES = {"।": 0.35, ".": 0.35, "?": 0.40, "!": 0.35, ",": 0.15, ";": 0.22, ":": 0.22}
_PAUSE_TAG = re.compile(r"\[pause(?:\s+(\d+(?:\.\d+)?)\s*(ms|s)?)?\]", re.I)
MAX_PAUSE = 5.0


class TTSError(ValueError):
    """The request cannot be spoken; the message is fit to show to a user."""


@dataclass
class Chunk:
    text: str               # what was spoken, after normalisation ("" for a pause)
    samples: np.ndarray     # float32, mono
    rate: int


def _join_short(sentences: list[str], shortest: int = 16) -> list[str]:
    """Attach a tiny sentence ("नमस्ते!") to the next one; SYSPIN voices are unclear on very short input."""
    out, held = [], ""
    for s in sentences:
        s = held + s
        held = ""
        if len(s) < shortest:
            held = s.rstrip("।.?!") + ", "
        else:
            out.append(s)
    if held:
        last = s                                # nothing follows it, so keep its own ending
        if out and len(out[-1]) < 120:
            out[-1] = out[-1].rstrip("।.?!") + ", " + last
        else:
            out.append(last)
    return out


class Voice:
    """One ONNX VITS voice. Two kinds of input: espeak phonemes (Piper) or plain characters (SYSPIN)."""

    def __init__(self, info: dict, path: Path, threads: int):
        self.info, self.id, self.lang = info, info["id"], info["language"]
        self.cfg = json.loads(Path(f"{path}.json").read_text(encoding="utf8"))
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        self.session = ort.InferenceSession(str(path), opts, providers=["CPUExecutionProvider"])
        self.rate = self.cfg["audio"]["sample_rate"]
        self.speakers = max(1, self.cfg.get("num_speakers", 1))
        self.ids = self.cfg["phoneme_id_map"]
        self.characters = self.cfg["phoneme_type"] == "characters"
        self.clusters = {tuple(c) for c in self.cfg.get("vowel_clusters") or []}

    def _encode(self, sentence: str) -> list[int]:
        if self.characters:
            blank = self.cfg["blank_id"]
            out = [blank]
            for c in self.cfg.get("lead_in", "") + sentence + " ":
                if c in self.ids:
                    out += [self.ids[c], blank]
            return out
        out = [*self.ids["^"], *self.ids["_"]]
        for phones in espeak.phonemes(sentence, self.cfg["espeak"]["voice"], self.clusters):
            for p in phones:
                if p in self.ids:
                    out += [*self.ids[p], *self.ids["_"]]
        return out + list(self.ids["$"])

    def speak(self, sentence: str, speaker: int, length: float, expressiveness: float) -> np.ndarray:
        ids = self._encode(sentence)
        if len(ids) < 4:
            return np.zeros(0, np.float32)
        inf = self.cfg["inference"]
        feed = {"input": np.array([ids], np.int64), "input_lengths": np.array([len(ids)], np.int64),
                "scales": np.array([inf["noise_scale"] * expressiveness, inf["length_scale"] * length,
                                    inf["noise_w"] * expressiveness], np.float32)}
        if self.speakers > 1:
            feed["sid"] = np.array([speaker], np.int64)
        return self.session.run(None, feed)[0].reshape(-1).astype(np.float32)


class Engine:
    def __init__(self, voice_dir: str | Path = DEFAULT_VOICE_DIR, threads: int | None = None):
        self.dir = Path(voice_dir)
        self.threads = threads or int(os.environ.get("SHRIBI_TTS_THREADS", min(6, os.cpu_count() or 4)))
        self._loaded: dict[str, Voice] = {}
        self._lock = threading.Lock()
        catalogue = json.loads((Path(__file__).parent / "voices.json").read_text(encoding="utf8"))
        custom = self.dir / "custom_voices.json"           # your own fine-tuned voices
        if custom.exists():
            catalogue += json.loads(custom.read_text(encoding="utf8"))
        self.catalogue = {v["id"]: v for v in catalogue}

    # ---------- voices ----------
    def installed(self, info: dict) -> bool:
        return (self.dir / info["file"]).exists() and (self.dir / f"{info['file']}.json").exists()

    def voices(self) -> list[dict]:
        out = []
        for v in self.catalogue.values():
            if self.installed(v):
                cfg = json.loads((self.dir / f"{v['file']}.json").read_text(encoding="utf8"))
                out.append({**{k: x for k, x in v.items() if k not in ("file", "tone")}, "language_name": LANGS[v["language"]].name,
                            "native_name": LANGS[v["language"]].native, "speakers": max(1, cfg.get("num_speakers", 1)),
                            "sample_rate": cfg["audio"]["sample_rate"]})
        return out

    def pick(self, text: str, voice: str | None, language: str | None) -> dict:
        """The voice to use: the one asked for, else the best installed one for the language."""
        if voice:
            info = self.catalogue.get(voice)
            if not info:
                raise TTSError(f"Unknown voice '{voice}'. Installed: {', '.join(v['id'] for v in self.voices())}")
            if not self.installed(info):
                raise TTSError(f"Voice '{voice}' is not installed. Run setup.ps1, then try again.")
            return info
        lang = (language or detect_language(text)).split("-")[0].lower()
        if lang not in LANGS:
            raise TTSError(f"Language '{lang}' is not supported. Supported: {', '.join(LANGS)}")
        options = [v for v in self.catalogue.values() if v["language"] == lang and self.installed(v)]
        if not options:
            raise TTSError(f"No {LANGS[lang].name} voice is installed. Run setup.ps1, then try again.")
        return next((v for v in options if v.get("default")), options[0])

    def load(self, info: dict) -> Voice:
        with self._lock:
            if info["id"] not in self._loaded:
                self._loaded[info["id"]] = Voice(info, self.dir / info["file"], self.threads)
            return self._loaded[info["id"]]

    # ---------- speech ----------
    def stream(self, text: str, voice: str | None = None, language: str | None = None, speaker: int = 0,
               pace: float = 1.0, pitch: float = 0.0, volume: float = 1.0, expressiveness: float = 1.0,
               sample_rate: int | None = None) -> Iterator[Chunk]:
        """Yield audio sentence by sentence. `pitch` is in semitones. [pause 500ms] in the text adds silence.

        Arguments are checked before the first chunk is produced.
        """
        if not text or not text.strip():
            raise TTSError("Text is empty.")
        for name, value, lo, hi in (("pace", pace, 0.5, 2.0), ("pitch", pitch, -6, 6), ("volume", volume, 0, 2),
                                    ("expressiveness", expressiveness, 0, 1.5), ("sample_rate", sample_rate or 8000, 8000, 48000)):
            if not lo <= value <= hi:
                raise TTSError(f"{name} must be between {lo} and {hi}.")
        v = self.load(self.pick(text, voice, language))
        if not 0 <= speaker < v.speakers:
            raise TTSError(f"Voice '{v.id}' has speakers 0 to {v.speakers - 1}.")
        return self._stream(v, text, speaker, pace, pitch, volume, expressiveness, sample_rate or v.rate)

    def _stream(self, v, text, speaker, pace, pitch, volume, expressiveness, rate):
        shift = 2 ** (pitch / 12)
        pieces = _PAUSE_TAG.split(text)                    # text, amount, unit, text, amount, unit, ...
        for i in range(0, len(pieces), 3):
            sentences = split_sentences(normalize(pieces[i], v.lang))
            if v.characters:
                sentences = _join_short(sentences)
            for n, s in enumerate(sentences):
                x = v.speak(s if s[-1] in PAUSES else s + ".", speaker, shift / pace, expressiveness)
                if not len(x):
                    continue
                # raising pitch = play faster, after speaking slower by the same factor
                x = audio.tone(x, v.rate, v.info.get("tone"))
                x = audio.resample(audio.trim(x, v.rate), v.rate * shift, rate)
                x = np.clip(audio.fade(audio.level(x), rate) * volume, -1, 1)
                last = n == len(sentences) - 1 and i + 3 >= len(pieces)
                gap = 0.05 if last else PAUSES.get(s[-1], 0.1) / pace
                yield Chunk(s, np.concatenate([x, np.zeros(int(gap * rate), np.float32)]), rate)
            if i + 1 < len(pieces):
                sec = float(pieces[i + 1] or 0.5) / (1000 if (pieces[i + 2] or "").lower() == "ms" else 1)
                yield Chunk("", np.zeros(int(min(sec, MAX_PAUSE) * rate), np.float32), rate)

    def synthesize(self, text: str, **options) -> Chunk:
        """The whole text as one piece of audio."""
        chunks = list(self.stream(text, **options))
        if not any(c.text for c in chunks):
            raise TTSError("There is nothing to speak in this text.")
        return Chunk(" ".join(c.text for c in chunks if c.text), np.concatenate([c.samples for c in chunks]), chunks[0].rate)
