"""Fake voice: speak = print, listen = input(). Same signatures as the real thing."""

from __future__ import annotations

from pathlib import Path

from contracts import Transcript, Word

_CANNED_ANSWER = (
    "Um so photosynthesis is basically how plants turn light energy into, uh, chemical "
    "energy like glucose and it happens in the chloroplasts"
)
_WORD_SEC = 0.38  # ~158 WPM
_GAP_SEC = 0.04


def make_fake_transcript(text: str) -> Transcript:
    """Build a Transcript with plausible word timings: steady pace plus one long
    pause (2.5s) after the first filler, so metrics have something to find."""
    words: list[Word] = []
    t = 0.6  # leading silence
    paused = False
    for raw in text.split():
        start, end = t, t + _WORD_SEC
        words.append(Word(text=raw, start=round(start, 2), end=round(end, 2)))
        t = end + _GAP_SEC
        if not paused and raw.strip(",.").lower() in {"um", "uh", "umm"}:
            t += 2.5
            paused = True
    duration = round(t + 0.9, 2)  # trailing silence = VAD end-pointing
    return Transcript(text=text, words=words, duration=duration)


def listen() -> Transcript:
    try:
        text = input("🎤 (fake mic) type your answer, Enter for a canned one: ").strip()
    except EOFError:
        text = ""
    return make_fake_transcript(text or _CANNED_ANSWER)


def transcribe(audio_path: str) -> Transcript:
    """Fake STT: ignores the audio, returns the canned answer with plausible timings."""
    return make_fake_transcript(_CANNED_ANSWER)


def speak(text: str, audio_path: str | None = None) -> None:
    print(f"🔊 {text}")


def synthesize(text: str, path: str) -> str:
    # No audio in fake mode; nothing is written to disk.
    return str(Path(path))
