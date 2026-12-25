"""Audio helpers: levels, resampling, telephone codecs, WAV."""
from __future__ import annotations

import io
import wave

import numpy as np
import soxr

FORMATS = {"wav": "audio/wav", "pcm": "audio/L16", "mulaw": "audio/basic", "alaw": "audio/x-alaw"}


def level(x: np.ndarray, target_db: float = -20.0) -> np.ndarray:
    """Bring speech to a steady loudness so voices and sentences match, without clipping."""
    if not len(x):
        return x
    frames = x[: len(x) // 256 * 256].reshape(-1, 256) if len(x) >= 256 else x[None]
    power = (frames ** 2).mean(1)
    active = power[power > power.max() * 0.01]           # ignore pauses
    rms = float(np.sqrt(active.mean())) if len(active) else 0.0
    if rms < 1e-5:
        return x
    gain = min(10 ** (target_db / 20) / rms, 0.97 / float(np.abs(x).max()))
    return x * gain


def tone(x: np.ndarray, rate: int, curve: list[list[float]]) -> np.ndarray:
    """Equaliser: `curve` lists [frequency in Hz, change in dB]; values in between are joined smoothly."""
    if not curve or not len(x):
        return x
    n = len(x) + rate // 20                                # room for the filter to ring, so the ends do not wrap round
    hz = np.fft.rfftfreq(n, 1 / rate)
    points = np.array(curve, float)
    gain = np.interp(np.log2(np.maximum(hz, 20)), np.log2(points[:, 0]), points[:, 1])
    return np.fft.irfft(np.fft.rfft(x, n) * 10 ** (gain / 20), n)[:len(x)].astype(np.float32)


def trim(x: np.ndarray, rate: int, keep_ms: float = 40) -> np.ndarray:
    """Cut silence at both ends, so pauses are set by the engine and speech starts at once."""
    loud = np.flatnonzero(np.abs(x) > 0.01 * np.abs(x).max()) if len(x) else x
    if not len(loud):
        return x
    keep = int(rate * keep_ms / 1000)
    return x[max(0, loud[0] - keep):loud[-1] + keep]


def fade(x: np.ndarray, rate: int, ms: float = 4) -> np.ndarray:
    n = min(int(rate * ms / 1000), len(x) // 2)
    if n:
        x = x.copy()
        ramp = np.linspace(0, 1, n, dtype=np.float32)
        x[:n] *= ramp
        x[-n:] *= ramp[::-1]
    return x


def resample(x: np.ndarray, src: float, dst: float) -> np.ndarray:
    return x if src == dst or not len(x) else soxr.resample(x, src, dst).astype(np.float32)


def pcm16(x: np.ndarray) -> bytes:
    return (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()


def mulaw(x: np.ndarray) -> bytes:
    s = (np.clip(x, -1, 1) * 32767).astype(np.int32) >> 2
    sign = np.where(s < 0, 0x80, 0)
    s = np.minimum(np.abs(s), 8158) + 33
    exp = np.floor(np.log2(s)).astype(np.int32) - 5
    return (~(sign | exp << 4 | (s >> (exp + 1)) & 0x0F) & 0xFF).astype(np.uint8).tobytes()


def alaw(x: np.ndarray) -> bytes:
    s = (np.clip(x, -1, 1) * 32767).astype(np.int32) >> 3
    sign = np.where(s >= 0, 0x80, 0)
    s = np.where(s < 0, -s - 1, s)
    exp = np.where(s > 31, np.floor(np.log2(np.maximum(s, 1))).astype(np.int32) - 4, 0)
    mant = np.where(exp > 0, (s >> np.maximum(exp, 1)) & 0x0F, s >> 1)
    return ((sign | exp << 4 | mant) ^ 0x55).astype(np.uint8).tobytes()


def wav(x: np.ndarray, rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm16(x))
    return buf.getvalue()


def encode(x: np.ndarray, rate: int, fmt: str) -> bytes:
    return wav(x, rate) if fmt == "wav" else {"pcm": pcm16, "mulaw": mulaw, "alaw": alaw}[fmt](x)
