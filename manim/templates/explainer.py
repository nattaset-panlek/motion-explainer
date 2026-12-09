"""
Template: 3-scene math explainer — "The slope of x² is 2x".
Story: Hook (dot) → Question (curve + moving tangent) → Payoff (the rule, big).
Copy this file, keep the structure, change the maths. One class per scene.
"""
from mm import *

setup("ink", "16:9", preview=True)

f = lambda x: x ** 2


class S1_Hook(Scene):
    def construct(self):
        dot = Dot0()
        self.play(GrowFromCenter(dot), run_time=BEAT, rate_func=ENTER)
        title = T("How steep is x²?", "title", "BOLD")
        sub = Tracked("Minimal maths")
        VGroup(title, sub).arrange(DOWN, buff=0.35).next_to(dot, DOWN, buff=0.5)
        self.play(arrive(title, sub), run_time=1.0)
        hold(self, 4)
        # the dot leaves to become the point on the curve in the next scene
        self.play(leave(title, sub), dot.animate.move_to(DOWN * 2.2 + LEFT * 3.6), run_time=BEAT, rate_func=EASE)


class S2_Tangent(Scene):
    def construct(self):
        ax = Axes0((0, 3, 1), (0, 9, 3), w=8, h=5, labels=("x", "y")).shift(DOWN * 0.2)
        curve = Curve(ax, f, x_range=(0, 3))
        self.add(Dot0().move_to(ax.c2p(0, 0)))
        self.play(Create(ax), FadeIn(ax.labels_group), run_time=BEAT, rate_func=ENTER)
        self.play(Create(curve), run_time=1.2, rate_func=EASE)

        x = ValueTracker(0.5)
        p = always_redraw(lambda: Dot(ax.c2p(x.get_value(), f(x.get_value())), radius=0.08, color=C["accent"]))
        def tangent():
            a = x.get_value(); m = 2 * a
            x0, x1 = max(0, a - 0.8), min(3, a + 0.8)
            return Line(ax.c2p(x0, f(a) + m * (x0 - a)), ax.c2p(x1, f(a) + m * (x1 - a)),
                        color=C["accent"], stroke_width=2)
        tan = always_redraw(tangent)
        slope = Num(x, fmt="{:.1f}", size="title", prefix="slope  ", color=C["ink"])
        slope.clear_updaters()
        slope.add_updater(lambda m: m.become(T(f"slope  {2 * x.get_value():.1f}", "title", "BOLD")
                                             .to_corner(UL, buff=0.8)))
        self.add(p, tan, slope)  # always_redraw objects: add, don't FadeIn/Create (that freezes them)
        self.wait(0.3)
        cap = caption(self, "Slide the point. Watch the slope.")
        self.play(x.animate.set_value(2.5), run_time=3, rate_func=EASE)
        self.play(FadeOut(cap), run_time=0.3)
        cap2 = caption(self, "At every x, the slope is <b>twice</b> x", markup=True)
        self.play(x.animate.set_value(1.5), run_time=1.5, rate_func=EASE)
        hold(self, 7)
        self.play(leave(cap2, slope), run_time=0.4)
        flip(self, origin=p.get_center())


class S3_Payoff(Scene):
    def construct(self):
        use_theme(self, "paper")  # matches the flip() at the end of S2, also when rendered alone
        # ASCII-safe: many fonts lack → and ′ (they render as boxes). Use ' and an mm Arrow0.
        rule = VGroup(Eq("<i>f</i>(<i>x</i>) = <i>x</i><sup>2</sup>"), Arrow0(), Eq("<i>f</i> '(<i>x</i>) = 2<i>x</i>")).arrange(RIGHT, buff=0.3)
        big = T("2x", "hero", "BOLD", C["ink"]).scale(1.8).to_edge(LEFT, buff=1.0)
        side = VGroup(T("The derivative", "cap", color=C["ink"]), rule.scale(0.7)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        side.next_to(big, RIGHT, buff=0.8).align_to(big, DOWN)
        self.play(FadeIn(big, shift=RIGHT * 0.3), run_time=0.8, rate_func=ENTER)
        self.play(arrive(*side), run_time=0.8)
        hold(self, 8)
