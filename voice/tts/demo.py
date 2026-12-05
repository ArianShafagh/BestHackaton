"""Feed fake exam texts (what the LLM will produce later) to the TTS and save / play them.

    python -m voice.tts.demo                      # render all fake texts to data/cache/tts_demo/
    python -m voice.tts.demo --play               # ...and play them one after another
    python -m voice.tts.demo --voice am_michael   # male examiner
    python -m voice.tts.demo --stream             # simulate the LLM streaming feedback word by word

Independent of the rest of the project: the fake texts live here.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from .core import TextToSpeech
from .settings import TTSSettings

# What the brain (LLM) will hand us: questions, spoken feedback, intro/outro lines.
FAKE_TEXTS: list[tuple[str, str]] = [
    ("intro", "Let's begin. I will ask you three questions. Answer out loud, and take your time."),
    ("q1", "Can you explain what photosynthesis is and where it takes place in the cell?"),
    ("q2", "What are the products of the light-dependent reactions?"),
    ("q3", "Walk me through the role of the Calvin cycle."),
    ("feedback_good", "Great answer. You covered all the key points: light energy, glucose, and the "
                      "chloroplasts. Next time, try to say um a little less."),
    ("feedback_partial", "Good start. You mentioned ATP and oxygen, but you missed NADPH and where "
                         "the reactions happen, in the thylakoid membranes."),
    ("feedback_weak", "That one was difficult. The Calvin cycle uses ATP and NADPH to fix carbon "
                      "dioxide into sugar, in the stroma. Let's review it together after the exam."),
    ("delivery", "You spoke at about one hundred and sixty words per minute, which is a good pace. "
                 "You had two long pauses; outlining your answer first will help."),
    ("outro", "That's the end of the exam. Your average score is 6.5 out of 10. Well done!"),
]

_STREAM_TEXT = FAKE_TEXTS[4][1]


def _fake_llm_tokens(text: str, delay: float = 0.03):
    """Yield the text word by word, like an LLM streaming its answer."""
    for word in text.split(" "):
        time.sleep(delay)
        yield word + " "


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m voice.tts.demo", description=__doc__.split("\n")[0])
    p.add_argument("--out", default="data/cache/tts_demo", help="folder for the WAV files")
    p.add_argument("--voice", help="e.g. af_heart (default), am_michael, bf_emma")
    p.add_argument("--speed", type=float)
    p.add_argument("--play", action="store_true", help="play each file on this computer's speakers")
    p.add_argument("--stream", action="store_true", help="speak a streamed fake LLM answer live")
    a = p.parse_args(argv)

    tts = TextToSpeech(TTSSettings.from_env(voice=a.voice, speed=a.speed))
    print(f"voice={tts.settings.resolved_voice} speed={tts.settings.speed}  loading model...")
    t0 = time.perf_counter()
    tts.warmup()
    print(f"ready in {time.perf_counter() - t0:.1f}s\n")

    if a.stream:
        print("streaming a fake LLM answer, speaking each sentence as soon as it's complete...")
        t0 = time.perf_counter()
        tts.say_stream(_fake_llm_tokens(_STREAM_TEXT))
        print(f"done in {time.perf_counter() - t0:.1f}s")
        return 0

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    print(f"{'name':<18}{'render':>9}{'audio':>8}  text")
    total_render = total_audio = 0.0
    files = []
    for name, text in FAKE_TEXTS:
        t0 = time.perf_counter()
        path = tts.save(text, out / f"{name}.wav")
        render = time.perf_counter() - t0
        audio, sr = tts.render(text)  # cached: no re-synthesis
        secs = len(audio) / sr
        total_render += render
        total_audio += secs
        files.append(path)
        print(f"{name:<18}{render:>8.2f}s{secs:>7.1f}s  {text[:60]}{'...' if len(text) > 60 else ''}")
    print(f"\n{len(files)} files in {out}  |  {total_render:.1f}s to render {total_audio:.1f}s of speech "
          f"({total_audio / max(total_render, 1e-9):.0f}x faster than real time)")

    if a.play:
        for path in files:
            print(f"> {Path(path).name}")
            tts.play_file(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
