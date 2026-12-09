
# Minimal Motion & Infographic Style

Every element is *chosen*, not decorated. If a choice can't be justified in one sentence, cut it.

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

**No tool named? Default to the HTML sequence** (`design/references/html-sequence.md`):
footage from engines/scripts goes to `footage/`, the structure (text, code, timing, transitions) is one
`sequence.html` that plays, scrubs and records to mp4 (`tools/record.mjs`). Build and approve the structure with
placeholders first, drop footage in when it is rendered, edit the HTML to change anything.

## Fast path (do this, read more only if needed)

1. Write the one-sentence takeaway + <=5 real data points. Verify the maths.
2. Pick ONE preset:
   | Preset | Use for | Template |
   |---|---|---|
   | `mono` Mono Minimal | motion explainers, one big number, money/time stories | `templates/mono-minimal.html` |
   | `swiss` Editorial Swiss | posters, covers, quote cards, kinetic type | `templates/editorial-swiss.html` |
   | `clear` Clear Infographic | 3-4 stats, survey/report data, social cards | `templates/clear-infographic.html` |
   | `doc` Case Study | portfolios, project reports, multi-project documentation | `templates/case-study.html` (+ `references/case-study-system.md`) |
3. `node tools/new.mjs <preset> <out.html>` -> edit **only the `DATA` block** (don't rewrite the page; that's where the token savings are).
4. `node tools/slop-lint.mjs <out.html>` -> fix every FAIL, judge each WARN.
5. Motion/video: `bash tools/contact-sheet.sh <video>` and review the ONE sheet image, not single frames.

Run all `tools/` paths relative to this skill's folder.

## Anti-slop (always applies)

| Reject | Use instead |
|---|---|
| Purple/blue gradients, glass cards, neon glow | ground + ink + 1 accent, flat fills |
| Card grid with emoji/3D icon on each card | grid layout; icons only when meaningful, one style |
| Everything centred, same text size | scale jumps >=3:1, asymmetric, grid-snapped |
| Abstract blobs, sparkles, waves | one primitive (dot/line/circle) that IS the data |
| Same fade/bounce on everything | one motion verb per scene; morph between ideas |
| Walls of copy, 4+ fonts, 5+ colours | <=2 fonts, 3 colours, <=25 words per frame/block |
| Fake numbers, decorative charts | real data, chart type fits the data |
| Whoosh SFX + stock uplifting music | sparse ticks synced to motion; silence allowed |
| AI glyphs in text (em dash, en dash, right arrow (U+2192), middle dot, ellipsis char, curly quotes, unicode minus, check marks, emoji, invisible spaces (full list: references/ai-glyphs.md)) | plain ASCII, rewrite the sentence (lint FAILs, `references/ai-glyphs.md`) |
| Translated jargon ("รังสี" for ray) | keep the field's English term, translate the explanation |
| Captions + section labels repeating the voice-over | VO carries the words; screen shows values, labels, formulas |
| A shot that stops, then cuts | footage keeps moving to the last frame; crossfade every change |

## Code snapshot (tool)

Code shown in an infographic, slide or video: render it, don't screenshot an IDE.
`uv run --no-project -p 3.12 --with pygments --with pillow python <skill>/manim/style/codesnap.py file.js -o code.png -t mono --title file.js --hl 5-8`
Typing animation (transparent PNG sequence for AE/Premiere/Resolve): add `--type out_dir --fps 30 --cps 45 --by char|line`.
Keep `--min-cols` the same across snaps so every shot has the same font size; one function or idea per snap.
Themes: `mono` (dark, one accent, `--accent "#hex"`), `monokai`, `light`. `--hl` dims every other line, `--lines` crops,
`--wrap 80` wraps, `--bg "#hex"` adds a flat margin (default transparent). Output is a 2x PNG ready for AE/Premiere/Figma/HTML.

## Read only when the task needs it

- Full preset specs (colours, type, grounds): `references/presets.md`
- Infographic 14 do's & don'ts: `references/infographic-rules.md`
- Typography 5 principles: `references/typography-rules.md`
- Motion, story structure, easing, editing, audio, export: `references/motion-rules.md`
- Tool platforms (AE, Figma, Remotion, CapCut/Premiere) recipes: `references/tool-recipes.md`
- Case-study / portfolio documentation system: `references/case-study-system.md`
- Worked example: `examples/compound-interest.html`

## Rules of thumb (no need to open references for these)

- 4 type sizes max: hero / title / body 16-17px / caption 13px.
- One margin value for the whole piece; related items tight, groups far apart.
- Ease: `cubic-bezier(.65,0,.35,1)` in-out, `cubic-bezier(.16,1,.3,1)` enter. Stagger 40-80 ms. Never bounce text.
- Caption hold >= wordsx0.3 s + 0.5 s. One idea per 3-5 s.
- Sample data must be labelled once as sample. Only licensed images.
