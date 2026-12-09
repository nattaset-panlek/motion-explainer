"""
Violet Black Hole: how JumpRift.shader's Violet look is built. See timeline.md.
Render:  bash <manim-minimal>/tools/render.sh violet.py [--final] [--xfade 0.6]   (frames/ from render/render.py first)

Rules for this video:
  - no captions, no section headers: the voice-over (script.md) carries the words
  - formulas are written the way the shader writes them (cross, dot, pow, *, -), ASCII only
  - technical terms stay in English (ray, pixel, event horizon, lensing ...)
  - something always moves: clips never freeze (render.py TAIL + camera drift), diagrams have travelling dots
  - scene changes are crossfades (render.sh --xfade), so scenes start and end with their footage on screen

Variable tags:
  P  Property   set in the Material Inspector (names start with _)
  C  Constant   a number written in the shader code
  V  Variable   computed per pixel / per ray step
  F  Function   helper function (noise, fbm, smoothstep)
  T  Time       _Time.y, seconds
"""
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image
from mm import *

setup("mono", "16:9", fps=60, font="Noto Sans", code="Noto Sans Mono",  # mm-lint: allow=font
      bg="#0B0A10", ink="#EDEAF5", mute="#8A8698", faint="#24212E", accent="#9970FF",
      v1="#5C21D9", v2="#9970FF", v3="#F5EDFF", red="#FF4D6D", grn="#4DFFB8", blu="#4D8BFF",
      tagP="#9970FF", tagC="#8A8698", tagV="#EDEAF5", tagF="#4DFFB8", tagT="#FFC24D")

FRAMES = Path(__file__).resolve().parent / "frames"
SRC_FPS = 60 if os.environ.get("MM_FINAL") == "1" else 15

CLIP_AT, CLIP_H = LEFT * 3.5, 5.4
COL_X, COL_W, COL_TOP, COL_BOTTOM = 0.45, 7.0, 3.1, -3.1


# ---------------------------------------------------------------- clips (frames load on demand)
@lru_cache(maxsize=None)
def paths(name):
    return sorted((FRAMES / name).glob("*.jpg"))


@lru_cache(maxsize=8)
def alpha(w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    if w > h * 1.2:
        d = np.maximum(np.abs(xx - w / 2) / (w / 2), np.abs(yy - h / 2) / (h / 2)) * 0.9
    else:
        d = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    return (np.clip((1.0 - d) / 0.25, 0, 1) * 255).astype(np.uint8)


@lru_cache(maxsize=400)
def frame(name, i):
    rgb = np.asarray(Image.open(paths(name)[i]).convert("RGB"))
    h, w = rgb.shape[:2]
    return np.dstack([rgb, alpha(w, h)])


class Clip(ImageMobject):
    """A rendered shader clip playing inside Manim. Loop clips wrap (crossfaded in render.py);
    build-up clips have an 8 s live tail and bounce inside it if a scene outlasts it: never frozen."""

    def __init__(self, name, height=CLIP_H, start=0.0):
        self.clip, self.n = name, len(paths(name))
        self.loop = name in ("full", "full_sq", "disk", "bands2d", "threads2d", "both2d")
        super().__init__(frame(name, 0))
        self.set_height(height)
        self.t, self.kp, self.op = start, 1.0, 1.0
        self.spin = 0.06 if name.endswith("2d") else 0.0     # 2D patterns turn slowly
        self.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        self.add_updater(Clip._tick)

    def index(self):
        i = int(self.t * SRC_FPS)
        if self.loop:
            return i % self.n
        if i < self.n:
            return i
        tail = int(6 * SRC_FPS)
        k = (i - self.n) % (2 * tail)
        return self.n - 1 - (k if k < tail else 2 * tail - k)

    @staticmethod
    def _tick(m, dt):
        m.t += dt
        px = frame(m.clip, m.index())
        if m.op < 1:
            px = px.copy(); px[..., 3] = (px[..., 3] * m.op).astype(np.uint8)
        m.pixel_array = px
        # always-alive camera: slow breathing zoom (+ slow turn for 2D patterns), never settles
        k = 1 + 0.012 * m.t + 0.012 * np.sin(2 * np.pi * m.t / 9.0)   # derivative stays > 0: always moving
        m.scale(k / m.kp)
        m.kp = k
        if m.spin:
            m.rotate(m.spin * dt)


def fade(clip, to, run_time=0.7, start=None):
    """Fade a Clip without pausing it (FadeIn/animate would freeze the frame swap and lose alpha)."""
    a0 = clip.op if start is None else start
    clip.op = a0

    def f(m, t):
        m.op = a0 + (to - a0) * smooth(t)
    return UpdateFromAlphaFunc(clip, f, run_time=run_time)


def glide(clip, to=None, height=None, opacity=None, run_time=0.8, rf=None):
    """Move / resize / fade a Clip while it keeps playing (UpdateFromAlphaFunc does not pause updaters)."""
    rf = rf or EASE
    c0, h0, o0 = clip.get_center().copy(), clip.height, clip.op
    c1 = c0 if to is None else np.array(to, dtype=float)
    h1 = h0 if height is None else height
    o1 = o0 if opacity is None else opacity

    def f(m, t):
        a = rf(t)
        hh = h0 + (h1 - h0) * a
        m.scale(hh / m.height)
        m.move_to(c0 + (c1 - c0) * a)
        m.op = o0 + (o1 - o0) * a
    return UpdateFromAlphaFunc(clip, f, run_time=run_time)


# ---------------------------------------------------------------- moving diagram helpers
def travellers(scene, curves, speed=0.35, color=None, r=0.045):
    """Dots that keep running along each curve, so a diagram is never still."""
    dots = VGroup()
    for k, c in enumerate(curves):
        d = Dot(radius=r, color=color or C["accent"]).move_to(c.get_start())
        d.u, d.c = (k * 0.137) % 1.0, c

        def run(m, dt):
            m.u = (m.u + speed * dt) % 1.0
            m.move_to(m.c.point_from_proportion(m.u))
        d.add_updater(run)
        dots.add(d)
    scene.add(dots)
    return dots


# ---------------------------------------------------------------- text helpers
def acc(s):
    return f'<span foreground="{C["accent"]}">{s}</span>'


def tag(letter):
    return T(letter, fs=17, weight="BOLD", color=C["tag" + letter], code=True)


def code(s, fs=22, color=None):
    return T(s, fs=fs, color=color or C["ink"], code=True, markup=True)


def gloss(rows, fs=17):
    """Variable table: tag, name, meaning. rows = (tag, name, text)."""
    lines = [(tag(t), T(n, fs=fs, code=True, markup=True, color=C["ink"]), T(d, fs=fs, color=C["mute"]))
             for t, n, d in rows]
    tw = max(l[0].width for l in lines)
    nw = max(l[1].width for l in lines)
    lh = max(max(l[1].height, l[2].height) for l in lines) + 0.16
    g, y = VGroup(), 0.0
    for tg, n, d in lines:
        tg.move_to([tw / 2, y, 0])
        n.move_to([0, y, 0]).align_to([tw + 0.18, 0, 0], LEFT)
        d.move_to([0, y, 0]).align_to([tw + 0.18 + nw + 0.3, 0, 0], LEFT)
        g.add(VGroup(tg, n, d))
        y -= lh
    return g


def column(formula_lines, rows=(), fs=22):
    f = VGroup(*[code(l, fs) for l in formula_lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
    parts = [f]
    if rows:
        g = gloss(rows)
        rule = Line(LEFT, RIGHT, stroke_width=1, color=C["faint"]).set_width(max(f.width, g.width))
        parts += [rule, g]
    col = VGroup(*parts).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
    if col.width > COL_W:
        col.scale_to_fit_width(COL_W)
    if col.height > COL_TOP - COL_BOTTOM:
        col.scale_to_fit_height(COL_TOP - COL_BOTTOM)
    col.move_to(ORIGIN).align_to(RIGHT * COL_X, LEFT)
    return fit(col)


def beat(scene, clip_name, col, hold_s):
    """Clip on the left (already on screen when the crossfade lands), column on the right."""
    clip = Clip(clip_name).move_to(CLIP_AT)
    scene.add(clip)
    scene.play(arrive(*col), run_time=0.8)
    scene.wait(hold_s)
    scene.play(leave(col), run_time=0.4)
    scene.wait(0.6)
    return clip


# ---------------------------------------------------------------- intro
class S0_Preview(Scene):
    def construct(self):
        self.add(Clip("full", height=9))
        self.wait(1.2)
        title = T("<span letter_spacing=\"8000\">VIOLET BLACK HOLE</span>", "title", "BOLD", markup=True).to_edge(DOWN, buff=1.1)
        sub = Tracked("JumpRift.shader   Look 02").next_to(title, DOWN, buff=0.25)
        self.play(FadeIn(title), FadeIn(sub), run_time=0.8)
        self.wait(3.5)
        self.play(leave(title, sub), run_time=0.4)
        self.wait(0.4)


class S1_Pull(Scene):
    def construct(self):
        full = Clip("full", height=9, start=6.1)
        self.add(full)
        dot = Dot0(color=C["accent"])
        self.play(glide(full, height=0.2, opacity=0, run_time=1.0), FadeIn(dot, scale=4), run_time=1.0)
        self.remove(full)
        ring = Circle(radius=0.3, stroke_width=1.5, color=C["accent"]).move_to(dot)
        ring.tt = 0.0

        def pulse(m, dt):
            m.tt = (m.tt + dt / 1.4) % 1.0
            m.set_width(0.2 + 1.6 * m.tt).set_stroke(opacity=1 - m.tt)
        ring.add_updater(pulse)
        self.add(ring)
        q = T("ประกอบจากอะไร?", "title", "BOLD").next_to(dot, DOWN, buff=0.7)
        self.play(FadeIn(q, shift=UP * 0.2), run_time=0.4, rate_func=ENTER)
        self.wait(1.6)


class S1b_Tags(Scene):
    def construct(self):
        side = Clip("full_sq", 5.0).move_to(RIGHT * 4.3)
        self.add(side)
        head = T("อ่านตัวแปรยังไง", "title", "BOLD")
        rows = [("P", "_Swirl", "Property ค่าที่ตั้งใน Material Inspector"),
                ("C", "0.64", "Constant ตัวเลขที่เขียนไว้ในโค้ด"),
                ("V", "r  p  d", "Variable คำนวณใหม่ทุก pixel ทุก step"),
                ("F", "fbm()", "Function เช่น noise, smoothstep"),
                ("T", "_Time.y", "Time เวลาเป็นวินาที")]
        g = gloss(rows, fs=24)
        grp = VGroup(head, g).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        fit(grp, max_w=7.6)
        grp.move_to(LEFT * 2.6)
        self.play(arrive(head), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in g], lag_ratio=0.15), run_time=1.2, rate_func=ENTER)
        self.wait(5.0)
        self.play(leave(head, g), run_time=0.4)
        self.wait(0.4)


# ---------------------------------------------------------------- 01 space
class S2_Ray(Scene):
    def construct(self):
        cam = Dot0(color=C["ink"]).move_to(LEFT * 6.6)
        quad = Line(UP * 2.0, DOWN * 2.0, stroke_width=1.5, color=C["mute"]).move_to(LEFT * 4.8)
        center = LEFT * 2.1
        bound = Circle(radius=1.35, stroke_width=1.5, color=C["mute"]).move_to(center)
        lc = T("camera", fs=16, color=C["mute"], code=True).next_to(cam, DOWN, buff=0.2)
        lq = T("quad", fs=16, color=C["mute"], code=True).next_to(quad, DOWN, buff=0.15)
        lb = T("R", fs=16, color=C["mute"], code=True).next_to(bound, UP, buff=0.1)
        self.play(FadeIn(cam, scale=0.5), Create(quad), FadeIn(lc), FadeIn(lq), run_time=0.6, rate_func=ENTER)
        self.play(Create(bound), FadeIn(lb), run_time=0.6, rate_func=EASE)
        rays, hits = VGroup(), []
        for y in np.linspace(1.9, -1.9, 11):
            end = np.array([-4.8, y, 0])
            d = end - cam.get_center(); d /= np.linalg.norm(d)
            far = cam.get_center() + d * 6.0
            oc = cam.get_center() - center
            b = np.dot(oc, d); disc = b * b - (np.dot(oc, oc) - 1.35 ** 2)
            ray = Line(cam.get_center(), far, stroke_width=1.5 if disc > 0 else 1,
                       color=C["accent"] if disc > 0 else C["faint"])
            rays.add(ray)
            if disc > 0:
                hits.append(ray)
        self.play(LaggedStart(*[Create(r) for r in rays], lag_ratio=0.08), run_time=1.4, rate_func=EASE)
        travellers(self, hits, speed=0.45)
        col = column(["ray = ro + d * s", "b = dot(ro, d)", "disc = b*b - dot(ro, ro) + R*R", acc("if (disc &lt; 0) clip(-1);")],
                     [("V", "ro", "ตำแหน่ง camera"),
                      ("V", "d", "ทิศของ ray ที่ผ่าน pixel นี้"),
                      ("V", "s", "ระยะที่เดินไปตาม ray"),
                      ("C", "R", "bounding sphere = _DiskRadius + 1.85"),
                      ("P", "_DiskRadius", "รัศมี disk = 7")])
        col.shift(RIGHT * 0.3)
        self.play(arrive(*col), run_time=0.8)
        self.wait(5.0)
        self.play(leave(col), run_time=0.4)
        self.wait(0.6)


class S3_Horizon(Scene):
    def construct(self):
        col = column(["rs = 0.64 * _RiftOpen", f"if (r &lt; rs * 1.02) {acc('return black;')}"],
                     [("V", "r", "ระยะจากจุดศูนย์กลาง = length(p)"),
                      ("C", "rs", "รัศมี event horizon = 0.64"),
                      ("P", "_RiftOpen", "0 ถึง 1 ใช้ตอน animate เปิด rift")])
        beat(self, "horizon", col, 4.5)


class S4_Bend(Scene):
    def construct(self):
        o = CLIP_AT
        rs, sc = 0.64, 0.36
        hole = Circle(radius=rs * sc * 1.6, fill_color=C["bg"], fill_opacity=1, stroke_width=1.5, color=C["ink"]).move_to(o)
        paths_ = VGroup()
        for b in np.linspace(-3.4, 3.4, 13):
            p, d = np.array([-9.0, b, 0.0]), np.array([1.0, 0.0, 0.0])
            pts = [p.copy()]
            for _ in range(400):
                r = np.linalg.norm(p)
                if r < rs * 1.02 or r > 12:
                    break
                h = np.cross(p, d)
                a = -1.5 * rs * 1.1 * np.dot(h, h) * p / (r ** 5 + 1e-4)
                st = min(max(0.11 * max(r - rs * 0.72, 0.08), 0.03), 0.34)
                nd = d + a * st; nd /= np.linalg.norm(nd)
                p = p + 0.5 * (d + nd) * st; d = nd
                pts.append(p.copy())
            pts = [o + q * sc for q in pts if abs(q[0]) < 8.5 and abs(q[1]) < 7.5]
            captured = np.linalg.norm(pts[-1] - o) < 0.6
            paths_.add(VMobject(stroke_width=1.4, color=C["faint"] if captured else C["mute"]).set_points_smoothly(pts))
        self.play(FadeIn(hole), run_time=0.4)
        self.play(LaggedStart(*[Create(pth) for pth in paths_], lag_ratio=0.05), run_time=2.0, rate_func=EASE)
        dots = travellers(self, list(paths_), speed=0.22)
        col = column(["h = cross(p, d);", "a = -1.5 * rs * L * dot(h, h) * p / pow(r, 5);",
                      acc("d = normalize(d + a * step);")],
                     [("V", "p", "ตำแหน่งปัจจุบันของ ray"),
                      ("V", "d", "ทิศของ ray"),
                      ("V", "h", "angular momentum ของ ray"),
                      ("V", "r", "length(p)"),
                      ("C", "rs", "0.64"),
                      ("P", "_LensingStrength", "L ความแรงของ lensing = 1.1"),
                      ("V", "step", "ระยะต่อ step 0.03 ถึง 0.34")])
        self.play(arrive(*col), run_time=0.8)
        self.wait(3.2)
        self.play(FadeOut(paths_), FadeOut(dots), FadeOut(hole), run_time=0.5, rate_func=EXIT)
        lens = Clip("lens").move_to(CLIP_AT)
        lens.op = 0
        self.add(lens)
        self.play(fade(lens, 1, 0.7))
        self.wait(3.4)
        chroma = Clip("chroma").move_to(CLIP_AT)
        col2 = column(["uv = screenUV - (d - d0) * 0.36 * L;",
                       f'col.r = <span foreground="{C["red"]}">Scene(uv + chroma).r</span>;',
                       "col.g = Scene(uv).g;",
                       f'col.b = <span foreground="{C["blu"]}">Scene(uv - chroma).b</span>;'],
                      [("V", "d - d0", "ทิศที่ ray เปลี่ยนไป"),
                       ("V", "uv", "ตำแหน่งที่ไปอ่านภาพพื้นหลัง"),
                       ("P", "_ChromaticShift", "chroma ระยะแยก RGB = 0.018"),
                       ("F", "Scene()", "SampleSceneColor อ่าน Opaque Texture")])
        chroma.op = 0
        self.add(chroma)
        self.play(fade(lens, 0, 0.8), fade(chroma, 1, 0.8), FadeOut(col), run_time=0.8)
        self.remove(lens)
        self.play(arrive(*col2), run_time=0.7)
        self.wait(4.0)
        self.play(leave(col2), run_time=0.4)
        self.wait(0.6)


class S5_Ring(Scene):
    def construct(self):
        col = column([f"glow += exp(-18 * abs(r - {acc('1.48')} * rs) / rs)", "        * 0.085 * T;"],
                     [("V", "glow", "แสง ring ที่สะสมระหว่างทาง"),
                      ("C", "1.48", "ตำแหน่ง photon ring (เท่าของ rs)"),
                      ("C", "18", "ความคมของ ring"),
                      ("C", "0.085", "ความสว่างต่อ step"),
                      ("V", "T", "transmittance แสงที่ยังลอดผ่าน")])
        beat(self, "ring", col, 4.5)


# ---------------------------------------------------------------- 02 disk
class S6_Plane(Scene):
    def construct(self):
        c = CLIP_AT
        outer = Circle(radius=2.3, stroke_width=1.5, color=C["ink"]).move_to(c)
        inner = Circle(radius=0.55, stroke_width=1.5, color=C["accent"]).move_to(c)
        li = T("1.42 * rs", fs=16, code=True, color=C["accent"]).next_to(inner, UP, buff=0.1)
        lo = T("R = 7", fs=16, code=True, color=C["mute"]).next_to(outer, UP, buff=0.1)
        self.play(Create(outer), Create(inner), FadeIn(li), FadeIn(lo), run_time=0.8, rate_func=EASE)
        dots = travellers(self, [outer, inner], speed=0.18, color=C["ink"])
        disk = VGroup(outer, inner)
        self.play(disk.animate.stretch(0.28, 1).rotate(0.16), FadeOut(li), FadeOut(lo), run_time=1.0, rate_func=EASE)
        tilt = T("tilt  Z 0.16 rad  X 0.10 rad", fs=16, color=C["mute"], code=True).next_to(disk, DOWN, buff=0.4)
        self.play(FadeIn(tilt), run_time=0.4)
        self.play(FadeOut(disk), FadeOut(dots), FadeOut(tilt), run_time=0.5, rate_func=EXIT)
        clip = Clip("disk").move_to(c)
        clip.op = 0
        self.add(clip)
        self.play(fade(clip, 1, 0.7))
        col = column(["if (r &gt; 1.42 * rs &amp;&amp; r &lt; R)", f"    fadeY = {acc('exp(-2.4 * pow(y / th, 2))')};",
                      "th = 0.065 + 0.14 * t;", "t = (r - 1.42 * rs) / (R - 1.42 * rs);"],
                     [("V", "r", "ระยะบนระนาบ disk"),
                      ("C", "1.42 * rs", "ขอบในของ disk"),
                      ("P", "_DiskRadius", "R ขอบนอก = 7"),
                      ("V", "y", "ความสูงจากระนาบ disk"),
                      ("V", "th", "ความหนา ขอบนอกหนากว่า"),
                      ("V", "t", "0 ขอบใน, 1 ขอบนอก"),
                      ("C", "0.16  0.10", "มุม tilt รอบแกน Z และ X (rad)")])
        self.play(arrive(*col), run_time=0.8)
        self.wait(4.6)
        self.play(leave(col), run_time=0.4)
        self.wait(0.6)


class S7_Swirl(Scene):
    def construct(self):
        col = column([f"theta = -t * spin - {acc('swirl')} / (r + 0.45);", "spin = 1.1;  swirl = 0 to 2.8"],
                     [("V", "theta", "มุมที่หมุน pattern ของ disk"),
                      ("T", "_Time.y", "t เวลา (วินาที)"),
                      ("P", "_SpinSpeed", "spin ความเร็วหมุน = 1.1"),
                      ("P", "_Swirl", "swirl ความบิด spiral = 2.8"),
                      ("C", "0.45", "กันหารด้วยศูนย์ที่ใจกลาง")])
        beat(self, "swirl2d", col, 4.8)


# ---------------------------------------------------------------- 03 gas
class S8_Noise(Scene):
    def construct(self):
        a = Clip("noise2d", 2.7).move_to(LEFT * 5.2)
        b = Clip("fbm2d", 2.7).move_to(LEFT * 2.2)
        la = T("noise(p)", fs=16, code=True, color=C["mute"]).next_to(a, DOWN, buff=0.2)
        lb = T("fbm(p)  1 to 4 octaves", fs=16, code=True, color=C["accent"]).next_to(b, DOWN, buff=0.2)
        self.add(a, b)
        self.play(FadeIn(la), FadeIn(lb), run_time=0.5, rate_func=ENTER)
        col = column(["for (i = 0; i &lt; 4; i++)", "    v += amp * noise(p);", "    p *= 2.04;  amp *= 0.5;"],
                     [("F", "noise", "gradient noise ค่า -1 ถึง 1 ต่อเนื่อง"),
                      ("F", "fbm", "noise ซ้อน 4 octave"),
                      ("V", "p", "จุดบน disk (หมุนด้วย theta แล้ว)"),
                      ("C", "2.04", "lacunarity ความถี่คูณต่อชั้น"),
                      ("C", "0.5", "gain ความแรงต่อชั้น")])
        self.play(arrive(*col), run_time=0.8)
        self.wait(4.2)
        self.play(leave(col, la, lb), run_time=0.4)
        self.wait(0.6)


class S9_Warp(Scene):
    def construct(self):
        col = column(["w = r", f"  + {acc('wobble')} * 1.3 * noise(p * 0.32)", f"  + {acc('jagged')} * 0.5 * noise(p * 0.8);"],
                     [("V", "w", "warped radius ใช้วาดเส้นแทน r"),
                      ("P", "_Wobble", "wobble โค้งใหญ่ไม่สม่ำเสมอ = 1"),
                      ("P", "_Jagged", "jagged ความหยักของขอบ = 1"),
                      ("P", "_JaggedDetail", "จำนวนฟันต่อรอบ = 0.8"),
                      ("F", "noise", "ทำให้แต่ละจุดบิดไม่เท่ากัน")])
        beat(self, "warp2d", col, 5.0)


class S10_Lines(Scene):
    def construct(self):
        y = UP * 1.35
        a = Clip("bands2d", 2.4).move_to(LEFT * 4.6 + y)
        b = Clip("threads2d", 2.4).move_to(y)
        ab = Clip("both2d", 2.4).move_to(RIGHT * 4.6 + y)
        ab.op = 0
        self.add(a, b, ab)
        la = VGroup(T("A", "title", "BOLD"), code("smoothstep(noise(w * 0.8))", 15)).arrange(DOWN, buff=0.1).next_to(a, DOWN, buff=0.15)
        lb = VGroup(T("B", "title", "BOLD", C["accent"]), code("pow(1 - abs(noise(w * 2.3)) * 6, 2)", 15)).arrange(DOWN, buff=0.1).next_to(b, DOWN, buff=0.15)
        self.play(FadeIn(la), FadeIn(lb), run_time=0.5, rate_func=ENTER)
        self.wait(1.2)
        lab = T("A + B", "title", "BOLD").next_to(ab, DOWN, buff=0.15)
        plus = T("+", "title", color=C["mute"]).move_to((a.get_right() + b.get_left()) / 2)
        eq = T("=", "title", color=C["mute"]).move_to((b.get_right() + ab.get_left()) / 2)
        self.play(FadeIn(plus), FadeIn(eq), fade(ab, 1, 0.7), FadeIn(lab), run_time=0.7, rate_func=ENTER)
        g = gloss([("P", "_BandCount", "A จำนวน band = 0.8"),
                   ("P", "_BandWidth", "A ความหนา band = 0.5"),
                   ("P", "_ThreadCount", "B จำนวน thread = 2.3"),
                   ("P", "_ThreadWidth", "B ความหนา thread = 1"),
                   ("F", "smoothstep", "ไล่ค่า 0 ถึง 1 แบบนุ่ม")], fs=17)
        top = min(la.get_bottom()[1], lb.get_bottom()[1], lab.get_bottom()[1]) - 0.35
        g.move_to(ORIGIN).align_to(UP * top, UP).set_x(0)
        fit(g)
        self.play(FadeIn(g), run_time=0.5)
        self.wait(4.4)
        self.play(leave(a, b, la, lb, plus, eq, lab, g),
                  glide(ab, CLIP_AT, CLIP_H), run_time=0.8)
        self.wait(0.4)


class S11_Mask(Scene):
    def construct(self):
        clip = Clip("mask2d").move_to(CLIP_AT)
        self.add(clip)
        steps = [("v = (A + B)", None),
                 ("  * arcs", ("P", "_Break  _BreakScale", "หักเป็นช่วง arc 0.85 / 0.5")),
                 ("  * lopsided", ("P", "_Lopsided", "หนักไปข้างเดียว 0.42")),
                 ("  * rimTear", ("P", "_RimTear", "ขอบนอกขาด 0.7")),
                 ("  + haze;", ("P", "_Haze", "หมอกจางระหว่างเส้น 0.28"))]
        f = VGroup(*[code(s, 24, color=C["ink"] if i == 0 else C["mute"]) for i, (s, _) in enumerate(steps)])
        f.arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        g = gloss([r for _, r in steps[1:]])
        col = VGroup(f, g).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        if col.width > COL_W:
            col.scale_to_fit_width(COL_W)
        col.move_to(ORIGIN).align_to(RIGHT * COL_X, LEFT)
        fit(col)
        for r in g:
            r.set_opacity(0.25)
        self.play(FadeIn(f[0]), FadeIn(g), run_time=0.3)
        for i in range(1, 5):
            self.play(f[i].animate.set_color(C["accent"]), g[i - 1].animate.set_opacity(1), run_time=0.3)
            self.wait(1.3)
            self.play(f[i].animate.set_color(C["ink"]), run_time=0.2)
        self.wait(2.0)
        self.play(leave(col), run_time=0.4)
        self.wait(0.6)


# ---------------------------------------------------------------- 04 light
class S12_Heat(Scene):
    def construct(self):
        clip = Clip("heat").move_to(CLIP_AT)
        self.add(clip)
        cols = [C["v1"], C["v2"], C["v3"]]
        bar = VGroup(*[Rectangle(width=0.07, height=0.28, stroke_width=0, fill_opacity=1,
                                 fill_color=interpolate_color(ManimColor(cols[0]), ManimColor(cols[1]), min(1, i / 40))
                                 if i < 40 else interpolate_color(ManimColor(cols[1]), ManimColor(cols[2]), (i - 40) / 40))
                       for i in range(80)]).arrange(RIGHT, buff=0)
        col = column(["heat = (1 - t) * 1.15", f"     + {acc('thread')} * 0.35 + broad * 0.12", "     + doppler * 0.22;"],
                     [("V", "heat", "ค่าความร้อน 0 ถึง 1.35"),
                      ("V", "t", "0 ขอบใน, 1 ขอบนอก"),
                      ("V", "thread  broad", "เส้นบางและ band จาก gas"),
                      ("C", "ramp", "#5C21D9  #9970FF  #F5EDFF")])
        bar.next_to(col, DOWN, buff=0.4, aligned_edge=LEFT)
        ticks = VGroup(code("0", 15, C["mute"]).next_to(bar, DOWN, buff=0.1).align_to(bar, LEFT),
                       code("1.35", 15, C["mute"]).next_to(bar, DOWN, buff=0.1).align_to(bar, RIGHT))
        self.play(arrive(*col), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(r) for r in bar], lag_ratio=0.01), FadeIn(ticks), run_time=0.8)
        self.wait(3.8)
        self.play(leave(bar, ticks, col), run_time=0.4)
        self.wait(0.6)


class S13_Doppler(Scene):
    def construct(self):
        col = column([f"beam = pow(1 + 0.42 * {acc('dot(v, -d)')}, 1.65);"],
                     [("V", "v", "ทิศที่ gas วิ่ง (tangent ของวง)"),
                      ("V", "d", "ทิศที่ camera มอง"),
                      ("V", "beam", "ตัวคูณความสว่าง"),
                      ("C", "0.42  1.65", "ความแรงของ Doppler beaming")])
        beat(self, "doppler", col, 3.8)


class S14_Jets(Scene):
    def construct(self):
        col = column(["jet = exp(-9 * dot(xz, xz) / (0.35 + 0.2 * abs(y)))", f"    * exp(-0.2 * abs(y)) * {acc('2.2')};"],
                     [("V", "xz", "ระยะห่างจากแกนของ disk"),
                      ("V", "y", "ระยะตามแกน ยิ่งไกลยิ่งบานและจาง"),
                      ("C", "9  0.35  0.2", "ความแคบของ jet"),
                      ("C", "2.2", "ความสว่าง (Violet ใช้ jet ยาว)")])
        beat(self, "jets", col, 3.8)


# ---------------------------------------------------------------- 05 sum
class S15_Sum(Scene):
    def construct(self):
        names = [("horizon", "horizon"), ("lens", "lens"), ("ring", "ring"), ("disk", "disk"), ("mask2d", "gas"), ("jets", "jets")]
        thumbs = Group(*[Group(Clip(n, 1.3, start=9.0), T(l, "cap")).arrange(DOWN, buff=0.12) for n, l in names])
        thumbs.arrange(RIGHT, buff=0.3).to_edge(UP, buff=0.7)
        build = Clip("build", 4.4).move_to(LEFT * 3.5 + DOWN * 1.2)
        self.add(build)
        for th in thumbs:
            th[0].op = 0
        self.add(thumbs)
        self.play(LaggedStart(*[AnimationGroup(fade(t[0], 1, 0.5), FadeIn(t[1])) for t in thumbs], lag_ratio=0.12), run_time=1.0)
        col = column(["col = bg * T + light + ring * glow;"],
                     [("V", "bg", "พื้นหลังที่ผ่าน lensing"),
                      ("V", "T", "transmittance หลังโดน hole และ disk บัง"),
                      ("V", "light", "แสงจาก disk และ jets"),
                      ("V", "ring  glow", "photon ring")])
        col.align_to(UP * 0.3, UP)
        times = [0.0, 0.6, 1.8, 3.0, 4.2, 6.6]   # = render.py "build"
        last = 1.0
        for th, t0 in zip(thumbs, times):
            if t0 + 1.0 - last > 0.02:
                self.wait(t0 + 1.0 - last)
            self.play(th[1].animate.set_color(C["accent"]), run_time=0.2)
            last = t0 + 1.2
        self.play(arrive(*col), run_time=0.6)
        self.wait(2.4)
        self.play(*[fade(t[0], 0, 0.8) for t in thumbs], *[FadeOut(t[1]) for t in thumbs], FadeOut(col), glide(build, ORIGIN, 9), run_time=0.8)


class S16_End(Scene):
    def construct(self):
        full = Clip("full", 9, start=2.0)
        self.add(full)
        t = T("Violet", "title", "BOLD").to_edge(DOWN, buff=1.1)
        sub = Tracked("JumpRift.shader").next_to(t, DOWN, buff=0.25)
        self.play(arrive(t, sub), run_time=0.8)
        self.wait(4.0)
        self.play(FadeOut(t), FadeOut(sub), fade(full, 0, 0.8), run_time=0.8, rate_func=EXIT)
