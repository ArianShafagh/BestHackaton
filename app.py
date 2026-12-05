"""Orchestrator: runs the full oral-exam loop using only the contracts.

    python app.py                          # all fakes, sample material, terminal mode
    python app.py notes.pdf slides.docx -n 5

Shared file: changes go through a small PR the team agrees on.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

import config
from brain import evaluate, generate_questions, load_materials
from contracts import ExamReport, Question, QuestionResult
from metrics import delivery_metrics
from voice import listen, speak, synthesize, transcribe


def prepare_exam(paths: Sequence[str], n: int) -> list[Question]:
    """Steps 1-2, done ONCE upfront: materials -> questions -> pre-rendered audio."""
    text = load_materials(paths)
    questions = generate_questions(text, n)
    config.AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for q in questions:
        q.audio_path = synthesize(q.text, str(config.AUDIO_CACHE_DIR / f"{q.id}.wav"))
    return questions


def _grade(question: Question, transcript) -> QuestionResult:
    metrics = delivery_metrics(transcript)
    feedback = evaluate(question, transcript, metrics)
    return QuestionResult(question=question, transcript=transcript, metrics=metrics, feedback=feedback)


def grade_answer(question: Question, audio_path: str) -> tuple[QuestionResult, str]:
    """UI entry point, called when the student clicks "stop" on the mic.

    Returns the result and the path of the spoken-feedback audio for the UI to autoplay.
    """
    result = _grade(question, transcribe(audio_path))
    config.AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    fb_path = synthesize(result.feedback.spoken_summary, str(config.AUDIO_CACHE_DIR / f"{question.id}_feedback.wav"))
    return result, fb_path


def ask_one(question: Question) -> QuestionResult:
    """Terminal mode, one question: speak -> listen -> metrics -> evaluate -> speak feedback."""
    speak(question.text, audio_path=question.audio_path)
    result = _grade(question, listen())
    # TODO(speed): stream evaluate() -> TTS sentence by sentence instead of waiting for all of it
    speak(result.feedback.spoken_summary)
    return result


def run_exam(paths: Sequence[str], n: int = config.NUM_QUESTIONS) -> ExamReport:
    questions = prepare_exam(paths, n)
    speak(f"Let's begin. I will ask you {len(questions)} questions. Answer out loud.")
    report = ExamReport()
    for q in questions:
        report.results.append(ask_one(q))
    speak(f"That's the end of the exam. Your average score is {report.average_score:.1f} out of 10.")
    return report


def format_report(report: ExamReport) -> str:
    lines = ["# Exam report", f"**Average score: {report.average_score:.1f} / 10**", ""]
    for i, r in enumerate(report.results, 1):
        m, f = r.metrics, r.feedback
        lines += [
            f"## Q{i}. {r.question.text}",
            f"- Score: {f.score:g} / 10",
            f"- Your answer: {r.transcript.text}",
            f"- Covered: {', '.join(f.covered_points) or '-'}",
            f"- Missing: {', '.join(f.missing_points) or '-'}",
            f"- Mistakes: {', '.join(f.mistakes) or '-'}",
            f"- Delivery: {m.wpm:.0f} WPM, {m.filler_count} fillers {m.filler_words}, "
            f"{len(m.long_pauses)} long pause(s), {m.duration:.1f}s",
            f"- Tips: {' '.join(f.delivery_tips) or '-'}",
            f"- Model answer: {r.question.model_answer}",
            "",
        ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Local oral exam simulator")
    parser.add_argument("materials", nargs="*", help="PDF/DOCX/TXT files (default: data/sample/*)")
    parser.add_argument("-n", type=int, default=config.NUM_QUESTIONS, help="number of questions")
    args = parser.parse_args()

    paths = args.materials or sorted(str(p) for p in Path(config.SAMPLE_DIR).glob("*.txt"))
    print(f"[config] fakes={config.USE_FAKES} model={config.OLLAMA_MODEL} lang={config.LANGUAGE}")
    print(format_report(run_exam(paths, args.n)))


if __name__ == "__main__":
    main()
