"""voice/ — INPUT: STT (listen.py, Laura). OUTPUT: TTS (speak.py).

Exports real or fake implementations depending on config.USE_FAKES["stt"] / ["tts"].
"""

import config

if config.USE_FAKES["stt"]:
    from voice.fakes import listen, transcribe
else:
    from voice.listen import listen, transcribe

if config.USE_FAKES["tts"]:
    from voice.fakes import speak, synthesize
else:
    from voice.speak import speak, synthesize

__all__ = ["transcribe", "listen", "speak", "synthesize"]
