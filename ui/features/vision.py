"""Vision (future): e.g. webcam presence / eye contact during the oral exam, or reading
diagrams from the materials with a local vision model."""

from __future__ import annotations

from ui.features.base import Feature, coming_soon


def build(session) -> None:
    import gradio as gr

    coming_soon(gr, "Vision", [
        "Webcam: eye contact and posture feedback while answering (all local)",
        "Ask about figures and diagrams in your PDFs with a local vision model",
    ], icon="👁️")


FEATURE = Feature(id="vision", title="Vision", icon="👁️",
                  description="Camera and image based practice", build=build, ready=False)
