# Recipes (all assume `from mm import *` and `setup(...)`)
Recipes marked check were rendered while building this kit; the rest follow the Manim CE 0.22 API but are untested.

## check Moving tangent (templates/explainer.py builds the line by hand; the secant-group form below is untested)
```python
x = ValueTracker(0.5)
p = always_redraw(lambda: Dot(ax.c2p(x.get_value(), f(x.get_value())), radius=0.08, color=C["accent"]))
tan = always_redraw(lambda: ax.get_secant_slope_group(x.get_value(), Curve(ax, f), dx=0.001,
                                                       secant_line_length=3, secant_line_color=C["accent"])[-1])
self.add(p, tan)                       # add, don't FadeIn
self.play(x.animate.set_value(2.5), run_time=3, rate_func=EASE)
```

## Area under a curve (Riemann -> integral)
```python
c = Curve(ax, f)
for dx in (0.5, 0.25, 0.1):
    r = ax.get_riemann_rectangles(c, x_range=[0, 2], dx=dx, stroke_width=0.5, stroke_color=C["bg"],
                                  fill_opacity=0.9, color=[C["mute"], C["mute"]])
    self.play(Transform(rects, r) if dx != 0.5 else FadeIn(r), run_time=0.8, rate_func=EASE); rects = r
area = ax.get_area(c, x_range=[0, 2], color=C["accent"], opacity=0.85)
self.play(ReplacementTransform(rects, area), run_time=1, rate_func=EASE)
```

## check Sequence -> limit (see templates/mono-notebook.py)
Lollipops on `Axes0`, a `DashedLine` at the limit in `mute`, last term in `accent`, then `Num` counts to the limit.

## Transform one equation into the next
```python
a = Eq("(<i>a</i> + <i>b</i>)<sup>2</sup>")
b = Eq("<i>a</i><sup>2</sup> + 2<i>ab</i> + <i>b</i><sup>2</sup>")
self.play(TransformMatchingShapes(a, b), run_time=1.2, rate_func=EASE)
```
(With LaTeX installed and a LaTeX look wanted: `MathTex` + `TransformMatchingTex`, and use it for ALL maths in the video.)

## Highlight without gimmicks
```python
self.play(term.animate.set_color(C["accent"]), others.animate.set_opacity(0.35), run_time=0.4)
```

## Geometry proof beat
Draw shapes with `stroke_width=2, color=C["ink"]`, fill only the region being argued about (`accent`, opacity 0.85). Move pieces with `animate.move_to` / `rotate` (EASE), never fade-swap pieces.

## Vertical / square formats
`setup("ink", "9:16")`: stack graph above caption; hero numbers `scale(0.8)`. `1:1`: axes w=6, h=4.

## Shader / rendered footage inside Manim check (tested: videos/violet-blackhole)

- Render frames on the GPU with moderngl (`create_standalone_context`, a fullscreen triangle,
  uniforms per frame) into `frames/<clip>/NNNN.jpg`. Port HLSL row-major matrices as `transpose(mat3(...))`.
- `Clip(ImageMobject)`: load frames on demand (`lru_cache`), swap `pixel_array` in an updater from `dt`.
  Do NOT store the clip name in `self.name`: `Mobject.__init__` overwrites it with the class name.
- Add a soft alpha vignette so square clips have no hard edge on the ground.
- Freeze test:
  ```python
  import sys, numpy as np   # stdin = gray 428x240 rawvideo at the video fps
  a = np.frombuffer(sys.stdin.buffer.read(), np.uint8).reshape(-1, 240, 428).astype(np.float32)
  d = np.abs(np.diff(a, axis=0)).max(axis=(1, 2)); run = 0
  for i, s in enumerate(d < 3):
      run = run + 1 if s else 0
      if run == 8: print("frozen at", round(i / 15 - 0.5, 1))
  ```
