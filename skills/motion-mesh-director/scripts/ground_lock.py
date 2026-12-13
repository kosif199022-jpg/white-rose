#!/usr/bin/env python3
"""Ground lock: keep a screen-space actor planted on a moving 2.5D plate.

Problem (measured in StarParcel V5, shot 1): the stance foot was anchored in the actor's
own world z, but the actor was composited in screen space while the plate under him
dollied and panned. Each planted foot drifted against the ground by up to 10 px.

Fix: track the plate texture point under the feet through the camera move and carry the
actor's projection with it (translation plus local scale). In V6 slip fell to 0.86 px.

Use from Python:
    from ground_lock import GroundLock
    gl = GroundLock(cam_point, anchor_px=(612, 812), size=(1920, 1080))
    origin, target, scale = gl.lock(n)              # per frame
    u, v = gl.apply(n, u, v)                        # move actor mesh / splash points
    report = gl.slip_report(foot_px, plants)        # QA, before vs after

cam_point(n, x, y) -> (sx, sy) must reproduce the plate projection for frame n at
normalized texture point (x, y), without purely decorative wobble (water ripple, shake).
foot_px(n, locked) -> (sx, sy) gives the sole point of the planted foot.
plants is a list of frame lists, one per stance phase.
"""
import math


class GroundLock:
    def __init__(self, cam_point, anchor_px, size=(1920, 1080), ref_frame=0):
        self.cam = cam_point
        self.anchor = tuple(anchor_px)
        self.size = size
        self.ref = ref_frame
        self.g = self.ground_under(ref_frame, *anchor_px)

    def ground_under(self, n, sx, sy, iters=30, eps=1e-5):
        """Invert cam_point at frame n with Newton steps: plate point under (sx, sy)."""
        x, y = sx / self.size[0], sy / self.size[1]
        for _ in range(iters):
            px, py = self.cam(n, x, y)
            ax, ay = self.cam(n, x + eps, y)
            bx, by = self.cam(n, x, y + eps)
            j00, j01, j10, j11 = (ax - px) / eps, (bx - px) / eps, (ay - py) / eps, (by - py) / eps
            det = j00 * j11 - j01 * j10
            if abs(det) < 1e-12:
                break
            rx, ry = sx - px, sy - py
            x += (j11 * rx - j01 * ry) / det
            y += (-j10 * rx + j00 * ry) / det
        return x, y

    def lock(self, n, e=.02):
        cx, cy = self.cam(n, *self.g)
        span = lambda k: self.cam(k, self.g[0] + e, self.g[1])[0] - self.cam(k, self.g[0] - e, self.g[1])[0]
        return self.anchor, (cx, cy), span(n) / span(self.ref)

    def apply(self, n, u, v):
        (ox, oy), (tx, ty), s = self.lock(n)
        return tx + (u - ox) * s, ty + (v - oy) * s

    def slip(self, foot_px, plants, locked):
        rows = []
        for frames in plants:
            if len(frames) < 2:
                continue
            g = self.ground_under(frames[0], *foot_px(frames[0], locked))
            worst = max(math.dist(foot_px(n, locked), self.cam(n, *g)) for n in frames)
            rows.append({"frames": [frames[0], frames[-1]], "max_slip_px": round(worst, 3)})
        return rows

    def slip_report(self, foot_px, plants, budget_px=1.5):
        before, after = self.slip(foot_px, plants, False), self.slip(foot_px, plants, True)
        worst = lambda rows: max((r["max_slip_px"] for r in rows), default=0.0)
        return {"method": "sole point vs tracked plate point under it, output pixels",
                "unlocked": before, "locked": after,
                "max_slip_px_unlocked": worst(before), "max_slip_px_locked": worst(after),
                "budget_px": budget_px, "ok": worst(after) <= budget_px}
