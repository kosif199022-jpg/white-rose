"""Stage 3d, real part: glazing - dried washes stacked as Kubelka-Munk layers.

Curtis et al. 1997 section 5: each dried wash is a layer with its own reflectance R and
transmittance T per channel (Kubelka-Munk, from the layer's K, S and thickness):

    a = 1 + K/S,  b = sqrt(a^2 - 1),  c = a sinh(bSx) + b cosh(bSx)
    R = sinh(bSx) / c,                T = b / c

and two layers combine (top 1 over bottom 2) by the KM composition rule, which counts the light
bouncing between them:

    R = R1 + T1^2 R2 / (1 - R1' R2),  T = T1 T2 / (1 - R1' R2)

(R1' is the top layer's reflectance seen from below: equal to R1 for one uniform layer, kept
separately for a composed stack so the rule stays associative).
The stack sits over the paper (reflectance Rg). One layer over the paper gives exactly
``media.km_layer``; a thin transparent glaze over a dry wash tints it (blue over yellow reads
green); swapping the order of two glazes changes the colour, as it does on paper.

    from living_pen import paper, wetflow, glaze
    p = paper.make_paper(128, 128, seed=1)
    stack = glaze.Stack(p)
    a = wetflow.FlowState(p); a.stroke([(50, 64)], 30, "cadmium_yellow", 0.6); a.run(800)
    stack.add(a)                          # dries the wash and keeps it as a layer
    b = wetflow.FlowState(p); b.stroke([(80, 64)], 30, "french_ultramarine", 0.5); b.run(800)
    stack.add(b)
    img = stack.render()

Still prose: spectral bands (this is RGB), re-wetting a lower layer through an upper one.
Numpy only, deterministic.
"""
from __future__ import annotations

import numpy as np

from living_pen.media import PIGMENTS


def km_rt(K, S, x):
    """Kubelka-Munk (R, T) of a layer with absorption K, scattering S and thickness x (arrays broadcast)."""
    K = np.asarray(K, np.float64)
    S = np.maximum(np.asarray(S, np.float64), 1e-6)
    x = np.maximum(np.asarray(x, np.float64), 0.0)
    a = 1.0 + K / S
    b = np.maximum(np.sqrt(a * a - 1.0), 1e-12)   # K = 0: the limit R = Sx / (1 + Sx) still comes out
    bsx = np.minimum(b * S * x, 300.0)       # cosh overflows past ~700; the layer is opaque long before
    sh, ch = np.sinh(bsx), np.cosh(bsx)
    c = a * sh + b * ch
    return sh / c, b / c


def compose(top, bottom):
    """KM composition of two layers, `top` over `bottom`.

    A layer is (R, T) for a single uniform layer (same reflectance from both sides) or (R_top,
    R_bottom, T) for a stack, which is what this returns, so composition stays exact and
    associative: compose(a, compose(b, c)) == compose(compose(a, b), c).
    """
    Ra, Rab, Ta = _three(top)
    Rb, Rbb, Tb = _three(bottom)
    d = 1.0 - Rab * Rb
    return Ra + Ta * Ta * Rb / d, Rbb + Tb * Tb * Rab / d, Ta * Tb / d


def _three(layer):
    if len(layer) == 2:
        R, T = layer
        return R, R, T
    return layer


def over_ground(layer, Rg):
    """Reflectance of a layer ((R, T) or (R_top, R_bottom, T)) over an opaque ground of reflectance Rg."""
    Rt, Rb, T = _three(layer)
    return Rt + T * T * Rg / (1.0 - Rb * Rg)


def layer_from_deposits(dep, scale=0.35):
    """(R, T) per pixel and channel (HxWx3) from {pigment: thickness map}, amount-weighted K and S."""
    names = list(dep)
    if not names:
        raise ValueError("a glaze needs at least one pigment")
    shape = dep[names[0]].shape
    K = np.zeros(shape + (3,))
    S = np.zeros(shape + (3,))
    tot = np.zeros(shape)
    for n in names:
        if n not in PIGMENTS:
            raise KeyError(f"unknown pigment {n!r}")
        k, s = PIGMENTS[n]
        d = np.maximum(np.asarray(dep[n], np.float64), 0.0)
        K += d[..., None] * np.array(k)
        S += d[..., None] * np.array(s)
        tot += d
    safe = np.maximum(tot, 1e-9)[..., None]
    R, T = km_rt(K / safe, S / safe, tot[..., None] * scale)
    empty = (tot <= 1e-9)[..., None]
    return np.where(empty, 0.0, R), np.where(empty, 1.0, T)


class Stack:
    """Glazes over one sheet, bottom first."""

    def __init__(self, paper, paper_rgb=(246, 242, 232), scale=0.35):
        self.paper = paper
        self.h, self.w = paper["height"].shape
        self.scale = scale
        Rg = np.array(paper_rgb, np.float64) / 255.0
        self.Rg = np.broadcast_to(Rg, (self.h, self.w, 3)) * (0.94 + 0.06 * paper["height"][..., None])
        self.layers = []                     # list of (name, R, T), bottom first

    def add(self, state, name=None):
        """Dry a wet-media state (``media.State`` or ``wetflow.FlowState``) and keep it as the new top glaze."""
        state.dry()
        if state.paper is not self.paper and state.paper["height"].shape != (self.h, self.w):
            raise ValueError("the wash is on a sheet of another size")
        R, T = layer_from_deposits(state.dep, self.scale)
        self.layers.append((name or f"glaze{len(self.layers) + 1}", R, T))
        return len(self.layers)

    def add_deposits(self, dep, name=None):
        R, T = layer_from_deposits(dep, self.scale)
        self.layers.append((name or f"glaze{len(self.layers) + 1}", R, T))
        return len(self.layers)

    def reflectance(self, order=None):
        """Reflectance over the paper (HxWx3, 0..1); `order` lists layer indices bottom first."""
        idx = range(len(self.layers)) if order is None else order
        R = self.Rg
        for i in idx:                        # walking up: each new glaze goes over what is below
            _, Rl, Tl = self.layers[i]
            R = over_ground((Rl, Tl), R)
        return R

    def render(self, order=None):
        return np.clip(self.reflectance(order) * 255, 0, 255).astype(np.uint8)
