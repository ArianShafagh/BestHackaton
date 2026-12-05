"""Settings + voice catalog for the standalone TTS module (no project imports)."""

from __future__ import annotations

import os
from dataclasses import dataclass, replace

# Kokoro voice names start with the language code + gender: "af_heart" = American Female.
# Grades are from the Kokoro-82M voice list (A = best).
VOICES: dict[str, dict[str, str]] = {
    "af_heart":   {"lang": "en", "accent": "American", "gender": "female", "grade": "A",
                   "note": "default: warm, calm, very clear"},
    "af_bella":   {"lang": "en", "accent": "American", "gender": "female", "grade": "A-",
                   "note": "more energetic"},
    "af_nicole":  {"lang": "en", "accent": "American", "gender": "female", "grade": "B-",
                   "note": "soft, close-mic"},
    "am_michael": {"lang": "en", "accent": "American", "gender": "male", "grade": "C+",
                   "note": "calm, neutral male examiner"},
    "am_fenrir":  {"lang": "en", "accent": "American", "gender": "male", "grade": "C+",
                   "note": "deeper male"},
    "bf_emma":    {"lang": "en", "accent": "British", "gender": "female", "grade": "B-",
                   "note": "British female"},
    "bm_george":  {"lang": "en", "accent": "British", "gender": "male", "grade": "C",
                   "note": "British male"},
    "ef_dora":    {"lang": "es", "accent": "Spanish", "gender": "female", "grade": "-",
                   "note": "Spanish"},
    "em_alex":    {"lang": "es", "accent": "Spanish", "gender": "male", "grade": "-",
                   "note": "Spanish"},
    "pf_dora":    {"lang": "pt", "accent": "Brazilian", "gender": "female", "grade": "-",
                   "note": "Portuguese (BR)"},
    "pm_alex":    {"lang": "pt", "accent": "Brazilian", "gender": "male", "grade": "-",
                   "note": "Portuguese (BR)"},
}

DEFAULT_MODEL_DIR = os.path.join("models", "kokoro")  # relative to where you run it (project root)

DEFAULT_VOICE_FOR_LANG = {"en": "af_heart", "es": "ef_dora", "pt": "pf_dora"}


def _env_bool(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class TTSSettings:
    engine: str = "kokoro"              # kokoro | piper
    voice: str | None = None            # None -> DEFAULT_VOICE_FOR_LANG[lang]
    lang: str = "en"                    # en | es | pt
    speed: float = 1.0                  # 0.8 (slow) .. 1.2 (fast)
    device: str = "auto"                # auto | cpu | cuda
    piper_voice_path: str | None = None  # .onnx file for the Piper fallback
    cache_size: int = 256               # sentences kept in the in-memory audio cache
    debug: bool = False                 # print load time, time-to-first-audio, real-time factor
    repo_id: str = "hexgrad/Kokoro-82M"
    model_dir: str | None = None        # folder with config.json, kokoro-v1_0.pth, voices/*.pt

    @property
    def resolved_voice(self) -> str:
        return self.voice or DEFAULT_VOICE_FOR_LANG.get(self.lang, "af_heart")

    def with_(self, **changes) -> "TTSSettings":
        return replace(self, **{k: v for k, v in changes.items() if v is not None})

    @classmethod
    def from_env(cls, **overrides) -> "TTSSettings":
        """Read TTS_ENGINE, TTS_VOICE, TTS_LANG, TTS_SPEED, TTS_DEVICE, TTS_PIPER_VOICE, TTS_DEBUG."""
        base = cls(
            engine=os.getenv("TTS_ENGINE", "kokoro"),
            voice=os.getenv("TTS_VOICE") or None,
            lang=os.getenv("TTS_LANG", "en"),
            speed=float(os.getenv("TTS_SPEED", "1.0")),
            device=os.getenv("TTS_DEVICE", "auto"),
            piper_voice_path=os.getenv("TTS_PIPER_VOICE") or None,
            debug=_env_bool("TTS_DEBUG", False),
            model_dir=os.getenv("TTS_MODEL_DIR") or (DEFAULT_MODEL_DIR if os.path.isdir(DEFAULT_MODEL_DIR) else None),
        )
        return base.with_(**overrides)
