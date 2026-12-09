# Style: why it looks like this

## The default-Manim / AI-slop tells we remove
| Tell (as in many generated Manim videos) | Instead |
|---|---|
| Gradient title (blue->purple) centred at top, `Write()` | Left- or centre-anchored title in one weight; arrives with `arrive()`; often no title at all, start with the dot |
| Rainbow stock colours: BLUE / GREEN / YELLOW / PURPLE per item | ink + mute + one accent; accent marks the one thing that matters now |
| Coloured rounded boxes with icons ("Plan -> Code -> Render") | Space and alignment; a thin rule if you must separate |
| Computer Modern (LaTeX) mixed with a sans UI font | One font for words *and* maths (`Eq()`), or LaTeX for everything |
| Faint decorative symbols floating in the background (∑ ∫ Δ) | Empty ground. Negative space is the style |
| `Indicate`, `Flash`, `Circumscribe` to point at things | Recolour to accent, or move the thing |
| Every object fades in the same way, at once | Stagger; one motion verb per scene |

## Palette roles
- `bg` ground / `ink` everything by default / `mute` axes, labels, secondary text / `faint` grids/guides / `accent` the focus (<=1 per scene, <=3 frames on screen at once).
- Themes: `ink` (dark), `paper` (light), `mono` (monospace font, colours free). Any colour can be overridden in `setup()`.
- Keep contrast: ink vs bg >= 7:1; mute vs bg >= 3:1.

## Type
- Four sizes: hero 96 / title 44 / body 28 / cap 18 (at 16:9).
- Caps captions are small, tracked, and sit low; never over the graph.
- `mono` theme: monospace everything; tracking reduced automatically.

## Motion
- Beats: Hook (one dot, 2-3 s) -> Question (one caption) -> Mechanism (the moving part: tracker, morph) -> Payoff (big number / rule, flip to the other ground).
- `EASE` for moves, `ENTER` for arrivals, `EXIT` for departures. Stagger 0.06 s.
- Continuity: the dot from the hook becomes the point on the curve; the last point is where the `flip()` circle grows from.
- Hold = wordsx0.3 + 0.5 s (`hold()`).
- Numbers count (`Num`), curves draw (`Create`), text never `Write`s letter by letter unless it's the hero.

## Composition
- One idea per frame. Axes <= 60% of the frame; labels only where they're read.
- Leave 0.8 units margin; captions at y ~ -3.3.
- Graph numbers: label only the values the story mentions.

## Footage and continuity (from the Violet Black Hole video)

- **Nothing on screen ever stops.** A clip that finishes its build-up keeps running (render the
  build-up plus a live tail where time still advances; loop or bounce inside the tail). A diagram
  gets travelling dots along its curves (`travellers()`), a pulse, or a slow camera. Check with the
  freeze test below, not by eye.
- **Every clip has a slow camera.** Breathing zoom that never reaches zero speed
  (`k = 1 + 0.012*t + 0.012*sin(2*pi*t/9)`); 2D patterns also turn slowly.
- **Scene changes are crossfades** (`render.sh --xfade 0.6`). End each scene with its footage
  alone on screen for ~0.6 s, and start the next one with its footage already there: the
  crossfade is the transition. Inside a scene, swap footage with simultaneous FadeOut/FadeIn.
- **Loops are seamless**: render the clip `XFADE` seconds longer and blend that tail into the start.
- **With a voice-over: no captions, no `00 / section` headers.** Show formulas, values and labels only.
- Freeze test (any frame-to-frame change under 3/255 for 0.5 s is a freeze):
  `ffmpeg -i video.mp4 -vf scale=428:240,format=gray -f rawvideo - | python freeze.py`
  (see the snippet in `recipes.md`).
