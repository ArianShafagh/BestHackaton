"""brain/ — OWNER: Person B. Materials ingestion, question generation, answer evaluation.

Exports the real or fake implementation depending on config.USE_FAKES["brain"].
"""

import config

if config.USE_FAKES["brain"]:
    from brain.fakes import evaluate, generate_questions, load_materials
else:
    from brain.evaluate import evaluate
    from brain.ingest import load_materials
    from brain.questions import generate_questions

__all__ = ["load_materials", "generate_questions", "evaluate"]
