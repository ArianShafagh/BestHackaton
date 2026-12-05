"""Standalone local text-to-speech (Kokoro-82M, Piper fallback).

Independent of the rest of the project: imports nothing from config / contracts / app.

    from voice.tts import get_tts
    tts = get_tts()                 # shared instance, model loaded once
    tts.say("Hello, I am your examiner.")

CLI: python -m voice.tts --help
"""

from .core import TextToSpeech, get_tts
from .settings import DEFAULT_VOICE_FOR_LANG, VOICES, TTSSettings

__all__ = ["TextToSpeech", "TTSSettings", "get_tts", "VOICES", "DEFAULT_VOICE_FOR_LANG"]
