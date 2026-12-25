"""Runs every installed voice. Skips when no voices are present."""
import audioop
import base64
import io
import wave

import numpy as np
import pytest
from fastapi.testclient import TestClient

from shribi_tts import TTSError, audio
from shribi_tts.server import app, engine

TEXT = {"hi": "नमस्ते, आपका स्वागत है।", "mr": "नमस्कार, तुमचे स्वागत आहे.", "gu": "નમસ્તે, તમારું સ્વાગત છે.", "bn": "নমস্কার, আপনাকে স্বাগতম।",
        "ta": "வணக்கம், உங்களை வரவேற்கிறோம்.", "te": "నమస్కారం, మీకు స్వాగతం.", "kn": "ನಮಸ್ಕಾರ, ನಿಮಗೆ ಸ್ವಾಗತ.", "ml": "നമസ്കാരം, നിങ്ങൾക്ക് സ്വാഗതം."}
VOICES = engine.voices()
client = TestClient(app)
pytestmark = pytest.mark.skipif(not VOICES, reason="no voices installed")


@pytest.mark.parametrize("v", VOICES, ids=lambda v: v["id"])
def test_voice(v):
    for speaker in {0, v["speakers"] - 1}:
        out = engine.synthesize(TEXT[v["language"]], voice=v["id"], speaker=speaker)
        assert 0.8 < len(out.samples) / out.rate < 8
        assert np.abs(out.samples).max() <= 1 and np.sqrt((out.samples ** 2).mean()) > 0.02
    with pytest.raises(TTSError):
        engine.synthesize("अ", voice=v["id"], speaker=v["speakers"])


def test_controls():
    n = lambda **k: np.mean([len(engine.synthesize(TEXT["hi"], sample_rate=16000, **k).samples) for _ in range(4)])  # noqa: E731
    base = n()
    assert n(pace=2) < 0.7 * base and n(pace=0.6) > 1.3 * base
    assert abs(n(pitch=4) / base - 1) < 0.25                       # pitch keeps the duration
    assert len(engine.synthesize("एक [pause 2s] दो", sample_rate=16000).samples) > 2 * 16000


def test_tone():
    rate = 22050
    wave_at = lambda hz: 0.1 * np.sin(2 * np.pi * hz * np.arange(rate) / rate).astype(np.float32)  # noqa: E731
    loud = lambda x: 20 * np.log10(np.sqrt((x[2000:-2000] ** 2).mean()))  # noqa: E731
    curve = [[500, 0], [5000, 6]]
    assert abs(loud(audio.tone(wave_at(5000), rate, curve)) - loud(wave_at(5000)) - 6) < 0.2
    assert abs(loud(audio.tone(wave_at(300), rate, curve)) - loud(wave_at(300))) < 0.2
    x = wave_at(300)
    assert audio.tone(x, rate, None) is x


def test_codecs():
    x = np.linspace(-1, 1, 5001, dtype=np.float32)
    pcm = audio.pcm16(x)
    assert audio.mulaw(x) == audioop.lin2ulaw(pcm, 2) and audio.alaw(x) == audioop.lin2alaw(pcm, 2)


def test_api():
    wav = client.post("/v1/tts", json={"text": "नमस्ते", "sample_rate": 8000})
    with wave.open(io.BytesIO(wav.content)) as w:
        assert w.getframerate() == 8000 and w.getnframes() > 2000
    s = client.post("/v1/tts/stream", json={"text": "एक। दो।", "sample_rate": 8000, "format": "mulaw"})
    assert s.status_code == 200 and s.headers["x-sample-rate"] == "8000" and len(s.content) > 4000
    r = client.post("/text-to-speech", json={"text": "नमस्ते", "language_code": "hi-IN", "speaker": "priya", "model": "bulbul:v3",
                                             "pace": 1.0, "speech_sample_rate": 22050})
    assert base64.b64decode(r.json()["audios"][0])[:4] == b"RIFF"
    assert client.post("/v1/audio/speech", json={"input": "hello", "voice": "alloy", "model": "tts-1"}).content[:4] == b"RIFF"


@pytest.mark.parametrize("body", [{"text": " "}, {"text": "😀"}, {"text": "hi", "voice": "nope"}, {"text": "hi", "pace": 9},
                                  {"text": "hi", "language": "fr"}, {"text": "hi", "sample_rate": 1}])
@pytest.mark.parametrize("path", ["/v1/tts", "/v1/tts/stream"])
def test_bad_requests(path, body):
    r = client.post(path, json=body)
    assert r.status_code == 400 and r.json()["error"]["message"]
