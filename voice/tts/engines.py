"""TTS engines: Kokoro-82M (main) and Piper (fallback). Each renders ONE sentence to
float32 mono audio. Models are loaded once in load(), never per sentence."""

from __future__ import annotations

import os
import warnings
from typing import Protocol

import numpy as np

# 100% local: no telemetry, no symlink nag on Windows. Must be set before huggingface_hub loads.
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")


class Engine(Protocol):
    name: str
    sample_rate: int

    def load(self) -> None: ...

    def render(self, sentence: str) -> np.ndarray: ...


def _resolve_device(device: str) -> str:
    import torch

    if device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        warnings.warn("TTS: CUDA requested but not available, using CPU")
        return "cpu"
    return device


KOKORO_FILES = ("config.json", "kokoro-v1_0.pth")


def _hf_file(repo_id: str, filename: str, model_dir: str | None = None) -> str:
    """Local path of a model file, in this order:
      1. model_dir/filename  (a copied models/kokoro folder -> works on a laptop with no internet)
      2. the Hugging Face cache, with NO network call
      3. download (first setup only)"""
    if model_dir:
        local = os.path.join(model_dir, *filename.split("/"))
        if os.path.isfile(local):
            return local
    from huggingface_hub import hf_hub_download

    try:
        return hf_hub_download(repo_id, filename, local_files_only=True)
    except Exception:
        return hf_hub_download(repo_id, filename)


class KokoroEngine:
    name = "kokoro"
    sample_rate = 24_000

    def __init__(self, voice: str, speed: float = 1.0, device: str = "auto",
                 repo_id: str = "hexgrad/Kokoro-82M", model_dir: str | None = None):
        self.model_dir = model_dir
        self.voice = voice
        self.speed = speed
        self.device = device
        self.repo_id = repo_id
        self._pipeline = None
        self._voice_ref = None

    def load(self) -> None:
        if self._pipeline is not None:
            return
        import torch

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # torch weight_norm / rnn-dropout deprecation noise
            from kokoro import KModel, KPipeline

            device = _resolve_device(self.device)
            if device == "cpu":
                torch.set_num_threads(os.cpu_count() or 4)
            model = KModel(
                repo_id=self.repo_id,
                config=_hf_file(self.repo_id, "config.json", self.model_dir),
                model=_hf_file(self.repo_id, "kokoro-v1_0.pth", self.model_dir),
            ).to(device).eval()
            # Kokoro voice names start with their language code: "a"f_heart -> American English.
            self._pipeline = KPipeline(lang_code=self.voice[0], repo_id=self.repo_id, model=model)
            self._voice_ref = _hf_file(self.repo_id, f"voices/{self.voice}.pt", self.model_dir)
        self.device = device

    def render(self, sentence: str) -> np.ndarray:
        self.load()
        import torch

        parts = []
        with torch.inference_mode():
            for result in self._pipeline(sentence, voice=self._voice_ref, speed=self.speed):
                audio = result.audio
                if audio is not None:
                    parts.append(audio.detach().cpu().numpy().astype(np.float32, copy=False))
        return np.concatenate(parts) if parts else np.zeros(0, dtype=np.float32)


def export_kokoro(model_dir: str, voices: list[str], repo_id: str = "hexgrad/Kokoro-82M") -> list[str]:
    """Copy the Kokoro weights + chosen voices into model_dir (downloading them once if needed),
    so the folder can be copied to another computer and used fully offline."""
    import shutil

    copied = []
    for name in [*KOKORO_FILES, *(f"voices/{v}.pt" for v in voices)]:
        src = _hf_file(repo_id, name)
        dst = os.path.join(model_dir, *name.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not (os.path.isfile(dst) and os.path.getsize(dst) == os.path.getsize(src)):
            shutil.copyfile(src, dst)
        copied.append(dst)
    return copied


class PiperEngine:
    name = "piper"

    def __init__(self, model_path: str, speed: float = 1.0):
        self.model_path = model_path
        self.speed = speed
        self._voice = None
        self.sample_rate = 22_050

    def load(self) -> None:
        if self._voice is not None:
            return
        if not self.model_path or not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Piper voice not found: {self.model_path!r}")
        from piper import PiperVoice

        self._voice = PiperVoice.load(self.model_path)
        self.sample_rate = int(self._voice.config.sample_rate)

    def render(self, sentence: str) -> np.ndarray:
        self.load()
        v = self._voice
        if hasattr(v, "synthesize") and hasattr(v, "synthesize_wav"):  # piper-tts >= 1.3
            from piper import SynthesisConfig

            cfg = SynthesisConfig(length_scale=1.0 / max(self.speed, 0.1))
            parts = [c.audio_float_array for c in v.synthesize(sentence, syn_config=cfg)]
            return np.concatenate(parts).astype(np.float32) if parts else np.zeros(0, np.float32)
        raw = b"".join(v.synthesize_stream_raw(sentence, length_scale=1.0 / max(self.speed, 0.1)))
        return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0  # piper-tts 1.2
