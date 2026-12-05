# Oral Exam Simulator — CLAUDE.md

Hackathon project, theme "AI on small spaces": a **100% local** oral exam simulator.

## Goal + flow
1. Student uploads study materials (PDF / DOCX / TXT).
2. The AI asks questions **out loud**. Question text is **never shown on screen** during the exam.
3. The student answers **out loud**.
4. The AI gives short **spoken** feedback on (1) content/technical accuracy and
   (2) delivery: filler words, pace (WPM), long pauses.
5. A full written report is shown at the end.

## Stack — everything local, NO cloud APIs ever
No OpenAI/Anthropic/Google/etc. APIs, no network calls at runtime, no telemetry. If a library
phones home by default, turn it off. Only exception: downloading models once during setup.

| Part | Tool |
|---|---|
| Materials parsing | PyMuPDF (PDF), python-docx, plain text |
| LLM | Ollama on localhost, default `qwen3:4b` (`config.OLLAMA_MODEL`) |
| STT | faster-whisper, `word_timestamps=True` |
| Audio I/O | the **browser** (Gradio) records the mic and autoplays audio; answer ends on "stop" |
| TTS | Kokoro-82M, Piper as fallback |
| UI | Gradio on 127.0.0.1 |
| Python | 3.11 |

Known issue: Whisper drops filler words. Plan: a filler-heavy `initial_prompt` or CrisperWhisper
(see TODO in `voice/listen.py`).

## Contracts
`contracts.py` is the **single source of truth**: dataclasses (`Question`, `Word`, `Transcript`,
`Metrics`, `Feedback`, `QuestionResult`, `ExamReport`) and module interfaces (`BrainAPI`,
`VoiceAPI`, `MetricsAPI`). Real code and fakes must match them exactly.
**Changing a contract requires agreement from the whole team** (PR tagged to everyone).

Each module's `__init__.py` exports the real or the fake implementation based on
`config.USE_FAKES[module]` (env override: `USE_FAKES_BRAIN|VOICE|METRICS=0|1`). All fakes are ON
by default, so `python app.py` always runs end-to-end.

## Folder ownership — only edit your own folder
| Folder | Owner | Scope |
|---|---|---|
| `brain/ingest.py`, `voice/listen.py` | Laura (INPUT) | uploads → text, answer audio → `transcribe()` |
| `voice/speak.py` | output owner (OUTPUT) | `synthesize()` TTS for questions + feedback |
| `brain/questions.py`, `brain/evaluate.py`, `brain/fakes.py` | Person B | question generation, answer evaluation (LLM) |
| `metrics/` | Person C | delivery metrics, filler lists (pure Python) |
| `ui/` | Person C | Gradio interface |
| `contracts.py`, `app.py`, `tests/`, `CLAUDE.md` | shared | changes by team agreement only |
| `config.py` | shared | add keys only in your own section; prefer env vars while developing |

**Never edit another person's folder.** If you need something from another module, ask the owner
or propose a contract change. Keep your module's `fakes.py` working and in sync with the contract.

## Speed principles
- **Pre-generate** all questions and **pre-render their audio** before the exam starts
  (`app.prepare_exam`), so asking a question is instant.
- **Load models once** (module-level, lazy on first use) — never per question / per answer.
- **Stream LLM → TTS sentence by sentence**: start speaking the first sentence while the rest is
  still being generated.
- **Delivery metrics in plain code** (no LLM) from word timestamps.
- **Short spoken feedback**: 2-3 sentences. Details go in the written report.
- Disable qwen3 "thinking" for latency-sensitive calls.

## Commands
```bash
python app.py                     # full loop, terminal, all fakes
python app.py notes.pdf -n 5      # your materials, 5 questions
USE_FAKES_STT=0 python app.py     # real transcription (input), everything else fake
USE_FAKES_TTS=0 python app.py     # real TTS (output), everything else fake
python -m ui.gradio_app           # Gradio UI on http://127.0.0.1:7860
python -m pytest                  # must stay green (tests/test_pipeline_fakes.py)
```

## Git workflow
- One branch per module: `feat/brain`, `feat/voice`, `feat/metrics-ui`.
- Small PRs to `main`; `python -m pytest` must pass before merging.
- Contract changes go in their own PR, approved by everyone.
- Never commit models, audio (`*.wav`), uploads, or `.env`.
