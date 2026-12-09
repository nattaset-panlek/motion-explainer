"""
codesnap: render source code as an editor-window image (PNG, transparent outside the window).

CLI:
  uv run --no-project -p 3.12 --with pygments --with pillow python style/codesnap.py FILE|- [options]
    -o out.png        output (default: <file>.png or snap.png)
    -l js             language (default: from file name, else guessed)
    -t mono|monokai|light   theme (default mono: the skill's palette; pass --accent to change it)
    --title "file.js" text in the title bar     --no-dots  hide the window dots
    --lines 3-9       show only these lines      --hl 5,7-8  highlight lines (others dimmed)
    --bg "#1B1A22"    colour outside the window (default transparent)
    --min-cols 60     fixed window width in columns (same font size across many snaps)
    --scale 2         pixel density             --wrap 80   wrap long lines at N columns
    --type DIR        typing animation as a transparent PNG sequence (--fps 30 --cps 40 --by char|line
                      --line-pause 0.12 --hold 1.5): import into AE/Premiere/Resolve as an image sequence
In Manim:  CodeSnap(code, "js", height=5, hl=[3]) -> ImageMobject;  TypeCode(code, "hlsl", cps=40) types itself
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pygments import lex
from pygments.lexers import get_lexer_by_name, get_lexer_for_filename, guess_lexer
from pygments.token import Token

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
FONT_CANDIDATES = [FONT_DIR / "NotoSansMono[wdth,wght].ttf", Path("C:/Windows/Fonts/CascadiaMono.ttf"),
                   Path("C:/Windows/Fonts/consola.ttf"), Path("/System/Library/Fonts/Menlo.ttc"),
                   Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")]

# token -> colour. Few hues on purpose: keywords, strings, names, comments.
THEMES = {
    "mono": dict(win="#14131A", fg="#EDEAF5", mute="#6E6A7A", guide="#26242F", bar="#14131A",
                 kw="#9970FF", str="#C6F2A0", num="#FFC24D", fn="#D6CCFF", name="#EDEAF5", param="#FFB86B",
                 com="#6E6A7A", op="#9970FF", hl="#1F1D29"),
    "monokai": dict(win="#272822", fg="#F8F8F2", mute="#75715E", guide="#3B3C35", bar="#272822",
                    kw="#F92672", str="#E6DB74", num="#AE81FF", fn="#A6E22E", name="#F8F8F2", param="#FD971F",
                    com="#75715E", op="#66D9EF", hl="#3E3D32"),
    "light": dict(win="#FAFAF7", fg="#161616", mute="#8A8A8A", guide="#E6E4DE", bar="#FAFAF7",
                  kw="#D2401E", str="#2E7D32", num="#1F5FBF", fn="#161616", name="#161616", param="#8A5A00",
                  com="#9A9A9A", op="#D2401E", hl="#EFEDE6"),
}


def _color(tt, th):
    if tt in Token.Comment:
        return th["com"]
    if tt in Token.Keyword:
        return th["kw"]
    if tt in Token.Literal.String:
        return th["str"]
    if tt in Token.Literal.Number:
        return th["num"]
    if tt in Token.Name.Function or tt in Token.Name.Builtin:
        return th["fn"]
    if tt in Token.Name.Other or tt in Token.Name.Variable:
        return th["name"]
    if tt in Token.Operator or tt in Token.Punctuation and False:
        return th["op"]
    return th["fg"]


def _font(size):
    for f in FONT_CANDIDATES:
        if f.exists():
            return ImageFont.truetype(str(f), size)
    return ImageFont.load_default()


def _lexer(code, lang=None, filename=None):
    if lang:
        return get_lexer_by_name(lang)
    if filename:
        try:
            return get_lexer_for_filename(filename)
        except Exception:
            pass
    return guess_lexer(code)


def _ranges(spec):
    out = set()
    for part in filter(None, (spec or "").split(",")):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def snap(code: str, lang: str | None = None, theme: str = "mono", title: str = "", dots: bool = True,
         hl=None, lines: str | None = None, bg: str | None = None, scale: int = 2, wrap: int = 0,
         accent: str | None = None, font_size: int = 15, reveal: int | None = None,
         cursor: bool = False, min_cols: int = 0, min_rows: int = 0, numbers: int | None = None) -> Image.Image:
    """reveal = how many characters are typed so far (window size stays that of the full code);
    cursor = draw a caret after the last typed character."""
    th = dict(THEMES[theme])
    if accent:
        th["kw"] = th["op"] = accent
    code = code.expandtabs(4).rstrip("\n")
    all_lines = code.split("\n")
    keep = _ranges(lines) if lines else set(range(1, len(all_lines) + 1))
    hl = set(hl) if isinstance(hl, (list, set, tuple)) else _ranges(hl)

    # tokens per source line
    rows, cur = [[]], 0
    for tt, val in lex(code, _lexer(code, lang)):
        parts = val.split("\n")
        for k, p in enumerate(parts):
            if k:
                rows.append([])
            if p:
                rows[-1].append((tt, p))
    rows = rows[:len(all_lines)]
    # a name followed by "(" is a call: colour it as a function (lexers rarely tag calls)
    for toks in rows:
        for i, (tt, v) in enumerate(toks):
            nxt = next((w for _, w in toks[i + 1:] if w.strip()), "")
            if tt in Token.Name and tt not in Token.Name.Builtin and nxt.startswith("("):
                toks[i] = (Token.Name.Function, v)

    # optional wrap (continuation lines indent one step deeper)
    vis = []  # (src_line_no, tokens, is_cont)
    for n, toks in enumerate(rows, 1):
        if n not in keep:
            continue
        if not wrap:
            vis.append((n, toks, False)); continue
        line, width, first = [], 0, True
        indent = len(all_lines[n - 1]) - len(all_lines[n - 1].lstrip(" "))
        for tt, v in toks:
            while v:
                room = wrap - width
                if len(v) <= room:
                    line.append((tt, v)); width += len(v); v = ""
                else:
                    cut = v.rfind(" ", 0, room) + 1 or room
                    line.append((tt, v[:cut])); vis.append((n, line, not first)); first = False
                    line, width, v = [(Token.Text, " " * (indent + 4))], indent + 4, v[cut:]
        vis.append((n, line, not first))

    fs = font_size * scale
    font = _font(fs)
    cw = font.getlength("M")
    lh = int(fs * 1.55)
    pad, bar_h = 28 * scale, (40 * scale if (dots or title) else 14 * scale)
    max_cols = max(max((sum(len(v) for _, v in t) for _, t, _ in vis), default=1), min_cols)
    # line-number gutter: numbers = the real line number of the first line of `code`
    gut = (len(str((numbers or 1) + len(all_lines))) + 2) if numbers is not None else 0
    win_w = int(pad * 2 + cw * (max_cols + gut))
    win_h = bar_h + pad + lh * max(len(vis), min_rows) + pad // 2
    margin = 0 if bg is None else 40 * scale
    img = Image.new("RGBA", (win_w + 2 * margin, win_h + 2 * margin), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0 = margin, margin
    d.rounded_rectangle([x0, y0, x0 + win_w, y0 + win_h], radius=10 * scale, fill=th["win"])
    if dots:
        for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
            cx, cy, r = x0 + pad + i * 20 * scale, y0 + bar_h // 2, 6 * scale
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    if title:
        tw = font.getlength(title)
        d.text((x0 + (win_w - tw) / 2, y0 + bar_h / 2), title, font=font, fill=th["mute"], anchor="lm")

    y = y0 + bar_h + pad // 3
    prev_lead = 0
    budget = float("inf") if reveal is None else reveal
    caret = None
    for n, toks, cont in vis:
        if budget <= 0 and reveal is not None:
            break
        dim = bool(hl) and n not in hl
        if hl and n in hl:
            d.rectangle([x0, y - lh * 0.12, x0 + win_w, y + lh * 0.88], fill=th["hl"])
        # indent guides
        text = "".join(v for _, v in toks)
        lead = len(text) - len(text.lstrip(" "))
        depth = min(lead, prev_lead + 4) if text.strip() else 0   # alignment spaces get no extra guides
        if text.strip():
            prev_lead = lead if lead <= prev_lead + 4 else prev_lead
        for g in range(4, depth + (0 if cont else 1), 4):
            gx = x0 + pad + cw * (gut + g - 4) + cw * 0.3
            d.line([gx, y - lh * 0.12, gx, y + lh * 0.88], fill=th["guide"], width=max(1, scale))
        if gut and not cont:
            num = str(numbers + n - 1).rjust(gut - 2)
            d.text((x0 + pad, y + lh * 0.38), num, font=font,
                   fill=th["kw"] if (hl and n in hl) else th["guide" if hl else "mute"], anchor="lm")
        x = x0 + pad + cw * gut
        for tt, v in toks:
            if budget <= 0:
                break
            v = v[:int(min(len(v), budget))]
            budget -= len(v)
            col = th["mute"] if dim else _color(tt, th)
            d.text((x, y + lh * 0.38), v, font=font, fill=col, anchor="lm")
            x += cw * len(v)
        caret = (x, y)
        budget -= 1          # the newline
        y += lh
    if cursor and caret:
        cx, cy = caret
        d.rectangle([cx + scale, cy, cx + scale + max(2, 2 * scale), cy + lh * 0.78], fill=th["kw"])
    return img


def type_schedule(code: str, cps: float = 40, line_pause: float = 0.12, by: str = "char", lines: str | None = None):
    """[(time_s, reveal_chars)] for a typing animation. Leading indentation is typed instantly
    (it looks like an editor auto-indent); by="line" drops one whole line per step."""
    rows = code.expandtabs(4).rstrip("\n").split("\n")
    keep = _ranges(lines) if lines else set(range(1, len(rows) + 1))
    rows = [r for i, r in enumerate(rows, 1) if i in keep]
    t, done, out = 0.0, 0, [(0.0, 0)]
    for r in rows:
        lead = len(r) - len(r.lstrip(" "))
        if by == "line":
            done += len(r) + 1; t += max(line_pause, 0.05) + len(r.strip()) / (cps * 4)
            out.append((t, done)); continue
        done += lead
        out.append((t, done))
        for _ in r[lead:]:
            t += 1.0 / cps; done += 1
            out.append((t, done))
        done += 1; t += line_pause if r.strip() else line_pause * 0.5
        out.append((t, done))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="code -> editor-window PNG")
    ap.add_argument("file")
    ap.add_argument("-o", "--out")
    ap.add_argument("-l", "--lang")
    ap.add_argument("-t", "--theme", default="mono", choices=list(THEMES))
    ap.add_argument("--title", default="")
    ap.add_argument("--no-dots", action="store_true")
    ap.add_argument("--lines")
    ap.add_argument("--hl")
    ap.add_argument("--bg")
    ap.add_argument("--accent")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--wrap", type=int, default=0)
    ap.add_argument("--size", type=int, default=15)
    ap.add_argument("--min-cols", type=int, default=0)
    ap.add_argument("--type", metavar="DIR", help="write a typing animation as a PNG sequence into DIR")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--cps", type=float, default=40, help="characters per second while typing")
    ap.add_argument("--by", choices=["char", "line"], default="char", help="type characters, or drop whole lines")
    ap.add_argument("--line-pause", type=float, default=0.12, help="seconds to pause at each line end")
    ap.add_argument("--hold", type=float, default=1.5, help="seconds to hold the finished code")
    a = ap.parse_args(argv)
    if a.file == "-":
        code, name = sys.stdin.read(), None
    else:
        code, name = Path(a.file).read_text(encoding="utf-8"), a.file
    lang = a.lang or (None if name is None else None)
    if not a.lang and name:
        try:
            get_lexer_for_filename(name); lang = None
        except Exception:
            lang = None
    img = snap(code, a.lang or (None if not name else _lexer(code, None, name).aliases[0]), a.theme, a.title,
               not a.no_dots, a.hl, a.lines, a.bg, a.scale, a.wrap, a.accent, a.size, min_cols=a.min_cols)
    if a.type:
        lang2 = a.lang or (None if not name else _lexer(code, None, name).aliases[0])
        times = type_schedule(code, a.cps, a.line_pause, a.by, a.lines)
        out_dir = Path(a.type); out_dir.mkdir(parents=True, exist_ok=True)
        total = times[-1][0] + a.hold
        n = int(total * a.fps)
        last, k = None, 0
        for f in range(n):
            t = f / a.fps
            while k + 1 < len(times) and times[k + 1][0] <= t:
                k += 1
            rv = times[k][1]
            blink = rv >= times[-1][1] and int(t * 2) % 2 == 1
            key = (rv, blink)
            if key != last:
                frame = snap(code, lang2, a.theme, a.title, not a.no_dots, a.hl, a.lines, a.bg, a.scale, a.wrap,
                             a.accent, a.size, reveal=rv, cursor=not blink, min_cols=a.min_cols)
                last = key
            frame.save(out_dir / f"{f:04d}.png")
        print(f"OK {out_dir} {n} frames @ {a.fps} fps ({total:.1f}s), {frame.width}x{frame.height}, alpha")
        return
    out = a.out or (str(Path(name).with_suffix(".png")) if name else "snap.png")
    img.save(out)
    print(f"OK {out} {img.width}x{img.height}")


if __name__ == "__main__":
    main()
