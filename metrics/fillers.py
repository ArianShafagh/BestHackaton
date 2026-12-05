"""Filler words per language. OWNER: Person C.

Single tokens are matched against normalized words (lowercase, punctuation stripped).
Multi-word fillers are matched as consecutive word sequences.
"""

FILLERS: dict[str, dict[str, list[str]]] = {
    "en": {
        "single": ["um", "umm", "uh", "uhh", "er", "erm", "ah", "hmm", "like", "basically",
                   "actually", "literally", "so", "well", "right", "okay"],
        "multi": ["you know", "i mean", "sort of", "kind of", "you see"],
    },
    "pt": {
        "single": ["é", "éé", "hum", "hã", "tipo", "então", "assim", "né", "basicamente"],
        "multi": ["quer dizer", "sabe como", "tipo assim"],
    },
    "es": {
        "single": ["eh", "em", "este", "pues", "bueno", "tipo"],
        "multi": ["o sea", "es que", "en plan"],
    },
}

# TODO(Person C): context-sensitive fillers ("like", "so", "right", "well") are real words
# too. Decide a heuristic (e.g. only at clause start / followed by a pause) to avoid
# false positives.


def get_fillers(language: str) -> dict[str, list[str]]:
    return FILLERS.get(language, FILLERS["en"])
