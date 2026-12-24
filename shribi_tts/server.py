"""HTTP API and web playground.   python -m uvicorn shribi_tts.server:app --port 8020

POST /v1/tts              text -> audio file
POST /v1/tts/stream       text -> raw audio, sentence by sentence (low delay)
POST /text-to-speech      same shape as Sarvam's API, for apps already written for it
POST /v1/audio/speech     same shape as OpenAI's API
GET  /v1/voices
"""
from __future__ import annotations

import base64
import hmac
import os
import uuid
from itertools import chain
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from pydantic import BaseModel, Field

from . import audio
from .engine import Engine, TTSError
from .langdata import LANGS
from .normalize import detect_language, normalize

MAX_CHARS = 5000
WEB = Path(__file__).resolve().parent.parent / "web"
API_KEY = os.environ.get("SHRIBI_TTS_API_KEY", "")
engine = Engine()
app = FastAPI(title="Shribi TTS")


@app.exception_handler(TTSError)
def tts_error(_: Request, e: TTSError):
    return JSONResponse({"error": {"message": str(e)}}, 400)


def check_key(request: Request) -> None:
    """Only used when SHRIBI_TTS_API_KEY is set."""
    if not API_KEY:
        return
    h = request.headers
    given = h.get("api-subscription-key") or h.get("authorization", "").removeprefix("Bearer ")
    if not hmac.compare_digest(given.encode(), API_KEY.encode()):
        raise HTTPException(401, "Wrong or missing API key.")


class Speech(BaseModel):
    text: str = Field(max_length=MAX_CHARS)
    voice: str | None = None
    language: str | None = None
    speaker: int = 0
    pace: float = 1.0
    pitch: float = 0.0
    volume: float = 1.0
    expressiveness: float = 1.0
    sample_rate: int | None = None
    format: Literal["wav", "pcm", "mulaw", "alaw"] = "wav"

    def options(self) -> dict:
        return self.model_dump(exclude={"text", "format"})


@app.post("/v1/tts", dependencies=[Depends(check_key)])
def tts(q: Speech):
    out = engine.synthesize(q.text, **q.options())
    return Response(audio.encode(out.samples, out.rate, q.format), media_type=audio.FORMATS[q.format],
                    headers={"X-Sample-Rate": str(out.rate)})


@app.post("/v1/tts/stream", dependencies=[Depends(check_key)])
def tts_stream(q: Speech):
    """Headerless audio (16-bit PCM unless mulaw/alaw is asked for); the rate is in X-Sample-Rate."""
    fmt = "pcm" if q.format == "wav" else q.format
    chunks = engine.stream(q.text, **q.options())
    first = next(chunks, None)              # errors surface here, before the response starts
    if first is None:
        raise TTSError("There is nothing to speak in this text.")
    return StreamingResponse((audio.encode(c.samples, c.rate, fmt) for c in chain([first], chunks)),
                             media_type=audio.FORMATS[fmt], headers={"X-Sample-Rate": str(first.rate)})


class SarvamRequest(BaseModel):
    text: str = Field(max_length=MAX_CHARS)
    language_code: str | None = None
    target_language_code: str | None = None
    speaker: str | None = None
    pace: float = 1.0
    speech_sample_rate: int = 22050


@app.post("/text-to-speech", dependencies=[Depends(check_key)])
def sarvam_style(q: SarvamRequest):
    lang = q.language_code or q.target_language_code
    lang = None if lang in (None, "unknown") else lang
    # Sarvam's own speaker names fall back to the default voice of the language
    voice = q.speaker if q.speaker in engine.catalogue else None
    out = engine.synthesize(q.text, voice=voice, language=lang, pace=q.pace, sample_rate=q.speech_sample_rate)
    return {"request_id": uuid.uuid4().hex, "audios": [base64.b64encode(audio.wav(out.samples, out.rate)).decode()]}


class OpenAIRequest(BaseModel):
    input: str = Field(max_length=MAX_CHARS)
    voice: str | None = None
    speed: float = 1.0
    response_format: Literal["wav", "pcm"] = "wav"


@app.post("/v1/audio/speech", dependencies=[Depends(check_key)])
def openai_style(q: OpenAIRequest):
    voice = q.voice if q.voice in engine.catalogue else None
    out = engine.synthesize(q.input, voice=voice, pace=q.speed, sample_rate=24000)
    return Response(audio.encode(out.samples, out.rate, q.response_format), media_type=audio.FORMATS[q.response_format])


class NormalizeRequest(BaseModel):
    text: str = Field(max_length=MAX_CHARS)
    language: str | None = None


@app.post("/v1/normalize", dependencies=[Depends(check_key)])
def show_normalized(q: NormalizeRequest):
    lang = q.language or detect_language(q.text)
    if lang not in LANGS:
        raise TTSError(f"Language '{lang}' is not supported.")
    return {"language": lang, "text": normalize(q.text, lang)}


@app.get("/v1/voices", dependencies=[Depends(check_key)])
def voices():
    return {"voices": engine.voices()}


@app.get("/health")
def health():
    return {"ok": True, "voices": len(engine.voices())}


@app.get("/")
def home():
    return FileResponse(WEB / "index.html")
