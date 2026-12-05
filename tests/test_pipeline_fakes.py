"""The full exam loop must run end-to-end with all fakes. Keep this green on main."""

import os

# Force fakes BEFORE config / modules are imported, regardless of the dev's env.
for _m in ("BRAIN", "VOICE", "METRICS"):
    os.environ[f"USE_FAKES_{_m}"] = "1"

import builtins  # noqa: E402

import app  # noqa: E402
import config  # noqa: E402
from contracts import ExamReport, Feedback, Metrics, Question, Transcript  # noqa: E402


def test_all_fakes_enabled():
    assert all(config.USE_FAKES.values())


def test_full_loop_with_fakes(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(config, "AUDIO_CACHE_DIR", tmp_path / "audio")
    answers = iter([
        "Um photosynthesis converts light energy into chemical energy, glucose, in the chloroplasts",
        "",  # empty -> canned answer
        "uh I am not sure",
    ])
    monkeypatch.setattr(builtins, "input", lambda *_: next(answers))

    report = app.run_exam([str(config.SAMPLE_DIR / "photosynthesis.txt")], n=3)

    assert isinstance(report, ExamReport)
    assert len(report.results) == 3
    for r in report.results:
        assert isinstance(r.question, Question) and r.question.audio_path
        assert isinstance(r.transcript, Transcript) and r.transcript.words
        assert all(w.end >= w.start for w in r.transcript.words)
        assert isinstance(r.metrics, Metrics)
        assert isinstance(r.feedback, Feedback)
        assert 0 <= r.feedback.score <= 10
        assert r.feedback.spoken_summary
    assert 0 <= report.average_score <= 10

    out = capsys.readouterr().out
    assert "🔊" in out  # fake speak prints

    text = app.format_report(report)
    assert "Exam report" in text and "Q3." in text


def test_listen_survives_no_stdin(monkeypatch):
    def _eof(*_):
        raise EOFError

    monkeypatch.setattr(builtins, "input", _eof)
    from voice import listen

    t = listen()
    assert t.text and t.duration > 0
