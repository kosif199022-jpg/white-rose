"""Deterministic airborne spray in metres. Independent of renderer and frame rate."""
from dataclasses import dataclass
from math import exp, pi, sin, cos, isfinite
from random import Random


def _number(x, low, high):
    if type(x) not in (int, float) or not low <= x <= high or not isfinite(x):
        raise ValueError("invalid splash parameter")
    return x


@dataclass(frozen=True)
class Drop:
    delay: float
    vx: float
    vy: float
    vz: float
    radius: float

    def position(self, elapsed, wind=0.0):
        """World x, height, depth. None before emission and after water contact."""
        t = _number(elapsed, -86400, 86400) - self.delay
        _number(wind, -50, 50)
        if t < 0 or t > 2 * self.vy / 9.81:
            return None
        drag = 0.12 / (self.radius + 0.03)
        travel = (1 - exp(-drag * t)) / drag
        return (
            self.vx * travel + wind * (t - travel),
            max(0.0, self.vy * t - 4.905 * t * t),
            self.vz * travel,
        )


def crown(seed, speed, count=350):
    """Sample a corrugated outward sheet, returning immutable droplet trajectories."""
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("expected unsigned 32-bit seed")
    if type(count) is not int or not 1 <= count <= 5000:
        raise ValueError("count must be 1..5000")
    _number(speed, 0.01, 20)
    rng = Random(seed)
    phase = rng.uniform(0, 2 * pi)
    drops = []
    for index in range(count):
        angle = 2 * pi * (index + rng.random()) / count
        ridge = 0.5 + 0.5 * sin(9 * angle + phase) * cos(4 * angle)
        v = speed * rng.uniform(0.42, 1.1)
        elevation = 0.55 + 0.69 * ridge + rng.uniform(-0.21, 0.21)
        h = v * cos(elevation)
        drops.append(
            Drop(
                rng.uniform(0, 0.074),
                h * cos(angle),
                v * sin(elevation),
                h * sin(angle),
                rng.uniform(0.0015, 0.010),
            )
        )
    return tuple(drops)


def project_spray(
    drops,
    elapsed,
    origin,
    pixels_per_metre,
    wind=0.0,
    exposure=1 / 96,
    depth_scale=0.17,
):
    """Clipped exposure segments (x0, y0, x1, y1, radius_px), y down."""
    _number(elapsed, -86399, 86399)
    _number(wind, -50, 50)
    _number(exposure, 0.00001, 1)
    _number(depth_scale, -1, 1)
    scale = _number(pixels_per_metre, 0.01, 100000)
    ox, oy = origin
    _number(ox, -1e6, 1e6)
    _number(oy, -1e6, 1e6)
    if not isinstance(drops, (list, tuple)) or len(drops) > 5000:
        raise ValueError("expected at most 5000 drops")
    result = []
    for drop in drops:
        if not isinstance(drop, Drop):
            raise ValueError("expected a Drop from crown")
        now = drop.position(elapsed, wind)
        if now is None:
            continue
        prev = drop.position(max(drop.delay, elapsed - exposure), wind)
        x, y, z = now
        a, b, c = prev
        result.append(
            (
                ox + scale * a,
                oy + scale * (depth_scale * c - b),
                ox + scale * x,
                oy + scale * (depth_scale * z - y),
                scale * drop.radius,
            )
        )
    return result
