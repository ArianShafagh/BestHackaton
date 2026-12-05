"""CLI for the standalone TTS module.

    python -m voice.tts "Hello, I am your examiner."            # speak
    python -m voice.tts "text" --voice am_michael --speed 0.9   # male voice, slower
    python -m voice.tts "text" --out out.wav                    # save to WAV (no playback)
    python -m voice.tts --list-voices
    python -m voice.tts --bench [--device cpu]                  # latency numbers
    python -m voice.tts --export-model models/kokoro            # copy model for offline laptops
"""

from __future__ import annotations

import argparse
import os
import statistics
import sys
import time

from .core import TextToSpeech
from .settings import VOICES, TTSSettings
from .text import split_sentences

_BENCH_TEXTS = [
    "What is photosynthesis, and where does it take place in the plant cell?",
    "Good answer. You covered the role of chlorophyll and the light reactions. "
    "Next time, also mention the Calvin cycle, and try to use fewer filler words.",
    "Explain the difference between the light-dependent reactions and the Calvin cycle.",
]


def _list_voices() -> None:
    print(f"{'voice':<12}{'lang':<6}{'accent':<11}{'gender':<8}{'grade':<7}note")
    for name, v in VOICES.items():
        print(f"{name:<12}{v['lang']:<6}{v['accent']:<11}{v['gender']:<8}{v['grade']:<7}{v['note']}")


def _bench(tts: TextToSpeech) -> None:
    t0 = time.perf_counter()
    engine = tts.engine
    load = time.perf_counter() - t0
    t0 = time.perf_counter()
    tts.warmup()
    warm = time.perf_counter() - t0
    print(f"engine={engine.name} voice={tts.settings.resolved_voice} "
          f"device={getattr(engine, 'device', 'cpu')}")
    print(f"model load: {load:.2f}s   warm-up: {warm:.2f}s\n")
    print(f"{'first sentence (TTFA)':>22} {'full text synth':>16} {'audio length':>13} {'RTF':>7}")
    ttfas, rtfs = [], []
    for text in _BENCH_TEXTS:
        sentences = split_sentences(text)
        total_synth = total_audio = 0.0
        ttfa = None
        for s in sentences:
            t0 = time.perf_counter()
            audio = engine.render(s)  # bypass the cache: measure real synthesis
            dt = time.perf_counter() - t0
            ttfa = dt if ttfa is None else ttfa
            total_synth += dt
            total_audio += len(audio) / engine.sample_rate
        rtf = total_synth / total_audio
        ttfas.append(ttfa)
        rtfs.append(rtf)
        print(f"{ttfa * 1000:>19.0f} ms {total_synth:>14.2f} s {total_audio:>11.2f} s {rtf:>7.3f}")
    print(f"\nmedian time-to-first-audio: {statistics.median(ttfas) * 1000:.0f} ms   "
          f"median RTF: {statistics.median(rtfs):.3f}  (RTF < 1 = faster than real time)")
    t0 = time.perf_counter()
    tts.render(_BENCH_TEXTS[0])
    tts.render(_BENCH_TEXTS[0])
    print(f"cached repeat of a phrase: {(time.perf_counter() - t0) * 1000 / 2:.1f} ms")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m voice.tts", description="Local text-to-speech")
    p.add_argument("text", nargs="*", help="text to speak (or '-' to read stdin)")
    p.add_argument("--voice", help="e.g. af_heart (default), am_michael, bf_emma")
    p.add_argument("--lang", help="en | es | pt (picks a default voice)")
    p.add_argument("--speed", type=float, help="0.8 .. 1.2, default 1.0")
    p.add_argument("--device", choices=["auto", "cpu", "cuda"])
    p.add_argument("--engine", choices=["kokoro", "piper"])
    p.add_argument("--piper-voice", help="path to a Piper .onnx voice (fallback)")
    p.add_argument("--out", help="save to this WAV instead of playing")
    p.add_argument("--list-voices", action="store_true")
    p.add_argument("--bench", action="store_true", help="measure load time, latency and RTF")
    p.add_argument("--model-dir", help="local Kokoro folder (default: models/kokoro if it exists)")
    p.add_argument("--export-model", metavar="DIR",
                   help="copy Kokoro weights + voices to DIR (downloads once) for offline use")
    p.add_argument("--voices", default="all",
                   help="voices to export: 'all' (default) or comma list, e.g. af_heart,am_michael")
    p.add_argument("-q", "--quiet", action="store_true", help="no timing logs")
    a = p.parse_args(argv)

    if a.list_voices:
        _list_voices()
        return 0

    if a.export_model:
        from .engines import export_kokoro

        voices = [v for v in VOICES if VOICES[v]["lang"]] if a.voices == "all" else a.voices.split(",")
        files = export_kokoro(a.export_model, [v.strip() for v in voices if v.strip()])
        size = sum(os.path.getsize(f) for f in files) / 1e6
        print(f"exported {len(files)} files ({size:.0f} MB) to {a.export_model}")
        return 0

    settings = TTSSettings.from_env(model_dir=a.model_dir, voice=a.voice, lang=a.lang, speed=a.speed, device=a.device,
                                    engine=a.engine, piper_voice_path=a.piper_voice)
    settings = settings.with_(debug=not a.quiet)
    tts = TextToSpeech(settings)

    if a.bench:
        _bench(tts)
        return 0

    text = " ".join(a.text)
    if text == "-":
        text = sys.stdin.read()
    if not text.strip():
        p.error("give some text, --list-voices or --bench")

    if a.out:
        t0 = time.perf_counter()
        path = tts.save(text, a.out)
        print(f"saved {path} in {time.perf_counter() - t0:.2f}s")
    else:
        tts.say(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
