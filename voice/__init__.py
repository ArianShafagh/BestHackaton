"""voice/ — OWNER: Laura. VAD (silero), STT (faster-whisper), TTS (Kokoro, Piper fallback).

Exports the real or fake implementation depending on config.USE_FAKES["voice"].
"""

import config

if config.USE_FAKES["voice"]:
    from voice.fakes import listen, speak, synthesize
else:
    from voice.listen import listen
    from voice.speak import speak, synthesize

__all__ = ["listen", "speak", "synthesize"]
