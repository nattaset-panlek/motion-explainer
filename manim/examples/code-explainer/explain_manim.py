"""
Reading the Violet Black Hole shader, one method per scene.
Every scene shows a whole method cut from JumpRift.shader (real line numbers in the gutter); the lines
that matter for the Violet look light up one group at a time, with a short note and matching footage.
Long methods scroll: the window keeps a fixed number of rows and follows the highlight.

    VLANG=th bash <skill>/manim/tools/render.sh explain.py th --xfade 0.5
    VLANG=en bash <skill>/manim/tools/render.sh explain.py en --xfade 0.5
"""
import os
import textwrap
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image
from mm import *

setup("mono", "16:9", fps=60, font="Noto Sans", code="Noto Sans Mono",  # mm-lint: allow=font
      bg="#0B0A10", ink="#EDEAF5", mute="#8A8698", faint="#24212E", accent="#9970FF")

LANG = os.environ.get("VLANG", "th")
HERE = Path(__file__).resolve().parent
SHADER = Path(os.environ.get("SHADER", "JumpRift.shader"))
FRAMES = HERE.parent / "violet-blackhole" / "frames"
COLS, ROWS = 74, 22          # code window: fixed width (same font size everywhere), max rows before scrolling
STEP = 3.6                   # seconds a note stays up
SRC = SHADER.read_text(encoding="utf-8").splitlines()

# method: (first line, last line, [(lines to highlight, footage, thai, english), ...])  line numbers = the .shader file
METHODS = {
    "Hash22": (145, 149, [
        ("147-148", "noise2d", "เปลี่ยนตำแหน่ง cell ของ grid\nเป็นทิศสุ่ม ค่า -1 ถึง 1",
                               "Turns a grid cell into\na pseudo-random direction, -1 to 1."),
    ]),
    "Noise2D": (151, 160, [
        ("153-155", "noise2d", "แยก p เป็น cell (i) กับตำแหน่งใน cell (f)\nu คือเส้นโค้งที่ทำให้รอยต่อนุ่ม",
                               "Split p into the cell i and the position f.\nu is the smooth blend curve."),
        ("156-159", "noise2d", "dot ทิศสุ่มของ 4 มุมกับ f แล้ว lerp รวมกัน\nได้ gradient noise ที่ต่อเนื่อง",
                               "Dot each corner's direction with f,\nlerp the four: continuous gradient noise."),
    ]),
    "Fbm": (162, 173, [
        ("164-165", "fbm2d", "เริ่มจาก value 0 และ amp 0.5", "Start at value 0, amplitude 0.5."),
        ("166-171", "fbm2d", "4 octave: บวก noise, หมุน p ราว 37 องศา\nคูณ 2.04 แล้วลด amp ลงครึ่งหนึ่ง",
                             "Four octaves: add noise, turn p about 37 degrees,\nscale by 2.04, halve the amplitude."),
        ("172", "fbm2d", "ผลรวม = รายละเอียดหลายขนาดในค่าเดียว", "The sum: detail at several sizes in one value."),
    ]),
    "DiskRotation": (176, 182, [
        ("178-181", "disk", "tilt ของ disk: 0.10 rad รอบแกน X\nแล้ว 0.16 rad รอบแกน Z",
                            "The disk tilt: 0.10 rad around X,\nthen 0.16 rad around Z."),
    ]),
    "SampleDisk": (229, 311, [
        ("231-235", "disk", "นอกช่วง 1.42 rs ถึง _DiskRadius\nไม่มี disk คืนค่า 0",
                            "Outside 1.42 rs to _DiskRadius\nthere is no disk: return 0."),
        ("244-249", "disk", "disk หนาขึ้นที่ขอบนอก\nความสว่างจางตามความสูง y",
                            "The disk gets thicker outside;\nbrightness fades with height y."),
        ("252-254", "swirl2d", "มุมหมุนตามเวลา ด้านในหมุนมากกว่า\nได้ spiral แล้วหมุนพิกัดเป็น rotXZ",
                               "Angle turns with time, more inside:\na spiral. Coordinates become rotXZ."),
        ("265-267", "doppler", "doppler: ฝั่งที่วิ่งเข้าหา camera\nbeam สว่างขึ้นสูงสุดราว 1.8 เท่า",
                               "doppler: the side moving toward the camera,\nbeam up to about 1.8 times brighter."),
        ("277-281", "both2d", "Violet: warped radius แล้ววาด\nbroad (band หนา) กับ thread (เส้นบาง)",
                              "Violet: a warped radius, then\nbroad bands and thin threads."),
        ("282-283,288", "mask2d", "arcs หักเป็นช่วง lopsided หนักข้างเดียว\nรวมเป็น wispy กับ haze",
                                  "arcs breaks, lopsided weights one side;\ncombined with haze into wispy."),
        ("284-286", "heat", "heat ร้อนที่ใจกลาง thread ร้อนกว่า\nramp ม่วงเข้ม ม่วง เกือบขาว",
                            "heat: hotter inside, threads hotter.\nRamp: deep violet, violet, near white."),
        ("289", "mask2d", "ขอบนอกจาง และถูก noise ฉีก (_RimTear)", "The rim fades and noise tears it (_RimTear)."),
        ("309-310", "full_sq", "คูณทุกอย่างรวมกัน\nคืนสีและความทึบของ disk ที่จุดนี้",
                               "Everything multiplied together:\ncolour and opacity of the disk at this point."),
    ]),
    "Frag": (343, 479, [
        ("372-377", "full_sq", "ray ที่ไม่ผ่าน bounding sphere\nถูก clip ทิ้ง ไม่ต้อง raymarch",
                               "Rays that miss the bounding sphere\nare clipped: no raymarch at all."),
        ("379", "horizon", "rs = 0.64 คูณ activeScale\n(ตอนเปิดและปิด rift)", "rs = 0.64 times activeScale\n(while the rift opens and closes)."),
        ("394-402", "horizon", "raymarch สูงสุด 112 step\nเข้าใกล้กว่า rs = event horizon สีดำ",
                               "Up to 112 raymarch steps;\ncloser than rs is the black event horizon."),
        ("406-407", "ring", "ผ่านใกล้วง 1.48 rs แสงสะสม\nเป็น photon ring", "Passing near 1.48 rs builds up light:\nthe photon ring."),
        ("409-411,425-426", "lens", "ทุก step ทิศถูกดึงเข้าหาหลุม\nแรงตาม dot(h, h) หารด้วย r ยกกำลัง 5",
                                    "Every step bends the direction inward,\nby dot(h, h) over r to the 5th."),
        ("413-423", "jets", "Violet ใช้ jet ยาว\nสะสมแสงตามแกนของ disk คูณ 2.2",
                            "Violet uses long jets:\nlight along the disk axis, times 2.2."),
        ("429-443", "disk", "ทุกครั้งที่ ray ผ่านระนาบ disk\nเรียก SampleDisk แล้วลด transmittance",
                            "Each time the ray crosses the disk plane\nit calls SampleDisk and loses transmittance."),
        ("458-466", "chroma", "ray ที่หลุดออกไปอ่านพื้นหลังตามทิศที่ถูกดัด\nแยก R G B ด้วย _ChromaticShift",
                              "Rays that escape read the background\nwhere they now point, R G B split apart."),
        ("475", "full_sq", "รวม: พื้นหลัง x transmittance\n+ แสงจาก disk และ jets + photon ring",
                           "Sum: background times transmittance,\nplus disk and jet light, plus the ring."),
    ]),
}


def ranges(spec):
    out = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


@lru_cache(maxsize=None)
def method_code(name):
    a, b, _ = METHODS[name]
    return textwrap.dedent("\n".join(SRC[a - 1:b]))


# ---------------------------------------------------------------- footage (keeps playing, never freezes)
@lru_cache(maxsize=None)
def paths(name):
    return sorted((FRAMES / name).glob("*.jpg"))


@lru_cache(maxsize=4)
def alpha(w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    return (np.clip((1.0 - d) / 0.25, 0, 1) * 255).astype(np.uint8)


@lru_cache(maxsize=300)
def frame(name, i):
    rgb = np.asarray(Image.open(paths(name)[i]).convert("RGB"))
    return np.dstack([rgb, alpha(rgb.shape[1], rgb.shape[0])])


class Clip(ImageMobject):
    def __init__(self, name, height=3.6):
        self.clip, self.n = name, len(paths(name))
        self.fps = 60 if Image.open(paths(name)[0]).width > 500 else 15
        super().__init__(frame(name, 0))
        self.set_height(height)
        self.t, self.kp, self.op = 0.0, 1.0, 1.0
        self.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        self.add_updater(Clip._tick)

    @staticmethod
    def _tick(m, dt):
        m.t += dt
        i = int(m.t * m.fps)
        tail = min(m.n - 1, int(4 * m.fps))
        if i >= m.n:
            k = (i - m.n) % (2 * tail)
            i = m.n - 1 - (k if k < tail else 2 * tail - k)
        px = frame(m.clip, i)
        if m.op < 1:
            px = px.copy(); px[..., 3] = (px[..., 3] * m.op).astype(np.uint8)
        m.pixel_array = px
        k = 1 + 0.012 * m.t + 0.012 * np.sin(2 * np.pi * m.t / 9.0)
        m.scale(k / m.kp)
        m.kp = k


def fade(clip, to, run_time=0.6):
    a0 = clip.op

    def f(m, t):
        m.op = a0 + (to - a0) * smooth(t)
    return UpdateFromAlphaFunc(clip, f, run_time=run_time)


# ---------------------------------------------------------------- code window
CLIP_AT = LEFT * 4.65 + UP * 0.85


def view(name, hl_real=None):
    """Editor window for a whole method; scrolled so the highlight is in view when the method is long."""
    a, b, _ = METHODS[name]
    code = method_code(name)
    n_lines = b - a + 1
    hl = sorted(x - a + 1 for x in ranges(hl_real)) if hl_real else None
    lines = None
    if n_lines > ROWS:
        top = 1 if not hl else max(1, min(n_lines - ROWS + 1, (hl[0] + hl[-1]) // 2 - ROWS // 2))
        lines = f"{top}-{top + ROWS - 1}"
    m = CodeSnap(code, "hlsl", title=f"JumpRift.shader   {name}()", wrap=COLS, min_cols=COLS,
                 min_rows=min(n_lines, ROWS) if n_lines > ROWS else 0, numbers=a, hl=hl, lines=lines)
    m.set_width(8.7)
    if m.height > 7.3:
        m.set_height(7.3)
    return m.move_to(RIGHT * 2.35)


def note(text):
    m = T(text, fs=24 if LANG == "th" else 22, color=C["ink"])
    return fit(m, max_w=5.1).move_to(LEFT * 4.65 + DOWN * 2.45)


def explain(scene, name):
    steps = METHODS[name][2]
    clip = Clip(steps[0][1]).move_to(CLIP_AT)
    full = view(name)
    scene.add(clip)
    scene.play(FadeIn(full, shift=UP * 0.15), run_time=0.6, rate_func=ENTER)
    scene.wait(1.2)
    cur_code, cur_note = full, None
    for spec, footage, th, en in steps:
        new_code, n = view(name, spec), note(th if LANG == "th" else en)
        anims = [FadeIn(new_code), FadeOut(cur_code)]
        if cur_note:
            anims.append(FadeOut(cur_note, shift=UP * 0.1))
        if footage != clip.clip:
            new_clip = Clip(footage).move_to(CLIP_AT)
            new_clip.op = 0
            scene.add(new_clip)
            anims += [fade(clip, 0), fade(new_clip, 1)]
        scene.play(*anims, run_time=0.6)
        if footage != clip.clip:
            scene.remove(clip)
            clip = new_clip
        scene.play(FadeIn(n, shift=UP * 0.1), run_time=0.4, rate_func=ENTER)
        scene.wait(STEP)
        cur_code, cur_note = new_code, n
    end = view(name)
    scene.play(FadeOut(cur_note), FadeIn(end), FadeOut(cur_code), run_time=0.5)
    scene.wait(0.6)


# ---------------------------------------------------------------- scenes
class S00_Title(Scene):
    def construct(self):
        self.add(Clip("full", height=9))
        t = T("อ่านโค้ด Violet Black Hole" if LANG == "th" else "Reading the Violet Black Hole shader",
              "title", "BOLD").to_edge(DOWN, buff=1.1)
        s = Tracked("JumpRift.shader").next_to(t, DOWN, buff=0.25)
        self.play(arrive(t, s), run_time=0.8)
        self.wait(3.0)
        self.play(leave(t, s), run_time=0.4)
        self.wait(0.5)


class S01_Hash22(Scene):
    def construct(self):
        explain(self, "Hash22")


class S02_Noise2D(Scene):
    def construct(self):
        explain(self, "Noise2D")


class S03_Fbm(Scene):
    def construct(self):
        explain(self, "Fbm")


class S04_DiskRotation(Scene):
    def construct(self):
        explain(self, "DiskRotation")


class S05_SampleDisk(Scene):
    def construct(self):
        explain(self, "SampleDisk")


class S06_Frag(Scene):
    def construct(self):
        explain(self, "Frag")
