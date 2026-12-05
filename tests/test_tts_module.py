"""Standalone TTS module (voice/tts). Uses a fake engine + fake player: no model, no audio device."""

import threading

import numpy as np
import pytest

from voice.tts import TextToSpeech, TTSSettings, get_tts
from voice.tts.text import clean, sentences_from_chunks, split_sentences


class FakeEngine:
    name = "fake"
    sample_rate = 16_000

    def __init__(self):
        self.calls: list[str] = []

    def load(self):
        pass

    def render(self, sentence: str) -> np.ndarray:
        self.calls.append(sentence)
        n = 160 * max(1, len(sentence))  # 10 ms per character
        return (0.1 * np.sin(np.arange(n) / 10)).astype(np.float32)


class FakePlayer:
    def __init__(self):
        self.played: list[np.ndarray] = []

    def play_chunks(self, chunks, sample_rate, stop_event: threading.Event):
        for c in chunks:
            if stop_event.is_set():
                break
            self.played.append(c)


@pytest.fixture
def tts():
    return TextToSpeech(TTSSettings(), engine=FakeEngine(), player=FakePlayer())


def test_clean_strips_markdown():
    assert clean("**Good** answer!\n- point `one`") == "Good answer! point one"


def test_split_sentences_keeps_abbreviations():
    s = split_sentences("Plants use light, e.g. sunlight. Is that clear? Yes!")
    assert s == ["Plants use light, e.g. sunlight.", "Is that clear?", "Yes!"]


def test_split_long_sentence_into_chunks():
    long = ", ".join(["this is a fairly long clause about photosynthesis"] * 10) + "."
    parts = split_sentences(long)
    assert len(parts) > 1 and all(len(p) <= 260 for p in parts)
    assert " ".join(parts) == long


def test_sentences_from_streamed_tokens():
    tokens = ["Good ", "answer", ". You mis", "sed the Calvin", " cycle", ", e.g. ", "its steps. ", "Bye"]
    assert list(sentences_from_chunks(tokens)) == [
        "Good answer.", "You missed the Calvin cycle, e.g. its steps.", "Bye"]


def test_empty_text_is_noop(tts):
    tts.say("   ")
    audio, sr = tts.render("")
    assert audio.size == 0 and sr == 16_000
    assert tts._player.played == [] and tts._engine.calls == []


def test_say_plays_every_sentence_in_order(tts):
    tts.say("First sentence. Second one! Third?")
    assert tts._engine.calls == ["First sentence.", "Second one!", "Third?"]
    assert len(tts._player.played) == 3


def test_cache_avoids_re_rendering(tts):
    tts.say("Let's begin.")
    tts.say("Let's begin.")
    assert tts._engine.calls == ["Let's begin."]


def test_save_and_play_file(tts, tmp_path):
    sf = pytest.importorskip("soundfile")
    path = tts.save("Question one. What is a chloroplast?", tmp_path / "sub" / "q1.wav")
    assert path.endswith("q1.wav")
    audio, sr = sf.read(path)
    assert sr == 16_000 and len(audio) > 0
    tts.play_file(path)
    assert len(tts._player.played) == 1 and len(tts._player.played[0]) == len(audio)


def test_engine_error_reaches_caller():
    class Broken(FakeEngine):
        def render(self, sentence):
            raise ValueError("boom")

    t = TextToSpeech(TTSSettings(), engine=Broken(), player=FakePlayer())
    with pytest.raises(ValueError, match="boom"):
        t.say("Hello.")


def test_get_tts_is_shared_per_settings():
    a = get_tts(TTSSettings(voice="af_heart"))
    b = get_tts(TTSSettings(voice="af_heart"))
    c = get_tts(TTSSettings(voice="am_michael"))
    assert a is b and a is not c
