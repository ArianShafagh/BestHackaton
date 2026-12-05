"""Question generation with a local Ollama model. OWNER: Person B."""

from __future__ import annotations

from contracts import Question


def generate_questions(text: str, n: int) -> list[Question]:
    """Ask the local LLM (config.OLLAMA_MODEL via Ollama) for n oral-exam questions.

    TODO(Person B):
      - use the `ollama` Python client with format="json" (structured output)
      - each Question needs: id, text (short, sounds natural when SPOKEN), model_answer, key_points
      - qwen3 "thinking" is slow: disable it (think=False / "/no_think") for speed
      - this runs ONCE upfront, before the exam starts
    """
    raise NotImplementedError("brain.questions.generate_questions — Person B")
