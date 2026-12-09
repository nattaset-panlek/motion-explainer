#!/usr/bin/env python3
"""
Anti-slop style lint for Manim scripts. Regex-level, instant, one line per problem.
Exit 1 on FAIL. Allow a rule in a file with a comment:  # mm-lint: allow=gradient,box (reason)
Usage: python tools/style_lint.py script.py
"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAINBOW = r"\b(BLUE|GREEN|YELLOW|PURPLE|TEAL|GOLD|MAROON|PINK|ORANGE|RED)(_[A-E])?\b"
RULES = [
    # (id, level, regex, message)
    ("rainbow",  "FAIL", RAINBOW, "Manim stock colour constant — use C['ink'|'mute'|'accent']"),
    ("gradient", "FAIL", r"set_color_by_gradient|color_gradient|gradient=|sheen", "gradient colour (the blue→purple title tell)"),
    ("hex",      "WARN", r"['\"]#[0-9A-Fa-f]{6}['\"]", "raw hex in scene code — put colours in setup(...)/THEMES"),
    ("box",      "WARN", r"SurroundingRectangle|RoundedRectangle|BackgroundRectangle", "boxes/cards around things — use space and alignment"),
    ("fx",       "FAIL", r"\b(Flash|Indicate|Wiggle|Circumscribe|ApplyWave|ShowPassingFlash|Blink)\b", "attention gimmick — move or recolour instead"),
    ("draw",     "WARN", r"DrawBorderThenFill|SpiralIn", "showy entrance — prefer arrive()/FadeIn(shift)"),
    ("spin",     "WARN", r"Rotating\(|rotate\(.*TAU", "decorative spinning"),
    ("font",     "FAIL", r"font\s*=\s*['\"](?!.*mono)", "hard-coded font — one font comes from setup()"),
    ("tex",      "WARN", r"\b(MathTex|Tex)\(", "LaTeX (Computer Modern) — use Eq() for a consistent font, or keep if LaTeX math is the point"),
    ("title",    "WARN", r"to_edge\(UP\).*\n.*Write\(", "centred title + Write() at top — the default-template look"),
    ("emoji",    "FAIL", r"[\U0001F300-\U0001FAFF☀-➿]", "emoji"),
    ("glyph",    "FAIL", "[—–…“”‘’  ​­−→←↔↳✓✗•·≈]",
     "AI-typical glyph on screen (em/en dash, ellipsis, curly quotes, arrows, middle dot, checks, unicode minus, "
     "invisible spaces): use ASCII or code syntax, see references/ai-glyphs.md"),
    ("caption",  "WARN", r"\bcaption\(|\bsection\(", "captions/section labels: let the voice-over carry words (keep only without VO)"),
]


def main(path: str) -> int:
    src = open(path, encoding="utf-8").read()
    allow = set(re.findall(r"mm-lint:\s*allow=([\w,]+)", src) and re.findall(r"mm-lint:\s*allow=([\w,]+)", src)[0].split(","))
    fails, out = 0, []
    for rid, lvl, rx, msg in RULES:
        if rid in allow:
            continue
        hits = [src.count("\n", 0, m.start()) + 1 for m in re.finditer(rx, src)]
        if rid in ("hex", "rainbow", "emoji", "glyph"):
            # colours/symbols in setup()/use_theme() calls and in docstrings/comments are fine
            lines = src.splitlines()
            doc_end = src.find('"""', src.find('"""') + 3) if src.lstrip().startswith('"""') else -1
            doc_lines = src.count("\n", 0, doc_end) + 1 if doc_end > 0 else 0
            hits = [h for h in hits if h > doc_lines
                    and not re.search(r"setup\(|use_theme\(|^\s*#", lines[h - 1])]
        if hits:
            out.append(f"  {lvl} {rid}: {msg} (line {', '.join(map(str, hits[:5]))}{'…' if len(hits) > 5 else ''})")
            fails += lvl == "FAIL"
    # structural checks
    plays = len(re.findall(r"self\.play\(", src))
    no_rt = len(re.findall(r"self\.play\((?![^\n]*run_time)", src))
    if no_rt:
        out.append(f"  WARN timing: {no_rt}/{plays} play() without run_time — set it explicitly")
    if not re.search(r"from mm import|import mm", src):
        out.append("  FAIL style: script does not use the mm style kit"); fails += 1
    scenes = re.findall(r"^class (\w+)\(", src, re.M)
    if len(scenes) > 1 and not all(re.match(r"S\d+_", s) for s in scenes):
        out.append("  WARN naming: name scenes S1_Hook, S2_… so order and re-render are obvious")
    print(f"{path}: {'PASS' if not out else ''} ({len(scenes)} scenes, {plays} plays)")
    print("\n".join(out)) if out else None
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(max(main(p) for p in sys.argv[1:]))
