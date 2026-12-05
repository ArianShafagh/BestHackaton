"""Central configuration. Everything runs locally — no cloud endpoints, ever.

To avoid merge conflicts, prefer overriding with environment variables while
developing your module instead of editing this file, e.g.:

    USE_FAKES_VOICE=0 python app.py      # real voice, fake brain + metrics
    OLLAMA_MODEL=qwen3:8b python app.py

Each owner adds new keys only inside their own section below.
"""

from __future__ import annotations

import os
from pathlib import Path


def _env_bool(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


ROOT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- general
LANGUAGE = os.getenv("EXAM_LANGUAGE", "en")
NUM_QUESTIONS = int(os.getenv("NUM_QUESTIONS", "3"))
SAMPLE_DIR = ROOT / "data" / "sample"
UPLOAD_DIR = ROOT / "data" / "uploads"
AUDIO_CACHE_DIR = ROOT / "data" / "cache" / "audio"  # pre-rendered question audio

# Which modules use their fakes. All ON by default so `python app.py` works
# out of the box. Override per module: USE_FAKES_BRAIN / _VOICE / _METRICS = 0|1
USE_FAKES: dict[str, bool] = {
    "brain": _env_bool("USE_FAKES_BRAIN", True),
    "voice": _env_bool("USE_FAKES_VOICE", True),
    "metrics": _env_bool("USE_FAKES_METRICS", True),
}
# voice is split by direction so input (STT) and output (TTS) can go real independently.
# Default: follow USE_FAKES_VOICE.  e.g. USE_FAKES_STT=0 -> real transcription, fake TTS.
USE_FAKES["stt"] = _env_bool("USE_FAKES_STT", USE_FAKES["voice"])
USE_FAKES["tts"] = _env_bool("USE_FAKES_TTS", USE_FAKES["voice"])

# ---------------------------------------------------------------- brain (Person B)
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")  # local only
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")
LLM_TEMPERATURE = 0.3
MAX_MATERIAL_CHARS = 20_000  # truncate study materials fed to the LLM

# ---------------------------------------------------------------- voice (STT: Laura / TTS: output owner)
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")  # tiny|base|small|medium|large-v3
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "auto")  # cpu|cuda|auto
WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
SAMPLE_RATE = 16_000
VAD_SILENCE_SEC = 0.9  # end-of-answer = this much continuous silence
VAD_THRESHOLD = 0.5  # silero speech probability threshold
MAX_ANSWER_SEC = 120  # hard cap on a single answer recording
TTS_ENGINE = os.getenv("TTS_ENGINE", "kokoro")  # kokoro | piper
KOKORO_VOICE = os.getenv("KOKORO_VOICE", "af_heart")
PIPER_VOICE_PATH = os.getenv("PIPER_VOICE_PATH", str(ROOT / "models" / "piper" / "en_US-lessac-medium.onnx"))
TTS_SPEED = float(os.getenv("TTS_SPEED", "1.0"))  # 0.8 slow .. 1.2 fast
TTS_DEVICE = os.getenv("TTS_DEVICE", "auto")  # auto | cpu | cuda
VOICE_DEBUG = _env_bool("VOICE_DEBUG", False)  # print TTS load time / latency / real-time factor
# Kokoro weights + voices copied here (python -m voice.tts --export-model models/kokoro) are used
# first, so another laptop can run fully offline by copying this folder. Git-ignored.
TTS_MODEL_DIR = os.getenv("TTS_MODEL_DIR", str(ROOT / "models" / "kokoro"))

# ---------------------------------------------------------------- metrics (Person C)
LONG_PAUSE_SEC = 2.0  # a gap between words longer than this counts as a long pause
WPM_TOO_SLOW = 110
WPM_TOO_FAST = 170

# ---------------------------------------------------------------- ui (Person C)
UI_HOST = "127.0.0.1"
UI_PORT = int(os.getenv("UI_PORT", "7860"))
