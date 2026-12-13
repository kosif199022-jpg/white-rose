"""Stage 3c, real part: the shallow-water layer, the capillary layer and back-runs (blooms).

``media.State`` spreads water by diffusion. This module adds the three parts of Curtis et al. 1997
("Computer-Generated Watercolor", sections 4.3-4.6) that were still prose, in a small honest form:

* **Shallow water.** Water depth ``water`` and a velocity field (``u``, ``v``) inside the wet area.
  Velocity follows the shallow-water momentum equation: pushed down the gradient of the free
  surface (water depth + paper relief x ``slope``, minus an optional ``tilt`` of the whole sheet:
  ``tilt=(0, 0.01)`` means the bed drops 0.01 per cell towards +y, so water runs down the page),
  minus drag, plus viscosity, with upwind self-advection. Water and suspended pigment move by
  upwind fluxes across cell faces, so both are conserved to rounding. No flow crosses the edge of
  the wet area (the wet mask is a wall). A lower surface near the rim (``edge_flow``) pulls water
  and pigment outward: the coffee-ring edge appears from the flow, not from a painted rule.
* **Capillary layer.** The sheet drinks surface water into a saturation map ``sat`` up to a
  per-cell capacity (from ``paper["absorb"]``). Saturation diffuses from wetter to drier cells once
  it passes ``sigma``; a dry cell whose saturation passes ``delta`` joins the wet area. That is how
  the wash grows into the sheet, faster along absorbent fibres.
* **Back-runs / blooms.** ``rewet()`` drops clear water on a drying wash. Water lifts part of the
  deposited pigment back into suspension (``desorb``, less for staining pigments), and the capillary
  front that runs out into the damp paper carries pigment with it (``bloom``). Where the front
  stalls the pigment drops: a pale centre with a dark, ragged edge.

Optional (``pressure_iters > 0``): a pressure projection that relaxes the divergence of the flow
inside the wet area (Curtis 4.3.1), solved by over-relaxed red-black Gauss-Seidel. Dried washes can
be stacked as glazes with ``glaze.Stack``.

Still not done (prose): measured pigment K/S, 16 spectral bands, GPU speed.

    from living_pen import paper, wetflow
    s = wetflow.FlowState(paper.make_paper(160, 160, seed=1))
    s.stroke([(80, 80)], 40, "french_ultramarine", 0.6)
    s.run(160)                      # let it start to dry
    s.rewet([(80, 80)], 12, 1.2)    # a drop of clear water
    s.run(500).dry(); img = s.render()

Numpy only, deterministic. All amounts are per cell; one ``step()`` is one time unit, split into
as many sub-steps as the CFL limit needs.
"""
from __future__ import annotations

import math

import numpy as np

from living_pen.media import PIGMENTS, State
from living_pen.paper import _blur

# How strongly each pigment stains the fibres (0 = lifts freely on re-wetting, 1 = never lifts).
STAINING = {
    "quinacridone_rose": 0.55,
    "indian_red": 0.35,
    "cadmium_yellow": 0.30,
    "hookers_green": 0.60,
    "cerulean_blue": 0.20,
    "burnt_umber": 0.25,
    "french_ultramarine": 0.15,
    "sumi_ink": 0.85,
}


def _shift(a, dy, dx):
    """a moved by (dy, dx) with zeros coming in (no wrap-around)."""
    out = np.zeros_like(a)
    h, w = a.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = a[ys, xs]
    return out


_DIRS = ((0, 1), (0, -1), (1, 1), (1, -1))   # (axis, step)


def _nb(a, ax, sh):
    """Value of the neighbour at +sh along axis ax, zero past the border."""
    return _shift(a, -sh, 0) if ax == 0 else _shift(a, 0, -sh)


class FlowState(State):
    """Wet media with a shallow-water velocity field, a capillary layer and re-wetting."""

    def __init__(self, paper, gravity=1.0, slope=0.6, tilt=(0.0, 0.0), drag=0.08, viscosity=0.1,
                 edge_flow=0.2, rim_radius=3, absorb_rate=0.01, cap_min=0.15, cap_max=0.55,
                 cap_rate=0.12, sigma=0.12, delta=0.15, sat_evaporation=0.0015, evaporation=0.004,
                 rim_evaporation=2.0, settle=0.012, granulation=1.2, desorb=0.06, bloom=0.5, max_substeps=40,
                 pressure_iters=0):
        super().__init__(paper, evaporation=evaporation, settle=settle, granulation=granulation,
                         edge_flow=edge_flow, rim_radius=rim_radius)
        self.gravity, self.slope, self.tilt = float(gravity), float(slope), tuple(map(float, tilt))
        self.drag, self.viscosity = float(drag), float(viscosity)
        self.absorb_rate, self.cap_rate = float(absorb_rate), float(cap_rate)
        self.sigma, self.delta = float(sigma), float(delta)
        self.sat_evaporation, self.rim_evaporation = float(sat_evaporation), float(rim_evaporation)
        self.desorb, self.bloom, self.max_substeps = float(desorb), float(bloom), int(max_substeps)
        self.pressure_iters = int(pressure_iters)
        a = paper["absorb"].astype(np.float64)
        self.capacity = cap_min + (cap_max - cap_min) * a
        self.sat = np.zeros((self.h, self.w))
        self.u = np.zeros((self.h, self.w))           # x velocity, cells / time unit
        self.v = np.zeros((self.h, self.w))           # y velocity
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        # paper relief plus a tilt of the whole sheet: the "bed" the water lies on
        self.bed = self.slope * paper["height"].astype(np.float64) - self.tilt[0] * xx - self.tilt[1] * yy
        self.substeps = 0

    # ----------------------------------------------------------------- strokes
    def stroke(self, points, radius, pigment, amount=0.5, water=1.0, mask=None):
        n = super().stroke(points, radius, pigment, amount, water, mask)
        for name in self.sus:
            STAINING.setdefault(name, 0.5)
        return n

    def rewet(self, points, radius, water=1.0, mask=None):
        """Drop clear water (no pigment) on the sheet: the start of a back-run where the wash is damp."""
        m = self._disc_mask(points, radius) if mask is None else np.asarray(mask, bool)
        self.wet |= m
        self.water[m] += water
        return int(m.sum())

    # ----------------------------------------------------------------- physics
    def _faces(self, wf):
        """Face masks: x-face between (i, j) and (i, j+1); y-face between (i, j) and (i+1, j)."""
        fx = wf[:, :-1] * wf[:, 1:]
        fy = wf[:-1, :] * wf[1:, :]
        return fx, fy

    def _velocity(self, dt, wf, fx, fy):
        h = self.water
        rim = (1.0 - _blur(wf, self.rim_radius)) * wf if self.edge_flow else 0.0
        eta = h + self.bed - self.edge_flow * rim
        gx_face = (eta[:, 1:] - eta[:, :-1]) * fx            # surface slope on each wet face
        gy_face = (eta[1:, :] - eta[:-1, :]) * fy
        gx = np.zeros_like(h)
        gy = np.zeros_like(h)
        nx = np.zeros_like(h)
        ny = np.zeros_like(h)
        gx[:, :-1] += gx_face
        gx[:, 1:] += gx_face
        nx[:, :-1] += fx
        nx[:, 1:] += fx
        gy[:-1, :] += gy_face
        gy[1:, :] += gy_face
        ny[:-1, :] += fy
        ny[1:, :] += fy
        gx /= np.maximum(nx, 1)
        gy /= np.maximum(ny, 1)
        u, v = self.u, self.v
        lap_u = np.zeros_like(u)
        lap_v = np.zeros_like(v)
        adv_u = np.zeros_like(u)
        adv_v = np.zeros_like(v)
        for ax, sh in _DIRS:
            nwf = _nb(wf, ax, sh)
            lap_u += (_nb(u, ax, sh) - u) * nwf
            lap_v += (_nb(v, ax, sh) - v) * nwf
        # upwind self-advection: (u.grad) u
        for comp, adv in ((u, adv_u), (v, adv_v)):
            dxm = (comp - _nb(comp, 1, -1)) * _nb(wf, 1, -1)
            dxp = (_nb(comp, 1, 1) - comp) * _nb(wf, 1, 1)
            dym = (comp - _nb(comp, 0, -1)) * _nb(wf, 0, -1)
            dyp = (_nb(comp, 0, 1) - comp) * _nb(wf, 0, 1)
            adv += np.where(u > 0, u * dxm, u * dxp) + np.where(v > 0, v * dym, v * dyp)
        self.u = (u + dt * (-self.gravity * gx + self.viscosity * lap_u - adv_u)) / (1.0 + dt * self.drag) * wf
        self.v = (v + dt * (-self.gravity * gy + self.viscosity * lap_v - adv_v)) / (1.0 + dt * self.drag) * wf

    def _face_velocity(self, fx, fy):
        return 0.5 * (self.u[:, :-1] + self.u[:, 1:]) * fx, 0.5 * (self.v[:-1, :] + self.v[1:, :]) * fy

    @staticmethod
    def _div(uf, vf, shape):
        """Net outflow velocity of each cell (sum over its faces)."""
        d = np.zeros(shape)
        d[:, :-1] += uf
        d[:, 1:] -= uf
        d[:-1, :] += vf
        d[1:, :] -= vf
        return d

    def _project(self, uf, vf, fx, fy, iters):
        """Pressure projection (Curtis 1997 4.3.1, "relax divergence"): solve the Poisson equation
        sum_nb (p_nb - p) = div on the wet cells (walls = no-flux) by red-black Gauss-Seidel and take
        the pressure gradient off the face velocities, so the flow inside the wet area becomes
        (nearly) divergence-free."""
        shape = self.water.shape
        div = self._div(uf, vf, shape)
        cnt = np.zeros(shape)
        cnt[:, :-1] += fx
        cnt[:, 1:] += fx
        cnt[:-1, :] += fy
        cnt[1:, :] += fy
        ok = cnt > 0
        p = np.zeros(shape)
        yy, xx = np.indices(shape)
        colours = [((yy + xx) % 2 == c) & ok for c in (0, 1)]
        for _ in range(iters):
            for col in colours:
                nb = np.zeros(shape)
                nb[:, :-1] += p[:, 1:] * fx
                nb[:, 1:] += p[:, :-1] * fx
                nb[:-1, :] += p[1:, :] * fy
                nb[1:, :] += p[:-1, :] * fy
                p[col] = 1.9 * (nb[col] - div[col]) / cnt[col] - 0.9 * p[col]     # over-relaxed
        uf = uf - (p[:, 1:] - p[:, :-1]) * fx
        vf = vf - (p[1:, :] - p[:-1, :]) * fy
        # back to the cells: mean of the faces each cell touches
        for comp, faces, axis in ((self.u, uf, 1), (self.v, vf, 0)):
            acc = np.zeros(shape)
            n = np.zeros(shape)
            m = fx if axis == 1 else fy
            if axis == 1:
                acc[:, :-1] += faces; acc[:, 1:] += faces; n[:, :-1] += m; n[:, 1:] += m
            else:
                acc[:-1, :] += faces; acc[1:, :] += faces; n[:-1, :] += m; n[1:, :] += m
            comp[...] = np.where(n > 0, acc / np.maximum(n, 1), 0.0)
        return uf, vf

    def divergence(self):
        """Mean |net outflow velocity| over wet cells (0 = divergence-free flow)."""
        wf = self.wet.astype(np.float64)
        fx, fy = self._faces(wf)
        uf, vf = self._face_velocity(fx, fy)
        d = self._div(uf, vf, wf.shape)
        return float(np.abs(d[self.wet]).mean()) if self.wet.any() else 0.0

    def _transport(self, dt, fx, fy, uf=None, vf=None):
        """Move water and suspended pigment by upwind face fluxes; both are conserved."""
        h = self.water
        if uf is None:
            uf, vf = self._face_velocity(fx, fy)
        # donor-cell water flux (positive = towards +x / +y)
        Fx = np.where(uf > 0, h[:, :-1], h[:, 1:]) * uf * dt
        Fy = np.where(vf > 0, h[:-1, :], h[1:, :]) * vf * dt
        out = np.zeros_like(h)
        out[:, :-1] += np.maximum(Fx, 0)
        out[:, 1:] += np.maximum(-Fx, 0)
        out[:-1, :] += np.maximum(Fy, 0)
        out[1:, :] += np.maximum(-Fy, 0)
        scale = np.where(out > 0.9 * h, 0.9 * h / np.maximum(out, 1e-300), 1.0)
        Fx = Fx * np.where(Fx > 0, scale[:, :-1], scale[:, 1:])
        Fy = Fy * np.where(Fy > 0, scale[:-1, :], scale[1:, :])
        conc = {n: g / np.maximum(h, 1e-12) for n, g in self.sus.items()}
        new_h = h.copy()
        new_h[:, :-1] -= Fx
        new_h[:, 1:] += Fx
        new_h[:-1, :] -= Fy
        new_h[1:, :] += Fy
        for n, c in conc.items():
            Px = Fx * np.where(Fx > 0, c[:, :-1], c[:, 1:])
            Py = Fy * np.where(Fy > 0, c[:-1, :], c[1:, :])
            g = self.sus[n]
            g[:, :-1] -= Px
            g[:, 1:] += Px
            g[:-1, :] -= Py
            g[1:, :] += Py
            np.maximum(g, 0.0, out=g)
        self.water = np.maximum(new_h, 0.0)

    def _capillary(self, dt, wf):
        """Surface water soaks in; saturation spreads; the front carries pigment; damp cells turn wet."""
        room = np.maximum(self.capacity - self.sat, 0.0)
        soak = np.minimum(np.minimum(self.absorb_rate * dt * self.paper["absorb"], self.water), room) * wf
        self.water -= soak
        self.sat += soak
        sat = self.sat
        flows = []
        total = np.zeros_like(sat)
        for ax, sh in _DIRS:
            nsat = _nb(sat, ax, sh)
            nroom = _nb(np.maximum(self.capacity - sat, 0.0), ax, sh)
            f = np.minimum(self.cap_rate * dt * np.maximum(sat - nsat, 0.0), nroom / 4.0) * (sat > self.sigma)
            flows.append((ax, sh, f))
            total += f
        lim = np.where(total > sat, sat / np.maximum(total, 1e-300), 1.0)
        film = np.clip(1.0 - self.water / 0.05, 0.0, 1.0)      # pigment rides the front where the surface is thin
        carry_frac = self.bloom * film / np.maximum(sat, 1e-12)
        moved = {n: np.zeros_like(sat) for n in self.sus}
        dsat = np.zeros_like(sat)
        for ax, sh, f in flows:
            f = f * lim
            dsat -= f
            dsat += _shift(f, sh, 0) if ax == 0 else _shift(f, 0, sh)
            for n, g in self.sus.items():
                p = np.minimum(g * np.minimum(f * carry_frac, 0.25), g / 4.0)
                moved[n] -= p
                moved[n] += _shift(p, sh, 0) if ax == 0 else _shift(p, 0, sh)
        self.sat = np.maximum(sat + dsat, 0.0)
        for n in self.sus:
            self.sus[n] = np.maximum(self.sus[n] + moved[n], 0.0)
        joined = (~self.wet) & (self.sat > self.delta)
        self.wet |= joined
        # the sheet dries: saturation leaves only where no surface water sits on it
        self.sat = np.maximum(self.sat - self.sat_evaporation * dt * (self.water <= 1e-4), 0.0)

    def _pigment_exchange(self, dt, wf):
        hgt = self.paper["height"].astype(np.float64)
        surf = (self.water > 1e-3).astype(np.float64)
        for n, g in self.sus.items():
            rate = self.settle * dt * (1.0 + self.granulation * (1.0 - hgt))
            down = np.minimum(rate * g, g)
            d = self.dep[n]
            up = np.minimum(self.desorb * dt * (1.0 - STAINING.get(n, 0.5)) * d * surf * wf, d)
            self.dep[n] = d + down - up
            self.sus[n] = g - down + up

    def step(self):
        wf = self.wet.astype(np.float64)
        hmax = float(self.water.max()) if self.water.size else 0.0
        speed = float(np.abs(self.u).max() + np.abs(self.v).max()) + math.sqrt(self.gravity * max(hmax, 0.0))
        n = min(self.max_substeps, max(1, math.ceil(speed / 0.4)))
        dt = 1.0 / n
        for _ in range(n):
            wf = self.wet.astype(np.float64)
            fx, fy = self._faces(wf)
            self._velocity(dt, wf, fx, fy)
            uf, vf = self._face_velocity(fx, fy)
            if self.pressure_iters:
                uf, vf = self._project(uf, vf, fx, fy, self.pressure_iters)
            self._transport(dt, fx, fy, uf, vf)
            self._capillary(dt, wf)
            wf = self.wet.astype(np.float64)
            self._pigment_exchange(dt, wf)
            self.substeps += 1
        # evaporation of surface water, faster at the edge of the wet area
        nbw = sum(_nb(wf, ax, sh) for ax, sh in _DIRS)
        edge = 1.0 - nbw / 4.0
        self.water = np.maximum(self.water - self.evaporation * (1.0 + self.rim_evaporation * edge) * wf, 0.0)
        # pigment cannot stay suspended without water: it drops where the surface ran dry
        dry_surface = self.water <= 1e-4
        for name in self.sus:
            self.dep[name][dry_surface] += self.sus[name][dry_surface]
            self.sus[name][dry_surface] = 0.0
        self.water[dry_surface] = 0.0
        # a cell leaves the wet area when the surface is dry and the sheet is no longer damp
        self.wet &= ~(dry_surface & (self.sat < self.delta))
        self.u *= self.wet
        self.v *= self.wet
        self.steps += 1

    def run(self, n):
        for _ in range(int(n)):
            self.step()
            if not self.wet.any() and not (self.sat > self.delta).any():
                break
        return self

    def dry(self):
        super().dry()
        self.sat[:] = 0.0
        self.u[:] = 0.0
        self.v[:] = 0.0
        return self

    # ----------------------------------------------------------------- measures
    def pigment_total(self):
        """Suspended + deposited pigment over the sheet: constant from stroke to dry (to rounding)."""
        return float(sum(self.sus[n].sum() + self.dep[n].sum() for n in self.dep))

    def max_speed(self):
        return float(np.hypot(self.u, self.v).max())

    def report(self):
        return {"steps": self.steps, "substeps": self.substeps, "wet_cells": int(self.wet.sum()),
                "water": float(self.water.sum()), "saturation": float(self.sat.sum()),
                "pigment": self.pigment_total(), "max_speed": self.max_speed()}


def bloom_profile(dep, center, radii):
    """Mean deposit on rings around ``center`` (x, y): one value per (r0, r1) in ``radii``."""
    h, w = dep.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(xx - center[0], yy - center[1])
    return [float(dep[(r >= a) & (r < b)].mean()) for a, b in radii]


def render_program(spec):
    """Run a JSON wash program and return (RGB uint8 image, report dict).

    spec = {"width": 256, "height": 256, "paper": "cold_press", "seed": 1, "physics": {...},
            "ops": [{"op": "stroke", "points": [[x, y], ...], "radius": 20, "pigment": "...", "amount": 0.5},
                    {"op": "run", "steps": 60},
                    {"op": "rewet", "points": [[x, y]], "radius": 10, "water": 1.0},
                    {"op": "glaze"},   # dry this wash as a KM layer and paint the next one over it
                    ...]}
    The sheet is always dried at the end.
    """
    from living_pen import paper as _paper

    if not isinstance(spec, dict):
        raise ValueError("watercolor spec must be a JSON object")
    W, H = int(spec.get("width", 256)), int(spec.get("height", 256))
    if not (8 <= W <= 1024 and 8 <= H <= 1024):
        raise ValueError("width and height must be within 8..1024")
    physics = spec.get("physics", {}) or {}
    allowed = set(FlowState.__init__.__code__.co_varnames[2:FlowState.__init__.__code__.co_argcount])
    bad = sorted(set(physics) - allowed)
    if bad:
        raise ValueError(f"unknown physics keys {bad}; allowed: {sorted(allowed)}")
    if "tilt" in physics:
        physics = dict(physics, tilt=tuple(physics["tilt"]))
    sheet = _paper.make_paper(W, H, spec.get("paper", "cold_press"), seed=int(spec.get("seed", 0)))
    paper_rgb = tuple(spec.get("paper_rgb", (246, 242, 232)))
    s = FlowState(sheet, **physics)
    stack = None
    reports = []
    total_steps = 0
    for op in spec.get("ops", []):
        kind = op.get("op")
        if kind == "stroke":
            s.stroke(op["points"], float(op.get("radius", 12)), op["pigment"], float(op.get("amount", 0.5)),
                     float(op.get("water", 1.0)))
        elif kind == "rewet":
            s.rewet(op["points"], float(op.get("radius", 8)), float(op.get("water", 1.0)))
        elif kind == "run":
            steps = int(op.get("steps", 100))
            total_steps += steps
            if steps < 0 or total_steps > 5000:
                raise ValueError("run steps must be >= 0 and total at most 5000")
            s.run(steps)
        elif kind == "glaze":
            # dry this wash, keep it as a Kubelka-Munk layer, and start a new wash on top of it
            from living_pen.glaze import Stack
            if stack is None:
                stack = Stack(sheet, paper_rgb=paper_rgb)
            if s.dep:
                stack.add(s, op.get("name"))
                reports.append(s.report())
            s = FlowState(sheet, **physics)
        else:
            raise ValueError(f"unknown op {kind!r}; use stroke, rewet, run or glaze")
    s.dry()
    rep = s.report()
    if stack is None:
        rep["pigments"] = sorted(s.dep)
        return s.render(paper_rgb=paper_rgb), rep
    if s.dep:
        stack.add(s)
        reports.append(rep)
    rep = {"glazes": len(stack.layers), "steps": sum(r["steps"] for r in reports),
           "substeps": sum(r["substeps"] for r in reports), "wet_cells": 0,
           "pigment": float(sum(r["pigment"] for r in reports)), "layers": [n for n, _, _ in stack.layers]}
    return stack.render(), rep
