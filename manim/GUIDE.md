
# Manim Minimal

Every scene is one idea; every object is earned. A dot becomes the data; the data becomes the answer.
Workflow ideas (one class per scene, timing discipline, frame review) adapted from Yusuke710/manim-skill (MIT); the visual system is new.

## Step 0: ask for the tool first (before any work)

Ask the user, in one message, and wait for the answer:
1. **Which tool will assemble and render the final video?** (After Effects, Premiere, DaVinci Resolve, CapCut, Figma/Rive, Remotion, or "you render it")
2. **What do they need from you?** (footage / sources only, a full edit project, or a finished file)
3. Output spec if it matters: resolution, fps, alpha (transparent) or not.

Then split the work:
- **You make sources with tools/scripts**: shader or Manim footage, PNG/JPG sequences or ProRes 4444 / PNG-in-MOV with alpha,
  stills, SVG, data, and a timed script (`script.md`: scene, start to end seconds, on screen, VO line).
- **The user renders and edits** in their tool. Give them an import guide: file list, in/out points per scene,
  transitions (e.g. crossfade 0.6 s), and which layers loop.
- Do not run full final renders unless the user asks for them. Preview only what you need to check (low res, one frame sheet).
- Pick only the matching recipe in `references/tool-recipes.md` (infographic skill) or the source pipeline below; don't load the rest.

**No tool named? Default to the HTML sequence** (`design/references/html-sequence.md`; Manim only makes the maths footage):
footage from engines/scripts goes to `footage/`, the structure (text, code, timing, transitions) is one
`sequence.html` that plays, scrubs and records to mp4 (`tools/record.mjs`). Build and approve the structure with
placeholders first, drop footage in when it is rendered, edit the HTML to change anything.

## Fast path

1. Write the one-line takeaway and 3-5 beats: **Hook -> Question -> Mechanism -> Payoff**. Verify the maths.
2. Copy a template next to the user's work (not into this skill folder):
   | Template | Look | Use for |
   |---|---|---|
   | `templates/explainer.py` | `ink` (dark) -> `paper` flip, sans | calculus, functions, geometry, proofs |
   | `templates/mono-notebook.py` | `mono`, monospace font, your colours | sequences, algorithms, code-adjacent maths, numbers |
3. Edit the maths and copy; keep the scene structure. Colours and font go only in `setup(...)`:
   `setup("mono", accent="#FFB000")` / `setup("ink", accent="#2F6BFF")` / `setup("paper", font="mono")`
4. `bash <skill>/tools/render.sh <script.py>` (lints, renders every scene in order, concats `video.mp4`, writes `sheet.jpg`).
5. **Read `sheet.jpg` (one image, 15 frames)**, not the video, to review. Fix, re-render only changed scenes: `render.sh script.py S2_Tangent`.
6. Final: `render.sh script.py --final --xfade 0.6` (1080p at the fps from `setup(fps=)`; crossfades between scenes).

## Style kit (`style/mm.py`, `from mm import *`)

| Need | Use | Not |
|---|---|---|
| text | `T(s, "hero"|"title"|"body"|"cap")`, `Tracked(s)` | `Text(..., font=...)`, `Tex` prose |
| maths | `Eq("<i>f</i>(<i>x</i>) = <i>x</i><sup>2</sup>")` (no LaTeX needed, same font) | `MathTex` (Computer Modern clashes) unless LaTeX look is the point |
| colour | `C["ink"]`, `C["mute"]`, `C["faint"]`, `C["accent"]` (accent <= 1 thing per scene) | `BLUE`, `YELLOW`, gradients |
| axes | `Axes0(...)`, `Curve(ax, f, accent=)`, `Lollipops(...)` | default Axes with tips + number labels everywhere |
| numbers | `Num(tracker, fmt, prefix=)` count-up | `DecimalNumber` (needs LaTeX) |
| code | `CodeSnap(code, "js", height=5, title="a.js", hl=[3, 4])` editor window, follows the palette | Manim `Code` (default look), screenshots |
| typing code | `TypeCode(code, "hlsl", cps=50, wrap=58, min_cols=58)`: types itself with a caret, `.duration` = seconds; same `min_cols` in every scene = same font size | `AddLetterByLetter` on `Code` |
| arrows | `Arrow0()`, or code syntax | arrow glyph U+2192 (AI tell, and missing in many fonts) |
| moves | `arrive(...)`, `leave(...)`, `caption(scene, s)` (only without VO), `fit(m)`, `flip(scene, origin)`, `use_theme(scene, name)`, `hold(scene, words)` | `Write` on everything, `Indicate/Flash/Wiggle`, boxes |
| timing | `EASE`, `ENTER`, `EXIT`, `BEAT=0.6`, `STAGGER` | default linear/smooth on everything |

## Sources for the user's editor (when they render themselves)

- One scene = one file: `render.sh script.py S3_Horizon` (preview) or `--final`; files land in `media/videos/<script>/<res>/`.
  Hand over the per-scene MP4s, not the concatenated `video.mp4`, so they can cut and crossfade in their tool.
- Transparent overlays (formulas, labels only): `manim -t --format mov` (alpha), place over the footage in the editor.
- Shader/GPU footage: a standalone renderer writing an image sequence (`frames/<clip>/0000.jpg`, see `recipes.md`);
  the editor imports it as a sequence at the given fps. Loops already crossfaded, build-ups have a live tail.
- Give `script.md` (timed VO) + a short import table (file, start, length, loop yes/no, transition).

## Explaining code (Manim concepts + code walkthrough in one video)

Everything above still applies: Manim explains the idea (diagrams, maths, footage). When the video also has to
read the real source, add a code walkthrough and cut both together:

1. **Manim scenes = concept footage.** Render each concept scene as its own clip (`render.sh`, one mp4 per Scene).
2. **Code = one method per scene.** Cut the whole method from the real file (real line numbers in a gutter),
   never a fragment. Light up only the lines in use, one group at a time, with a short note and matching footage.
   Long methods scroll with the highlight. Never type code character by character.
   **Layout when code and footage share the screen:** footage left, code right, the note in a band at the
   bottom, centred, one line when short (2 lines only when long), standard font size 18px (down to 16px only if it does not fit; px on the
   1920x1080 stage). Keep the code window above the band.
3. **Story order:** concept scene(s) first, then the method that does it in code
   (e.g. `S8_Noise` then `Hash22`, `Noise2D`, `Fbm`).
4. **Where to assemble:**
   - No editor named: the HTML sequence (`design/references/html-sequence.md`).
     Manim clips go in `footage/manim/<Scene>.mp4` as full-frame slots, code windows are HTML, the order is one
     list. Worked example: `examples/code-explainer/build_html.py` + `shell.html`.
   - All in Manim: `CodeSnap(code, "hlsl", numbers=first_line, hl=[...], lines="a-b", min_cols=...)`
     crossfaded per step (`examples/code-explainer/explain_manim.py`).
   - User's editor: hand over the Manim clips plus code stills from `style/codesnap.py` (one PNG per step).
5. Keep the method data in one place so every route reads it:
   `METHODS = {"Name": (first_line, last_line, [("lines", "footage", "th note", "en note"), ...])}`.

## Non-negotiables (video)

- On-screen text has no AI glyphs (em dash, en dash, right arrow, middle dot, ellipsis char, curly quotes, unicode minus, check marks, emoji, invisible spaces): lint FAILs. Full list: `references/ai-glyphs.md`. Same rule for files written for the user (skills, docs, scripts).
- The big preview/title header is always UPPERCASE, with wide letter spacing, and only fades in (no slide up).
- Code window is centred vertically in the area above the note band (same centre as the footage).
- Keep technical terms in English inside Thai text (ray, pixel, lensing...). Formulas in the source's own code syntax.
- With a voice-over: no captions, no section headers. Write the VO script with per-scene seconds (`script.md`).
- Nothing freezes: clips keep running, diagrams keep moving, every scene change is a crossfade. Run the freeze test (`references/style.md`).
- Thai text works out of the box (`FALLBACK` = Noto Sans Thai, fonts in `fonts/`); `fit()` keeps any group inside the frame.

## Rules that bite (read `references/gotchas.md` for the full list)

- `always_redraw` objects: `self.add()` them; don't `FadeIn`/`Create` them.
- Never animate a group that contains a mobject you're animating in the same `play()`.
- Use ASCII `'` for prime and `Arrow0()` for arrows; check `sheet.jpg` for tofu boxes.
- `flip()` swaps the palette for the rest of that scene only; start the next scene with `use_theme(self, "paper")`.

## More (open only when needed)

- Look & motion rules, story beats, anti-slop table: `references/style.md`
- Recipes (tangent, area under curve, sequence -> limit, transform equation, 3D-free tricks): `references/recipes.md`
- Gotchas + fixes found while testing: `references/gotchas.md`
- Code snapshot as a source image (PNG, transparent outside the window) for any editor:
  `uv run --no-project -p 3.12 --with pygments --with pillow python style/codesnap.py file.js -t mono|monokai|light --title file.js --hl 5-8 --lines 1-20 --wrap 80`
- Typing animation for any editor (transparent PNG sequence):
  `... codesnap.py file.hlsl --type out_dir --fps 30 --cps 45 --by char|line --line-pause 0.12 --hold 1.5 --min-cols 58`
  Example project: `videos/shader-code-typing/` (one snippet per scene, real code next to its footage).
- AI glyphs and AI-sounding words to keep off screen: `references/ai-glyphs.md`
- Lint rules and exceptions: `tools/style_lint.py` (`# mm-lint: allow=box (reason)`)
