"""brain/ — OWNER: Person B. Materials ingestion, question generation, answer evaluation.

Exports the real or fake implementation depending on config.USE_FAKES["brain"].
"""

import config

# load_materials is always real: plain text needs no extra deps (PDF/DOCX import lazily).
from brain.ingest import load_materials

if config.USE_FAKES["brain"]:
    from brain.fakes import evaluate, generate_questions
else:
    from brain.evaluate import evaluate
    from brain.questions import generate_questions

__all__ = ["load_materials", "generate_questions", "evaluate"]
