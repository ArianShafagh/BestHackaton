"""Fake brain: realistic hardcoded data, same signatures as the real thing."""

from __future__ import annotations

from typing import Sequence

from contracts import Feedback, Metrics, Question, Transcript

_FAKE_TEXT = (
    "Photosynthesis is the process by which plants, algae and some bacteria convert light "
    "energy into chemical energy. It happens in the chloroplasts. The light-dependent "
    "reactions occur in the thylakoid membranes and produce ATP, NADPH and oxygen from water. "
    "The Calvin cycle, in the stroma, uses ATP and NADPH to fix carbon dioxide into glucose."
)

_FAKE_QUESTIONS = [
    Question(
        id="q1",
        text="Can you explain what photosynthesis is and where it takes place in the cell?",
        model_answer=(
            "Photosynthesis converts light energy into chemical energy stored in glucose. "
            "It takes place in the chloroplasts."
        ),
        key_points=["converts light energy to chemical energy", "produces glucose", "happens in chloroplasts"],
    ),
    Question(
        id="q2",
        text="What are the products of the light-dependent reactions?",
        model_answer="ATP, NADPH and oxygen, produced in the thylakoid membranes by splitting water.",
        key_points=["ATP", "NADPH", "oxygen from water", "thylakoid membranes"],
    ),
    Question(
        id="q3",
        text="Walk me through the role of the Calvin cycle.",
        model_answer=(
            "In the stroma, the Calvin cycle uses ATP and NADPH from the light reactions "
            "to fix carbon dioxide into sugars like glucose."
        ),
        key_points=["happens in the stroma", "uses ATP and NADPH", "fixes carbon dioxide", "makes glucose"],
    ),
]


def load_materials(paths: Sequence[str]) -> str:
    return _FAKE_TEXT


def generate_questions(text: str, n: int) -> list[Question]:
    # return copies so callers can set audio_path without mutating module state
    return [Question(**vars(q)) for q in _FAKE_QUESTIONS[:n]]


def evaluate(question: Question, transcript: Transcript, metrics: Metrics) -> Feedback:
    # Crude keyword overlap just so the fake feels alive; the real one uses the LLM.
    answer = transcript.text.lower()
    covered = [p for p in question.key_points if any(w in answer for w in p.lower().split() if len(w) > 3)]
    missing = [p for p in question.key_points if p not in covered]
    score = round(10 * len(covered) / max(1, len(question.key_points)), 1)

    tips: list[str] = []
    if metrics.filler_count >= 3:
        top = max(metrics.filler_words, key=metrics.filler_words.get)
        tips.append(f'You said "{top}" {metrics.filler_words[top]} times; try pausing silently instead.')
    if metrics.long_pauses:
        tips.append(f"You had {len(metrics.long_pauses)} long pause(s); outline your answer before speaking.")
    if metrics.wpm and metrics.wpm > 170:
        tips.append("You spoke quite fast; slow down on the key terms.")

    summary = f"You scored {score:g} out of 10. "
    summary += f"You missed: {missing[0]}. " if missing else "You covered all the key points. "
    summary += tips[0] if tips else "Your delivery was clear."
    return Feedback(
        score=score,
        covered_points=covered,
        missing_points=missing,
        mistakes=[],
        delivery_tips=tips,
        spoken_summary=summary,
    )
