# Tool recipes (per platform)

## After Effects (Mono Minimal motion)
- Comp 1920x1080, 30 fps. Two solids: `#1A1A1A`, `#F7F7F7`. Font: Inter Tight / Montserrat.
- Hero dot: Ellipse shape 14 px, Scale 0->100 over 18 f, keyframe velocity: Easy Ease, influence 80%.
- Dot -> chart: duplicate dot, Position offset per copy with expression
  `index*60` stagger via `valueAtTime(time - (index-1)*0.05)`; lines = Trim Paths End 0->100%.
- Scene flip: circle mask Expansion 0->2000 px (ease in-out 20 f) revealing the light solid.
- Tracked caption: Text Animator -> Tracking Amount 600->120 over 24 f + Opacity per character.
- Count-up: Slider Control + `Math.round(effect("Slider Control")("Slider")).toLocaleString()`.
- Render: H.264, 1080p, 12-16 Mbps; review with `tools/contact-sheet.sh`.

## Figma (static infographic / poster)
- Frame 1080x1080 (IG) or 1080x1350 (portrait). Layout grid: 6 columns, margin = gutter.
- Create colour styles: ground / ink / accent only. Text styles: hero / title / body / caption.
- Swiss: oversized glyph, then Outline Text -> Boolean subtract for negative-space shapes.
- Export PNG @2x; check contrast with a plugin.

## Remotion / GSAP (code motion)
- Reuse `templates/tokens.css` values. GSAP: `ease:"power3.inOut"` ~ ease-io, `"expo.out"` ~ ease-out.
- Timeline per scene; one verb per scene; `stagger:0.06`.
- Remotion: 30 fps, `spring({damping:200})` for no-overshoot moves; `interpolate` for count-ups.

## CapCut / Premiere (editing)
- Cut on the motion beat (dot hit = cut point). J/L cuts under VO.
- Music bed -18 LUFS, duck -12 dB under VO; tick SFX at each dot hit only.
- Captions: plain sans, ALL CAPS small, centred under the graphic, never over the hero shape. 5% safe area.
- No stock transitions; use the morph/wipe from the motion design, or a straight cut.
