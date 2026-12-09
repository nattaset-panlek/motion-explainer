# Gotchas (found while testing this kit on Manim CE 0.22, Windows)

| Symptom | Cause | Fix |
|---|---|---|
| Point/tangent stuck at the origin, tangent invisible | A group containing the axes was animated in the same `play()` as `Create(ax)`; c2p collapsed | `Axes0().labels_group` holds labels only; never animate a parent and child together |
| `always_redraw` object doesn't move | It was introduced with `FadeIn`/`Create` | `self.add(obj)` |
| Empty boxes (tofu) instead of -> ′ √ φ | Font lacks the glyph | `Arrow0()`, ASCII `'`; check `sheet.jpg`; pick a font with the glyph (`setup(font="...")`) |
| `ValueError: Unknown tag 'B'` | Upper-casing markup | `T(..., "cap", markup=True)` upper-cases only text outside tags |
| `DecimalNumber` / `MathTex` crash | No LaTeX installed | `Num()` / `Eq()`; or install MiKTeX/TeX Live |
| Wrong colours in scene 3 when rendered alone | Relied on the previous scene's `flip()` | `use_theme(self, "paper")` at scene start |
| Tracked caps look sparse in mono | Monospace is already wide | handled by `setup()` (tracking reduced) |
| Thai text | Needs a font with Thai glyphs | `setup(font="Noto Sans Thai")` (install it) or `"Leelawadee UI"` on Windows |
| Huge console output | Manim progress bars | render.sh uses `--progress_bar none -v WARNING` |
| `Failed to encode ... 1921x1080` | odd pixel width from 854x9/4 | final sizes are an explicit table of even sizes |
| Thai shows as tofu boxes | Pango does not fall back to fonts registered from fonts/ | `T()` wraps Thai runs in `FALLBACK` ("Noto Sans Thai") automatically |
| Thai caption split into letters | `letter_spacing` breaks Thai clusters | caps skip tracking when the text has Thai |
| Clip shows the wrong frames / IndexError in a custom ImageMobject | `Mobject.__init__` sets `self.name` to the class name | store your own fields under other names (`self.clip`) |
| A scene "pauses" while the clip still plays | the clip reached its last frame | render a live tail (time keeps running), bounce inside it |
| Freeze while a dark clip is on screen | zoom speed hits 0 at a sine peak | add a linear term so the derivative stays > 0 |
| `FadeIn`/`.animate` on a playing clip: no fade, it pops or overlaps, frames freeze | the updater swaps `pixel_array` (drops alpha) and animations pause updaters | give the clip its own `op` applied in the updater; fade/move with `UpdateFromAlphaFunc` (`fade()`, `glide()` in videos/violet-blackhole/violet.py) |
