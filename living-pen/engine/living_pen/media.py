"""Stage 3b, real part: wet ink / watercolour on paper, and Kubelka-Munk colour.

A small, honest version of Curtis et al. 1997 ("Computer-Generated Watercolor"):

* the wet area is a mask; water spreads inside it and creeps into dry paper where the sheet
  is absorbent (``paper.absorb``) and the neighbour is wet enough (capillary flow, biased by
  the fibres);
* suspended pigment diffuses with the water; evaporation is faster at the edge of the wet
  area, so pigment flows to the rim and dries there darker (edge darkening, the coffee ring);
* pigment settles faster in the paper's valleys (granulation, ``paper.height``);
* the deposited thickness of each pigment is turned into colour with Kubelka-Munk optics
  (mix K and S by amount, then the reflectance of a layer of that thickness over the paper).

The shallow-water velocity solver, the capillary layer and back-runs / blooms from re-wetting are in
``wetflow.py`` (``FlowState`` extends this class). Not done here (still prose):
16+ spectral bands (this is 3 bands, RGB), measured pigment data. The K/S values below follow
the table in Curtis et al. 1997 (RGB, as published); treat them as a starting palette.

    from living_pen import paper, media
    p = paper.make_paper(256, 256, seed=1)
    s = media.State(p)
    s.stroke([(40, 128), (216, 128)], radius=18, pigment="french_ultramarine", amount=0.8)
    s.run(120); img = s.render()          # RGB uint8

Numpy only, deterministic.
"""
from __future__ import annotations

import numpy as np

from living_pen.paper import _blur

# K (absorption) and S (scattering) per R, G, B channel, per unit thickness.
PIGMENTS = {
    "quinacridone_rose": ((0.22, 1.47, 0.57), (0.05, 0.003, 0.03)),
    "indian_red": ((0.46, 1.07, 1.50), (1.28, 0.38, 0.21)),
    "cadmium_yellow": ((0.10, 0.36, 3.45), (0.97, 0.65, 0.007)),
    "hookers_green": ((1.62, 0.61, 1.64), (0.01, 0.012, 0.003)),
    "cerulean_blue": ((1.52, 0.32, 0.25), (0.06, 0.26, 0.40)),
    "burnt_umber": ((0.74, 1.54, 2.10), (0.09, 0.09, 0.09)),
    "french_ultramarine": ((0.86, 0.86, 0.06), (0.005, 0.005, 0.09)),
    "sumi_ink": ((3.0, 3.0, 3.0), (0.02, 0.02, 0.02)),
}


def km_layer(K, S, x, Rg):
    """Kubelka-Munk reflectance of a layer (absorption K, scattering S, thickness x) over a
    background of reflectance Rg. Arrays broadcast; S must be > 0."""
    K = np.asarray(K, np.float64)
    S = np.maximum(np.asarray(S, np.float64), 1e-6)
    x = np.asarray(x, np.float64)
    a = 1.0 + K / S
    b = np.sqrt(a * a - 1.0)
    bsx = np.maximum(b * S * x, 1e-9)
    coth = 1.0 / np.tanh(bsx)
    return (1.0 - Rg * (a - b * coth)) / (a - Rg + b * coth)


def km_mix(amounts):
    """Mix pigments {name: amount} -> (K, S, total). K and S are amount-weighted means."""
    tot = sum(amounts.values())
    if tot <= 0:
        return np.zeros(3), np.full(3, 1e-6), 0.0
    K = sum(np.array(PIGMENTS[n][0]) * a for n, a in amounts.items()) / tot
    S = sum(np.array(PIGMENTS[n][1]) * a for n, a in amounts.items()) / tot
    return K, S, tot


def _lap(a):
    return np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1) - 4 * a


def _nb_max(a):
    return np.maximum.reduce([np.roll(a, 1, 0), np.roll(a, -1, 0), np.roll(a, 1, 1), np.roll(a, -1, 1)])


class State:
    """Wet-media state on a paper sheet: water, wet mask, suspended and deposited pigment."""

    def __init__(self, paper, evaporation=0.012, diffusion=0.18, settle=0.02, granulation=1.5, edge_flow=0.25,
                 capillary=0.35, rim_radius=3):
        self.paper = paper
        self.h, self.w = paper["height"].shape
        self.water = np.zeros((self.h, self.w))
        self.wet = np.zeros((self.h, self.w), bool)
        self.sus = {}                     # pigment -> suspended amount per cell
        self.dep = {}                     # pigment -> deposited thickness per cell
        self.evaporation, self.diffusion, self.settle = evaporation, diffusion, settle
        self.granulation, self.edge_flow, self.capillary = granulation, edge_flow, capillary
        self.rim_radius = rim_radius
        self.steps = 0

    def _disc_mask(self, points, radius):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        m = np.zeros((self.h, self.w), bool)
        pts = [tuple(map(float, p)) for p in points]
        if len(pts) == 1:
            pts = pts * 2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            L2 = dx * dx + dy * dy or 1e-9
            t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1)
            m |= (xx - x0 - t * dx) ** 2 + (yy - y0 - t * dy) ** 2 <= radius * radius
        return m

    def stroke(self, points, radius, pigment, amount=0.5, water=1.0, mask=None):
        """Lay a wet stroke (polyline of (x, y) with a radius, or a boolean mask) carrying pigment."""
        if pigment not in PIGMENTS:
            raise KeyError(f"unknown pigment {pigment!r}; known: {sorted(PIGMENTS)}")
        m = self._disc_mask(points, radius) if mask is None else np.asarray(mask, bool)
        self.wet |= m
        self.water[m] = np.maximum(self.water[m], water)
        self.sus.setdefault(pigment, np.zeros((self.h, self.w)))[m] += amount
        self.dep.setdefault(pigment, np.zeros((self.h, self.w)))
        return int(m.sum())

    def step(self):
        p = self.paper
        wet = self.wet
        wf = wet.astype(np.float64)
        # 1) capillary creep into dry, absorbent paper next to well-wetted cells (fibres help)
        reach = _nb_max(self.water * wf)
        grow = (~wet) & (reach > 0.35) & (p["absorb"] * (0.7 + 0.6 * p["fibre"]) > 1 - self.capillary * reach)
        if grow.any():
            self.water[grow] = reach[grow] * 0.5
            self.wet = wet = wet | grow
            wf = wet.astype(np.float64)
        # 2) water levels out inside the wet area (no flow across the dry boundary)
        nbw = (np.roll(wf, 1, 0) + np.roll(wf, -1, 0) + np.roll(wf, 1, 1) + np.roll(wf, -1, 1))
        lap_in = (np.roll(self.water * wf, 1, 0) + np.roll(self.water * wf, -1, 0) + np.roll(self.water * wf, 1, 1)
                  + np.roll(self.water * wf, -1, 1)) - nbw * self.water
        self.water = np.where(wet, self.water + self.diffusion * lap_in, 0.0)
        # 3) evaporation, faster where the wet area meets dry paper (fewer wet neighbours)
        edge = 1.0 - nbw / 4.0
        evap = self.evaporation * (1.0 + 3.0 * edge) * wf
        self.water = np.maximum(self.water - evap, 0.0)
        # 4) pigment: diffuses with water, is pulled toward the evaporating rim, settles into valleys
        rim_pull = np.where(wet, 1.0 - _blur(wf, self.rim_radius), 0.0)   # rises toward the edge, several px deep
        for name, g in self.sus.items():
            gw = g * wf
            nb = (np.roll(gw, 1, 0) + np.roll(gw, -1, 0) + np.roll(gw, 1, 1) + np.roll(gw, -1, 1)) - nbw * g
            g = np.where(wet, g + self.diffusion * 0.5 * nb, 0.0)
            # move a share of pigment from each cell to its most "rim" wet neighbour (edge darkening)
            moved = np.zeros_like(g)
            give = self.edge_flow * g * wf
            for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
                nb_rim = np.roll(rim_pull, sh, ax)
                nb_wet = np.roll(wf, sh, ax)
                share = give * np.clip((nb_rim - rim_pull) * 8, 0, 1) * nb_wet / 4.0
                moved -= share
                moved += np.roll(share, -sh, ax)
            g = g + moved
            # granulation: suspended pigment slides into the paper's valleys before it settles
            hgt = p["height"]
            moved = np.zeros_like(g)
            give = self.granulation * 0.25 * g * wf
            for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
                drop = np.clip(hgt - np.roll(hgt, sh, ax), 0, 1) * np.roll(wf, sh, ax)
                share = give * drop / 4.0
                moved -= share
                moved += np.roll(share, -sh, ax)
            g = g + moved
            rate = self.settle * (1.0 + self.granulation * (1.0 - p["height"]))
            d = rate * g
            self.dep[name] += d
            self.sus[name] = g - d
        # 5) cells that ran dry drop all their remaining pigment where they are
        dried = wet & (self.water <= 1e-3)
        if dried.any():
            for name in self.sus:
                self.dep[name][dried] += self.sus[name][dried]
                self.sus[name][dried] = 0.0
            self.wet = wet & ~dried
            self.water[dried] = 0.0
        self.steps += 1

    def run(self, n):
        for _ in range(int(n)):
            self.step()
            if not self.wet.any():
                break
        return self

    def dry(self):
        """Finish: everything still suspended is deposited where it is."""
        for name in self.sus:
            self.dep[name] += self.sus[name]
            self.sus[name][:] = 0.0
        self.water[:] = 0.0
        self.wet[:] = False
        return self

    def thickness(self):
        return sum(self.dep.values()) if self.dep else np.zeros((self.h, self.w))

    def render(self, paper_rgb=(246, 242, 232), scale=0.35):
        """RGB uint8: the deposited pigments as one KM layer over the paper colour."""
        Rg = np.array(paper_rgb, np.float64) / 255.0
        Rg = np.broadcast_to(Rg, (self.h, self.w, 3)) * (0.94 + 0.06 * self.paper["height"][..., None])
        tot = self.thickness()
        if not self.dep:
            return np.clip(Rg * 255, 0, 255).astype(np.uint8)
        K = np.zeros((self.h, self.w, 3))
        S = np.zeros((self.h, self.w, 3))
        for name, d in self.dep.items():
            k, s = PIGMENTS[name]
            K += d[..., None] * np.array(k)
            S += d[..., None] * np.array(s)
        safe = np.maximum(tot, 1e-9)[..., None]
        R = km_layer(K / safe, S / safe, tot[..., None] * scale, Rg)
        R = np.where(tot[..., None] > 1e-6, R, Rg)
        return np.clip(R * 255, 0, 255).astype(np.uint8)


def edge_darkening(dep, mask):
    """Mean deposit on the mask's 2-px rim divided by the mean in its interior (> 1 = darker edge)."""
    m = np.asarray(mask, bool)
    inner = m.copy()
    for _ in range(2):
        inner &= np.roll(inner, 1, 0) & np.roll(inner, -1, 0) & np.roll(inner, 1, 1) & np.roll(inner, -1, 1)
    rim = m & ~inner
    return float(dep[rim].mean() / max(dep[inner].mean(), 1e-12))
