# AI glyphs and AI-sounding words (on-screen text)

Viewers read these as "a model wrote this". Keep them out of anything that ends up on screen.
Checked by `tools/style_lint.py` (rule `glyph`, FAIL). Docstrings and comments are not checked.

## Characters: use the plain version

| Avoid | Name | Use instead |
|---|---|---|
| `—` U+2014, `–` U+2013 | em / en dash | a new line, a comma, or `to` for ranges (`0 to 1`) |
| `…` U+2026 | ellipsis | `...` only in code, else rewrite |
| `“ ” ‘ ’` | curly quotes | `"` `'` |
| `−` U+2212 | unicode minus | `-` |
| `→ ← ↔ ↳` | arrows | code syntax (`return`, `=`), the word `to`, or a drawn `Arrow0()` |
| `✓ ✗` | check / ballot | colour or position, not a mark |
| `• ·` | bullet / middle dot | two spaces, or code `*` for multiply |
| `≈` | approx | `~` in code, or the real value |
| NBSP, NNBSP, ZWSP, SHY | invisible spaces | normal space (they break matching and wrapping) |
| emoji ✨🚀💡✅ | decoration | nothing |

## Formulas: write them like the source code

The audience is learning the shader, so show the shader's own syntax instead of typeset maths:
`a = -1.5 * rs * L * dot(h, h) * p / pow(r, 5);` not `a = −1.5·rs·|h|²·p / r⁵`.
`for (i = 0; i < 4; i++) v += amp * noise(p);` not `fbm = Σ ½ⁱ·noise(2ⁱp)`.

## Words: keep the technical term, not a translation

In Thai (or any non-English) narration and labels, keep the English term the field uses
(ray, pixel, raymarch, event horizon, lensing, noise, octave, band, thread, transmittance).
A literal translation ("รังสี", "การเลี้ยวเบน") sounds machine-translated. Translate the explanation, not the term.

## Layout tells

- Bold lead-in on every line (`**Term:** text`), headings on everything, a header on every scene.
- Captions repeating what the voice-over says. If there is a VO, show only formulas, labels and values.
