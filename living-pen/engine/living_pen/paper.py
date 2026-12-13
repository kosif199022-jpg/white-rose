"""Stage 3a, real part: a procedural paper sheet for the wet-media simulation (``media.py``).

A sheet is three float32 maps on the same grid, all deterministic from a seed:

* ``height``  0..1  - grain relief (fibres + tooth). Pigment settles in the valleys (granulation).
* ``absorb``  0..1  - how fast the sheet drinks water at each cell (sizing varies with fibre density).
* ``fibre``   0..1  - fibre direction strength, used to bias capillary spread along the fibres.

Model: band-limited noise (sum of octaves of smoothed white noise) plus directional fibre streaks
made by smoothing noise along one axis. This is a texture model, not a measured paper scan; the
presets below are tuned by eye (cold-press, hot-press, rice paper), and say so.

Numpy only.
"""
from __future__ import annotations

import numpy as np

PRESETS = {
    # name: (tooth scale px, tooth amount, fibre length px, fibre amount, mean absorbency, absorbency spread)
    "cold_press": (6.0, 0.75, 18, 0.25, 0.35, 0.20),
    "hot_press": (3.0, 0.30, 12, 0.15, 0.20, 0.10),
    "rice": (2.0, 0.20, 40, 0.70, 0.70, 0.25),
}


def _blur(a, r, axis=None):
    """Box blur of radius r (repeated 3x ~ gaussian), along one axis or both; wraps at the edges."""
    r = max(1, int(round(r)))
    axes = (0, 1) if axis is None else (axis,)
    for ax in axes:
        for _ in range(3):
            c = np.cumsum(np.concatenate([a.take(range(-r - 1, 0), axis=ax), a, a.take(range(r), axis=ax)], axis=ax),
                          axis=ax)
            n = a.shape[ax]
            a = (c.take(range(2 * r + 1, 2 * r + 1 + n), axis=ax) - c.take(range(0, n), axis=ax)) / (2 * r + 1)
    return a


def _norm(a):
    lo, hi = float(a.min()), float(a.max())
    return (a - lo) / (hi - lo) if hi > lo else np.zeros_like(a)


def noise(shape, scale, rng, octaves=3):
    """Band-limited noise in 0..1: octaves of blurred white noise, finest weighted least."""
    out = np.zeros(shape, np.float64)
    amp, s, tot = 1.0, float(scale), 0.0
    for _ in range(octaves):
        out += amp * _blur(rng.standard_normal(shape), s)
        tot += amp
        amp *= 0.5
        s = max(1.0, s / 2)
    return _norm(out / tot)


def make_paper(width, height, preset="cold_press", seed=0, fibre_angle="h"):
    """Paper maps {"height", "absorb", "fibre", "preset", "seed"} of shape (height, width)."""
    if preset not in PRESETS:
        raise KeyError(f"unknown paper {preset!r}; known: {sorted(PRESETS)}")
    tooth_s, tooth_a, fib_len, fib_a, abs_m, abs_s = PRESETS[preset]
    rng = np.random.default_rng(seed)
    shape = (int(height), int(width))
    tooth = noise(shape, tooth_s, rng)
    axis = 1 if fibre_angle == "h" else 0
    fib = _norm(_blur(_blur(rng.standard_normal(shape), 1), fib_len, axis=axis))
    h = _norm(tooth_a * tooth + fib_a * fib)
    density = noise(shape, tooth_s * 4, rng, octaves=2)
    absorb = np.clip(abs_m + abs_s * (density - 0.5) * 2 + 0.15 * (fib - 0.5), 0.02, 0.98)
    return {"height": h.astype(np.float32), "absorb": absorb.astype(np.float32), "fibre": fib.astype(np.float32),
            "preset": preset, "seed": seed}


def shade(paper, light=(-1.0, -1.0), strength=0.35, base=(246, 242, 232)):
    """RGB uint8 image of the bare sheet lit from `light` (emboss of the height map)."""
    h = paper["height"].astype(np.float64)
    gy, gx = np.gradient(h)
    lx, ly = light
    n = np.hypot(lx, ly) or 1.0
    lit = 1.0 + strength * (gx * lx + gy * ly) / n * 4
    img = np.clip(np.array(base, np.float64)[None, None, :] * lit[..., None], 0, 255)
    return img.astype(np.uint8)
