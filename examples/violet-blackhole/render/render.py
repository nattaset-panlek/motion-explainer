"""
Render every clip of the video from violet.frag on the GPU (moderngl, offscreen).
Usage: uv run --no-project -p 3.12 --with moderngl --with numpy --with pillow python -I render.py [--final] [clip ...]
Writes frames/<clip>/0000.png ... Each clip = a function of time returning shader uniforms.
"""
import math, sys
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "frames"
FINAL = "--final" in sys.argv
FPS = 60 if FINAL else 15
XFADE = 0.8                                   # seconds of crossfade that make loop clips seamless
SCALE = 2 if FINAL else 1
LOOP = 2 * math.pi / 1.1                      # one full turn of the disk at _SpinSpeed 1.1
TAIL = 8.0                                    # extra seconds after a build-up: time keeps running, nothing freezes

FULL = dict(uView=0, uPattern=0, uOct=4, uHorizon=1, uLens=1, uChroma=0.018, uRing=1, uDisk=1, uGas=1, uHeat=1,
            uDoppler=1, uJets=1, uSwirl=2.8, uSpin=1.1, uWobble=1, uJagged=1, uBands=1, uThreads=1, uArcs=1, uLop=1,
            uTear=1, uHaze=1, uZoom=0.55, uRo=(0.0, 6.5, 22.0))
OFF = dict(FULL, uLens=0, uChroma=0, uRing=0, uDisk=0, uGas=0, uHeat=0, uDoppler=0, uJets=0)
PAT = dict(FULL, uView=1, uZoom=1.0)


def ramp(t, a, b):
    return min(1.0, max(0.0, (t - a) / max(b - a, 1e-6)))


def ease(x):
    return x * x * (3 - 2 * x)


def drift(u, t):
    """Slow camera orbit, periodic in LOOP, so every 3D clip keeps moving (and loops stay seamless)."""
    if u.get("uView", 0) != 0:
        return dict(u, uSpin=u.get("uSpin") or 0.3)      # 2D patterns: always turn a little
    w = 2 * math.pi * t / LOOP
    a = 0.10 * math.sin(w)
    x, y, z = u.get("uRo", FULL["uRo"])
    r = math.hypot(x, z)
    return dict(u, uRo=(r * math.sin(a), y + 0.5 * math.sin(2 * w), r * math.cos(a)))


# name: (duration s, (w, h) at preview scale, f(t) -> uniforms)
CLIPS = {
    "full":      (LOOP, (640, 360), lambda t: dict(FULL, uZoom=0.5)),
    "full_sq":   (LOOP, (360, 360), lambda t: FULL),
    "horizon":   (4.0, (360, 360), lambda t: OFF),
    "lens":      (5.0, (360, 360), lambda t: dict(OFF, uLens=ease(ramp(t, 0.3, 3.0)))),
    "chroma":    (4.0, (360, 360), lambda t: dict(OFF, uLens=1, uChroma=0.05 * ease(ramp(t, 0.3, 2.5)))),
    "ring":      (4.0, (360, 360), lambda t: dict(OFF, uLens=1, uChroma=0.018, uRing=ease(ramp(t, 0.3, 2.0)))),
    "disk":      (LOOP, (360, 360), lambda t: dict(OFF, uLens=1, uChroma=0.018, uRing=1, uDisk=1, uSwirl=0)),
    "swirl2d":   (5.0, (360, 360), lambda t: dict(PAT, uPattern=7, uSpin=0, uSwirl=2.8 * ease(ramp(t, 0.5, 4.0)))),
    "noise2d":   (3.0, (360, 360), lambda t: dict(PAT, uPattern=0, uSpin=0)),
    "fbm2d":     (5.0, (360, 360), lambda t: dict(PAT, uPattern=1, uSpin=0, uOct=1 + min(3, int(t / 1.1)))),
    "warp2d":    (6.0, (360, 360), lambda t: dict(PAT, uPattern=2, uSpin=0, uSwirl=0,
                                                   uWobble=ease(ramp(t, 0.5, 2.5)), uJagged=ease(ramp(t, 3.0, 5.0)))),
    "bands2d":   (LOOP, (360, 360), lambda t: dict(PAT, uPattern=3)),
    "threads2d": (LOOP, (360, 360), lambda t: dict(PAT, uPattern=4)),
    "both2d":    (LOOP, (360, 360), lambda t: dict(PAT, uPattern=5, uHaze=0, uArcs=0, uLop=0, uTear=0)),
    "mask2d":    (8.0, (360, 360), lambda t: dict(PAT, uPattern=5, uArcs=ease(ramp(t, 0.5, 1.8)), uLop=ease(ramp(t, 2.3, 3.6)),
                                                  uTear=ease(ramp(t, 4.1, 5.4)), uHaze=ease(ramp(t, 5.9, 7.2)))),
    "heat":      (5.0, (360, 360), lambda t: dict(FULL, uDoppler=0, uJets=0, uHeat=ease(ramp(t, 0.5, 3.5)))),
    "doppler":   (5.0, (360, 360), lambda t: dict(FULL, uJets=0, uDoppler=ease(ramp(t, 0.5, 3.0)))),
    "jets":      (5.0, (360, 360), lambda t: dict(FULL, uJets=ease(ramp(t, 0.3, 4.0)))),
    # the build-up for the final sum: each piece joins every 1.2 s
    "build":     (9.0, (360, 360), lambda t: dict(OFF, uLens=ease(ramp(t, 0.6, 1.4)), uChroma=0.018 * ramp(t, 0.6, 1.4),
                                                  uRing=ease(ramp(t, 1.8, 2.6)), uDisk=ease(ramp(t, 3.0, 3.8)),
                                                  uGas=ease(ramp(t, 4.2, 5.0)), uHeat=ease(ramp(t, 5.4, 6.2)),
                                                  uDoppler=ease(ramp(t, 5.4, 6.2)), uJets=ease(ramp(t, 6.6, 7.8)))),
}


def background(w, h, seed=7):
    """Stand-in for Unity's opaque texture: faint grid + stars, so the bending is visible."""
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 3), np.float32)
    img[:] = (0.043, 0.039, 0.063)
    step = max(16, h // 12)
    img[::step, :, :] = (0.11, 0.10, 0.15)
    img[:, ::step, :] = (0.11, 0.10, 0.15)
    n = w * h // 220
    ys, xs = rng.integers(0, h, n), rng.integers(0, w, n)
    b = rng.random(n) ** 3 * 0.9 + 0.1
    for y, x, v in zip(ys, xs, b):
        img[y, x] = (v, v, v * 1.05)
        if v > 0.7 and 0 < x < w - 1 and 0 < y < h - 1:
            img[y - 1:y + 2, x] = img[y, x - 1:x + 2] = (v * 0.5,) * 3
    return np.clip(img, 0, 1)


def main():
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    ctx = moderngl.create_standalone_context()
    prog = ctx.program(
        vertex_shader="#version 330\nin vec2 p; void main(){ gl_Position = vec4(p, 0, 1); }",
        fragment_shader=(HERE / "violet.frag").read_text())
    vbo = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4"))
    vao = ctx.vertex_array(prog, [(vbo, "2f", "p")])
    for name, (dur, (w, h), f) in CLIPS.items():
        if only and name not in only:
            continue
        w, h = w * SCALE, h * SCALE
        bg = background(w, h)
        tex = ctx.texture((w, h), 3, (bg[::-1] * 255).astype("u1").tobytes())
        tex.use(0)
        fbo = ctx.simple_framebuffer((w, h))
        fbo.use()
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        for old in list(d.glob("*.png")) + list(d.glob("*.jpg")):
            old.unlink()
        is_loop = abs(dur - LOOP) < 1e-6
        n = max(1, round((dur if is_loop else dur + TAIL) * FPS))
        nx = round(XFADE * FPS) if is_loop else 0
        imgs = []
        for i in range(n + nx):
            t = i / FPS
            u = drift(f(t), t)
            for k, v in u.items():
                if k in prog:
                    prog[k].value = tuple(v) if isinstance(v, tuple) else float(v)
            prog["uRes"].value = (w, h)
            prog["uTime"].value = t
            prog["uBg"].value = 0
            fbo.clear()
            vao.render()
            imgs.append(np.frombuffer(fbo.read(components=3), np.uint8).reshape(h, w, 3)[::-1].astype(np.float32))
        # Seamless loop: the first k frames blend from the frames just after the end (n..n+k) into the start,
        # so frame n-1 -> frame 0 continues the motion instead of jumping.
        for i in range(nx):
            a = (i + 0.5) / nx
            a = a * a * (3 - 2 * a)
            imgs[i] = imgs[n + i] * (1 - a) + imgs[i] * a
        for i in range(n):
            Image.fromarray(np.clip(imgs[i], 0, 255).astype(np.uint8)).save(d / f"{i:04d}.jpg", quality=92)
        print(f"{name}: {n} frames {w}x{h}{' (loop, crossfaded)' if nx else ''}")


if __name__ == "__main__":
    main()
