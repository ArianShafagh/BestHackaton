"""Text-to-speech: Kokoro-82M (Piper as fallback) + playback. OWNER: Laura."""

from __future__ import annotations

# Load the TTS pipeline ONCE (lazily on first call).
_tts = None


def synthesize(text: str, path: str) -> str:
    """Render text to a WAV at path and return path. Used to pre-render all questions
    before the exam starts, so asking is instant.

    TODO(Laura): kokoro KPipeline(lang_code="a"), voice=config.KOKORO_VOICE, 24 kHz;
    fall back to Piper (config.PIPER_VOICE_PATH) if Kokoro is unavailable.
    """
    raise NotImplementedError("voice.speak.synthesize — Laura")


def speak(text: str, audio_path: str | None = None) -> None:
    """Say text aloud; blocks until playback ends.

    If audio_path is given (pre-rendered), just play it. Otherwise synthesize live.
    TODO(Laura): for long text, split into sentences and start playing sentence 1
    while synthesizing sentence 2 (and later accept a stream of sentences from the LLM).
    """
    raise NotImplementedError("voice.speak.speak — Laura")
