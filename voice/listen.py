"""Mic capture + VAD end-pointing + STT with word timestamps. OWNER: Laura."""

from __future__ import annotations

from contracts import Transcript

# Load models ONCE at module level (lazily on first call), never per answer.
_whisper_model = None
_vad_model = None


def listen() -> Transcript:
    """Record until config.VAD_SILENCE_SEC (0.9s) of silence, then transcribe.

    TODO(Laura):
      - capture 16 kHz mono with sounddevice; run silero-vad on chunks; stop after
        VAD_SILENCE_SEC of silence (only once speech has started) or MAX_ANSWER_SEC
      - transcribe with faster-whisper: word_timestamps=True, language=config.LANGUAGE,
        vad_filter=False (we already did VAD; don't let it strip pauses we want to measure)
      - Transcript.duration = full recording length (so leading/trailing silence counts)
      - TODO(fillers): Whisper tends to DROP filler words ("um", "uh"), which breaks the
        delivery metrics. Options: (a) initial_prompt packed with fillers, e.g.
        "Umm, let me think, uh... like, you know, I mean, so, um, basically..."
        (b) swap in CrisperWhisper (verbatim fine-tune that keeps fillers). Measure both.
    """
    raise NotImplementedError("voice.listen.listen — Laura")
