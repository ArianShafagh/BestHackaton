"""Fake metrics: realistic hardcoded numbers, same signature as the real thing."""

from __future__ import annotations

from contracts import Metrics, Transcript


def delivery_metrics(transcript: Transcript) -> Metrics:
    return Metrics(
        filler_count=4,
        filler_words={"um": 2, "uh": 1, "basically": 1},
        wpm=142.0,
        long_pauses=[(1.4, 3.9)],
        duration=transcript.duration or 9.5,
    )
