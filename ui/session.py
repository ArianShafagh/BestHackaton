"""Per-browser-tab session shared by every feature: who the student is + their materials.

No login, no accounts: the student types a name and an ID, everything stays on this machine.
"""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

import config

ALLOWED_SUFFIXES = {".pdf", ".docx", ".txt", ".md"}
_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,40}$")


@dataclass
class StudentSession:
    name: str = ""
    student_id: str = ""
    material_paths: list[str] = field(default_factory=list)
    material_text: str = ""  # loaded once, reused by every feature (exam, flashcards, ...)

    @property
    def has_student(self) -> bool:
        return bool(self.name and self.student_id)

    @property
    def has_materials(self) -> bool:
        return bool(self.material_paths and self.material_text)

    @property
    def ready(self) -> bool:
        return self.has_student and self.has_materials


def validate_student(name: str, student_id: str) -> str | None:
    """Return an error message, or None if OK."""
    name, student_id = (name or "").strip(), (student_id or "").strip()
    if len(name) < 2:
        return "Please enter your name."
    if not _ID_RE.match(student_id):
        return "Student ID: 1-40 characters, letters, digits, '.', '_' or '-' only."
    return None


def save_uploads(student_id: str, files: Sequence[str]) -> list[str]:
    """Copy uploaded temp files to data/uploads/<student_id>/ and return the new paths."""
    dest = Path(config.UPLOAD_DIR) / student_id
    dest.mkdir(parents=True, exist_ok=True)
    saved = []
    for f in files:
        src = Path(f)
        if src.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        target = dest / src.name
        shutil.copy2(src, target)
        saved.append(str(target))
    return saved


def sample_materials() -> list[str]:
    return sorted(str(p) for p in Path(config.SAMPLE_DIR).glob("*.txt"))
