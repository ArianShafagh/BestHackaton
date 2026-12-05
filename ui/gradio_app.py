"""Gradio UI on localhost. OWNER: Person C.

Run:  python -m ui.gradio_app

Rule: question TEXT is never shown during the exam — only spoken. Show it (with the
model answer) in the final report.
"""

from __future__ import annotations

import config


def build_ui():
    import gradio as gr  # imported lazily so tests don't need gradio

    # TODO(Person C):
    #   - file upload (pdf/docx/txt) -> save under config.UPLOAD_DIR
    #   - "Start exam" -> call app.run_exam(paths, n) (or step through it question by question,
    #     reusing app.prepare_exam / app.ask_one so the UI can show progress)
    #   - live indicator: "speaking" / "listening" / "thinking"; NO question text on screen
    #   - final report: per question score, covered/missing points, fillers, WPM, pauses
    with gr.Blocks(title="Oral Exam Simulator") as demo:
        gr.Markdown("# Oral Exam Simulator\n100% local. Upload your materials and start.")
        files = gr.File(file_count="multiple", file_types=[".pdf", ".docx", ".txt", ".md"])
        n = gr.Slider(1, 10, value=config.NUM_QUESTIONS, step=1, label="Number of questions")
        start = gr.Button("Start exam")
        report = gr.Markdown()

        def _run(uploaded, n_questions):
            from app import format_report, run_exam

            paths = [f.name if hasattr(f, "name") else str(f) for f in (uploaded or [])]
            return format_report(run_exam(paths, int(n_questions)))

        start.click(_run, inputs=[files, n], outputs=report)
    return demo


if __name__ == "__main__":
    build_ui().launch(server_name=config.UI_HOST, server_port=config.UI_PORT)
