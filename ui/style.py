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

/* ---------------------------------------------------------------- setup */
.setup-card {border-radius: 18px !important; padding: 6px 4px !important}
.sec-title {display: flex; align-items: center; gap: 8px; margin: 10px 2px 2px; font-weight: 700;
            font-size: 1rem; color: var(--body-text-color)}
.sec-title .n {width: 24px; height: 24px; border-radius: 50%; display: grid; place-items: center;
               font-size: .78rem; color: #fff; background: linear-gradient(135deg, #6366f1, #8b5cf6)}
.hint {font-size: .85rem; color: var(--body-text-color-subdued); margin: 0 2px}
.msg {font-size: .9rem; padding: 8px 12px; border-radius: 10px; margin-top: 2px}
.msg-ok {background: rgba(34, 197, 94, .12); color: #16a34a}
.msg-err {background: rgba(239, 68, 68, .12); color: #dc2626}
.topbar {display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding: 10px 14px;
         border-radius: 14px; border: 1px solid var(--border-color-primary);
         background: var(--block-background-fill)}
.topbar .who {font-weight: 700; margin-right: 6px; color: var(--body-text-color)}
.settings-btn {align-self: center}

/* ---------------------------------------------------------------- exam room: avatar */
.room {display: flex; flex-direction: column; align-items: center; gap: 14px; padding: 26px 16px 18px;
       border-radius: 22px; border: 1px solid var(--border-color-primary);
       background: radial-gradient(ellipse at top, rgba(139, 92, 246, .14), transparent 65%),
                   var(--block-background-fill)}
.room > * {width: 100% !important; display: flex; flex-direction: column; align-items: center}
.room .qprog, .room details.reveal {margin-left: auto; margin-right: auto}
.room button {max-width: 560px; align-self: center}
.face {position: relative; width: 150px; height: 150px; border-radius: 50%; display: grid;
       place-items: center; font-size: 86px; line-height: 1; user-select: none;
       background: rgba(100, 116, 139, .14); border: 3px solid rgba(100, 116, 139, .25);
       transition: border-color .3s, background .3s}
.face .em {display: inline-block}
.face .badge {position: absolute; right: 2px; bottom: 6px; width: 46px; height: 46px; border-radius: 50%;
              display: grid; place-items: center; font-size: 24px; background: var(--block-background-fill);
              border: 2px solid var(--border-color-primary); box-shadow: 0 2px 8px rgba(0, 0, 0, .15)}
.bubble {position: relative; max-width: 560px; text-align: center; padding: 12px 18px; border-radius: 16px;
         font-size: 1.08rem; line-height: 1.45; color: var(--body-text-color);
         background: rgba(100, 116, 139, .10); border: 1px solid var(--border-color-primary)}
.bubble::before {content: ""; position: absolute; top: -8px; left: 50%; width: 14px; height: 14px;
                 transform: translateX(-50%) rotate(45deg); background: inherit;
                 border-left: 1px solid var(--border-color-primary); border-top: 1px solid var(--border-color-primary)}
.bubble b.t {display: block; font-size: .74rem; letter-spacing: .09em; text-transform: uppercase;
             color: var(--body-text-color-subdued); margin-bottom: 2px}

.av-speaking .face {border-color: #6366f1; background: rgba(99, 102, 241, .16)}
.av-speaking .face::before, .av-speaking .face::after {content: ""; position: absolute; inset: -3px;
    border-radius: 50%; border: 3px solid rgba(99, 102, 241, .5); animation: ring 1.8s ease-out infinite}
.av-speaking .face::after {animation-delay: .9s}
.av-speaking .face .em {animation: talk .45s ease-in-out infinite alternate}
.av-listening .face {border-color: #ef4444; background: rgba(239, 68, 68, .14);
                     animation: beat 1.3s ease-in-out infinite}
.av-turn .face {border-color: #22c55e}
.av-thinking .face {border-color: #f59e0b; background: rgba(245, 158, 11, .14)}
.av-thinking .face .em {animation: tilt 1.6s ease-in-out infinite}
.av-thinking .face::before {content: ""; position: absolute; inset: -7px; border-radius: 50%;
    border: 4px solid transparent; border-top-color: #f59e0b; animation: spin 1s linear infinite}
.av-done .face {border-color: #22c55e; background: rgba(34, 197, 94, .16)}
.av-done .face .em {animation: hop .9s ease-in-out 3}
.av-error .face {border-color: #ef4444}
@keyframes ring {0% {transform: scale(1); opacity: .9} 100% {transform: scale(1.45); opacity: 0}}
@keyframes beat {50% {transform: scale(1.05)}}
@keyframes spin {to {transform: rotate(360deg)}}
@keyframes talk {from {transform: translateY(0) scale(1)} to {transform: translateY(-3px) scale(1.04)}}
@keyframes tilt {0%, 100% {transform: rotate(-6deg)} 50% {transform: rotate(6deg)}}
@keyframes hop {50% {transform: translateY(-12px)}}

.qprog {display: flex; align-items: center; gap: 12px; width: 100%; max-width: 560px}
.qprog .dots {display: flex; gap: 6px; flex: 1}
.qprog .dot {height: 8px; flex: 1; border-radius: 99px; background: var(--border-color-primary)}
.qprog .dot.done {background: linear-gradient(90deg, #22c55e, #16a34a)}
.qprog .dot.now {background: linear-gradient(90deg, #6366f1, #8b5cf6)}
.qprog .lbl {font-size: .85rem; font-weight: 600; color: var(--body-text-color-subdued); white-space: nowrap}

/* ---------------------------------------------------------------- question reveal */
details.reveal {width: 100%; max-width: 560px}
details.reveal > summary {list-style: none; cursor: pointer; text-align: center; font-weight: 600;
    font-size: .92rem; padding: 8px 14px; border-radius: 999px; width: fit-content; margin: 0 auto;
    color: #6366f1; background: rgba(99, 102, 241, .10); border: 1px solid rgba(99, 102, 241, .35)}
details.reveal > summary::-webkit-details-marker {display: none}
details.reveal > summary .hide {display: none}
details.reveal[open] > summary .hide {display: inline}
details.reveal[open] > summary .show {display: none}
details.reveal .qtext {margin-top: 10px; padding: 14px 18px; border-radius: 14px; font-size: 1.05rem;
    text-align: center; color: var(--body-text-color); background: var(--block-background-fill);
    border: 1px dashed rgba(99, 102, 241, .5)}

/* ---------------------------------------------------------------- what you said */
.said {padding: 16px 18px; border-radius: 16px; border: 1px solid var(--border-color-primary);
       background: var(--block-background-fill)}
.said.empty {text-align: center; color: var(--body-text-color-subdued); border-style: dashed}
.said h4 {margin: 0 0 8px; font-size: .95rem; color: var(--body-text-color)}
.said .words {font-size: 1.05rem; line-height: 1.9; color: var(--body-text-color)}
.said mark {background: rgba(245, 158, 11, .25); color: inherit; padding: 1px 4px; border-radius: 5px}
.said .pause {display: inline-block; font-size: .75rem; font-weight: 700; padding: 0 7px; margin: 0 2px;
              border-radius: 999px; background: rgba(239, 68, 68, .14); color: #dc2626; line-height: 1.6}
.said .legend {font-size: .78rem; color: var(--body-text-color-subdued); margin-top: 4px}
.stt {margin-top: 12px}
.stt .raw {font-family: var(--font-mono); font-size: .9rem; white-space: pre-wrap; padding: 10px 12px;
           border-radius: 10px; background: rgba(100, 116, 139, .10); color: var(--body-text-color)}
.stt details {margin-top: 8px}
.stt details > summary {cursor: pointer; font-size: .85rem; font-weight: 600; color: #6366f1}
.stt .tbl {max-height: 240px; overflow: auto; margin-top: 6px; border-radius: 10px;
           border: 1px solid var(--border-color-primary)}
.stt table {width: 100%; border-collapse: collapse; font-size: .85rem}
.stt th, .stt td {padding: 4px 10px; text-align: left; border-bottom: 1px solid var(--border-color-primary)}
.stt th {position: sticky; top: 0; background: var(--block-background-fill);
         color: var(--body-text-color-subdued); font-weight: 600}
.stt td.num {font-family: var(--font-mono); color: var(--body-text-color-subdued)}
.stt tr.filler td {background: rgba(245, 158, 11, .12)}
.said .fb {display: flex; gap: 14px; align-items: center; margin-top: 12px; padding-top: 12px;
           border-top: 1px solid var(--border-color-primary)}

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
  .stats {grid-template-columns: 1fr 1fr}
  .report-head, .said .fb {flex-direction: column; align-items: flex-start}
  .face {width: 120px; height: 120px; font-size: 68px}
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


def msg(text: str, ok: bool = True) -> str:
    return f"<div class='msg {'msg-ok' if ok else 'msg-err'}'>{'✓' if ok else '⚠'} {esc(text)}</div>"


def section(n: int, title: str) -> str:
    return f"<div class='sec-title'><span class='n'>{n}</span>{esc(title)}</div>"


def topbar(name: str, student_id: str, files: list[str], n_questions: int, voice: str) -> str:
    names = ", ".join(f.replace("\\", "/").rsplit("/", 1)[-1] for f in files)
    return (f"<div class='topbar'><span class='who'>👤 {esc(name)} · {esc(student_id)}</span>"
            f"<span class='chip'>📚 {esc(names)}</span><span class='chip'>❓ {n_questions} question(s)</span>"
            f"<span class='chip'>🔊 {esc(voice)}</span></div>")


def avatar(face: str, badge: str, title: str, text_html: str, kind: str) -> str:
    """kind: idle | speaking | turn | listening | thinking | done | error (drives the animation)."""
    badge_html = f"<span class='badge'>{badge}</span>" if badge else ""
    return (f"<div class='av-{kind}' style='display:flex;flex-direction:column;align-items:center;gap:16px'>"
            f"<div class='face'><span class='em'>{face}</span>{badge_html}</div>"
            f"<div class='bubble'><b class='t'>{esc(title)}</b>{text_html}</div></div>")


def question_reveal(text: str) -> str:
    """Hidden by default; the student clicks to read it (pure HTML, no server round trip)."""
    return ("<details class='reveal'><summary><span class='show'>👁️ Show question</span>"
            "<span class='hide'>🙈 Hide question</span></summary>"
            f"<div class='qtext'>{esc(text)}</div></details>")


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


# ------------------------------------------------------------------------------ audio playback
def play_new_audio_js(elem_id: str) -> str:
    """JS for an event listener: play the audio inside component #elem_id once.

    Why not gr.Audio(autoplay=True): Gradio rebuilds a player every time it becomes visible again
    (⚙️ Settings and back, hidden -> shown), and an autoplay player then replays its OLD sound,
    so the student hears it twice. Instead we keep autoplay off and call this only when the server
    sends new audio. The <audio> may sit inside a shadow root (waveform player), so search deep.
    """
    return """() => {
  const id = '%s';
  const deep = (n, out) => { if (!n) return out; if (n.tagName === 'AUDIO') out.push(n);
    for (const c of (n.children || [])) deep(c, out); if (n.shadowRoot) deep(n.shadowRoot, out);
    return out; };
  const srcOf = (a) => a.currentSrc || a.src || '';
  const root = document.getElementById(id); if (!root) return;
  const before = new Set(deep(root, []).map(srcOf));
  let tries = 0;
  const tick = () => {
    const el = document.getElementById(id); if (!el) return;
    const auds = deep(el, []).filter(srcOf);
    const fresh = auds.find((a) => !before.has(srcOf(a)));
    const pick = fresh || (tries > 8 ? auds[0] : null);  // same file again: play it anyway
    if (pick) { pick.currentTime = 0; pick.play().catch(() => {}); return; }
    if (++tries < 60) setTimeout(tick, 100);
  };
  setTimeout(tick, 50);
}""" % elem_id
