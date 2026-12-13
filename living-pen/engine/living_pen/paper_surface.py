"""Deterministic procedural paper for the existing Living Pen scene renderer.

An artistic approximation, not calibrated physical media or sampled assets.
"""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Profile:
    rgb: tuple
    grain: float
    fibers: float
    mobility: float


PROFILES = {
    "parchment": Profile((245,238,222), .066, .21, .52),
    "cold_press": Profile((250,248,242), .106, .17, .70),
    "washi": Profile((246,242,232), .048, .50, .86),
    "hot_press": Profile((252,251,248), .026, .06, .38),
    "midnight_vellum": Profile((18,23,40), .068, .29, .46),
}


@dataclass(frozen=True)
class PaperSurface:
    canvas: np.ndarray
    mobility: np.ndarray


def field(rng, w, h, step_x, step_y):
    x = np.arange(w, dtype=np.float32) / step_x
    y = np.arange(h, dtype=np.float32) / step_y
    ix, iy = x.astype(int), y.astype(int)
    u, v = x-ix, y-iy
    q = rng.uniform(-1,1,(int(iy[-1])+2,int(ix[-1])+2)).astype(np.float32)
    left = (1-v[:,None])*q[iy[:,None],ix] + v[:,None]*q[iy[:,None]+1,ix]
    right = (1-v[:,None])*q[iy[:,None],ix+1] + v[:,None]*q[iy[:,None]+1,ix+1]
    return (1-u)*left+u*right


def make_surface(width, height, name, seed, *, background=None):
    if not isinstance(name,str) or name not in PROFILES:
        raise ValueError("unknown paper profile")
    if (type(width) is not int or type(height) is not int
            or not 1 <= width <= 768 or not 1 <= height <= 768):
        raise ValueError("paper dimensions outside studio limits")
    p = PROFILES[name]
    rng = np.random.default_rng(np.random.SeedSequence([seed, 82449]))
    grain = .68*field(rng,width,height,3,3) + .32*field(rng,width,height,16,17)
    fibers = field(rng,width,height,27,2)
    tooth = np.clip(grain+p.fibers*fibers, -1, 1)
    multiplier = 1 + p.grain*tooth
    base = np.array(p.rgb if background is None else background, dtype=np.float32)
    # On dark paper add restrained local variation, rather than crushing the shadows.
    canvas = np.clip(base + np.maximum(base, 76)*(multiplier[...,None]-1), 0, 255).astype(np.float32)
    mobility = np.clip(p.mobility + .15*tooth, .05, 1)
    canvas.setflags(write=False)
    mobility.setflags(write=False)
    return PaperSurface(canvas, mobility)
