"""Oral exam tab. The BROWSER does all audio: it autoplays the examiner's audio and records the
student's mic. Flow per question:

    question audio autoplays -> student clicks record, answers, clicks stop
    -> app.grade_answer(question, audio_path) -> feedback audio autoplays -> next question

The question TEXT is never shown until the final report (except in dev mode with fake TTS,
where there is no audio at all).
"""

from __future__ import annotations

import datetime as dt
import importlib
from pathlib import Path

import config
from contracts import ExamReport
from ui import style
from ui.features.base import Feature

# key -> (icon, kicker, text, css kind)
_STATUS = {
    "idle":      ("🎙️", "Ready when you are", "Pick how many questions and a voice, then press "
                  "<b>Start exam</b>. Make sure your speakers and microphone are on.", "idle"),
    "preparing": ("⏳", "Preparing", "Writing your questions and recording the examiner…", "busy"),
    "question":  ("🔊", "Examiner speaking", "Listen to the question, then press <b>Record</b> and "
                  "answer out loud. Press <b>Stop</b> when you're done.", "speaking"),
    "thinking":  ("🧠", "Evaluating", "Listening back to your answer and checking it against your notes…",
                  "busy"),
    "feedback":  ("💬", "Feedback", "Here's how that went. Press <b>Next question</b> when you're ready.",
                  "speaking"),
    "last":      ("🏁", "Last question done", "That was the final one. Open your report when you're ready.",
                  "speaking"),
    "done":      ("🎉", "Exam finished", "Great work! Your full report is below.", "done"),
    "error":     ("⚠️", "Something went wrong", "", "error"),
}

REPORT_DIR = Path(config.ROOT) / "data" / "cache" / "reports"  # git-ignored, stays on this machine


def _status(key: str, extra: str = "") -> str:
    icon, kicker, text, css = _STATUS[key]
    return style.stage(icon, kicker, style.esc(extra) if extra else text, css)


def _tts_is_fake() -> bool:
    return bool(config.USE_FAKES.get("tts", config.USE_FAKES["voice"]))


def _audio(path: str | None):
    """Only hand real files to the browser (fake TTS writes nothing)."""
    return path if path and Path(path).is_file() else None


def _apply_voice(voice_name: str, speed: float) -> None:
    """Pass the chosen examiner voice to the TTS module if it supports it."""
    speak_mod = importlib.import_module("voice.speak")
    if hasattr(speak_mod, "configure"):
        speak_mod.configure(voice=voice_name, speed=float(speed))


def _voice_choices() -> list[tuple[str, str]]:
    from voice.tts import VOICES

    return [(f"{name} — {v['accent']} {v['gender']} ({v['note']})", name)
            for name, v in VOICES.items() if v["lang"] == config.LANGUAGE] or [("af_heart", "af_heart")]


def _dev_question_hint(q) -> str:
    if not _tts_is_fake():
        return ""
    return (f"<p class='hint'>🛠️ dev mode (fake TTS, no audio) — question: "
            f"<i>{style.esc(q.text)}</i></p>")


def _delivery_chips(m) -> str:
    pace = style.wpm_kind(m.wpm, config.WPM_TOO_SLOW, config.WPM_TOO_FAST)
    fill = "good" if m.filler_count <= 1 else "warn" if m.filler_count <= 4 else "bad"
    pause = "good" if not m.long_pauses else "warn" if len(m.long_pauses) <= 2 else "bad"
    return ("<div class='chips'>"
            f"<span class='chip {pace}'>🏃 {m.wpm:.0f} words/min</span>"
            f"<span class='chip {fill}'>💭 {m.filler_count} filler word(s)</span>"
            f"<span class='chip {pause}'>⏸️ {len(m.long_pauses)} long pause(s)</span>"
            f"<span class='chip'>⏱️ {m.duration:.0f}s</span></div>")


def _answer_summary(i: int, r) -> str:
    m, f = r.metrics, r.feedback
    said = style.esc(r.transcript.text) if r.transcript.text else "(nothing recorded)"
    return (f"<div class='answer-card'>{style.score_ring(f.score)}<div class='body'>"
            f"<h4>Question {i}: what we heard</h4><div class='heard'>“{said}”</div>"
            f"{_delivery_chips(m)}<div class='quote'>{style.esc(f.spoken_summary)}</div></div></div>")


def _report_html(session, report: ExamReport) -> str:
    rs = report.results
    when = dt.datetime.now().strftime("%d %b %Y, %H:%M")
    avg = report.average_score
    verdict = ("Excellent! You really know this." if avg >= 8 else "Solid work, a few gaps to close."
               if avg >= 6 else "Good start. Review the missing points below." if avg >= 4
               else "Keep practising: go through the model answers below.")
    n = max(1, len(rs))
    fillers = sum(r.metrics.filler_count for r in rs)
    wpm = sum(r.metrics.wpm for r in rs) / n
    pauses = sum(len(r.metrics.long_pauses) for r in rs)
    head = (f"<div class='report-head'>{style.score_ring(avg, big=True)}<div>"
            f"<h2>{style.esc(verdict)}</h2><div class='meta'>{style.esc(session.name)} · ID "
            f"{style.esc(session.student_id)} · {when} · {len(rs)} question(s)</div></div></div>"
            "<div class='stats'>"
            f"<div class='stat'><b>{avg:.1f}</b><span>average score / 10</span></div>"
            f"<div class='stat'><b>{wpm:.0f}</b><span>avg words per minute</span></div>"
            f"<div class='stat'><b>{fillers}</b><span>filler words in total</span></div>"
            f"<div class='stat'><b>{pauses}</b><span>long pauses in total</span></div></div>")
    cards = []
    for i, r in enumerate(rs, 1):
        f, m, c = r.feedback, r.metrics, style.score_color(r.feedback.score)
        said = style.esc(r.transcript.text) if r.transcript.text else "<i>(nothing recorded)</i>"
        fillers_detail = ", ".join(f"{w} ×{k}" for w, k in m.filler_words.items())
        cards.append(
            f"<details class='qcard'{' open' if i == 1 else ''}><summary>"
            f"<span class='badge' style='background:{c}22;color:{c}'>{f.score:g}/10</span>"
            f"<span class='q'>Q{i}. {style.esc(r.question.text)}</span><span class='hint'>▾</span></summary>"
            f"<div class='inner'><h5>Your answer</h5><p class='heard'>“{said}”</p>"
            f"<h5>Covered</h5>{style.chips(f.covered_points, 'good')}"
            f"<h5>Missing</h5>{style.chips(f.missing_points, 'warn')}"
            + (f"<h5>Mistakes</h5>{style.chips(f.mistakes, 'bad')}" if f.mistakes else "")
            + f"<h5>Delivery</h5>{_delivery_chips(m)}"
            + (f"<p class='hint'>Fillers: {style.esc(fillers_detail)}</p>" if fillers_detail else "")
            + (f"<h5>Tips</h5>" + "".join(f"<p>💡 {style.esc(t)}</p>" for t in f.delivery_tips)
               if f.delivery_tips else "")
            + f"<h5>Model answer</h5><div class='quote'>{style.esc(r.question.model_answer)}</div>"
            "</div></details>")
    return head + "".join(cards)


def _report_markdown(session, report: ExamReport) -> str:
    from app import format_report

    when = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    head = f"**Student:** {session.name} · **ID:** {session.student_id} · {when}\n\n"
    return head + format_report(report)


def _save_report(session, text: str) -> str:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    path = REPORT_DIR / f"{session.student_id}_{stamp}.md"
    path.write_text(text, encoding="utf-8")
    return str(path)


def _synth(text: str, name: str) -> str | None:
    from voice import synthesize

    config.AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return _audio(synthesize(text, str(config.AUDIO_CACHE_DIR / name)))


def build(session) -> None:
    import gradio as gr

    exam = gr.State(None)  # {"questions": [...], "idx": int, "results": [...]}

    with gr.Group():
        with gr.Row():
            n = gr.Slider(1, 10, value=config.NUM_QUESTIONS, step=1, label="Number of questions")
            voice_dd = gr.Dropdown(_voice_choices(), value=config.KOKORO_VOICE, label="Examiner voice")
            speed = gr.Slider(0.8, 1.2, value=1.0, step=0.05, label="Speaking speed")
    with gr.Row():
        test_voice = gr.Button("🔈 Test voice", scale=0, min_width=150)
        start = gr.Button("▶ Start exam", variant="primary", size="lg")

    status = gr.HTML(_status("idle"))
    progress = gr.HTML("")
    dev_hint = gr.HTML("")
    with gr.Row(equal_height=True):
        examiner = gr.Audio(label="🔊 Examiner (press ▶ to hear it again)", autoplay=True,
                            interactive=False, type="filepath", visible=False)
        mic = gr.Audio(label="🎤 Your answer: Record → answer → Stop", sources=["microphone", "upload"],
                       type="filepath", visible=False)
    with gr.Row():
        next_q = gr.Button("Next question ➜", variant="primary", visible=False)
        finish = gr.Button("🏁 See my report", variant="primary", visible=False)
    last_answer = gr.HTML("")
    report_md = gr.HTML("")
    report_file = gr.File(label="📄 Download your report (Markdown)", visible=False)

    outputs = [exam, status, progress, dev_hint, examiner, mic, next_q, finish, last_answer,
               report_md, report_file, start]

    def show_question(st):
        qs, i = st["questions"], st["idx"]
        q = qs[i]
        return {exam: st, status: _status("question"),
                progress: style.question_progress(i, len(qs), len(st["results"])),
                dev_hint: _dev_question_hint(q),
                examiner: gr.update(value=_audio(q.audio_path), visible=True),
                mic: gr.update(value=None, visible=True, interactive=True),
                next_q: gr.update(visible=False), finish: gr.update(visible=False)}

    # ------------------------------------------------------------------ handlers
    def on_start(sess, n_q, voice_name, spd):
        if sess is None or not sess.ready:
            yield {status: _status("error", "Finish steps 1 and 2 first (your details + materials).")}
            return
        yield {status: _status("preparing"), start: gr.update(interactive=False), progress: "",
               report_md: "", last_answer: "", report_file: gr.update(visible=False, value=None),
               examiner: gr.update(visible=False, value=None), mic: gr.update(visible=False),
               next_q: gr.update(visible=False), finish: gr.update(visible=False)}
        try:
            _apply_voice(voice_name, spd)
            from app import prepare_exam

            questions = prepare_exam(sess.material_paths, int(n_q))
        except Exception as exc:  # show it instead of a stuck spinner
            yield {status: _status("error", f"Could not prepare the exam: {exc}"),
                   start: gr.update(interactive=True)}
            return
        yield show_question({"questions": questions, "idx": 0, "results": []})

    def on_answer(audio_path, st):
        if not st or not audio_path or st["idx"] >= len(st["questions"]) \
                or len(st["results"]) > st["idx"]:  # ignore clears / double events
            return
        yield {status: _status("thinking"), mic: gr.update(interactive=False)}
        from app import grade_answer

        q = st["questions"][st["idx"]]
        try:
            result, fb_audio = grade_answer(q, audio_path)
        except Exception as exc:
            yield {status: _status("error", f"Could not process your answer: {exc}. Try again."),
                   mic: gr.update(value=None, interactive=True)}
            return
        st["results"].append(result)
        is_last = st["idx"] + 1 >= len(st["questions"])
        yield {exam: st, status: _status("last" if is_last else "feedback"),
               progress: style.question_progress(st["idx"], len(st["questions"]), len(st["results"])),
               examiner: gr.update(value=_audio(fb_audio)),
               last_answer: _answer_summary(st["idx"] + 1, result),
               next_q: gr.update(visible=not is_last), finish: gr.update(visible=is_last)}

    def on_next(st):
        st["idx"] += 1
        return show_question(st)

    def on_finish(st, sess):
        report = ExamReport(results=st["results"])
        end_audio = _synth(f"That's the end of the exam. Your average score is "
                           f"{report.average_score:.1f} out of 10. Well done!", "exam_end.wav")
        text = _report_markdown(sess, report)
        return {status: _status("done"), progress: "", dev_hint: "", last_answer: "",
                examiner: gr.update(value=end_audio), mic: gr.update(visible=False),
                finish: gr.update(visible=False), report_md: _report_html(sess, report),
                report_file: gr.update(value=_save_report(sess, text), visible=True),
                start: gr.update(interactive=True, value="▶ Start a new exam")}

    def on_test_voice(voice_name, spd):
        try:
            from voice.tts import get_tts

            path = get_tts(voice=voice_name, speed=float(spd)).save(
                "Hello, I am your examiner. Let's practise together.",
                config.AUDIO_CACHE_DIR / f"voice_test_{voice_name}.wav")
        except Exception as exc:
            raise gr.Error(f"Voice not available yet: {exc}")
        return gr.update(value=path, visible=True)

    start.click(on_start, [session, n, voice_dd, speed], outputs)
    mic.stop_recording(on_answer, [mic, exam], outputs)
    mic.upload(on_answer, [mic, exam], outputs)
    next_q.click(on_next, [exam], outputs)
    finish.click(on_finish, [exam, session], outputs)
    test_voice.click(on_test_voice, [voice_dd, speed], examiner)


FEATURE = Feature(id="oral_exam", title="Oral exam", icon="🎓",
                  description="The examiner asks out loud, you answer out loud", build=build)
