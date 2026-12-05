"""Text cleanup + sentence splitting, so synthesis can start on the first sentence early."""

from __future__ import annotations

import re
from typing import Iterable, Iterator

_ABBREVIATIONS = {
    "e.g.", "i.e.", "etc.", "vs.", "mr.", "mrs.", "ms.", "dr.", "prof.", "st.", "no.", "fig.",
    "approx.", "cf.", "al.",
}
_SENTENCE_END = re.compile(r"(?<=[.!?…])[\"')\]]*\s+")
_MAX_CHUNK_CHARS = 220  # split very long sentences at commas so the first audio comes fast
_MIN_CHUNK_CHARS = 40


def clean(text: str) -> str:
    """Strip markdown / symbols the TTS would read badly, collapse whitespace."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)        # code blocks
    text = re.sub(r"`([^`]*)`", r"\1", text)                  # inline code
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)      # [label](url) -> label
    text = re.sub(r"https?://\S+", " ", text)                 # bare urls
    text = re.sub(r"^\s*(#+|[-*•]|\d+[.)])\s+", "", text, flags=re.M)  # headings, bullets
    text = re.sub(r"[*_#>|~]+", " ", text)                    # emphasis / table chars
    text = text.replace("&", " and ")
    return re.sub(r"\s+", " ", text).strip()


def _split_long(sentence: str) -> list[str]:
    if len(sentence) <= _MAX_CHUNK_CHARS:
        return [sentence]
    parts, buf = [], ""
    for piece in re.split(r"(?<=[,;:])\s+", sentence):
        buf = f"{buf} {piece}".strip() if buf else piece
        if len(buf) >= _MIN_CHUNK_CHARS and len(buf) >= _MAX_CHUNK_CHARS // 2:
            parts.append(buf)
            buf = ""
    if buf:
        if parts and len(buf) < _MIN_CHUNK_CHARS:
            parts[-1] = f"{parts[-1]} {buf}"
        else:
            parts.append(buf)
    return parts


def split_sentences(text: str) -> list[str]:
    """Clean text and split it into speakable sentences (abbreviation-aware)."""
    text = clean(text)
    if not text:
        return []
    raw = _SENTENCE_END.split(text)
    sentences: list[str] = []
    for piece in raw:
        piece = piece.strip()
        if not piece:
            continue
        last_word = sentences[-1].rsplit(" ", 1)[-1].lower() if sentences else ""
        if sentences and last_word in _ABBREVIATIONS:
            sentences[-1] = f"{sentences[-1]} {piece}"
        else:
            sentences.append(piece)
    out: list[str] = []
    for s in sentences:
        out.extend(_split_long(s))
    return out


def sentences_from_chunks(chunks: Iterable[str]) -> Iterator[str]:
    """Turn a stream of text pieces (e.g. LLM tokens) into complete sentences as soon as
    each sentence is finished. The last partial sentence is flushed at the end."""
    buf = ""
    for chunk in chunks:
        if not chunk:
            continue
        buf += chunk
        # Cut at the last real sentence boundary (end punctuation + whitespace, not an abbreviation).
        cut = 0
        for m in _SENTENCE_END.finditer(buf):
            last_word = buf[: m.start()].rsplit(None, 1)[-1].lower() if buf[: m.start()].strip() else ""
            if last_word not in _ABBREVIATIONS:
                cut = m.end()
        if cut:
            yield from split_sentences(buf[:cut])
            buf = buf[cut:]
    yield from split_sentences(buf)
