#!/usr/bin/env python3
"""
motion_demo.py — Companion demo for the Motion (Framer Motion) lesson.

ORIGINAL CODE, written from scratch for the Living Pen teaching program.
It implements the IDEAS learned from Motion v14.14.0 (MIT) in our own words
and our own code: damped-harmonic-oscillator springs, duration/bounce
springs, drag inertia, elastic constraints, scroll-progress mapping,
FLIP layout inversion and stagger delays.

Nothing here is copied from the Motion repository. The physics is the
standard analytic solution of the damped harmonic oscillator
    m x'' + c x' + k (x - target) = 0
solved in closed form for the three damping regimes, plus Motion's
documented design choices (rest thresholds, bounce -> damping-ratio
mapping in the SwiftUI style, duration springs solved by root finding,
velocity inheritance on retarget).

Run:
    python3 motion_demo.py
Outputs:
    motion-demo-springs.png  (trajectory plot, 1200x700)
    prints sampled values and "checks passed" when every assertion holds.
"""

import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 1. Spring: analytic damped harmonic oscillator
# ---------------------------------------------------------------------------

DEFAULT_STIFFNESS = 100.0
DEFAULT_DAMPING = 10.0
DEFAULT_MASS = 1.0
DEFAULT_DURATION_S = 0.8
DEFAULT_BOUNCE = 0.25
SAFE_MIN = 0.001  # residual distance treated as "arrived" when solving duration


def bounce_to_damping_ratio(bounce: float) -> float:
    """Map Motion's `bounce` (-1..1) to a damping ratio, SwiftUI-style.

    bounce 0  -> ratio 1 (critically damped, no overshoot)
    bounce 1  -> ratio -> 0 (almost undamped, very bouncy)
    bounce -1 -> ratio -> large (heavily overdamped, slow settle)
    The ends are clamped (min 0.05) so the spring still moves and settles.
    """
    if bounce < 0:
        return 1.0 / max(1.0 + bounce, 0.05)
    return max(1.0 - bounce, 0.05)


class Spring:
    """A spring sampled analytically at any time t (seconds).

    Parameters mirror Motion's documented options:
      stiffness (default 100), damping (default 10), mass (default 1),
      velocity (initial, units/second), rest_speed / rest_delta thresholds.
    Alternatively build one with Spring.from_duration(duration, bounce).
    """

    def __init__(self, origin, target, stiffness=DEFAULT_STIFFNESS,
                 damping=DEFAULT_DAMPING, mass=DEFAULT_MASS,
                 velocity=0.0, rest_speed=None, rest_delta=None,
                 duration=None):
        if stiffness <= 0 or mass <= 0 or damping < 0:
            raise ValueError("stiffness and mass must be > 0, damping >= 0")
        self.origin = float(origin)
        self.target = float(target)
        self.stiffness = float(stiffness)
        self.damping = float(damping)
        self.mass = float(mass)
        self.velocity = float(velocity)  # units per second
        self.duration = duration  # seconds, only for duration-based springs
        self._resolve_coefficients()
        delta = abs(self.target - self.origin)
        granular = delta < 5
        self.rest_speed = rest_speed if rest_speed is not None else (0.01 if granular else 2.0)
        self.rest_delta = rest_delta if rest_delta is not None else (0.005 if granular else 0.5)

    # -- coefficients ------------------------------------------------------
    def _resolve_coefficients(self):
        k, c, m = self.stiffness, self.damping, self.mass
        self.omega0 = math.sqrt(k / m)                 # undamped angular freq
        self.zeta = c / (2.0 * math.sqrt(k * m))       # damping ratio
        self.decay = self.zeta * self.omega0
        self.delta = self.target - self.origin
        v0 = self.velocity
        if self.zeta < 1.0:  # underdamped
            self.omega_d = self.omega0 * math.sqrt(1.0 - self.zeta ** 2)
            self._a = (v0 + self.decay * self.delta) / self.omega_d
            self._sin_c = self.decay * self._a + self.delta * self.omega_d
            self._cos_c = self.decay * self.delta - self._a * self.omega_d
        elif self.zeta == 1.0:  # critically damped
            self._c = v0 + self.omega0 * self.delta
        else:  # overdamped: sum of a slow and a fast decaying exponential
            w = self.omega0 * math.sqrt(self.zeta ** 2 - 1.0)
            self._slow = self.decay - w
            self._fast = self.decay + w
            p = (v0 + self.decay * self.delta) / w
            self._s = (self.delta + p) / 2.0
            self._f = (self.delta - p) / 2.0

    # -- sampling ----------------------------------------------------------
    def value(self, t: float) -> float:
        """Position at time t (seconds). Sampling is non-linear: any t works."""
        if self.zeta < 1.0:
            env = math.exp(-self.decay * t)
            return self.target - env * (
                self._a * math.sin(self.omega_d * t)
                + self.delta * math.cos(self.omega_d * t)
            )
        if self.zeta == 1.0:
            return self.target - math.exp(-self.omega0 * t) * (
                self.delta + self._c * t
            )
        return self.target - (
            self._s * math.exp(-self._slow * t)
            + self._f * math.exp(-self._fast * t)
        )

    def velocity_at(self, t: float) -> float:
        """Analytical derivative (units/second) at time t."""
        if self.zeta < 1.0:
            env = math.exp(-self.decay * t)
            return env * (
                self._sin_c * math.sin(self.omega_d * t)
                + self._cos_c * math.cos(self.omega_d * t)
            )
        if self.zeta == 1.0:
            return math.exp(-self.omega0 * t) * (
                self.omega0 * self._c * t - self.velocity
            )
        return (
            self._slow * self._s * math.exp(-self._slow * t)
            + self._fast * self._f * math.exp(-self._fast * t)
        )

    def done(self, t: float) -> bool:
        """Settled? Duration springs end exactly at their duration; physics
        springs end when slow enough AND close enough (rest thresholds)."""
        if self.duration is not None:
            return t >= self.duration
        return (abs(self.velocity_at(t)) <= self.rest_speed
                and abs(self.target - self.value(t)) <= self.rest_delta)

    def sample_until_done(self, step=1 / 120, max_time=10.0):
        """Sample every `step` seconds until done; returns [(t, value)]."""
        out, t = [], 0.0
        while t <= max_time:
            out.append((t, self.value(t)))
            if self.done(t):
                break
            t += step
        return out

    def retarget(self, new_target, current_time):
        """Aim at a new target from the current position and velocity,
        reusing the same physics (Motion's `retarget`)."""
        pos = self.value(current_time)
        vel = self.velocity_at(current_time)
        self.origin = pos
        self.target = float(new_target)
        self.velocity = vel
        self.duration = None
        self._resolve_coefficients()
        return pos, vel

    # -- duration / bounce construction ------------------------------------
    @classmethod
    def from_duration(cls, origin, target, duration=DEFAULT_DURATION_S,
                      bounce=DEFAULT_BOUNCE):
        """Duration-based spring: find the stiffness whose envelope has
        shrunk to SAFE_MIN exactly at `duration` (Newton/bisection root
        search on the undamped frequency). Mass is 1, starts from rest,
        so it always lasts exactly its duration and ignores velocity."""
        zeta = bounce_to_damping_ratio(bounce)
        if zeta >= 1.0:
            # critically/overdamped envelope: exp(-w*d)*(w*d + 1) = SAFE_MIN
            f = lambda w: math.exp(-w * duration) * (w * duration + 1.0) - SAFE_MIN
        else:
            # underdamped envelope amplitude at t=duration
            f = lambda w: (zeta * w / (w * math.sqrt(1 - zeta ** 2))
                           * math.exp(-zeta * w * duration)) - SAFE_MIN
        lo, hi = 0.01, 500.0
        for _ in range(200):
            mid = (lo + hi) / 2.0
            if f(mid) > 0:
                lo = mid
            else:
                hi = mid
        omega0 = (lo + hi) / 2.0
        stiffness = omega0 * omega0
        damping = 2.0 * zeta * math.sqrt(stiffness)
        return cls(origin, target, stiffness=stiffness, damping=damping,
                   mass=1.0, velocity=0.0, duration=duration)

    @classmethod
    def from_visual_duration(cls, origin, target, visual_duration,
                             bounce=DEFAULT_BOUNCE):
        """visualDuration spring: the bulk of the motion happens before
        visual_duration; the bouncy tail mostly after. Unlike a duration
        spring it DOES inherit velocity."""
        zeta = bounce_to_damping_ratio(bounce)
        root = (2.0 * math.pi) / (visual_duration * 1.2)
        stiffness = root * root
        damping = 2.0 * zeta * math.sqrt(stiffness)
        return cls(origin, target, stiffness=stiffness, damping=damping,
                   mass=1.0)


# ---------------------------------------------------------------------------
# 2. Drag inertia: exponential decay after release
# ---------------------------------------------------------------------------

def inertia_position(x0, velocity, t, time_constant=0.2, power=0.8):
    """Position t seconds after release. Velocity decays exponentially;
    total travel approaches velocity * time_constant * power."""
    return x0 + velocity * power * time_constant * (1.0 - math.exp(-t / time_constant))


def inertia_velocity(velocity, t, time_constant=0.2):
    return velocity * math.exp(-t / time_constant)


# ---------------------------------------------------------------------------
# 3. Elastic constraints (drag beyond bounds)
# ---------------------------------------------------------------------------

def apply_elastic(value, minimum, maximum, elastic=0.35):
    """Inside bounds: unchanged. Outside: the overshoot is scaled by
    `elastic` (0 = hard stop, 1 = full motion beyond the bound)."""
    if value < minimum:
        return minimum + (value - minimum) * elastic
    if value > maximum:
        return maximum + (value - maximum) * elastic
    return value


# ---------------------------------------------------------------------------
# 4. Scroll progress -> value mapping (useScroll + useTransform idea)
# ---------------------------------------------------------------------------

def map_range(progress, in_min, in_max, out_min, out_max, clamp=True):
    """Piecewise-linear map of scroll progress (0..1) onto an output range.
    Motion's useTransform clamps by default; outside input maps to the ends."""
    if in_max == in_min:
        return out_min
    p = (progress - in_min) / (in_max - in_min)
    if clamp:
        p = max(0.0, min(1.0, p))
    return out_min + p * (out_max - out_min)


# ---------------------------------------------------------------------------
# 5. FLIP layout projection: measure First, Last, Invert, Play
# ---------------------------------------------------------------------------

def flip_invert(first, last):
    """first/last are (x, y, w, h) rects. Returns the transform that makes
    the element LOOK like it is still at `first` while laid out at `last`:
    translate(dx, dy) + scale(sx, sy). Animating that transform to the
    identity is the FLIP 'Play' step."""
    fx, fy, fw, fh = first
    lx, ly, lw, lh = last
    return {
        "dx": fx - lx,
        "dy": fy - ly,
        "scale_x": fw / lw if lw else 1.0,
        "scale_y": fh / lh if lh else 1.0,
    }


# ---------------------------------------------------------------------------
# 6. Stagger delays
# ---------------------------------------------------------------------------

def stagger_delay(index, step=0.1, start=0.0, from_center=False, count=None):
    """Delay for item `index`. `from_center` radiates outwards from the
    middle item (Motion's stagger `from: 'center'`)."""
    if from_center and count:
        centre = (count - 1) / 2.0
        return start + abs(index - centre) * step
    return start + index * step


# ---------------------------------------------------------------------------
# 7. Demo run + assertions
# ---------------------------------------------------------------------------

def main():
    print("== Motion springs (own implementation) ==")
    # Default physics spring: stiffness 100, damping 10, mass 1 -> zeta 0.5
    spring = Spring(0, 100)
    print(f"default spring: zeta={spring.zeta:.3f} omega0={spring.omega0:.2f}")
    samples = spring.sample_until_done()
    print(f"default spring settled in {samples[-1][0]:.3f}s "
          f"after {len(samples)} samples; final={samples[-1][1]:.4f}")
    print("  t=0.10 ->", round(spring.value(0.10), 2),
          "| t=0.25 ->", round(spring.value(0.25), 2),
          "| t=0.50 ->", round(spring.value(0.50), 2))
    assert abs(samples[-1][1] - 100) < 0.6, "spring must settle at target"
    assert max(v for _, v in samples) > 100, "underdamped spring must overshoot"
    assert spring.value(0.0) == 0.0
    # Non-linear sampling: any time, in any order
    assert abs(spring.value(0.30) - spring.value(0.30)) < 1e-12

    # Critically damped: stiffness 100, damping 20 -> zeta 1, no overshoot
    critical = Spring(0, 100, stiffness=100, damping=20, mass=1)
    cs = critical.sample_until_done()
    print(f"critical spring: zeta={critical.zeta:.3f} "
          f"settled in {cs[-1][0]:.3f}s; max={max(v for _, v in cs):.2f}")
    assert max(v for _, v in cs) <= 100.0 + 1e-9, "critical spring never overshoots"
    assert critical.done(cs[-1][0])

    # Overdamped: damping 40 -> zeta 2, slower than critical to reach 99
    over = Spring(0, 100, stiffness=100, damping=40, mass=1)
    t99_crit = next(t for t, v in cs if v >= 99)
    os_ = over.sample_until_done()
    t99_over = next(t for t, v in os_ if v >= 99)
    print(f"overdamped: zeta={over.zeta:.3f} reaches 99 at {t99_over:.3f}s "
          f"(critical: {t99_crit:.3f}s)")
    assert t99_over > t99_crit, "overdamped must be slower than critical"
    assert max(v for _, v in os_) <= 100.0 + 1e-9

    # Zero damping oscillates forever (never done)
    free = Spring(0, 100, stiffness=100, damping=0, mass=1)
    assert not free.done(5.0), "damping 0 must never settle"
    assert free.value(0.0) == 0.0 and abs(free.value(2 * math.pi / 10) - 0.0) < 1e-6, \
        "undamped spring returns to origin each period"

    # Duration-based spring: 0.8s, bounce 0.25 -> ends exactly at duration
    dur = Spring.from_duration(0, 100, duration=0.8, bounce=0.25)
    print(f"duration spring: stiffness={dur.stiffness:.1f} "
          f"damping={dur.damping:.1f} duration={dur.duration}s")
    assert dur.done(0.8) and not dur.done(0.79)
    assert abs(dur.value(0.8) - 100) < 1.0
    assert abs(dur.value(0.0)) < 1e-9

    # visualDuration spring: bulk of motion before 0.5s
    vis = Spring.from_visual_duration(0, 100, visual_duration=0.5, bounce=0.25)
    print(f"visualDuration spring: stiffness={vis.stiffness:.1f} "
          f"value at 0.5s = {vis.value(0.5):.1f}")
    assert vis.value(0.5) > 90, "visualDuration spring mostly there by its time"

    # Velocity inheritance: a flung spring overshoots more than one at rest
    still = Spring(0, 100, stiffness=100, damping=10)
    flung = Spring(0, 100, stiffness=100, damping=10, velocity=500)
    s_max = max(v for _, v in still.sample_until_done())
    f_max = max(v for _, v in flung.sample_until_done())
    print(f"velocity inheritance: rest max={s_max:.1f}, flung max={f_max:.1f}")
    assert f_max > s_max

    # Retarget mid-flight: position continuous, new target reached
    r = Spring(0, 100, stiffness=100, damping=10)
    pos, vel = r.retarget(200, current_time=0.3)
    assert abs(pos - Spring(0, 100, stiffness=100, damping=10).value(0.3)) < 1e-9
    tail = r.sample_until_done()
    print(f"retarget at t=0.3: pos={pos:.1f} vel={vel:.1f} -> settles at "
          f"{tail[-1][1]:.2f} in {tail[-1][0]:.3f}s")
    assert abs(tail[-1][1] - 200) < 0.6

    print("== Drag inertia + elastic constraints ==")
    x = inertia_position(0, velocity=800, t=1.0)
    print(f"inertia: v0=800 -> x(1s)={x:.1f}, asymptote={800 * 0.8 * 0.2:.1f}")
    assert abs(x - 800 * 0.8 * 0.2 * (1 - math.exp(-5))) < 1e-6
    assert inertia_velocity(800, 1.0) < 10, "velocity decays to near zero"
    assert inertia_position(0, 800, 0.0) == 0.0
    assert apply_elastic(150, 0, 100, elastic=0.35) == 100 + 50 * 0.35
    assert apply_elastic(150, 0, 100, elastic=0.0) == 100.0, "elastic 0 = hard stop"
    assert apply_elastic(150, 0, 100, elastic=1.0) == 150.0, "elastic 1 = full motion"
    assert apply_elastic(50, 0, 100) == 50, "inside bounds unchanged"
    print("elastic(150, bounds 0..100, 0.35) =", apply_elastic(150, 0, 100, 0.35))

    print("== Scroll mapping + FLIP + stagger ==")
    y = map_range(0.5, 0, 1, 0, -300)
    print(f"scroll: progress 0.5 -> y={y} (parallax -300 at full scroll)")
    assert y == -150
    assert map_range(0, 0, 1, 0, -300) == 0
    assert map_range(1, 0, 1, 0, -300) == -300
    assert map_range(1.5, 0, 1, 0, -300) == -300, "clamped past the end"
    inv = flip_invert(first=(0, 0, 100, 100), last=(200, 50, 200, 50))
    print("FLIP invert:", inv)
    assert inv == {"dx": -200, "dy": -50, "scale_x": 0.5, "scale_y": 2.0}
    assert flip_invert((10, 20, 50, 50), (10, 20, 50, 50)) == {
        "dx": 0, "dy": 0, "scale_x": 1.0, "scale_y": 1.0}
    delays = [stagger_delay(i, 0.1) for i in range(5)]
    print("stagger delays:", delays)
    assert delays == [0.0, 0.1, 0.2, 0.30000000000000004, 0.4] or delays == [0.0, 0.1, 0.2, 0.3, 0.4]
    centre = [stagger_delay(i, 0.1, from_center=True, count=5) for i in range(5)]
    assert centre[2] == 0.0 and centre[0] == centre[4] == 0.2

    # -- figure: three spring regimes + inertia ---------------------------
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        t = [i / 120 for i in range(0, 241)]
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7))
        for spr, label in [
            (Spring(0, 100, stiffness=100, damping=10), "underdamped (damping 10)"),
            (Spring(0, 100, stiffness=100, damping=20), "critically damped (20)"),
            (Spring(0, 100, stiffness=100, damping=40), "overdamped (40)"),
        ]:
            ax1.plot(t, [spr.value(x) for x in t], label=label)
        ax1.axhline(100, color="gray", linestyle="--", linewidth=0.8)
        ax1.set_title("Spring regimes: 0 -> 100 (stiffness 100, mass 1)")
        ax1.set_xlabel("time (s)")
        ax1.set_ylabel("position")
        ax1.legend()
        ax1.grid(alpha=0.3)
        ti = [i / 120 for i in range(0, 121)]
        ax2.plot(ti, [inertia_position(0, 800, x) for x in ti],
                 label="drag inertia (v0=800)")
        ax2.plot(ti, [apply_elastic(100 + 60 * math.sin(x * 6), 0, 100, 0.35)
                       for x in ti], label="elastic overshoot (bound 100)")
        ax2.set_title("Drag release: inertia decay and elastic constraint")
        ax2.set_xlabel("time (s)")
        ax2.set_ylabel("position")
        ax2.legend()
        ax2.grid(alpha=0.3)
        fig.tight_layout()
        out = os.path.join(HERE, "motion-demo-springs.png")
        fig.savefig(out, dpi=100)
        print("figure saved:", out)
    except Exception as exc:  # pragma: no cover - figure is a bonus
        print("figure skipped:", exc)

    print("checks passed")


if __name__ == "__main__":
    main()
