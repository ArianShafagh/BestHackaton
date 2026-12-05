"""Gradio UI on localhost.

Run:  python -m ui.gradio_app

Two screens (no login, nothing leaves this machine):
  1. Setup      done ONCE: name + student ID, study materials, examiner voice / speed / #questions
  2. Workspace  one tab per feature in ui/features (oral exam room now; flashcards, vision later).
                "⚙️ Settings" goes back to the setup screen.

Look & feel (theme, CSS, HTML snippets) lives in ui/style.py.
"""

from __future__ import annotations

import os

# 100% local: no Gradio usage analytics / telemetry.
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import config  # noqa: E402
from ui import style  # noqa: E402
from ui.session import (StudentSession, sample_materials, save_uploads,  # noqa: E402
                        validate_student, voice_choices)


def _tts_is_fake() -> bool:
    return bool(config.USE_FAKES.get("tts", config.USE_FAKES["voice"]))


def build_ui():
    import gradio as gr  # imported lazily so tests don't need gradio

    from ui.features import FEATURES

    with gr.Blocks(title="Oral Exam Simulator", analytics_enabled=False,
                   **style.blocks_kwargs()) as demo:
        session = gr.State(StudentSession())

        gr.HTML(style.hero())

        # ================================================================ 1. setup (once)
        with gr.Column(visible=True) as setup:
            with gr.Group(elem_classes="setup-card"):
                gr.HTML(style.section(1, "About you") +
                        "<p class='hint'>No account needed. This only labels your report, "
                        "which stays on this computer.</p>")
                with gr.Row():
                    name = gr.Textbox(label="Full name", placeholder="e.g. Maria Rossi", scale=3)
                    sid = gr.Textbox(label="Student ID", placeholder="e.g. S123456", scale=2)

                gr.HTML(style.section(2, "Study materials") +
                        "<p class='hint'>The examiner only asks about what's in these files. "
                        "Text-based PDFs work best.</p>")
                files = gr.File(label="Drop your PDF / DOCX / TXT files here", file_count="multiple",
                                file_types=[".pdf", ".docx", ".txt", ".md"])
                use_sample = gr.Checkbox(label="No files? Use the sample material (photosynthesis)",
                                         value=False)

                gr.HTML(style.section(3, "Your examiner"))
                with gr.Row():
                    voice_dd = gr.Dropdown(voice_choices(), value=config.KOKORO_VOICE,
                                           label="Voice", scale=3)
                    speed = gr.Slider(0.8, 1.2, value=config.TTS_SPEED, step=0.05,
                                      label="Speaking speed", scale=2)
                    n = gr.Slider(1, 10, value=config.NUM_QUESTIONS, step=1,
                                  label="Number of questions", scale=2)
                with gr.Row():
                    test_voice = gr.Button("🔈 Hear this voice", scale=0, min_width=170)
                    # autoplay OFF on purpose: see style.play_new_audio_js (it played twice)
                    voice_preview = gr.Audio(label="Voice preview", interactive=False, type="filepath",
                                             visible=False, scale=3, elem_id="voice-preview")
            save = gr.Button("Save & start practising →", variant="primary", size="lg")
            setup_msg = gr.HTML("")

        # ================================================================ 2. workspace
        with gr.Column(visible=False) as workspace:
            with gr.Row(equal_height=True):
                bar = gr.HTML("", scale=5)
                settings_btn = gr.Button("⚙️ Settings", scale=0, min_width=130,
                                         elem_classes="settings-btn")
            with gr.Tabs():
                for feature in FEATURES:
                    with gr.Tab(feature.label, id=feature.id):
                        feature.build(session)

        # ================================================================ handlers
        def on_save(n_, i_, uploaded, sample, voice_, speed_, nq, s: StudentSession):
            def fail(text):
                return s, style.msg(text, ok=False), gr.update(), gr.update(), gr.update()

            err = validate_student(n_, i_)
            if err:
                return fail(err)
            s.name, s.student_id = n_.strip(), i_.strip()

            raw = [f if isinstance(f, str) else f.name for f in (uploaded or [])]
            if raw:
                paths = save_uploads(s.student_id, raw)
            elif sample:
                paths = sample_materials()
            elif s.has_materials:  # back from ⚙️ Settings: keep what was loaded
                paths = s.material_paths
            else:
                return fail("Add your study materials, or tick “use the sample material”.")
            if not paths:
                return fail("Those files aren't supported. Use PDF, DOCX or TXT.")

            if paths != s.material_paths or not s.material_text:
                from brain import load_materials

                try:
                    text = load_materials(paths)
                except Exception as exc:
                    return fail(f"Could not read the files: {exc}")
                if not text.strip():
                    return fail("No text found in those files (scanned PDFs have no text layer).")
                s.material_paths, s.material_text = paths, text

            s.voice, s.speed, s.n_questions = voice_, float(speed_), int(nq)
            return (s, "", gr.update(visible=False), gr.update(visible=True),
                    style.topbar(s.name, s.student_id, s.material_paths, s.n_questions, s.voice))

        def on_settings():
            return gr.update(visible=True), gr.update(visible=False)

        def on_test_voice(voice_, speed_):
            if _tts_is_fake():
                gr.Warning("Voice preview needs the real voice. Start the app with USE_FAKES_TTS=0.")
                return gr.update()
            try:
                from voice.tts import get_tts

                config.AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
                path = get_tts(voice=voice_, speed=float(speed_)).save(
                    "Hello, I am your examiner. Let's practise together.",
                    config.AUDIO_CACHE_DIR / f"voice_test_{voice_}.wav")
            except Exception as exc:
                raise gr.Error(f"Voice not available yet: {exc}")
            return gr.update(value=path, visible=True)

        save.click(on_save, [name, sid, files, use_sample, voice_dd, speed, n, session],
                   [session, setup_msg, setup, workspace, bar])
        settings_btn.click(on_settings, None, [setup, workspace])
        test_voice.click(on_test_voice, [voice_dd, speed], voice_preview).success(
            None, None, None, js=style.play_new_audio_js("voice-preview"))
    return demo


if __name__ == "__main__":
    print(f"[config] fakes={config.USE_FAKES}  ->  http://{config.UI_HOST}:{config.UI_PORT}")
    build_ui().launch(server_name=config.UI_HOST, server_port=config.UI_PORT,
                      inbrowser=os.getenv("UI_NO_BROWSER") is None,
                      allowed_paths=[str(config.ROOT / "data")],  # serve pre-rendered audio
                      **style.launch_kwargs())
