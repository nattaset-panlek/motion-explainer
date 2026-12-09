"""
mm — minimal Manim style kit. Import with:  from mm import *
(render.sh puts this folder on PYTHONPATH.)

One ground, one ink, one muted grey, ONE accent. One font. Thin lines. Morph, don't decorate.
Works without LaTeX: math is set with Pango markup (<sup>, <sub>, <i>) in the same font.
"""
from __future__ import annotations
import os
import re
import shutil
from pathlib import Path

import manimpango
from manim import *  # noqa: F401,F403

# ---------------------------------------------------------------- palette
THEMES = {
    # dark: for screens/video        paper: for print-like explainers
    "ink":   dict(bg="#141414", ink="#F2F2F2", mute="#7A7A7A", faint="#2A2A2A", accent="#E05A47"),
    "paper": dict(bg="#F4F1EA", ink="#161616", mute="#8C877D", faint="#DEDAD0", accent="#D2401E"),
    # mono = monospace type (code / terminal / maths-notebook feel). Colours are yours: override in setup().
    "mono":  dict(bg="#0E0E0E", ink="#EDEDED", mute="#6E6E6E", faint="#262626", accent="#C6FF3D", font="mono"),
}
C = dict(THEMES["ink"])  # live palette; setup() mutates it

# ---------------------------------------------------------------- type
_FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
MONO_PREFS = ["Noto Sans Mono", "JetBrains Mono", "IBM Plex Mono", "Berkeley Mono", "Cascadia Mono", "Cascadia Code",
              "SF Mono", "Menlo", "Consolas", "DejaVu Sans Mono", "Courier New"]
FONT_PREFS = ["Noto Sans", "Inter Tight", "Inter", "Bahnschrift", "Helvetica Neue", "Helvetica", "DejaVu Sans", "Arial"]
SIZES = dict(hero=96, title=44, body=28, cap=18)   # four sizes only
TRACK = dict(cap=3000, tracked=5000)               # Pango letter_spacing (1/1024 pt)
FONT = "Arial"
CODE = "Consolas"          # font for formulas/code (T(..., code=True))
FALLBACK = "Noto Sans Thai"  # glyphs the main font lacks (Thai) fall back to this


def _pick_font(prefs=None) -> str:
    if _FONT_DIR.is_dir():
        for f in _FONT_DIR.glob("*.[ot]tf"):
            manimpango.register_font(str(f))
    have = set(manimpango.list_fonts())
    return next((f for f in (prefs or FONT_PREFS) if f in have), (prefs or FONT_PREFS)[-1])


# ---------------------------------------------------------------- motion
EASE = rate_functions.ease_in_out_cubic     # moves
ENTER = rate_functions.ease_out_expo         # things arriving
EXIT = rate_functions.ease_in_cubic          # things leaving
BEAT = 0.6                                   # base duration (s)
STAGGER = 0.06                               # lag between repeated items


def setup(theme: str = "ink", aspect: str = "16:9", fps: int = 30, preview: bool | None = None,
          font: str | None = None, code: str | None = None, **colors):
    """Call once at module top.
    preview: None → 480p15 unless MM_FINAL=1 (render.sh --final) → 1080p.
    font:    a family name, or "mono" / "sans" to pick the best installed one. Default: theme's.
    code:    font for formulas/code; default: the mono font in a mono theme, else the best monospace.
    colors:  override any of bg, ink, mute, faint, accent — e.g. setup("mono", accent="#FFB000")."""
    global FONT, CODE
    if preview is None:
        preview = os.environ.get("MM_FINAL") != "1"
    C.clear(); C.update(THEMES[theme]); C.update(colors)
    want = font or C.pop("font", "sans")
    C.pop("font", None)
    FONT = _pick_font(MONO_PREFS if want == "mono" else FONT_PREFS if want == "sans" else [want] + FONT_PREFS)
    CODE = _pick_font(MONO_PREFS if (code in (None, "mono")) else [code] + MONO_PREFS)
    mono = FONT in MONO_PREFS
    TRACK.update(cap=1200 if mono else 3000, tracked=3000 if mono else 5000)  # monospace is already wide
    w, h = {"16:9": (16, 9), "9:16": (9, 16), "1:1": (8, 8)}[aspect]
    px = {"16:9": (854, 480), "9:16": (480, 854), "1:1": (480, 480)}[aspect]
    if not preview:
        px = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}[aspect]  # even sizes (x264 needs them)
    config.pixel_width, config.pixel_height = px
    config.frame_width, config.frame_height = w, h
    config.frame_rate = fps if not preview else 15
    config.background_color = C["bg"]
    return FONT


# ---------------------------------------------------------------- text
def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _fam(code=False):
    return CODE if code else FONT


_THAI = re.compile(r"[฀-๿]+(?:[ ]+[฀-๿]+)*")


def _fb(markup: str) -> str:
    """Wrap Thai runs in FALLBACK font (Pango won't fall back to registered fonts by itself)."""
    def seg(txt):
        txt = _THAI.sub(lambda t: f'<span font_family="{FALLBACK}">{t.group(0)}</span>', txt)
        return re.sub(r"[→←↔]+", lambda t: f'<span font_family="{CODE}">{t.group(0)}</span>', txt)
    return re.sub(r"(^|>)([^<]*)", lambda m: m.group(1) + seg(m.group(2)), markup)


def T(text: str, size: str = "body", weight: str = "NORMAL", color: str | None = None, markup: bool = False,
      code: bool = False, fs: float | None = None):
    """Text in the one font. size: hero|title|body|cap (or fs= exact size). markup=True for <b>/<i>/<sup>.
    code=True → the code/formula font. Thai and other missing glyphs fall back to FALLBACK."""
    col = color or (C["mute"] if size == "cap" else C["ink"])
    font, px = _fam(code), fs or SIZES[size]
    if fs is not None or code:
        body = text if markup else _esc(text)
        return MarkupText(_fb(body), font=font, font_size=px, color=col, weight=weight)
    if size == "cap":
        body = text if markup else _esc(text)
        body = re.sub(r"(^|>)([^<]*)", lambda m: m.group(1) + m.group(2).upper(), body)  # caps outside tags only
        return MarkupText(_fb(f'<span letter_spacing="{0 if _THAI.search(body) else TRACK["cap"]}">{body}</span>'),
                          font=font, font_size=SIZES["cap"], color=col, weight=weight)
    if markup:
        return MarkupText(_fb(text), font=font, font_size=px, color=col, weight=weight)
    return MarkupText(_fb(_esc(text)), font=font, font_size=px, color=col, weight=weight)


def fit(m, max_w: float | None = None, max_h: float | None = None, margin: float = 0.4):
    """Keep a mobject inside the frame (and inside max_w/max_h): scale down, then nudge back in. Returns m."""
    fw, fh = config.frame_width / 2 - margin, config.frame_height / 2 - margin
    mw = min(max_w or 2 * fw, 2 * fw); mh = min(max_h or 2 * fh, 2 * fh)
    if m.width > mw:
        m.scale_to_fit_width(mw)
    if m.height > mh:
        m.scale_to_fit_height(mh)
    dx = max(0, -fw - m.get_left()[0]) - max(0, m.get_right()[0] - fw)
    dy = max(0, -fh - m.get_bottom()[1]) - max(0, m.get_top()[1] - fh)
    m.shift(RIGHT * dx + UP * dy)
    return m


def Tracked(text: str, color: str | None = None):
    """Wide-tracked sub-label, e.g. a studio/series line."""
    return MarkupText(f'<span letter_spacing="{TRACK["tracked"]}">{_esc(text.upper())}</span>',
                      font=_fam(), font_size=16, color=color or C["mute"])


def Eq(markup: str, size: str = "title", color: str | None = None):
    """Math without LaTeX, same font as the rest: Eq("f<sup>′</sup>(x) = 2x").
    Variables are italicised automatically only if you wrap them: <i>x</i>."""
    return MarkupText(markup, font=_fam(), font_size=SIZES[size], color=color or C["ink"])


def Tex_ok() -> bool:
    return shutil.which("latex") is not None


# ---------------------------------------------------------------- shapes
def Dot0(r: float = 0.09, color: str | None = None):
    """The hero dot. Everything starts as this."""
    return Dot(radius=r, color=color or C["ink"])


def Axes0(x_range=(0, 5, 1), y_range=(0, 5, 1), w=9, h=5, labels=("", "")):
    """Thin, tip-less, muted axes; ticks but no numbers (add only the ones that matter)."""
    ax = Axes(x_range=list(x_range), y_range=list(y_range), x_length=w, y_length=h,
              tips=False,
              axis_config=dict(color=C["mute"], stroke_width=1.5, tick_size=0.05, include_numbers=False))
    xl, yl = labels
    group = VGroup()  # labels only — never include ax (animating both at once corrupts c2p)
    if xl:
        group.add(T(xl, "cap").next_to(ax.x_axis, DOWN, buff=0.25).align_to(ax.x_axis, RIGHT))
    if yl:
        group.add(T(yl, "cap").next_to(ax.y_axis, UP, buff=0.2).align_to(ax.y_axis, LEFT))
    ax.labels_group = group
    return ax


def Curve(ax, f, x_range=None, accent: bool = False, width: float = 3):
    return ax.plot(f, x_range=x_range, color=C["accent"] if accent else C["ink"], stroke_width=width)


def Lollipops(ax, xs, ys, highlight: int | None = None):
    """Dots on stems — the 'one dot became many' chart."""
    g = VGroup()
    for i, (x, y) in enumerate(zip(xs, ys)):
        col = C["accent"] if i == highlight else C["ink"]
        stem = Line(ax.c2p(x, 0), ax.c2p(x, y), stroke_width=1.5, color=col, stroke_opacity=0.9)
        head = Dot(ax.c2p(x, y), radius=0.06, color=col)
        g.add(VGroup(stem, head))
    return g


def Num(tracker: ValueTracker, fmt="{:,.0f}", size="hero", prefix="", suffix="", color=None):
    """Count-up number without LaTeX (DecimalNumber needs LaTeX)."""
    def make():
        return T(f"{prefix}{fmt.format(tracker.get_value())}{suffix}", size, "BOLD", color)
    m = make()
    def upd(mob):
        new = make().move_to(mob)
        mob.become(new)
    m.add_updater(upd)
    return m


def Arrow0(length: float = 0.8, color=None):
    """Thin arrow drawn as geometry (font-independent; '→' is missing in many fonts)."""
    return Arrow(LEFT * length / 2, RIGHT * length / 2, buff=0, stroke_width=2, tip_length=0.15,
                 max_tip_length_to_length_ratio=0.3, color=color or C["mute"])


def Rule(width: float = 3, color=None):
    return Line(LEFT * width / 2, RIGHT * width / 2, stroke_width=1.2, color=color or C["mute"])


# ---------------------------------------------------------------- moves
def caption(scene: Scene, text: str, markup: bool = False, at=DOWN * 3.3, rt: float = BEAT):
    """Small caps caption in the lower area; returns it so you can FadeOut later."""
    cap = fit(T(text, "cap", markup=markup, color=C["ink"]).move_to(at))
    scene.play(FadeIn(cap, shift=UP * 0.15), run_time=rt, rate_func=ENTER)
    return cap


def arrive(*mobs, shift=UP * 0.2):
    """Standard entrance: soft rise + fade, staggered."""
    return LaggedStart(*[FadeIn(m, shift=shift) for m in mobs], lag_ratio=STAGGER * 4, rate_func=ENTER)


def leave(*mobs):
    return AnimationGroup(*[FadeOut(m, shift=DOWN * 0.1) for m in mobs], rate_func=EXIT)


def flip(scene: Scene, origin=ORIGIN, rt: float = 0.9):
    """Scene transition: a circle grows from `origin` and becomes the new ground (ink↔bg swap)."""
    disc = Circle(radius=0.05, color=C["ink"], fill_color=C["ink"], fill_opacity=1, stroke_width=0).move_to(origin)
    scene.add(disc)
    scene.play(disc.animate.scale(400), run_time=rt, rate_func=EASE)
    C["bg"], C["ink"] = C["ink"], C["bg"]
    scene.camera.background_color = C["bg"]
    scene.remove(*scene.mobjects)


def use_theme(scene: Scene, name: str, **colors):
    """Switch palette at the start of a scene (deterministic, unlike relying on a previous flip).
    Keeps the current font."""
    C.clear(); C.update(THEMES[name]); C.pop("font", None); C.update(colors)
    scene.camera.background_color = C["bg"]


def hold(scene: Scene, words: int):
    """Hold long enough to read: words×0.3 s + 0.5 s."""
    scene.wait(words * 0.3 + 0.5)




# ---------------------------------------------------------------- code snapshot
def CodeSnap(code: str, lang: str | None = None, height: float = 5.0, theme: str = "mono", **kw):
    """Source code as an editor window (codesnap.py). kw: title, hl=[3, 5], lines="2-9", wrap=80, dots=False.
    theme "mono" follows the live palette (accent = keywords). Returns an ImageMobject."""
    import numpy as _np
    from codesnap import snap
    if theme == "mono":
        kw.setdefault("accent", C["accent"])
    img = snap(code, lang, theme, scale=3, **kw)
    m = ImageMobject(_np.asarray(img)).set_height(height)
    m.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
    return m


class TypeCode(ImageMobject):
    """Code that types itself (cursor included) in an editor window. Starts empty; plays as time passes.
    by="char" | "line". kw as CodeSnap (title, hl, lines, wrap, theme, dots). Window size is fixed from the
    start, so layout never jumps. `.done` is True when finished; `.duration` = seconds to type it all."""

    def __init__(self, code, lang=None, height=5.0, cps=40, by="char", line_pause=0.12, theme="mono", start=0.0, **kw):
        from codesnap import snap, type_schedule
        if theme == "mono":
            kw.setdefault("accent", C["accent"])
        self._snap = lambda rv, cur: _np_asarray(snap(code, lang, theme, scale=3, reveal=rv, cursor=cur, **kw))
        self._sched = type_schedule(code, cps, line_pause, by, kw.get("lines"))
        self.duration = self._sched[-1][0]
        self.t, self._k, self._key = start, 0, None
        super().__init__(self._snap(0, True))
        self.set_height(height)
        self.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        self.add_updater(TypeCode._tick)

    @property
    def done(self):
        return self.t >= self.duration

    @staticmethod
    def _tick(m, dt):
        m.t += dt
        s = m._sched
        while m._k + 1 < len(s) and s[m._k + 1][0] <= m.t:
            m._k += 1
        rv = s[m._k][1]
        cur = not (m.done and int(m.t * 2) % 2)
        if (rv, cur) != m._key:
            m._key = (rv, cur)
            m.pixel_array = m._snap(rv, cur)


def _np_asarray(img):
    import numpy as _np
    return _np.asarray(img).copy()



__all__ = [n for n in dir() if not n.startswith("_")]
