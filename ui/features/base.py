from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Feature:
    id: str
    title: str
    icon: str
    description: str
    build: Callable[[Any], None]  # build(session_state: gr.State) -> None
    ready: bool = True            # False = shown as "coming soon"

    @property
    def label(self) -> str:
        return f"{self.icon} {self.title}" + ("" if self.ready else " (soon)")


def coming_soon(gr, feature_title: str, ideas: list[str], icon: str = "✨") -> None:
    """Placeholder body for features that aren't built yet."""
    from ui import style

    gr.HTML(style.coming_soon(icon, feature_title, ideas))
