"""Speech-to-text for the student's answer. OWNER: Laura (input side).

The browser (Gradio) records the mic and hands us an audio file; we transcribe it
with faster-whisper, keeping word timestamps for the delivery metrics.
"""

from __future__ import annotations

import config
from contracts import Transcript, Word

# Whisper tends to DROP filler words. Priming it with a filler-heavy prompt makes it
# transcribe them verbatim. TODO(later): compare with CrisperWhisper (verbatim fine-tune).
FILLER_PROMPT = "Umm, let me think, uh... like, you know, I mean, so, um, basically, uh, hmm."

_model = None  # loaded once, reused for every answer
_device = config.WHISPER_DEVICE


def _load(device: str):
    from faster_whisper import WhisperModel

    compute = config.WHISPER_COMPUTE_TYPE if device != "cpu" else "int8"
    return WhisperModel(config.WHISPER_MODEL, device=device, compute_type=compute)


def warmup() -> None:
    """Call at startup so the first answer isn't slowed down by model loading."""
    global _model
    if _model is None:
        _model = _load(_device)


def _run(audio_path: str) -> Transcript:
    segments, info = _model.transcribe(
        audio_path,
        language=config.LANGUAGE,
        word_timestamps=True,
        vad_filter=False,  # keep the silences: long pauses are a metric
        initial_prompt=FILLER_PROMPT,
        condition_on_previous_text=False,  # reduces repeated/hallucinated text
        beam_size=5,
    )
    words: list[Word] = []
    for seg in segments:  # generator: decoding happens here
        for w in seg.words or []:
            token = w.word.strip()
            if token:
                words.append(Word(text=token, start=round(w.start, 2), end=round(w.end, 2)))
    text = " ".join(w.text for w in words)
    return Transcript(text=text, words=words, duration=round(info.duration, 2))


def transcribe(audio_path: str) -> Transcript:
    """Audio file (wav/webm/mp3...) -> Transcript with word timestamps.
    Transcript.duration is the whole recording, so leading/trailing silence counts."""
    global _model, _device
    warmup()
    try:
        return _run(audio_path)
    except RuntimeError:
        # GPU in WSL often lacks cuDNN/cuBLAS libs -> fall back to CPU once and retry.
        if _device == "cpu":
            raise
        _device, _model = "cpu", _load("cpu")
        return _run(audio_path)


def listen() -> Transcript:
    """Terminal-mode mic capture. Not used: the browser records the mic. Use transcribe()."""
    raise NotImplementedError("Record in the UI, then call transcribe(audio_path)")
