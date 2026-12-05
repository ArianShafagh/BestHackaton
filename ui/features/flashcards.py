"""Flashcards (future). Will reuse session.material_text, same as the oral exam."""

from __future__ import annotations

from ui.features.base import Feature, coming_soon


def build(session) -> None:
    import gradio as gr

    coming_soon(gr, "Flashcards", [
        "Generate question/answer cards from your materials (local LLM)",
        "Flip cards, mark known / unknown, spaced repetition",
        "Optional: hear the card read aloud (voice.tts)",
    ], icon="🗂️")


FEATURE = Feature(id="flashcards", title="Flashcards", icon="🗂️",
                  description="Study cards generated from your materials", build=build, ready=False)
