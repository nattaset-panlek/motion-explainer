---
name: motion-explainer
description: Make designed, not-AI-looking infographics, posters, motion graphics and explainer videos, including maths animations with Manim and code walkthrough videos (real source, one method at a time, highlighted lines, matching footage). Everything is built in (style kit, fonts, render and record tools, HTML sequence editor, code snapshot tool). Use for infographics, data explainers, kinetic typography, motion graphics, explainer video edits, Manim / 3Blue1Brown-style videos, shader or code explainers, or when output looks generic.
---

# Motion Explainer

One self-contained skill. Two built-in engines share one style and one set of rules:

| Part | Folder | Use for | Read |
|---|---|---|---|
| Design + motion | `design/` | infographics, posters, carousels, HTML/SVG motion, **HTML sequence** (the default video editor), recording to mp4 | `design/GUIDE.md` |
| Manim | `manim/` | maths and concept footage, Manim style kit `mm.py`, `render.sh`, code snapshots (`codesnap.py`, `CodeSnap`), code explainer example | `manim/GUIDE.md` |

Paths inside each GUIDE are relative to that folder (e.g. `references/x.md` in `manim/GUIDE.md` = `manim/references/x.md`).
Nothing outside this folder is needed. Runtimes are fetched on demand: Python via `uv` (`--with manim --with pygments`),
Node via `npx -y -p playwright-core` for recording, plus ffmpeg on PATH. Fonts ship in `manim/fonts/`.

## Step 0: ask for the tool first (before any work)

Ask once, then wait: which tool assembles the final video (After Effects, Premiere, Resolve, CapCut, Remotion, or "you do it"),
what they need from you (sources only, edit project, finished file), and output spec (resolution, fps, alpha).
You make sources with tools/scripts; the user renders unless they ask you to.

**No tool named: the HTML sequence** (`design/references/html-sequence.md`): engine footage (shader, Manim) goes in
`footage/`, structure (text, code, timing, transitions) is one `sequence.html` that plays, scrubs and records
(`design/tools/record.mjs`). Build the structure with placeholders first, drop footage in later, edit HTML to change.

## Code explainer videos

Full real project as a use case: `examples/violet-blackhole/` (shader footage, Manim concepts, code walkthrough, HTML sequence, TH/EN).

Concept scenes (Manim) first, then the method that does it. Show whole methods from the real file with real line
numbers, highlight only the lines in use, one group at a time. Full rules and layout: `manim/GUIDE.md` section
"Explaining code". Worked example: `manim/examples/code-explainer/` (`build_html.py`, `shell.html`, `explain_manim.py`).

## Rules that always apply

- No AI glyphs anywhere, on screen or in files (em/en dash, arrows, middle dot, ellipsis char, curly quotes, unicode minus,
  check marks, math glyphs, emoji, invisible spaces). List: `design/references/ai-glyphs.md`. Lint: `design/tools/slop-lint.mjs`, `manim/tools/render.sh`.
- No subtitles or section headers unless asked. Technical terms stay in English inside Thai text.
- Big preview/title header: UPPERCASE, wide letter spacing, fade in only.
- Notes beside code: bottom centre, 18px (16px if needed), one line when short, 2 lines only when long.
- Transitions between footage; footage never freezes.
