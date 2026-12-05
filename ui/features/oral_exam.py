"""Oral exam room. The BROWSER does all audio: it autoplays the examiner and records the mic.

Settings (voice, speed, number of questions) come from the setup screen via the session.
Flow per question:

    examiner speaks (avatar 👩‍🏫 talking) -> student clicks Record (avatar listening) -> Stop
    -> app.grade_answer(question, audio_path) (avatar 🤔 thinking)
    -> "what you said" shows the recognised words + feedback, feedback audio plays -> Next

The question TEXT is hidden by default; the student can click "Show question" to read it.
It always appears in the final report.
"""

from __future__ import annotations

import datetime as dt
import importlib
from pathlib import Path

import config
from contracts import ExamReport
from ui import style
from ui.features.base import Feature
from ui.session import voice_gender

REPORT_DIR = Path(config.ROOT) / "data" / "cache" / "reports"  # git-ignored, stays on this machine

_EMPTY_SAID = ("<div class='said empty'>📝 After you press <b>Stop</b>, you'll see here exactly what "
               "the examiner understood: your words, filler words and long pauses.</div>")


def _teacher(sess) -> str:
    return "👨‍🏫" if voice_gender(getattr(sess, "voice", "")) == "male" else "👩‍🏫"


def _avatar(state: str, sess, extra: str = "") -> str:
    """One place for every examiner mood: face, little badge, speech bubble, animation."""
    t, name = _teacher(sess), style.esc(getattr(sess, "name", "") or "there")
    states = {
        "idle":      (t, "👋", "Ready when you are",
                      f"Hi {name}! I'm your examiner. I'll ask you questions out loud and you "
                      "answer out loud. Press <b>Start exam</b> when you're ready.", "idle"),
        "preparing": ("🤔", "📝", "Preparing", "Reading your notes and writing your questions…",
                      "thinking"),
        "asking":    (t, "🔊", "Listen", "Listen carefully to the question…", "speaking"),
        "turn":      (t, "🎙️", "Your turn",
                      "Press <b>Record</b> and answer out loud. Press <b>Stop</b> when you're done.",
                      "turn"),
        "listening": (t, "🎧", "I'm listening", "Take your time… press <b>Stop</b> when you're done.",
                      "listening"),
        "thinking":  ("🤔", "💭", "Thinking", "Hmm, let me think about your answer…", "thinking"),
        "feedback":  (t, "🔊", "Feedback", "Here's what I think of that answer…", "speaking"),
        "next":      (t, "👉", "Feedback", "Check what you said below, then press "
                      "<b>Next question</b> when you're ready.", "turn"),
        "last":      (t, "🏁", "That's all", "That was the last question. Press "
                      "<b>See my report</b>.", "turn"),
        "done":      ("🥳", "🎉", "Exam finished", f"Well done, {name}! Your full report is below.",
                      "done"),
        "error":     ("😕", "⚠️", "Something went wrong", "", "error"),
    }
    face, badge, title, text, kind = states[state]
    return style.avatar(face, badge, title, style.esc(extra) if extra else text, kind)


def _tts_is_fake() -> bool:
    return bool(config.USE_FAKES.get("tts", config.USE_FAKES["voice"]))


def _audio(path: str | None):
    """Only hand real files to the browser (fake TTS writes nothing)."""
    return path if path and Path(path).is_file() else None


def _apply_voice(sess) -> None:
    """Pass the chosen examiner voice to the TTS module if it supports it."""
    if _tts_is_fake():
        return
    speak_mod = importlib.import_module("voice.speak")
    if hasattr(speak_mod, "configure"):
        speak_mod.configure(voice=sess.voice, speed=float(sess.speed))


def _norm(word: str) -> str:
    return word.strip(".,!?;:\"'()…").lower()


def _stt_engine() -> str:
    if config.USE_FAKES.get("stt", config.USE_FAKES["voice"]):
        return "fake STT (canned answer — set USE_FAKES_STT=0 for real transcription)"
    return f"faster-whisper · model {config.WHISPER_MODEL} · {config.WHISPER_DEVICE}"


def _stt_html(r) -> str:
    """The raw speech-to-text output, exactly as the STT model returned it."""
    t, fillers = r.transcript, {k.lower() for k in r.metrics.filler_words}
    rows = "".join(
        f"<tr class='{'filler' if _norm(w.text) in fillers else ''}'><td class='num'>{j}</td>"
        f"<td>{style.esc(w.text)}</td><td class='num'>{w.start:.2f}s</td><td class='num'>{w.end:.2f}s</td>"
        f"<td class='num'>{(w.end - w.start):.2f}s</td></tr>"
        for j, w in enumerate(t.words, 1))
    table = (f"<details><summary>Word-by-word timing ({len(t.words)} words)</summary><div class='tbl'>"
             "<table><tr><th>#</th><th>word</th><th>start</th><th>end</th><th>length</th></tr>"
             f"{rows}</table></div></details>") if t.words else ""
    return (f"<div class='said stt'><h4>🔎 Raw speech-to-text result</h4>"
            f"<p class='hint'>{style.esc(_stt_engine())} · recording {t.duration:.1f}s · "
            f"{len(t.words)} words</p>"
            f"<div class='raw'>{style.esc(t.text) or '(empty: the model heard nothing)'}</div>{table}</div>")


def _said_html(i: int, r) -> str:
    """What the model recognised, with filler words highlighted and long pauses marked."""
    t, m, f = r.transcript, r.metrics, r.feedback
    if t.words:
        toks = [style.esc(w.text) for w in t.words]
        normed = [_norm(w.text) for w in t.words]
        fill = [False] * len(toks)
        for key in m.filler_words:  # highlight exactly what metrics counted (1- or multi-word)
            parts = key.lower().split()
            for j in range(len(normed) - len(parts) + 1):
                if normed[j:j + len(parts)] == parts:
                    for k in range(j, j + len(parts)):
                        fill[k] = True
        before: dict[int, float] = {}
        for start, end in m.long_pauses:  # pause chip goes before the word that ends the gap
            j = min(range(len(t.words)), key=lambda k: abs(t.words[k].start - end))
            before[j] = end - start
        out = []
        for j, tok in enumerate(toks):
            if j in before:
                out.append(f"<span class='pause'>⏸ {before[j]:.1f}s</span>")
            out.append(f"<mark>{tok}</mark>" if fill[j] else tok)
        words = " ".join(out)
    else:
        words = style.esc(t.text) or "<i>(nothing recognised — try speaking closer to the mic)</i>"
    return (f"<div class='said'><h4>📝 What the examiner heard (question {i})</h4>"
            f"<div class='words'>{words}</div>"
            "<div class='legend'><mark>highlighted</mark> = filler word · "
            "<span class='pause'>⏸</span> = long pause · replay your own recording above</div>"
            f"{_delivery_chips(m)}"
            f"<div class='fb'>{style.score_ring(f.score)}<div class='quote' style='flex:1;margin:0'>"
            f"💬 {style.esc(f.spoken_summary)}</div></div></div>")


def _delivery_chips(m) -> str:
    pace = style.wpm_kind(m.wpm, config.WPM_TOO_SLOW, config.WPM_TOO_FAST)
    fill = "good" if m.filler_count <= 1 else "warn" if m.filler_count <= 4 else "bad"
    pause = "good" if not m.long_pauses else "warn" if len(m.long_pauses) <= 2 else "bad"
    return ("<div class='chips'>"
            f"<span class='chip {pace}'>🏃 {m.wpm:.0f} words/min</span>"
            f"<span class='chip {fill}'>💭 {m.filler_count} filler word(s)</span>"
            f"<span class='chip {pause}'>⏸️ {len(m.long_pauses)} long pause(s)</span>"
            f"<span class='chip'>⏱️ {m.duration:.0f}s</span></div>")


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

    exam = gr.State(None)  # {"questions": [...], "idx": int, "results": [...], "phase": str}

    with gr.Column(elem_classes="room"):
        progress = gr.HTML("")
        avatar = gr.HTML(_avatar("idle", None))
        question = gr.HTML("")
        start = gr.Button("▶ Start exam", variant="primary", size="lg")
    examiner = gr.Audio(label="🔊 Examiner (press ▶ to hear it again)", autoplay=True,
                        interactive=False, type="filepath", visible=False)
    mic = gr.Audio(label="🎤 Your answer: Record → speak → Stop", sources=["microphone", "upload"],
                   type="filepath", visible=False)
    said = gr.HTML("")
    with gr.Row():
        next_q = gr.Button("Next question ➜", variant="primary", visible=False)
        finish = gr.Button("🏁 See my report", variant="primary", visible=False)
    report_md = gr.HTML("")
    report_file = gr.File(label="📄 Download your report (Markdown)", visible=False)

    outputs = [exam, progress, avatar, question, start, examiner, mic, said, next_q, finish,
               report_md, report_file]

    def show_question(st, sess):
        qs, i = st["questions"], st["idx"]
        q, audio = qs[i], _audio(qs[i].audio_path)
        st["phase"] = "question"
        return {exam: st, progress: style.question_progress(i, len(qs), len(st["results"])),
                avatar: _avatar("asking" if audio else "turn", sess),
                question: style.question_reveal(q.text),
                examiner: gr.update(value=audio, visible=bool(audio)),
                mic: gr.update(value=None, visible=True, interactive=True), said: _EMPTY_SAID,
                next_q: gr.update(visible=False), finish: gr.update(visible=False)}

    # ------------------------------------------------------------------ handlers
    def on_start(sess):
        if sess is None or not sess.ready:
            yield {avatar: _avatar("error", sess, "Finish the setup first (⚙️ Settings).")}
            return
        yield {avatar: _avatar("preparing", sess), start: gr.update(visible=False), progress: "",
               question: "", report_md: "", said: "", report_file: gr.update(visible=False, value=None),
               examiner: gr.update(visible=False, value=None), mic: gr.update(visible=False),
               next_q: gr.update(visible=False), finish: gr.update(visible=False)}
        try:
            _apply_voice(sess)
            from app import prepare_exam

            questions = prepare_exam(sess.material_paths, int(sess.n_questions))
        except Exception as exc:  # show it instead of a stuck spinner
            yield {avatar: _avatar("error", sess, f"Could not prepare the exam: {exc}"),
                   start: gr.update(visible=True)}
            return
        yield show_question({"questions": questions, "idx": 0, "results": [], "phase": "question"}, sess)

    def on_recording(st, sess):
        if not st or st.get("phase") != "question":
            return gr.update()
        st["phase"] = "listening"
        return _avatar("listening", sess)

    def on_answer(audio_path, st, sess):
        if not st or not audio_path or st["idx"] >= len(st["questions"]) \
                or len(st["results"]) > st["idx"]:  # ignore clears / double events
            return
        st["phase"] = "thinking"
        yield {avatar: _avatar("thinking", sess), mic: gr.update(interactive=False),
               said: "<div class='said empty'>⏳ Transcribing what you said…</div>"}
        from app import grade_answer

        q = st["questions"][st["idx"]]
        try:
            result, fb_audio = grade_answer(q, audio_path)
        except Exception as exc:
            st["phase"] = "question"
            yield {avatar: _avatar("error", sess, f"Could not process your answer: {exc}. Try again."),
                   mic: gr.update(value=None, interactive=True), said: _EMPTY_SAID}
            return
        st["results"].append(result)
        is_last = st["idx"] + 1 >= len(st["questions"])
        audio = _audio(fb_audio)
        st["phase"] = "feedback" if audio else ("last" if is_last else "next")
        yield {exam: st, avatar: _avatar("feedback" if audio else st["phase"], sess),
               progress: style.question_progress(st["idx"], len(st["questions"]), len(st["results"])),
               examiner: gr.update(value=audio, visible=bool(audio)),
               said: _said_html(st["idx"] + 1, result) + _stt_html(result),
               next_q: gr.update(visible=not is_last), finish: gr.update(visible=is_last)}

    def on_play(st, sess):  # examiner audio started -> talking face
        phase = (st or {}).get("phase")
        if phase in ("question", "listening"):
            return _avatar("asking", sess)
        if phase in ("feedback", "next", "last"):
            return _avatar("feedback", sess)
        return gr.update()

    def on_audio_end(st, sess):  # examiner finished speaking -> what the student does next
        phase = (st or {}).get("phase")
        if phase == "question":
            return _avatar("turn", sess)
        if phase in ("feedback", "next", "last"):
            is_last = st["idx"] + 1 >= len(st["questions"])
            st["phase"] = "last" if is_last else "next"
            return _avatar(st["phase"], sess)
        if phase == "done":
            return _avatar("done", sess)
        return gr.update()

    def on_next(st, sess):
        st["idx"] += 1
        return show_question(st, sess)

    def on_finish(st, sess):
        report = ExamReport(results=st["results"])
        st["phase"] = "done"
        end_audio = _synth(f"That's the end of the exam. Your average score is "
                           f"{report.average_score:.1f} out of 10. Well done!", "exam_end.wav")
        text = _report_markdown(sess, report)
        return {exam: st, avatar: _avatar("done", sess), progress: "", question: "", said: "",
                examiner: gr.update(value=end_audio, visible=False), mic: gr.update(visible=False),
                finish: gr.update(visible=False), report_md: _report_html(sess, report),
                report_file: gr.update(value=_save_report(sess, text), visible=True),
                start: gr.update(visible=True, value="▶ Start a new exam")}

    start.click(on_start, [session], outputs)
    mic.start_recording(on_recording, [exam, session], avatar)
    mic.stop_recording(on_answer, [mic, exam, session], outputs)
    mic.upload(on_answer, [mic, exam, session], outputs)
    examiner.play(on_play, [exam, session], avatar)
    examiner.stop(on_audio_end, [exam, session], avatar)
    next_q.click(on_next, [exam, session], outputs)
    finish.click(on_finish, [exam, session], outputs)


FEATURE = Feature(id="oral_exam", title="Oral exam", icon="🎓",
                  description="The examiner asks out loud, you answer out loud", build=build)
