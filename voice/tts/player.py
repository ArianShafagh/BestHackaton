"""Audio output. One OutputStream per utterance, written block by block so sentences play
back-to-back without gaps and `stop()` can interrupt quickly."""

from __future__ import annotations

import threading
from typing import Iterable, Protocol

import numpy as np

_BLOCK = 2048  # samples per write (~85 ms at 24 kHz) -> stop() reacts within ~0.1 s


class Player(Protocol):
    def play_chunks(self, chunks: Iterable[np.ndarray], sample_rate: int,
                    stop_event: threading.Event) -> None:
        """Play float32 mono chunks in order, blocking until done or stop_event is set."""


class SoundDevicePlayer:
    def play_chunks(self, chunks: Iterable[np.ndarray], sample_rate: int,
                    stop_event: threading.Event) -> None:
        import sounddevice as sd  # lazy: importing the module must not need an audio device

        stream = None
        try:
            for chunk in chunks:
                if stop_event.is_set():
                    break
                if chunk is None or chunk.size == 0:
                    continue
                if stream is None:  # open on first audio -> no device time spent before it's ready
                    stream = sd.OutputStream(samplerate=sample_rate, channels=1, dtype="float32")
                    stream.start()
                data = np.ascontiguousarray(chunk, dtype=np.float32).reshape(-1, 1)
                for i in range(0, len(data), _BLOCK):
                    if stop_event.is_set():
                        break
                    stream.write(data[i:i + _BLOCK])
        finally:
            if stream is not None:
                if stop_event.is_set():
                    stream.abort()
                else:
                    stream.stop()  # waits for the buffered audio to finish
                stream.close()


def to_mono_float32(audio: np.ndarray) -> np.ndarray:
    audio = np.asarray(audio)
    if audio.ndim == 2:
        audio = audio.mean(axis=1)
    if audio.dtype == np.int16:
        audio = audio.astype(np.float32) / 32768.0
    return audio.astype(np.float32, copy=False)
