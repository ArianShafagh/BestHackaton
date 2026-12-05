"""Delivery metrics from a word-timestamped transcript. OWNER: Person C.

Pure Python — no LLM, no heavy deps. Must be fast (runs after every answer).
"""

from __future__ import annotations

from contracts import Metrics, Transcript


def delivery_metrics(transcript: Transcript) -> Metrics:
    """TODO(Person C):
      - filler_count / filler_words using metrics.fillers.get_fillers(config.LANGUAGE)
      - wpm = spoken words / speaking time (first word start -> last word end), in minutes
      - long_pauses = gaps between consecutive words > config.LONG_PAUSE_SEC, as (start, end)
      - duration = transcript.duration
      - handle the empty transcript (student said nothing) without crashing
    """
    raise NotImplementedError("metrics.delivery.delivery_metrics — Person C")
