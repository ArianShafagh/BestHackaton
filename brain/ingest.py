"""Materials ingestion: PDF (PyMuPDF), DOCX (python-docx), plain text. OWNER: Laura (input side)."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import config

TEXT_EXTS = {".txt", ".md", ".markdown", ".rst", ".csv", ""}


def _read_pdf(path: Path) -> str:
    import fitz  # PyMuPDF; imported lazily so `import brain` stays fast

    with fitz.open(path) as doc:
        return "\n".join(page.get_text() for page in doc)


def _read_docx(path: Path) -> str:
    import docx  # python-docx

    d = docx.Document(str(path))
    lines = [p.text for p in d.paragraphs]
    for table in d.tables:  # study notes often live in tables
        for row in table.rows:
            lines.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(lines)


def _read_one(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return _read_pdf(path)
    if ext == ".docx":
        return _read_docx(path)
    if ext in TEXT_EXTS:
        return path.read_text(encoding="utf-8", errors="replace")
    raise ValueError(f"Unsupported file type: {path.name} (use PDF, DOCX or TXT)")


def load_materials(paths: Sequence[str]) -> str:
    """Return the plain text of all files, concatenated with a header per file,
    truncated to config.MAX_MATERIAL_CHARS."""
    parts: list[str] = []
    for p in paths:
        path = Path(p)
        text = _read_one(path).strip()
        if text:
            parts.append(f"### {path.name}\n{text}")
    if not parts:
        raise ValueError("No text found in the uploaded files (scanned PDF? empty file?)")
    full = "\n\n".join(parts)
    return full[: config.MAX_MATERIAL_CHARS]
