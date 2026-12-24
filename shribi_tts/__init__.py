"""Shribi TTS: offline text-to-speech for Hindi and other Indian languages."""
from .engine import Chunk, Engine, TTSError
from .normalize import detect_language, normalize

__all__ = ["Chunk", "Engine", "TTSError", "detect_language", "normalize"]
