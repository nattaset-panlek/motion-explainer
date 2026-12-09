"""
Template: mono theme — monospace type, terminal/notebook feel. Colours are yours:
    setup("mono", accent="#FFB000")                     # amber
    setup("mono", bg="#F2EFE6", ink="#111111", mute="#8A8A8A", faint="#DDD8CC", accent="#0047FF")  # paper + cobalt
Story: Fibonacci ratios settle on φ. Hook (one dot) → dots become a lollipop chart → the number.
"""
from mm import *

setup("mono", "16:9")          # ← change colours here, nowhere else

fib = [1, 1]
for _ in range(10):
    fib.append(fib[-1] + fib[-2])
ratios = [fib[i + 1] / fib[i] for i in range(1, 11)]   # 2.0, 1.5, 1.667 … → 1.618


class S1_Hook(Scene):
    def construct(self):
        prompt = T("> fib(n+1) / fib(n)", "body", color=C["mute"]).to_edge(UL, buff=0.8)
        dot = Dot0()
        self.play(FadeIn(prompt, shift=RIGHT * 0.2), GrowFromCenter(dot), run_time=BEAT, rate_func=ENTER)
        q = T("Where does this ratio go?", "title", "BOLD").next_to(dot, DOWN, buff=0.5)
        self.play(arrive(q), run_time=0.8)
        hold(self, 5)
        self.play(leave(q, prompt), dot.animate.move_to(LEFT * 4 + DOWN * 2.2), run_time=BEAT, rate_func=EASE)


class S2_Converge(Scene):
    def construct(self):
        ax = Axes0((0, 11, 1), (1, 2.1, 0.5), w=9, h=4.5, labels=("n", "ratio")).shift(DOWN * 0.3)
        phi = (1 + 5 ** 0.5) / 2
        guide = DashedLine(ax.c2p(0, phi), ax.c2p(11, phi), dash_length=0.08, stroke_width=1, color=C["mute"])
        self.play(Create(ax), FadeIn(ax.labels_group), run_time=BEAT, rate_func=ENTER)

        pops = VGroup()
        for i, r in enumerate(ratios, start=1):
            col = C["accent"] if i == len(ratios) else C["ink"]
            stem = Line(ax.c2p(i, 1), ax.c2p(i, r), stroke_width=1.5, color=col)
            head = Dot(ax.c2p(i, r), radius=0.06, color=col)
            pops.add(VGroup(stem, head))
        grow = LaggedStart(*[GrowFromPoint(p, p[0].get_start()) for p in pops], lag_ratio=0.15)
        self.play(grow, run_time=2.4, rate_func=EASE)
        self.play(Create(guide), run_time=0.6)
        lab = T("φ = 1.618…", "cap", color=C["accent"]).next_to(guide, RIGHT, buff=0.15)
        self.play(FadeIn(lab, shift=LEFT * 0.1), run_time=0.4, rate_func=ENTER)
        cap = caption(self, "Each ratio swings less, closing in on one number")
        hold(self, 9)
        self.play(leave(cap, lab), run_time=0.4)


class S3_Number(Scene):
    def construct(self):
        v = ValueTracker(1.0)
        n = Num(v, fmt="{:.6f}", size="hero", color=C["accent"]).scale(1.2)
        note = T("(1 + √5) / 2", "body", color=C["mute"]).next_to(n, DOWN, buff=0.4)
        self.add(n)
        self.play(v.animate.set_value((1 + 5 ** 0.5) / 2), run_time=2.0, rate_func=EASE)
        n.clear_updaters()
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.5, rate_func=ENTER)
        hold(self, 4)
