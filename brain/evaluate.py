"""Answer evaluation (content via LLM + delivery tips from Metrics). OWNER: Person B."""

from __future__ import annotations

from contracts import Feedback, Metrics, Question, Transcript


def evaluate(question: Question, transcript: Transcript, metrics: Metrics) -> Feedback:
    """Grade the transcript against question.model_answer / key_points.

    TODO(Person B):
      - LLM judges content only: score 0-10, covered/missing points, factual mistakes
      - delivery_tips come from `metrics` (already computed in plain code, no LLM needed)
      - spoken_summary: 2-3 SHORT sentences; it is read aloud, so no lists/markdown
      - later: stream the summary sentence by sentence into TTS for lower latency
    """
    raise NotImplementedError("brain.evaluate.evaluate — Person B")
