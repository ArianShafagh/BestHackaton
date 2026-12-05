"""Feature registry. Every activity the student can do (oral exam, flashcards, vision, ...)
is one module here exposing a `FEATURE`. To add a new one:

    1. create ui/features/my_feature.py with
           FEATURE = Feature(id="my_feature", title="My feature", icon="✨",
                             description="...", build=build)
       where build(session: gr.State) creates the tab's components inside the current context
       and reads the student + materials from session (a StudentSession).
    2. add it to FEATURES below. That's it: it appears as a new tab after setup.
"""

from ui.features.base import Feature
from ui.features.flashcards import FEATURE as FLASHCARDS
from ui.features.oral_exam import FEATURE as ORAL_EXAM
from ui.features.vision import FEATURE as VISION

FEATURES: list[Feature] = [ORAL_EXAM, FLASHCARDS, VISION]

__all__ = ["Feature", "FEATURES"]
