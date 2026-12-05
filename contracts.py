"""SINGLE SOURCE OF TRUTH for data shapes and module interfaces.

Changing anything in this file requires agreement from the whole team
(open a PR, tag everyone). Real implementations AND fakes must match these
signatures exactly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, Sequence


# --------------------------------------------------------------------------- data


@dataclass
class Question:
    id: str
    text: str  # spoken aloud — never shown on screen during the exam
    model_answer: str
    key_points: list[str]
    audio_path: str | None = None  # filled by app.py after synthesize()


@dataclass
class Word:
    text: str
    start: float  # seconds from start of the answer recording
    end: float


@dataclass
class Transcript:
    text: str
    words: list[Word]
    duration: float  # seconds of the whole answer recording (incl. silences)


@dataclass
class Metrics:
    filler_count: int
    filler_words: dict[str, int]  # e.g. {"um": 3, "like": 2}
    wpm: float
    long_pauses: list[tuple[float, float]]  # (start, end) of each long gap, seconds
    duration: float


@dataclass
class Feedback:
    score: float  # 0-10
    covered_points: list[str]
    missing_points: list[str]
    mistakes: list[str]
    delivery_tips: list[str]
    spoken_summary: str  # 2-3 short sentences, read aloud by TTS


@dataclass
class QuestionResult:
    question: Question
    transcript: Transcript
    metrics: Metrics
    feedback: Feedback


@dataclass
class ExamReport:
    results: list[QuestionResult] = field(default_factory=list)

    @property
    def average_score(self) -> float:
        if not self.results:
            return 0.0
        return sum(r.feedback.score for r in self.results) / len(self.results)


# ------------------------------------------------------------------ interfaces
# Each module's __init__.py must export callables matching these.


class BrainAPI(Protocol):  # brain/  — Person B
    def load_materials(self, paths: Sequence[str]) -> str:
        """Read PDF / DOCX / TXT files and return their plain text, concatenated."""

    def generate_questions(self, text: str, n: int) -> list[Question]:
        """Generate n oral-exam questions (with model answers + key points) from text."""

    def evaluate(self, question: Question, transcript: Transcript, metrics: Metrics) -> Feedback:
        """Grade the spoken answer on content AND turn metrics into delivery tips."""


class VoiceAPI(Protocol):  # voice/  — Laura
    def listen(self) -> Transcript:
        """Record from mic until VAD detects config.VAD_SILENCE_SEC of silence, then transcribe
        with word timestamps."""

    def speak(self, text: str, audio_path: str | None = None) -> None:
        """Say text out loud. If audio_path (pre-rendered by synthesize) is given, just play it."""

    def synthesize(self, text: str, path: str) -> str:
        """Render text to an audio file at path and return path (used to pre-render questions)."""


class MetricsAPI(Protocol):  # metrics/ — Person C
    def delivery_metrics(self, transcript: Transcript) -> Metrics:
        """Pure Python, NO LLM: fillers, WPM, long pauses from word timestamps."""
