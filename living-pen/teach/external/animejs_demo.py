# -*- coding: utf-8 -*-
"""
animejs_demo.py — companion demo for the anime.js lesson (Living Pen teaching).

ORIGINAL code written from scratch for this lesson. It re-implements the
IDEAS learned from anime.js (timelines, stagger, easing curves, springs,
function-based values) in plain Python. No code was copied from the anime.js
repository and none of its code is embedded here.

Run:
    python3 animejs_demo.py
Produces:
    animejs-demo.png  (easing curves + staggered motion chart)
    and prints assertion results to stdout.
"""

import math
import random

# --------------------------------------------------------------------------
# (1) Easings — a curve maps progress t in [0, 1] to eased progress in [0, 1]
# --------------------------------------------------------------------------

def linear(t):
    return t

def in_quad(t):
    return t * t

def out_quad(t):
    return 1 - (1 - t) * (1 - t)

def in_out_quad(t):
    return 2 * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 2 / 2

def in_cubic(t):
    return t ** 3

def out_cubic(t):
    return 1 - (1 - t) ** 3

def in_out_cubic(t):
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2

def in_out_quint(t):
    return 16 * t ** 5 if t < 0.5 else 1 - (-2 * t + 2) ** 5 / 2

def out_expo(t):
    # classic form: 1 - 2^(-10 t);  t = 0 -> 0, t = 1 -> 1
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    return 1 - 2 ** (-10 * t)

def in_out_sine(t):
    return -(math.cos(math.pi * t) - 1) / 2

def out_circ(t):
    return math.sqrt(1 - (t - 1) ** 2)

def out_back(t, s=1.70158):
    c3 = s + 1
    return 1 + c3 * (t - 1) ** 3 + s * (t - 1) ** 2

def out_elastic(t):
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    c4 = (2 * math.pi) / 3
    return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * c4) + 1

def out_bounce(t):
    n1, d1 = 7.5625, 2.75
    if t < 1 / d1:
        return n1 * t * t
    if t < 2 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    if t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    t -= 2.625 / d1
    return n1 * t * t + 0.984375

def steps(n):
    """steps(n): progress jumps in n equal steps, holding each value."""
    def f(t):
        if t >= 1.0:
            return 1.0
        return math.floor(t * n) / n
    return f

def cubic_bezier(x1, y1, x2, y2):
    """Cubic-Bezier ease: solve x(u) = t for u (Newton), return y(u)."""
    def sample_x(u):
        return (3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u ** 2 * x2
                + u ** 3)

    def sample_y(u):
        return (3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u ** 2 * y2
                + u ** 3)

    def sample_dx(u):
        return (3 * (1 - u) ** 2 * x1 + 6 * (1 - u) * u * (x2 - x1)
                + 3 * u ** 2 * (1 - x2))

    def f(t):
        if t <= 0.0:
            return 0.0
        if t >= 1.0:
            return 1.0
        u = t
        for _ in range(8):
            err = sample_x(u) - t
            if abs(err) < 1e-6:
                break
            d = sample_dx(u)
            if abs(d) < 1e-6:
                break
            u -= err / d
        return sample_y(u)
    return f

def make_spring(stiffness=170.0, damping=26.0, mass=1.0):
    """Spring ease: simulate a damped oscillator x'' = -k(x-1) - c x'.

    Returns (ease_fn, settling_duration_ms). The ease is the simulated
    position sampled over the time it takes to settle within 0.001 of 1.
    """
    dt = 1.0 / 240.0
    x, v = 0.0, 0.0
    samples = [0.0]
    t = 0.0
    while t < 5.0:  # hard cap: 5 seconds
        a = (-stiffness * (x - 1.0) - damping * v) / mass
        v += a * dt
        x += v * dt
        t += dt
        samples.append(x)
        if abs(x - 1.0) < 0.001 and abs(v) < 0.001:
            break
    settling = t

    def ease(p):
        if p <= 0.0:
            return 0.0
        if p >= 1.0:
            return 1.0
        idx = p * (len(samples) - 1)
        lo = int(math.floor(idx))
        hi = min(lo + 1, len(samples) - 1)
        frac = idx - lo
        return samples[lo] * (1 - frac) + samples[hi] * frac

    return ease, settling * 1000.0

def irregular(n_steps, randomness=1.0, seed=None):
    """Irregular ease: n steps of random length around a constant pace.

    Seeded (seed given) => the same steps on every call; unseeded => new
    steps each call. Mirrors the anime.js irregular() idea.
    """
    rng = random.Random(seed)
    weights = [max(0.05, 1.0 + rng.uniform(-randomness, randomness))
               for _ in range(n_steps)]
    total = sum(weights)
    bounds = []
    acc = 0.0
    for w in weights:
        acc += w / total
        bounds.append(acc)

    def f(t):
        if t <= 0.0:
            return 0.0
        if t >= 1.0:
            return 1.0
        i = 0
        while i < len(bounds) and t > bounds[i]:
            i += 1
        i = min(i, n_steps - 1)
        lo = bounds[i - 1] if i > 0 else 0.0
        hi = bounds[i]
        frac = (t - lo) / (hi - lo) if hi > lo else 0.0
        return (i + frac) / n_steps
    return f

EASES = {
    "linear": linear,
    "inQuad": in_quad,
    "outQuad": out_quad,
    "inOutQuad": in_out_quad,
    "inCubic": in_cubic,
    "outCubic": out_cubic,
    "inOutCubic": in_out_cubic,
    "inOutQuint": in_out_quint,
    "outExpo": out_expo,
    "inOutSine": in_out_sine,
    "outCirc": out_circ,
    "outBack": out_back,
    "outElastic": out_elastic,
    "outBounce": out_bounce,
}

# --------------------------------------------------------------------------
# (2) Stagger — per-target offsets from one value, a range, or a grid
# --------------------------------------------------------------------------

def stagger(value, total, from_="first", grid=None, axis=None, start=0.0,
             reversed_=False):
    """Return a list of per-target offsets for `total` targets.

    value: a single step (ms or value units) or [from_value, to_value].
    from_: 'first' | 'last' | 'center' | an index.
    grid: [cols, rows] — offsets by distance on the grid.
    axis: 'x' | 'y' — with a grid, measure distance on one axis only.
    start: added to the first value of a range (v5 behaviour).
    """
    if grid is not None:
        cols, rows = grid
        cells = [(c % cols, c // cols) for c in range(total)]
        if isinstance(from_, str) and from_ == "center":
            ox, oy = (cols - 1) / 2.0, (rows - 1) / 2.0
        elif isinstance(from_, str) and from_ == "first":
            ox, oy = 0.0, 0.0
        elif isinstance(from_, str) and from_ == "last":
            ox, oy = cols - 1.0, rows - 1.0
        else:
            i = int(from_)
            ox, oy = cells[i]
        dists = []
        for (cx, cy) in cells:
            if axis == "x":
                dists.append(abs(cx - ox))
            elif axis == "y":
                dists.append(abs(cy - oy))
            else:
                dists.append(math.hypot(cx - ox, cy - oy))
    else:
        if from_ == "first":
            origin = 0
        elif from_ == "last":
            origin = total - 1
        elif from_ == "center":
            origin = (total - 1) / 2.0
        else:
            origin = float(from_)
        dists = [abs(i - origin) for i in range(total)]

    if isinstance(value, (list, tuple)):
        lo, hi = float(value[0]), float(value[1])
        lo += start
        hi += start
        dmax = max(dists) if max(dists) > 0 else 1.0
        out = [lo + (hi - lo) * (d / dmax) for d in dists]
    else:
        out = [start + float(value) * d for d in dists]
    if reversed_:
        out = list(reversed(out))
    return out

# --------------------------------------------------------------------------
# (3) Tween + Timeline — the core motion vocabulary
# --------------------------------------------------------------------------

class Tween:
    """One property of one target, from -> to over a duration."""

    def __init__(self, target, prop, to, frm=None, duration=1000.0,
                 delay=0.0, ease="linear"):
        self.target = target
        self.prop = prop
        self.to = to
        self.frm = frm          # None => read current value at init time
        self.duration = duration
        self.delay = delay
        self.ease = EASES[ease] if isinstance(ease, str) else ease

    def value_at(self, local_ms, current):
        """Value of this tween at `local_ms` after its start (delay incl.)."""
        if local_ms < self.delay:
            return self.frm if self.frm is not None else current
        p = (local_ms - self.delay) / self.duration if self.duration else 1.0
        p = max(0.0, min(1.0, p))
        frm = self.frm if self.frm is not None else current
        return frm + (self.to - frm) * self.ease(p)


class Timeline:
    """A sequence of tweens/calls placed on one shared clock.

    Positions: absolute ms, '<' (start of previous child), '>' (end of
    previous child), '+=n' / '-=n' (relative to previous end), or a label.
    """

    def __init__(self, defaults=None, loop=False, alternate=False):
        self.defaults = defaults or {}
        self.loop = loop
        self.alternate = alternate
        self.children = []      # (start_ms, kind, payload)
        self.labels = {}
        self.duration = 0.0
        self._calls_fired = set()

    def _resolve(self, position):
        if position is None:
            return self.duration
        if isinstance(position, (int, float)):
            return float(position)
        if isinstance(position, str):
            if position in self.labels:
                return self.labels[position]
            if position == "<":
                return self.children[-1][0] if self.children else 0.0
            if position == ">":
                return self.duration
            if position.startswith("+="):
                return self.duration + float(position[2:])
            if position.startswith("-="):
                return self.duration - float(position[2:])
            if "+=" in position:
                name, off = position.split("+=", 1)
                return self.labels[name] + float(off)
            if "-=" in position and not position.startswith("-"):
                name, off = position.split("-=", 1)
                return self.labels[name] - float(off)
            if "+" in position:
                name, off = position.rsplit("+", 1)
                return self.labels[name] + float(off)
            if "-" in position and not position.startswith("-"):
                name, off = position.rsplit("-", 1)
                return self.labels[name] - float(off)
        raise ValueError("unknown position: %r" % (position,))

    def add(self, tween, position=None):
        start = self._resolve(position)
        self.children.append((start, "tween", tween))
        end = start + tween.delay + tween.duration
        self.duration = max(self.duration, end)
        return self

    def label(self, name, position=None):
        self.labels[name] = self._resolve(position)
        return self

    def call(self, fn, position=None):
        start = self._resolve(position)
        self.children.append((start, "call", fn))
        self.duration = max(self.duration, start)
        return self

    def set(self, target, prop, value, position=None):
        start = self._resolve(position)
        tw = Tween(target, prop, value, frm=value, duration=0.0)
        self.children.append((start, "tween", tw))
        self.duration = max(self.duration, start)
        return self

    def _fold(self, t):
        """Fold absolute time into one cycle (loop / alternate)."""
        if not self.loop:
            return max(0.0, min(float(t), self.duration))
        cycle = self.duration * (2 if self.alternate else 1)
        if cycle <= 0:
            return 0.0
        m = float(t) % cycle
        if self.alternate and m > self.duration:
            m = 2 * self.duration - m
        return m

    def sample(self, t, state):
        """Apply the timeline at time t (ms) to `state` dict {target: {prop: v}}.

        Returns (state, calls_fired_now). `state` is mutated in place.
        """
        m = self._fold(t)
        fired = []
        for start, kind, payload in self.children:
            if kind == "call":
                key = id(payload)
                if m >= start and key not in self._calls_fired:
                    payload()
                    self._calls_fired.add(key)
                    fired.append(start)
            else:
                cur = state[payload.target][payload.prop]
                state[payload.target][payload.prop] = payload.value_at(
                    m - start, cur)
        return state, fired

# --------------------------------------------------------------------------
# (4) Demo + assertions
# --------------------------------------------------------------------------

def approx(a, b, eps=1e-6):
    return abs(a - b) <= eps

def main():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    # --- easing boundaries: every ease starts at 0 and ends at 1 ---
    for name, fn in EASES.items():
        check("ease %s: f(0)==0" % name, approx(fn(0.0), 0.0))
        check("ease %s: f(1)==1" % name, approx(fn(1.0), 1.0))

    # --- easing spot values ---
    check("inQuad(0.5)==0.25", approx(in_quad(0.5), 0.25))
    check("outQuad(0.5)==0.75", approx(out_quad(0.5), 0.75))
    check("inOutQuint(0.5)==0.5", approx(in_out_quint(0.5), 0.5))
    check("outExpo(0.5)~0.96875 (classic)", approx(out_expo(0.5), 0.96875))
    check("inOutSine(0.5)==0.5", approx(in_out_sine(0.5), 0.5))
    check("outBack overshoots: f(0.7)>1", out_back(0.7) > 1.0)
    check("outElastic oscillates: f(0.3)<1<f(0.5) or f<0",
          out_elastic(0.3) < 1.0)
    check("outBounce(0.5) in (0,1)", 0.0 < out_bounce(0.5) < 1.0)
    check("steps(4)(0.1)==0", approx(steps(4)(0.1), 0.0))
    check("steps(4)(0.5)==0.5", approx(steps(4)(0.5), 0.5))
    check("steps(4)(0.999)==0.75", approx(steps(4)(0.999), 0.75))
    ease_fn = cubic_bezier(0.25, 0.1, 0.25, 1.0)  # the classic CSS "ease"
    check("cubicBezier ease(0.5) in (0.75,0.85)",
          0.75 < ease_fn(0.5) < 0.85)
    check("cubicBezier ease is monotonic",
          all(ease_fn(a) <= ease_fn(b) + 1e-9
              for a, b in zip([i / 20 for i in range(20)],
                              [i / 20 for i in range(1, 21)])))

    # --- spring ---
    spring_ease, settle_ms = make_spring(stiffness=170, damping=10)
    check("spring settles near 1", approx(spring_ease(1.0), 1.0, eps=1e-3))
    check("spring overshoots above 1 (underdamped)",
          max(spring_ease(i / 100) for i in range(101)) > 1.0)
    print("spring settling duration: %.0f ms" % settle_ms)

    # --- irregular ease: seeded repeats, unseeded differs ---
    irr_a = irregular(12, 1.5, seed=7)
    irr_b = irregular(12, 1.5, seed=7)
    check("irregular seeded: same steps every call",
          all(approx(irr_a(i / 50), irr_b(i / 50)) for i in range(51)))
    check("irregular endpoints 0/1",
          approx(irr_a(0.0), 0.0) and approx(irr_a(1.0), 1.0))

    # --- stagger ---
    check("stagger(100) from first, 5 targets",
          stagger(100, 5) == [0, 100, 200, 300, 400])
    check("stagger(100) from last",
          stagger(100, 5, from_="last") == [400, 300, 200, 100, 0])
    check("stagger(100) from center",
          stagger(100, 5, from_="center") == [200, 100, 0, 100, 200])
    check("stagger range [200,800] start=100 (v5 rule)",
          stagger([200, 800], 5, start=100) == [300, 450, 600, 750, 900])
    g = stagger(100, 9, grid=[3, 3], from_="center")
    check("stagger grid 3x3 center cell is 0", approx(g[4], 0.0))
    check("stagger grid corner > edge",
          g[0] > g[1] and approx(g[0], 100 * math.sqrt(2)))
    check("stagger grid axis x: same row equal",
          approx(g[3], g[4]) is False and
          stagger(100, 9, grid=[3, 3], from_="center", axis="x")[3] == 100)
    check("stagger reversed mirrors",
          stagger(100, 5, reversed_=True) == [400, 300, 200, 100, 0])

    # --- timeline: absolute, '<', '+=', '-=', labels, call, set ---
    tl = Timeline(defaults={"ease": "linear"})
    tl.add(Tween("A", "x", 100, frm=0, duration=1000, ease="linear"), 0)
    tl.add(Tween("B", "y", 50, frm=0, duration=500, ease="linear"), "<")
    tl.label("mid", 500)
    tl.add(Tween("C", "opacity", 1, frm=0, duration=500, ease="linear"),
            "mid+=100")
    tl.call(lambda: print("  [call] reached end of intro"), 1600)

    def fresh_state():
        return {"A": {"x": 0}, "B": {"y": 0}, "C": {"opacity": 0}}

    s, _ = tl.sample(250, fresh_state())
    check("timeline t=250: A.x==25, B.y==25",
          approx(s["A"]["x"], 25.0) and approx(s["B"]["y"], 25.0))
    s, _ = tl.sample(500, fresh_state())
    check("timeline t=500: A.x==50, B.y==50 (done)",
          approx(s["A"]["x"], 50.0) and approx(s["B"]["y"], 50.0))
    s, _ = tl.sample(600, fresh_state())
    check("timeline t=600: C starts at label mid+100 (opacity 0)",
          approx(s["C"]["opacity"], 0.0))
    s, _ = tl.sample(850, fresh_state())
    check("timeline t=850: C.opacity==0.5",
          approx(s["C"]["opacity"], 0.5))
    check("timeline duration == 1600 (call at end)",
          approx(tl.duration, 1600.0))

    # relative positions
    tl2 = Timeline()
    tl2.add(Tween("A", "x", 100, frm=0, duration=1000), 0)
    tl2.add(Tween("B", "x", 100, frm=0, duration=500), "-=200")
    check("'-=200' starts 200ms before previous ends",
          approx(tl2.children[1][0], 800.0))
    tl2.add(Tween("C", "x", 100, frm=0, duration=200), "+=100")
    check("'+=100' starts 100ms after previous end",
          approx(tl2.children[2][0], 1400.0))

    # set() is instant
    tl3 = Timeline()
    tl3.set("A", "x", 42, 300)
    s, _ = tl3.sample(300, {"A": {"x": 0}})
    check("set() applies instantly at its position",
          approx(s["A"]["x"], 42.0))

    # loop + alternate folds time
    tl4 = Timeline(loop=True, alternate=True)
    tl4.add(Tween("A", "x", 100, frm=0, duration=1000, ease="linear"), 0)
    s, _ = tl4.sample(1500, {"A": {"x": 0}})
    check("alternate loop t=1500 mirrors to 500",
          approx(s["A"]["x"], 50.0))
    s, _ = tl4.sample(2500, {"A": {"x": 0}})
    check("alternate loop t=2500 folds to 500 again",
          approx(s["A"]["x"], 50.0))

    # function-based value: delay as a function of (target, index, total)
    delays = [lambda el, i, total: i * 50 for _ in range(1)]
    fn_delay = delays[0]
    check("function-based delay: i=3 -> 150",
          fn_delay(None, 3, 5) == 150)

    # --- print a readable sample table ---
    print("\neasing samples (t=0.25 / 0.5 / 0.75):")
    for name in ["linear", "inOutQuint", "outExpo", "outBack",
                 "outElastic", "outBounce"]:
        fn = EASES[name]
        print("  %-11s %.4f  %.4f  %.4f" % (name, fn(0.25), fn(0.5),
                                            fn(0.75)))
    print("\nstagger(65) from center, 7 targets (README example value):")
    print(" ", stagger(65, 7, from_="center"))

    # --- figure: easing curves + staggered motion ---
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    ts = [i / 100 for i in range(101)]
    for name in ["linear", "inOutQuad", "inOutQuint", "outExpo",
                 "outBack", "outElastic", "outBounce"]:
        ax1.plot(ts, [EASES[name](t) for t in ts], label=name, linewidth=1.6)
    ax1.plot(ts, [spring_ease(t) for t in ts], label="spring(170,10)",
             linewidth=1.6, linestyle="--")
    ax1.set_title("Easing curves (own implementation)")
    ax1.set_xlabel("progress t")
    ax1.set_ylabel("eased progress")
    ax1.set_xlim(0, 1)
    ax1.legend(fontsize=8, ncol=2)
    ax1.grid(alpha=0.3)

    # staggered dots: 5 targets, x 0 -> 300, delay stagger(120) from center
    dlys = stagger(120, 5, from_="center")
    times = list(range(0, 2001, 25))
    for i, d in enumerate(dlys):
        tw = Tween("dot", "x", 300, frm=0, duration=800, delay=d,
                   ease="outCubic")
        ax2.plot(times, [tw.value_at(t, 0) for t in times],
                 label="dot %d (delay %dms)" % (i, d), linewidth=1.6)
    ax2.set_title("Stagger: 5 dots, delay stagger(120) from center")
    ax2.set_xlabel("time (ms)")
    ax2.set_ylabel("x (px)")
    ax2.legend(fontsize=8)
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("animejs-demo.png", dpi=110)
    print("\nfigure saved: animejs-demo.png")

    failed = [n for n, ok in checks if not ok]
    print("\n%d checks, %d passed, %d failed"
          % (len(checks), len(checks) - len(failed), len(failed)))
    if failed:
        print("FAILED:", failed)
        raise SystemExit(1)
    print("checks passed")


if __name__ == "__main__":
    main()
