# Use case: Violet Black Hole shader explainer

A real project made with this skill: a video that explains a Unity black hole shader (`JumpRift.shader`, look 02
"Violet"), first the ideas with Manim, then the code itself, method by method. Thai and English versions.

![contact sheet](sheet.jpg)

## Pipeline (what each file does)

| Step | File | Skill part |
|---|---|---|
| 1. Port the HLSL shader to GLSL with switches per effect (horizon, lensing, disk, gas, jets) | `render/violet.frag` | footage track |
| 2. Render each effect on its own as a frame sequence on the GPU (moderngl) | `render/render.py` | footage track |
| 3. Concept scenes in Manim with the `mm` style kit (ray, horizon, bend, ring, plane, swirl, noise, warp, lines, mask, heat, doppler, jets, sum) | `violet.py` | `manim/` |
| 4. Script and timing per scene (Thai VO) | `script.md`, `timeline.md` | planning |
| 5. Code walkthrough data: per method, line range, highlight groups, footage, TH/EN note | `explain.py` (`METHODS`) | `manim/` code explainer |
| 6. Assemble: Manim clips + code windows in one HTML sequence, scrub, edit, record | `sequence/build.py`, `shell.html`, `sequence.th.html`, `sequence.en.html` | `design/` HTML sequence |

Story order: concept scene(s) first, then the method that does it (`S8_Noise` then `Hash22`, `Noise2D`, `Fbm`;
the disk scenes then `SampleDisk`; the ray scenes then `Frag`).

## Rebuild

Not in the repo (large or not ours to publish): the source `JumpRift.shader`, rendered frames and mp4s.
Put `JumpRift.shader` here, then:

```
uv run --no-project -p 3.12 --with moderngl --with pillow --with numpy python render/render.py   # frames/
bash ../../manim/tools/render.sh violet.py out --final                                            # Manim clips
uv run --no-project -p 3.12 --with pygments python sequence/build.py                              # sequence.*.html
npx -y -p playwright-core node ../../design/tools/record.mjs sequence/sequence.th.html th.mp4 --fps 60
```

Copy the Manim clips to `sequence/footage/manim/<Scene>.mp4` and the effect loops to `sequence/footage/<name>.mp4`
before recording. Missing footage shows as a labelled placeholder, so the structure can be checked first.

## Decisions worth copying

- No subtitles, no section headers; technical terms in English inside Thai.
- Whole methods with real line numbers; only the lines in use light up.
- Footage left, code right (centred vertically), note bottom centre 18px, one line when short.
- Preview title UPPERCASE, wide letter spacing, fade in only.
- Footage never freezes (loops play forward then back), crossfade between scenes.
