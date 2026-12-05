# voice/tts — standalone local text-to-speech

Speaks the exam questions and the spoken feedback. **100% local**, no cloud API.
Independent of the rest of the project (imports nothing from `config`, `contracts`, `app`),
so it can be run, demoed and benchmarked on its own, and called from anywhere.

## Model: Kokoro-82M (Piper as fallback)
- **Kokoro-82M** — 82M params (~330 MB), Apache-2.0, near-human quality for its size,
  much faster than real time on GPU and still faster than real time on CPU.
- **Piper** — fallback if Kokoro can't be installed: tiny ONNX model, no torch, fastest on CPU,
  more robotic. Used only when `piper_voice_path` is set.
- Rejected: XTTS-v2 / F5-TTS / Bark — too big/slow for "AI on small spaces".

## Voice (speaker)
| voice | who | note |
|---|---|---|
| **`af_heart`** (default) | American English, **female** | Kokoro's top-rated voice: warm, calm, very clear |
| `am_michael` | American English, male | calm, neutral examiner |
| `af_bella` | American English, female | more energetic |
| `bf_emma` / `bm_george` | British female / male | |
| `ef_dora`, `pf_dora` | Spanish / Portuguese-BR, female | default for `lang="es"` / `"pt"` |

`python -m voice.tts --list-voices` shows them all. Speech rate: `speed` 0.8–1.2 (default 1.0).

## Setup (Windows, once)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cu124   # GPU build; skip for CPU-only
pip install -r requirements.txt
```
The first run downloads the Kokoro weights + voice (~330 MB) and the small English spaCy model.
After that it runs offline: model files are loaded from the local cache with no network call.

## Use it
```powershell
python -m voice.tts "Hello, I am your examiner."              # speak
python -m voice.tts "Hello" --voice am_michael --speed 0.9    # male, slower
python -m voice.tts "What is photosynthesis?" --out q1.wav    # save WAV
python -m voice.tts --bench                                   # latency on GPU
python -m voice.tts --bench --device cpu                      # latency on CPU
```

```python
from voice.tts import get_tts

tts = get_tts()                          # shared instance: model loaded once per process
tts.warmup()                             # at startup, so the first sentence is fast
tts.say("Good answer. Next question.")   # speak now (blocking, sentence by sentence)
tts.save("What is a chloroplast?", "q1.wav")
tts.play_file("q1.wav")                  # pre-rendered -> instant
tts.say_stream(llm_token_iterator)       # speak while the LLM is still generating
tts.stop()                               # interrupt (from another thread, e.g. a UI button)
```
Settings: `get_tts(voice=..., speed=..., device=..., lang=...)` or env vars
`TTS_VOICE`, `TTS_SPEED`, `TTS_DEVICE`, `TTS_LANG`, `TTS_ENGINE`, `TTS_PIPER_VOICE`, `TTS_DEBUG=1`.

## Why it's fast
1. Questions are pre-rendered to WAV before the exam → asking = playing a file.
2. Model loaded once + warm-up inference; GPU used automatically when available.
3. Text is split into sentences; sentence N+1 is synthesized while N plays, so audio starts
   after the **first sentence only**. Long sentences are split at commas.
4. `say_stream` starts speaking LLM output before the LLM finishes.
5. In-memory cache: repeated phrases ("Let's begin…") are instant.
6. One audio stream per utterance → no gaps between sentences.
