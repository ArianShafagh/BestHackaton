"""The full exam loop must run end-to-end with all fakes. Keep this green on main."""

import os

# Force fakes BEFORE config / modules are imported, regardless of the dev's env.
for _m in ("BRAIN", "VOICE", "METRICS", "STT", "TTS"):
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


def test_grade_answer_ui_entry_point(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "AUDIO_CACHE_DIR", tmp_path / "audio")
    from brain import generate_questions

    q = generate_questions("", 1)[0]
    result, fb_audio = app.grade_answer(q, str(tmp_path / "answer.wav"))
    assert result.transcript.words and result.feedback.spoken_summary
    assert fb_audio.endswith("_feedback.wav")


def test_load_materials_reads_text_files(tmp_path):
    from brain import load_materials

    extra = tmp_path / "notes.md"
    extra.write_text("Chlorophyll absorbs red and blue light.")
    text = load_materials([str(config.SAMPLE_DIR / "photosynthesis.txt"), str(extra)])
    assert "### photosynthesis.txt" in text and "Calvin cycle" in text
    assert "### notes.md" in text and "Chlorophyll" in text
    assert len(text) <= config.MAX_MATERIAL_CHARS


def test_load_materials_rejects_bad_input(tmp_path):
    from brain import load_materials

    bad = tmp_path / "slides.pptx"
    bad.write_text("x")
    empty = tmp_path / "empty.txt"
    empty.write_text("   ")
    for paths in ([str(bad)], [str(empty)]):
        try:
            load_materials(paths)
        except ValueError:
            continue
        raise AssertionError(f"expected ValueError for {paths}")
