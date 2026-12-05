"""Materials ingestion: PDF (PyMuPDF), DOCX (python-docx), plain text. OWNER: Person B."""

from __future__ import annotations

from typing import Sequence


def load_materials(paths: Sequence[str]) -> str:
    """Return the plain text of all files, concatenated (with a header per file).

    TODO(Person B):
      - .pdf  -> `import fitz` (PyMuPDF), page.get_text()
      - .docx -> `import docx` (python-docx), paragraphs
      - .txt/.md -> read as UTF-8
      - truncate to config.MAX_MATERIAL_CHARS (or chunk) before it reaches the LLM
    Import heavy libs inside this function so `import brain` stays fast.
    """
    raise NotImplementedError("brain.ingest.load_materials — Person B")
