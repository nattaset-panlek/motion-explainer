# Motion & editing rules


**Narrative structure (~30 s explainer)**
1. *Hook* (0-3 s): a single dot on empty ground -> title reveal + tracked studio/brand line.
2. *Question* (3-8 s): one line caption; the dot multiplies into the data (dots -> lollipop chart growing).
3. *Payoff* (8-15 s): "That's the power of..." - the line from the chart curves into a transition (circle expands -> scene flips to light).
4. *Proof* (15-25 s): concrete number with a metaphor object (phone "DO THE MATH", calendar flipping days, clock sweeping).
5. *Call to action* (last 3-5 s): two words ("START TODAY"), then outro with brand line.

**Continuity is the style.** Every transition is a *morph*: the dot becomes the chart, the chart line becomes the curve, the curve becomes the circle that wipes the scene. Avoid hard cuts and stock transitions; if you must cut, cut on a motion beat.

**Timing & easing**
- Ease: strong ease-in-out (AE: Easy Ease + graph editor ~80% influence; CSS `cubic-bezier(0.65,0,0.35,1)`; enter `cubic-bezier(0.16,1,0.3,1)`).
- Hold every readable caption >= (words x 0.3 s) + 0.5 s.
- Stagger repeated items 40-80 ms. Overshoot only on the hero dot, <= 10%.
- Text in: per-letter tracking-out reveal or mask wipe; text out: blur+fade 150-250 ms. Never bounce text.
- One motion "verb" per scene (grow, rotate, wipe, count). Numbers *count up*.

**Editing (video)**
- Cut on action/beat; J/L cuts for VO. Pace ~ 1 idea per 3-5 s.
- Audio: soft minimal bed + small UI ticks/pops synced to dot hits; duck music -12 dB under VO.
- Export: 1080p/4K, 24 or 30 fps (motion graphics at 60 fps only if heavy panning). Keep a safe area of 5% each side; captions in lower third or centered under the graphic, never over the hero shape.


## Continuity (video): nothing stops, nothing jumps

- Footage never freezes. Every clip keeps moving until it leaves: a live tail after a build-up,
  a slow camera (zoom that never reaches zero speed), travelling dots on static diagrams.
- Every change of footage is a transition (crossfade 0.5 to 0.8 s), never a hard cut on a held frame.
  End a scene with its footage alone for about the length of the crossfade.
- Loops are seamless: blend the tail into the head, check that the step from last to first frame is no
  bigger than a normal step.
- With a voice-over: no subtitles and no `01 / SECTION` headers on screen. Write the VO as a timed script
  (scene, start to end seconds, what is on screen, the line).
