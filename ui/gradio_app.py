"""Gradio UI on localhost.

Run:  python -m ui.gradio_app

Layout (no login, nothing leaves this machine):
  1. Student      name + student ID
  2. Materials    upload PDF / DOCX / TXT (or use the sample)
  3. Activities   one tab per feature in ui/features (oral exam now; flashcards, vision later)

Rule: question TEXT is never shown during the exam — only spoken. It appears in the final report.
Look & feel (theme, CSS, HTML snippets) lives in ui/style.py.
"""

from __future__ import annotations

import os

# 100% local: no Gradio usage analytics / telemetry.
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import config  # noqa: E402
from ui import style  # noqa: E402
from ui.session import StudentSession, sample_materials, save_uploads, validate_student  # noqa: E402


def _stepper(s: StudentSession) -> str:
    return style.stepper(s.name, s.student_id, len(s.material_paths) if s.has_materials else 0,
                         len(s.material_text))


def build_ui():
    import gradio as gr  # imported lazily so tests don't need gradio

    from ui.features import FEATURES

    with gr.Blocks(title="Oral Exam Simulator", analytics_enabled=False,
                   **style.blocks_kwargs()) as demo:
        session = gr.State(StudentSession())

        gr.HTML(style.hero())
        steps = gr.HTML(_stepper(StudentSession()))

        # ---------------------------------------------------------------- 1. student
        with gr.Accordion("① Your details", open=True, elem_classes="section-card") as acc_student:
            gr.HTML("<p class='hint'>No account needed. Your name and ID only label your report, "
                    "which is saved on this computer.</p>")
            with gr.Row():
                name = gr.Textbox(label="Full name", placeholder="e.g. Maria Rossi", scale=3)
                sid = gr.Textbox(label="Student ID", placeholder="e.g. S123456", scale=2)
            with gr.Row():
                save_student = gr.Button("Continue →", variant="primary", scale=0, min_width=160)
            student_msg = gr.HTML("")

        # ---------------------------------------------------------------- 2. materials
        with gr.Accordion("② Study materials", open=False, elem_classes="section-card") as acc_materials:
            gr.HTML("<p class='hint'>The examiner only asks about what's in these files. "
                    "Text-based PDFs work best.</p>")
            files = gr.File(label="Drop your PDF / DOCX / TXT files here", file_count="multiple",
                            file_types=[".pdf", ".docx", ".txt", ".md"])
            with gr.Row():
                load_btn = gr.Button("📥 Load materials", variant="primary", scale=0, min_width=180)
                sample_btn = gr.Button("🧪 Try the sample (photosynthesis)", scale=0, min_width=240)
            materials_msg = gr.HTML("")

        # ---------------------------------------------------------------- 3. activities
        with gr.Column(visible=False) as activities:
            gr.Markdown("## ③ Choose an activity", elem_classes="activities-title")
            with gr.Tabs():
                for feature in FEATURES:
                    with gr.Tab(feature.label, id=feature.id):
                        gr.HTML(f"<p class='hint'>{style.esc(feature.description)}</p>")
                        feature.build(session)

        # ---------------------------------------------------------------- handlers
        def on_student(n, i, s: StudentSession):
            err = validate_student(n, i)
            if err:
                return s, style.msg(err, ok=False), gr.update(), gr.update(), gr.update(), _stepper(s)
            s.name, s.student_id = n.strip(), i.strip()
            return (s, style.msg(f"Hi {s.name}! Now add your study materials."), gr.update(open=False),
                    gr.update(open=True), gr.update(visible=s.ready), _stepper(s))

        def load(paths: list[str], s: StudentSession):
            from brain import load_materials

            def fail(text):
                return s, style.msg(text, ok=False), gr.update(), gr.update(), _stepper(s)

            if not s.has_student:
                return fail("Fill in your details first (step ①).")
            if not paths:
                return fail("Upload at least one file, or try the sample.")
            try:
                text = load_materials(paths)
            except Exception as exc:
                return fail(f"Could not read the files: {exc}")
            if not text.strip():
                return fail("No text found in those files (scanned PDFs have no text layer).")
            s.material_paths, s.material_text = paths, text
            names = ", ".join(p.replace("\\", "/").rsplit("/", 1)[-1] for p in paths)
            return (s, style.msg(f"Loaded {names}. Pick an activity below."), gr.update(open=False),
                    gr.update(visible=True), _stepper(s))

        def on_upload(uploaded, s: StudentSession):
            raw = [f if isinstance(f, str) else f.name for f in (uploaded or [])]
            return load(save_uploads(s.student_id, raw) if s.has_student else raw, s)

        def on_sample(s: StudentSession):
            return load(sample_materials(), s)

        student_out = [session, student_msg, acc_student, acc_materials, activities, steps]
        save_student.click(on_student, [name, sid, session], student_out)
        sid.submit(on_student, [name, sid, session], student_out)
        mat_out = [session, materials_msg, acc_materials, activities, steps]
        load_btn.click(on_upload, [files, session], mat_out)
        sample_btn.click(on_sample, [session], mat_out)
    return demo


if __name__ == "__main__":
    print(f"[config] fakes={config.USE_FAKES}  ->  http://{config.UI_HOST}:{config.UI_PORT}")
    build_ui().launch(server_name=config.UI_HOST, server_port=config.UI_PORT,
                      inbrowser=os.getenv("UI_NO_BROWSER") is None,
                      allowed_paths=[str(config.ROOT / "data")],  # serve pre-rendered audio
                      **style.launch_kwargs())
