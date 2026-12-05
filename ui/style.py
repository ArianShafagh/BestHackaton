"""Look & feel shared by every tab: theme, CSS and small HTML builders.

100% local: system fonts only (no Google Fonts / CDN), no external images.
Works in light and dark mode: colours come from Gradio's CSS variables plus translucent tints.
"""

from __future__ import annotations

import html
from typing import Iterable

FONT = ["Inter", "Segoe UI", "ui-sans-serif", "system-ui", "-apple-system", "Roboto", "sans-serif"]
MONO = ["Cascadia Code", "Consolas", "ui-monospace", "monospace"]


def theme():
    import gradio as gr

    return gr.themes.Soft(primary_hue="indigo", secondary_hue="violet", neutral_hue="slate",
                          radius_size="lg", font=FONT, font_mono=MONO).set(
        button_primary_background_fill="linear-gradient(135deg, #6366f1, #8b5cf6)",
        button_primary_background_fill_hover="linear-gradient(135deg, #4f46e5, #7c3aed)",
        button_primary_text_color="#ffffff",
        block_shadow="0 1px 3px rgba(15, 23, 42, .06)",
    )


def gradio_major() -> int:
    import gradio as gr

    try:
        return int(gr.__version__.split(".")[0])
    except ValueError:
        return 4


def blocks_kwargs() -> dict:
    """Gradio < 6 takes theme/css in Blocks(); Gradio 6 moved them to launch()."""
    return {} if gradio_major() >= 6 else {"theme": theme(), "css": CSS}


def launch_kwargs() -> dict:
    return {"theme": theme(), "css": CSS} if gradio_major() >= 6 else {}


CSS = """
.gradio-container {max-width: 1080px !important; margin: 0 auto !important}
footer {opacity: .55}

/* ---------------------------------------------------------------- hero */
.hero {position: relative; overflow: hidden; border-radius: 20px; padding: 28px 30px 24px;
       color: #fff; background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 55%, #c026d3 100%);
       box-shadow: 0 10px 30px rgba(79, 70, 229, .25)}
.hero::after {content: ""; position: absolute; right: -60px; top: -60px; width: 240px; height: 240px;
              border-radius: 50%; background: rgba(255, 255, 255, .10)}
.hero::before {content: ""; position: absolute; right: 90px; bottom: -90px; width: 180px; height: 180px;
               border-radius: 50%; background: rgba(255, 255, 255, .07)}
.hero h1 {margin: 0 0 6px; font-size: 1.9rem; font-weight: 800; letter-spacing: -.02em; color: #fff}
.hero p {margin: 0 0 14px; opacity: .92; font-size: 1.02rem; max-width: 620px; color: #fff}
.hero .pills {display: flex; gap: 8px; flex-wrap: wrap; position: relative; z-index: 1}
.hero .pill {font-size: .8rem; font-weight: 600; padding: 5px 11px; border-radius: 999px;
             background: rgba(255, 255, 255, .18); border: 1px solid rgba(255, 255, 255, .28)}

/* ---------------------------------------------------------------- stepper */
.stepper {display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 4px 0}
.step {display: flex; gap: 12px; align-items: center; padding: 12px 14px; border-radius: 14px;
       border: 1px solid var(--border-color-primary); background: var(--block-background-fill)}
.step .num {flex: none; width: 32px; height: 32px; border-radius: 50%; display: grid; place-items: center;
            font-weight: 700; font-size: .9rem; color: var(--body-text-color-subdued);
            border: 2px solid var(--border-color-primary)}
.step .lbl {font-weight: 650; font-size: .92rem; color: var(--body-text-color)}
.step .sub {font-size: .78rem; color: var(--body-text-color-subdued); white-space: nowrap;
            overflow: hidden; text-overflow: ellipsis; max-width: 220px}
.step-active {border-color: #6366f1; box-shadow: 0 0 0 3px rgba(99, 102, 241, .15)}
.step-active .num {border-color: #6366f1; color: #6366f1}
.step-done .num {background: linear-gradient(135deg, #22c55e, #16a34a); border-color: transparent; color: #fff}

/* ---------------------------------------------------------------- cards / sections */
.section-card {border-radius: 16px !important}
.hint {font-size: .85rem; color: var(--body-text-color-subdued)}
.msg {font-size: .9rem; padding: 8px 12px; border-radius: 10px; margin-top: 2px}
.msg-ok {background: rgba(34, 197, 94, .12); color: #16a34a}
.msg-err {background: rgba(239, 68, 68, .12); color: #dc2626}
.activities-title h2 {margin: 10px 0 0 !important}

/* ---------------------------------------------------------------- exam stage */
.stage {display: flex; align-items: center; gap: 22px; padding: 22px 26px; border-radius: 18px;
        border: 1px solid var(--border-color-primary); background: var(--block-background-fill);
        transition: border-color .3s, box-shadow .3s}
.stage .orb {flex: none; position: relative; width: 74px; height: 74px; border-radius: 50%;
             display: grid; place-items: center; font-size: 2rem;
             background: rgba(100, 116, 139, .12)}
.stage .txt {font-size: 1.15rem; line-height: 1.45; color: var(--body-text-color)}
.stage .kicker {display: block; font-size: .72rem; font-weight: 700; letter-spacing: .09em;
                text-transform: uppercase; color: var(--body-text-color-subdued); margin-bottom: 2px}
.stage-speaking {border-color: #6366f1; box-shadow: 0 0 0 4px rgba(99, 102, 241, .12)}
.stage-speaking .orb {background: rgba(99, 102, 241, .16)}
.stage-speaking .orb::before, .stage-speaking .orb::after {content: ""; position: absolute; inset: 0;
    border-radius: 50%; border: 2px solid rgba(99, 102, 241, .55); animation: ring 1.8s ease-out infinite}
.stage-speaking .orb::after {animation-delay: .9s}
.stage-listening {border-color: #ef4444; box-shadow: 0 0 0 4px rgba(239, 68, 68, .12)}
.stage-listening .orb {background: rgba(239, 68, 68, .16); animation: beat 1.3s ease-in-out infinite}
.stage-busy {border-color: #f59e0b}
.stage-busy .orb {background: rgba(245, 158, 11, .14)}
.stage-busy .orb::before {content: ""; position: absolute; inset: -4px; border-radius: 50%;
    border: 3px solid transparent; border-top-color: #f59e0b; animation: spin .9s linear infinite}
.stage-done {border-color: #22c55e; box-shadow: 0 0 0 4px rgba(34, 197, 94, .12)}
.stage-done .orb {background: rgba(34, 197, 94, .16)}
.stage-error {border-color: #ef4444}
.stage-error .txt {color: #dc2626}
@keyframes ring {0% {transform: scale(1); opacity: .9} 100% {transform: scale(1.6); opacity: 0}}
@keyframes beat {50% {transform: scale(1.08)}}
@keyframes spin {to {transform: rotate(360deg)}}

.qprog {display: flex; align-items: center; gap: 12px; margin: 2px 4px}
.qprog .dots {display: flex; gap: 6px; flex: 1}
.qprog .dot {height: 8px; flex: 1; border-radius: 99px; background: var(--border-color-primary)}
.qprog .dot.done {background: linear-gradient(90deg, #22c55e, #16a34a)}
.qprog .dot.now {background: linear-gradient(90deg, #6366f1, #8b5cf6)}
.qprog .lbl {font-size: .85rem; font-weight: 600; color: var(--body-text-color-subdued); white-space: nowrap}

/* ---------------------------------------------------------------- score / metrics */
.ring {--p: 0; --c: #6366f1; flex: none; width: 76px; height: 76px; border-radius: 50%;
       display: grid; place-items: center;
       background: conic-gradient(var(--c) calc(var(--p) * 1%), rgba(100, 116, 139, .18) 0)}
.ring > span {width: 60px; height: 60px; border-radius: 50%; display: grid; place-items: center;
              background: var(--block-background-fill); font-weight: 800; font-size: 1.15rem;
              color: var(--body-text-color)}
.ring > span small {display: block; font-size: .6rem; font-weight: 600; opacity: .6; margin-top: -4px}
.ring.big {width: 104px; height: 104px}
.ring.big > span {width: 84px; height: 84px; font-size: 1.6rem}

.chips {display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0}
.chip {font-size: .8rem; font-weight: 600; padding: 4px 10px; border-radius: 999px;
       background: rgba(100, 116, 139, .12); color: var(--body-text-color)}
.chip.good {background: rgba(34, 197, 94, .14); color: #15803d}
.chip.warn {background: rgba(245, 158, 11, .16); color: #b45309}
.chip.bad {background: rgba(239, 68, 68, .13); color: #b91c1c}
.dark .chip.good {color: #4ade80} .dark .chip.warn {color: #fbbf24} .dark .chip.bad {color: #f87171}

.answer-card {display: flex; gap: 18px; padding: 18px 20px; border-radius: 16px;
              border: 1px solid var(--border-color-primary); background: var(--block-background-fill)}
.answer-card .body {flex: 1; min-width: 0}
.answer-card h4 {margin: 0 0 4px; font-size: .95rem}
.quote {margin: 8px 0 0; padding: 8px 12px; border-left: 3px solid #8b5cf6; border-radius: 0 10px 10px 0;
        background: rgba(139, 92, 246, .08); font-size: .92rem; color: var(--body-text-color)}
.heard {font-size: .9rem; color: var(--body-text-color-subdued); font-style: italic}

/* ---------------------------------------------------------------- report */
.report-head {display: flex; gap: 22px; align-items: center; padding: 22px 24px; border-radius: 18px;
              background: linear-gradient(135deg, rgba(99, 102, 241, .10), rgba(192, 38, 211, .08));
              border: 1px solid var(--border-color-primary)}
.report-head h2 {margin: 0 0 2px; font-size: 1.35rem}
.report-head .meta {font-size: .88rem; color: var(--body-text-color-subdued)}
.stats {display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 12px 0 6px}
.stat {padding: 12px 14px; border-radius: 14px; border: 1px solid var(--border-color-primary);
       background: var(--block-background-fill)}
.stat b {display: block; font-size: 1.3rem; color: var(--body-text-color)}
.stat span {font-size: .78rem; color: var(--body-text-color-subdued)}
details.qcard {margin: 10px 0; border-radius: 14px; border: 1px solid var(--border-color-primary);
               background: var(--block-background-fill); overflow: hidden}
details.qcard > summary {display: flex; align-items: center; gap: 12px; padding: 14px 16px;
                         cursor: pointer; list-style: none; font-weight: 600}
details.qcard > summary::-webkit-details-marker {display: none}
details.qcard > summary .q {flex: 1; color: var(--body-text-color)}
details.qcard > summary .badge {font-size: .82rem; font-weight: 700; padding: 3px 10px; border-radius: 999px}
details.qcard[open] > summary {border-bottom: 1px solid var(--border-color-primary)}
details.qcard .inner {padding: 12px 18px 16px; font-size: .92rem}
details.qcard .inner h5 {margin: 12px 0 2px; font-size: .74rem; letter-spacing: .08em;
                         text-transform: uppercase; color: var(--body-text-color-subdued)}
details.qcard .inner p {margin: 2px 0}

/* ---------------------------------------------------------------- coming soon */
.soon {text-align: center; padding: 34px 20px; border-radius: 18px;
       border: 2px dashed var(--border-color-primary)}
.soon .icon {font-size: 2.6rem}
.soon h3 {margin: 6px 0 4px}
.soon ul {display: inline-block; text-align: left; margin: 10px auto 0; padding-left: 18px;
          color: var(--body-text-color-subdued)}
.soon .tag {display: inline-block; font-size: .72rem; font-weight: 700; letter-spacing: .08em;
            text-transform: uppercase; padding: 3px 10px; border-radius: 999px;
            background: rgba(139, 92, 246, .14); color: #7c3aed}

@media (max-width: 720px) {
  .stepper, .stats {grid-template-columns: 1fr 1fr}
  .stage {flex-direction: column; text-align: center}
  .answer-card, .report-head {flex-direction: column; align-items: flex-start}
}
"""


# ------------------------------------------------------------------------------ HTML builders
def esc(text) -> str:
    return html.escape(str(text if text is not None else ""))


def hero() -> str:
    return ("<div class='hero'><h1>🎓 Oral Exam Simulator</h1>"
            "<p>Upload your notes, answer the examiner out loud, and get instant feedback on "
            "<b>what</b> you said and <b>how</b> you said it.</p>"
            "<div class='pills'><span class='pill'>🔒 100% local</span>"
            "<span class='pill'>🗣️ Voice-first</span><span class='pill'>⚡ Works offline</span>"
            "<span class='pill'>📊 Delivery metrics</span></div></div>")


def stepper(name: str = "", student_id: str = "", n_files: int = 0, n_chars: int = 0) -> str:
    has_student, has_mats = bool(name and student_id), bool(n_files)
    steps = [
        ("Your details", f"{esc(name)} · {esc(student_id)}" if has_student else "Name + student ID",
         has_student, not has_student),
        ("Study materials", f"{n_files} file(s) · {n_chars:,} chars" if has_mats else "PDF, DOCX or TXT",
         has_mats, has_student and not has_mats),
        ("Practise", "Pick an activity below" if has_student and has_mats else "Unlocks after step 2",
         False, has_student and has_mats),
    ]
    out = []
    for i, (label, sub, done, active) in enumerate(steps, 1):
        cls = "step-done" if done else "step-active" if active else ""
        out.append(f"<div class='step {cls}'><div class='num'>{'✓' if done else i}</div>"
                   f"<div><div class='lbl'>{label}</div><div class='sub'>{sub}</div></div></div>")
    return f"<div class='stepper'>{''.join(out)}</div>"


def msg(text: str, ok: bool = True) -> str:
    return f"<div class='msg {'msg-ok' if ok else 'msg-err'}'>{'✓' if ok else '⚠'} {esc(text)}</div>"


def stage(icon: str, kicker: str, text_html: str, kind: str) -> str:
    return (f"<div class='stage stage-{kind}'><div class='orb'>{icon}</div>"
            f"<div class='txt'><span class='kicker'>{esc(kicker)}</span>{text_html}</div></div>")


def question_progress(idx: int, total: int, answered: int) -> str:
    if not total:
        return ""
    dots = "".join(
        f"<div class='dot {'done' if i < answered else 'now' if i == idx else ''}'></div>"
        for i in range(total))
    return (f"<div class='qprog'><span class='lbl'>Question {min(idx + 1, total)} of {total}</span>"
            f"<div class='dots'>{dots}</div></div>")


def score_color(score: float) -> str:
    return "#22c55e" if score >= 7 else "#f59e0b" if score >= 4 else "#ef4444"


def score_ring(score: float, big: bool = False) -> str:
    pct = max(0.0, min(100.0, score * 10))
    return (f"<div class='ring{' big' if big else ''}' style='--p:{pct:.0f};--c:{score_color(score)}'>"
            f"<span><div>{score:.1f}<small>/ 10</small></div></span></div>")


def chips(items: Iterable[str], kind: str = "") -> str:
    items = [i for i in items if i]
    if not items:
        return "<p class='hint'>—</p>"
    return "<div class='chips'>" + "".join(f"<span class='chip {kind}'>{esc(i)}</span>" for i in items) + "</div>"


def wpm_kind(wpm: float, slow: float, fast: float) -> str:
    if not wpm:
        return ""
    return "good" if slow <= wpm <= fast else "warn"


def coming_soon(icon: str, title: str, ideas: list[str]) -> str:
    bullets = "".join(f"<li>{esc(i)}</li>" for i in ideas)
    return (f"<div class='soon'><div class='icon'>{icon}</div><span class='tag'>Coming soon</span>"
            f"<h3>{esc(title)}</h3><p class='hint'>Here's what's planned:</p><ul>{bullets}</ul></div>")
