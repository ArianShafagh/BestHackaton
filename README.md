# Oral Exam Simulator (100% local)

Upload your study materials → the AI asks you questions **out loud** → you answer **out loud** →
it gives you spoken feedback on **what** you said (content accuracy) and **how** you said it
(filler words, pace, long pauses). Nothing leaves your machine.

## Setup

Requires Python 3.11 and [Ollama](https://ollama.com).

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# system deps (Debian/Ubuntu/WSL)
sudo apt install libportaudio2 espeak-ng

# local LLM
ollama pull qwen3:4b
```

The Whisper, silero-vad and Kokoro models download on first use. After that, everything runs offline.

> **Fakes only?** You don't need any of the above to run the pipeline with fakes: the
> standard library plus `pytest` is enough (`pip install pytest`).

## Run

```bash
python app.py                       # terminal mode, all fakes ON (speak = print, listen = typing)
python app.py notes.pdf -n 5        # your own materials, 5 questions
python -m ui.gradio_app             # web UI at http://127.0.0.1:7860
python -m pytest                    # end-to-end test with fakes
```

### Switching fakes off
Each module uses its fake until its owner switches it to the real implementation. Override per module with env vars
(no need to edit `config.py`):

```bash
USE_FAKES_STT=0 python app.py                       # real transcription, rest fake
USE_FAKES_BRAIN=0 OLLAMA_MODEL=qwen3:8b python app.py
```

## Layout & ownership

| Path | Owner | What |
|---|---|---|
| `brain/ingest.py` + `voice/listen.py` | Laura (input) | `load_materials`, `transcribe` |
| `voice/speak.py` | output owner | `synthesize` (TTS) |
| `brain/` (rest) | Person B | `generate_questions`, `evaluate` |
| `metrics/` | Person C | `delivery_metrics`, filler lists |
| `ui/` | Person C | Gradio app |
| `contracts.py` | everyone | dataclasses + interfaces. Change only by team agreement |
| `app.py` | everyone | orchestrator (exam loop) |
| `config.py` | everyone | settings; each owner edits only their own section |

Each module has a `fakes.py` with the same signatures, so all three people can work in parallel.
See [CLAUDE.md](CLAUDE.md) for the rules (local-only, ownership, speed principles, git workflow).

## Git workflow
Branches `feat/brain`, `feat/voice`, `feat/metrics-ui` → small PRs into `main`, tests green.
