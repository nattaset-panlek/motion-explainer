"""
Build sequence.th.html / sequence.en.html: the shader explainer as an HTML sequence.
Method data (line ranges, highlights, footage, notes) is read from ../shader-code-typing/explain.py,
the code itself from the real JumpRift.shader. Edit the notes there or edit the HTML directly.

    uv run --no-project -p 3.12 --with pygments python build.py
"""
import html, os, re, textwrap
from pathlib import Path
from pygments.lexers import get_lexer_by_name
from pygments.token import Comment, Keyword, Name, Number, Operator, String

HERE = Path(__file__).resolve().parent
SRC_PY = Path(os.environ.get("METHODS_PY", HERE.parent / "explain.py")).read_text(encoding="utf-8")
ns = {}
exec(re.search(r"^METHODS = \{.*?^\}\n", SRC_PY, re.S | re.M).group(0), ns)
METHODS = ns["METHODS"]
SHADER = Path(os.environ.get("SHADER", "JumpRift.shader")).read_text(encoding="utf-8").splitlines()
ROWS, STEP, XF_IN = 18, 3.6, 0.6

TOK = [(Comment, "c"), (Keyword.Type, "t"), (Keyword, "k"), (Number, "n"), (String, "s"),
       (Name.Function, "f"), (Name.Builtin, "f"), (Operator, "o")]


def cls(tt):
    for base, c in TOK:
        if tt in base:
            return c
    return ""


def code_lines(a, b):
    text = textwrap.dedent("\n".join(SHADER[a - 1:b]))
    out, cur = [], ""
    for tt, v in get_lexer_by_name("hlsl").get_tokens(text):
        for i, part in enumerate(v.split("\n")):
            if i:
                out.append(cur); cur = ""
            if part:
                c = cls(tt)
                e = html.escape(part)
                cur += f'<i class="{c}">{e}</i>' if c else e
    if cur:
        out.append(cur)
    return out[: b - a + 1]


def ranges(spec):
    s = set()
    for p in spec.split(","):
        x, _, y = p.partition("-")
        s.update(range(int(x), int(y or x) + 1))
    return s


def window(name, a, b, lines, hl, t_in, t_out):
    n = b - a + 1
    top = 1
    if n > ROWS and hl:
        h = sorted(x - a + 1 for x in hl)
        top = max(1, min(n - ROWS + 1, (h[0] + h[-1]) // 2 - ROWS // 2))
    rows = []
    for i in range(top, min(n, top + ROWS - 1) + 1):
        real = a + i - 1
        state = "" if not hl else ("hl" if real in hl else "dim")
        raw = textwrap.dedent("\n".join(SHADER[a - 1:b])).split("\n")[i - 1]
        ind = len(raw) - len(raw.lstrip()) + 4          # wrapped part hangs under the code, one step in
        pad = f'style="padding-left:calc(72px + {ind}ch);text-indent:calc(-72px - {ind}ch)"'
        rows.append(f'<b class="{state}" {pad}><u>{real}</u>{lines[i - 1] or " "}</b>')
    out = f' data-out="{t_out:.2f}"' if t_out else ""
    return (f'    <div class="win el" data-in="{t_in:.2f}"{out} data-a="fade">'
            f'<div class="bar"><s></s><s></s><s></s><em>JumpRift.shader &nbsp; {name}()</em></div>'
            f'<pre>{"".join(rows)}</pre></div>')


def scene(name, lang):
    a, b, steps = METHODS[name]
    lines = code_lines(a, b)
    parts, t = [], 0.0
    # footage runs
    t_full_end = 1.8
    times = [t_full_end + k * (XF_IN + 0.4 + STEP) for k in range(len(steps))]
    dur = times[-1] + XF_IN + 0.4 + STEP + 1.1 + 0.5
    runs = []
    for k, st in enumerate(steps):
        if not runs or runs[-1][0] != st[1]:
            runs.append([st[1], times[k] if runs else 0, None])
            if len(runs) > 1:
                runs[-2][2] = times[k] + XF_IN
    for foot, t0, t1 in runs:
        out = f' data-out="{t1:.2f}"' if t1 else ""
        parts.append(f'    <div class="slot el clip" data-src="footage/{foot}.mp4" data-label="{foot}" '
                     f'data-in="{t0:.2f}"{out} data-a="fade"></div>')
    # code windows: full, each step, full again
    marks = [0.0] + times + [times[-1] + XF_IN + 0.4 + STEP]
    hls = [None] + [ranges(s[0]) for s in steps] + [None]
    for k, hl in enumerate(hls):
        t_in = marks[k]
        t_out = marks[k + 1] + XF_IN if k + 1 < len(marks) else None
        parts.append(window(name, a, b, lines, hl, t_in, t_out))
    for k, st in enumerate(steps):
        txt = html.escape(st[2] if lang == "th" else st[3]).replace("\n", "<br>")
        parts.append(f'    <div class="el note" data-in="{times[k] + XF_IN:.2f}" data-out="{times[k] + XF_IN + 0.4 + STEP:.2f}" '
                     f'data-a="rise"><span>{txt}</span></div>')
    return f'  <section class="scene" data-dur="{dur:.2f}" data-name="{name}">\n' + "\n".join(parts) + "\n  </section>"


# Story order: the Manim concept scene(s) first (footage/manim/<Scene>.mp4, rendered by violet.py with
# manim-minimal), then the method that does it in code. Names starting S<digit> are Manim scenes.
ORDER = ["S0_Preview", "S1_Pull", "S1b_Tags",
         "S8_Noise", "Hash22", "Noise2D", "Fbm",
         "S6_Plane", "DiskRotation",
         "S7_Swirl", "S9_Warp", "S10_Lines", "S11_Mask", "S12_Heat", "S13_Doppler", "SampleDisk",
         "S2_Ray", "S3_Horizon", "S4_Bend", "S5_Ring", "S14_Jets", "Frag",
         "S15_Sum", "S16_End"]


def manim_scene(name):
    import subprocess
    f = HERE / "footage" / "manim" / f"{name}.mp4"
    try:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                   capture_output=True, text=True).stdout)
    except ValueError:
        dur = 6.0                                    # not rendered yet: placeholder keeps the slot timed
    return (f'  <section class="scene" data-dur="{dur:.2f}" data-name="{name.split("_", 1)[1]}">\n'
            f'    <div class="slot el full" data-src="footage/manim/{name}.mp4" data-label="manim {name}"></div>\n'
            f'  </section>')


def build(lang):
    tpl = (HERE / "shell.html").read_text(encoding="utf-8")
    title = "อ่านโค้ด Violet Black Hole" if lang == "th" else "Reading the Violet Black Hole shader"
    intro = f'''  <section class="scene" data-dur="5" data-name="Title">
    <div class="slot el full" data-src="footage/full.mp4" data-label="full" data-a="fade"></div>
    <div class="el title" data-in="0.4" data-out="4.2" data-a="rise">{title}</div>
    <div class="el cap" data-in="0.6" data-out="4.2" data-a="rise">JumpRift.shader</div>
  </section>'''
    body = "\n".join([manim_scene(x) if x.startswith("S") and x[1].isdigit() else scene(x, lang)
                                for x in ORDER])
    out = tpl.replace("<!--SCENES-->", body).replace('lang="en"', f'lang="{lang}"')
    (HERE / f"sequence.{lang}.html").write_text(out, encoding="utf-8")
    print(f"sequence.{lang}.html")


for L in ("th", "en"):
    build(L)
