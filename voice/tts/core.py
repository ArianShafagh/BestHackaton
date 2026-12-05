"""TextToSpeech: the one class everyone calls. Independent of the rest of the project."""

from __future__ import annotations

import queue
import threading
import time
import warnings
from collections import OrderedDict
from pathlib import Path
from typing import Iterable, Iterator

import numpy as np

from .engines import Engine, KokoroEngine, PiperEngine
from .player import Player, SoundDevicePlayer, to_mono_float32
from .settings import TTSSettings
from .text import sentences_from_chunks, split_sentences

_DONE = object()


class TextToSpeech:
    """Local text-to-speech.

        tts = TextToSpeech(TTSSettings(voice="af_heart"))
        tts.warmup()                     # once, at startup
        tts.say("Hello student.")        # speak now (blocking)
        tts.save("Question one.", "q1.wav")
        tts.play_file("q1.wav")
    """

    def __init__(self, settings: TTSSettings | None = None, engine: Engine | None = None,
                 player: Player | None = None):
        self.settings = settings or TTSSettings()
        self._engine = engine
        self._player = player or SoundDevicePlayer()
        self._cache: OrderedDict[str, np.ndarray] = OrderedDict()
        self._render_lock = threading.Lock()  # the model isn't re-entrant
        self._speak_lock = threading.Lock()   # one utterance at a time, never overlapping voices
        self._stop = threading.Event()
        self.load_seconds: float | None = None

    # ------------------------------------------------------------------ engine
    @property
    def engine(self) -> Engine:
        if self._engine is None:
            self._engine = self._create_engine()
        return self._engine

    @property
    def sample_rate(self) -> int:
        return self.engine.sample_rate

    def _create_engine(self) -> Engine:
        s = self.settings
        t0 = time.perf_counter()
        if s.engine == "piper":
            engine: Engine = PiperEngine(s.piper_voice_path or "", s.speed)
            engine.load()
        else:
            try:
                engine = KokoroEngine(s.resolved_voice, s.speed, s.device, s.repo_id, s.model_dir)
                engine.load()
            except Exception as exc:  # Kokoro missing/broken -> Piper if a voice is available
                if not s.piper_voice_path:
                    raise RuntimeError(f"Kokoro TTS failed to load ({exc!r}) and no Piper voice "
                                       "is configured as fallback") from exc
                warnings.warn(f"Kokoro failed ({exc!r}); falling back to Piper")
                engine = PiperEngine(s.piper_voice_path, s.speed)
                engine.load()
        self.load_seconds = time.perf_counter() - t0
        self._log(f"loaded {engine.name} in {self.load_seconds:.2f}s "
                  f"(voice={s.resolved_voice}, device={getattr(engine, 'device', 'cpu')})")
        return engine

    def warmup(self) -> None:
        """Load the model and run one tiny inference so the first real sentence is fast."""
        t0 = time.perf_counter()
        self._render_sentence("Hello.", use_cache=False)
        self._log(f"warm-up done in {time.perf_counter() - t0:.2f}s")

    # ------------------------------------------------------------------ rendering
    def _render_sentence(self, sentence: str, use_cache: bool = True) -> np.ndarray:
        key = sentence
        if use_cache and key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        with self._render_lock:
            audio = self.engine.render(sentence)
        if use_cache and self.settings.cache_size > 0:
            self._cache[key] = audio
            while len(self._cache) > self.settings.cache_size:
                self._cache.popitem(last=False)
        return audio

    def render(self, text: str) -> tuple[np.ndarray, int]:
        """Whole text -> (float32 mono audio, sample_rate). Empty text -> empty array."""
        parts = [self._render_sentence(s) for s in split_sentences(text)]
        audio = np.concatenate(parts) if parts else np.zeros(0, dtype=np.float32)
        return audio, self.sample_rate

    def save(self, text: str, path: str | Path) -> str:
        """Render text to a WAV file (overwrites) and return the path as str."""
        import soundfile as sf

        audio, sr = self.render(text)
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(path), audio, sr, subtype="PCM_16")
        return str(path)

    # ------------------------------------------------------------------ playback
    def _pipelined(self, sentences: Iterable[str]) -> Iterator[np.ndarray]:
        """Render sentence N+1 in a background thread while sentence N is playing."""
        q: queue.Queue = queue.Queue(maxsize=8)
        t_start = time.perf_counter()
        stats = {"synth": 0.0, "audio": 0.0}

        def producer() -> None:
            try:
                for s in sentences:
                    if self._stop.is_set():
                        break
                    t0 = time.perf_counter()
                    audio = self._render_sentence(s)
                    stats["synth"] += time.perf_counter() - t0
                    stats["audio"] += len(audio) / self.sample_rate
                    q.put(audio)
            except BaseException as exc:  # surface errors in the caller's thread
                q.put(exc)
            finally:
                q.put(_DONE)

        threading.Thread(target=producer, daemon=True, name="tts-render").start()
        first = True
        while True:
            item = q.get()
            if item is _DONE:
                break
            if isinstance(item, BaseException):
                raise item
            if first:
                first = False
                self._log(f"time to first audio: {(time.perf_counter() - t_start) * 1000:.0f} ms")
            yield item
        if stats["audio"]:
            self._log(f"synth {stats['synth']:.2f}s for {stats['audio']:.2f}s of audio "
                      f"(RTF {stats['synth'] / stats['audio']:.3f})")

    def say(self, text: str) -> None:
        """Speak text now. Blocks until finished (or stop() is called)."""
        sentences = split_sentences(text)
        if sentences:
            self._play_sentences(sentences)

    def say_stream(self, chunks: Iterable[str]) -> None:
        """Speak text that arrives in pieces (e.g. streamed LLM tokens or sentences):
        each sentence starts playing as soon as it is complete."""
        self._play_sentences(sentences_from_chunks(chunks))

    def _play_sentences(self, sentences: Iterable[str]) -> None:
        with self._speak_lock:
            self._stop.clear()
            self._player.play_chunks(self._pipelined(sentences), self.sample_rate, self._stop)

    def play(self, audio: np.ndarray, sample_rate: int) -> None:
        with self._speak_lock:
            self._stop.clear()
            self._player.play_chunks([to_mono_float32(audio)], sample_rate, self._stop)

    def play_file(self, path: str | Path) -> None:
        """Play a pre-rendered audio file (WAV/FLAC/OGG). Blocks until finished."""
        import soundfile as sf

        audio, sr = sf.read(str(path), dtype="float32", always_2d=False)
        self.play(audio, sr)

    def stop(self) -> None:
        """Interrupt whatever is being spoken (safe to call from another thread)."""
        self._stop.set()

    # ------------------------------------------------------------------ misc
    def _log(self, msg: str) -> None:
        if self.settings.debug:
            print(f"[tts] {msg}", flush=True)


_instances: dict[TTSSettings, TextToSpeech] = {}
_instances_lock = threading.Lock()


def get_tts(settings: TTSSettings | None = None, **overrides) -> TextToSpeech:
    """Shared instance per settings: the model is loaded once per process and reused by
    every caller (pipeline, UI, scripts).  get_tts(voice="am_michael", speed=0.9)"""
    settings = (settings or TTSSettings.from_env()).with_(**overrides)
    with _instances_lock:
        if settings not in _instances:
            _instances[settings] = TextToSpeech(settings)
        return _instances[settings]
