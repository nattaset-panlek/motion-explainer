# HTML sequence: the default editor when no tool is named

Use this when the user did not name an app (After Effects, Premiere, Resolve, Remotion...) for the edit.
It is much faster to iterate than rendering Manim or an NLE: edit text, open the page, scrub, done.

## Split the work in two tracks

| Track | What | Made with | Output |
|---|---|---|---|
| Footage | anything that needs an engine: shaders, 3D, simulations, Manim maths | its own script/engine (moderngl, Unity, Blender, Manim) | `footage/<name>.mp4` (or `.png` still) |
| Structure | layout, text, code, notes, timing, transitions | one `sequence.html` | the edit project itself |

The structure is built and approved first. Every footage slot shows a labelled placeholder
(`FOOTAGE: horizon`) until the file exists. Render footage in parallel; when a file lands in `footage/`, reload
the page and it is in. Edits later = edit the HTML, not a re-render of everything.

## Project layout

```
project/
  sequence.html      copy of templates/sequence.html
  footage/           engine renders, one file per slot (data-src)
  out.mp4            recorded result
```

## Authoring (templates/sequence.html)

- One `<section class="scene" data-dur="9">` per scene. Scenes crossfade (`XF`, default 0.5 s).
- Each element: `class="el"`, `data-in` / `data-out` in seconds inside the scene, `data-a` = fade | rise | left | scale.
- Footage: `<div class="slot el" data-src="footage/horizon.mp4" data-label="horizon" style="left;top;width;height">`.
  Video time follows the timeline and loops, so footage never freezes.
- Code: `<pre class="code">` with `<span class="hl">` for the lines in use and `<span class="dim">` for the rest.
  Show the whole method, highlight only what runs.
- The big preview/title header is always UPPERCASE, with wide letter spacing, and only fades in (no slide up).
- Code window is centred vertically in the area above the note band (same centre as the footage).
- Code + footage on one screen: footage left, code right, note bottom centre in a fixed band, max 2 lines,
  font 18px (16px if it does not fit), one line when short, 2 lines only when long (fit script in `manim/examples/code-explainer/shell.html`).
- Stage is fixed 1920x1080 px; position with px. Tokens (colours, fonts) live in `:root` only.
- Everything on screen is a pure function of time `t`, so it can be scrubbed and recorded frame-exact.

## Preview and edit

- Open over a local server (file:// may block video): `python -m http.server` in the project, then the page.
- Space = play, arrows = 1 frame, shift+arrows = 1 s, buttons = jump to scene.
- Deep links: `?t=12.5`, `?scene=3`.

## Record

```
npx -y -p playwright-core node <skill>/design/tools/record.mjs project/sequence.html out.mp4 --fps 60
```

Uses the installed Chrome/Edge, seeks every frame and waits for video frames, pipes PNG to ffmpeg.
Preview fast with `--fps 15 --w 960 --h 540`, or a range with `--from 10 --to 20`.
If the user's tool is an NLE after all, record only the structure track and hand both tracks over.

Rules from SKILL.md still apply: no subtitles/headers unless asked, English technical terms, no AI glyphs
(`references/ai-glyphs.md`), transitions between footage, footage never frozen.
