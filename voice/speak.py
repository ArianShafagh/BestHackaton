"""Text-to-speech for the exam (OUTPUT side). Thin adapter: the real work lives in the standalone
module voice/tts (Kokoro-82M, Piper fallback). This file only maps config.py onto it and
implements the VoiceAPI contract.

    synthesize(text, path) -> path   questions + spoken feedback, autoplayed by the browser
    speak(text, audio_path)          terminal mode only (plays on this machine's speakers)
    configure(voice=, speed=)        change the examiner voice at runtime (UI dropdown)
    warmup()                         load the model before the exam starts
"""

from __future__ import annotations

from pathlib import Path

import config
from voice.tts import TextToSpeech, TTSSettings, get_tts

_overrides: dict = {}


def _settings() -> TTSSettings:
    piper = config.PIPER_VOICE_PATH if Path(config.PIPER_VOICE_PATH).is_file() else None
    return TTSSettings(
        engine=config.TTS_ENGINE,
        voice=config.KOKORO_VOICE,
        lang=config.LANGUAGE,
        speed=config.TTS_SPEED,
        device=config.TTS_DEVICE,
        piper_voice_path=piper,
        debug=config.VOICE_DEBUG,
        model_dir=config.TTS_MODEL_DIR if Path(config.TTS_MODEL_DIR).is_dir() else None,
    ).with_(**_overrides)


def _tts() -> TextToSpeech:
    return get_tts(_settings())  # shared instance: the model is loaded once per voice


def configure(voice: str | None = None, speed: float | None = None) -> None:
    """Pick the examiner voice / speed for everything synthesized from now on."""
    if voice:
        _overrides["voice"] = voice
    if speed:
        _overrides["speed"] = float(speed)


def warmup() -> None:
    _tts().warmup()


def synthesize(text: str, path: str) -> str:
    """Render text to a WAV at path and return path (overwrites)."""
    return _tts().save(text, path)


def speak(text: str, audio_path: str | None = None) -> None:
    """Terminal mode: play on this machine. Pre-rendered audio_path is played as-is."""
    if audio_path and Path(audio_path).is_file():
        _tts().play_file(audio_path)
    else:
        _tts().say(text)
