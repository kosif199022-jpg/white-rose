#!/usr/bin/env python3
"""Independent two-joint finger chains for 2.5D textured-mesh hands.

Field-tested in StarParcel V6 shot 7 (palm catches a star). Each finger is a chain
knuckle -> PIP -> tip marked on the texture in normalized UV. The closed pose is solved
with analytic two-bone IK (bone lengths preserved exactly); the curl is then animated per
finger with a damped spring, so fingers roll in order, the thumb lags, and impacts open
the hand briefly before it settles. `finger_warp` turns the angles into a displacement
field on the mesh grid by blending rigid rotations (linear blend skinning).

This is still a texture-region rig, not a modelled 3D hand: neighbouring fingers share
one mesh, so expect slight stretching of whatever lies between them.

CLI:
  python3 finger_rig.py rig.json --out fingers.json
rig.json:
  {"aspect": 1.7768, "frames": 72, "fps": 24,
   "fingers": [[[x,y],[x,y],[x,y]], ...],      # knuckle, PIP, tip; index finger first
   "thumb": [[x,y],[x,y],[x,y]],                 # optional
   "close": [.015, .02, .025, .03], "lift": [.30, .34, .38, .42],   # per finger cup pose
   "thumb_close": .01, "thumb_lift": .16,
   "roll_delay": [6, 4, 2, 0], "thumb_delay": 9,  # frames; little finger first
   "start": 30.5, "ramp": 14,                     # curl onset frame and length
   "impacts": [[30, 1.0], [42, .37], [48, .14]],  # frame, strength (hand opens a bit)
   "impact_open": .32, "zeta": .62, "freq": 3.1}
Run with --example to print the StarParcel V6 rig.
"""
import argparse
import json
import math

EXAMPLE = {
    "aspect": 1672 / 941, "frames": 72, "fps": 24,
    "fingers": [[[.744, .627], [.772, .600], [.800, .581]],
                [[.752, .603], [.778, .565], [.800, .540]],
                [[.775, .605], [.805, .570], [.839, .540]],
                [[.785, .595], [.812, .555], [.836, .521]]],
    "thumb": [[.680, .600], [.712, .585], [.740, .583]],
    "close": [.015, .02, .025, .03], "lift": [.30, .34, .38, .42],
    "thumb_close": .01, "thumb_lift": .16,
    "roll_delay": [6, 4, 2, 0], "thumb_delay": 9,
    "start": 30.5, "ramp": 14,
    "impacts": [[30, 1.0], [42, .37], [48, .14]],
    "impact_open": .32, "zeta": .62, "freq": 3.1,
}


def smooth(s):
    s = min(1.0, max(0.0, s))
    return s * s * (3 - 2 * s)


def two_bone(root, target, l1, l2, bend=1.0):
    """Analytic 2-D IK (law of cosines); returns the middle joint."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    dist = max(math.hypot(dx, dy), 1e-12)
    reach = min(max(dist, abs(l1 - l2) + 1e-9), l1 + l2 - 1e-12)
    a = math.acos(max(-1, min(1, (l1 * l1 + reach * reach - l2 * l2) / (2 * l1 * reach))))
    ang = math.atan2(dy, dx) + math.copysign(a, bend)
    return (root[0] + l1 * math.cos(ang), root[1] + l1 * math.sin(ang))


def _angles(r, j, t):
    a1 = math.atan2(j[1] - r[1], j[0] - r[0])
    return a1, math.atan2(t[1] - j[1], t[0] - j[0]) - a1


def cup_pose(chain, aspect, close, lift):
    """Rotate the tip about the knuckle by -lift rad, pull it in by `close`; IK the PIP.
    Returns (d_mcp, d_pip, bone_error). Negative angles curl toward the palm on screen
    (y down). bend=+1 keeps both joints flexing the same way for a right-pointing hand;
    use bend=-1 (or mirror the landmarks) for a hand pointing left."""
    R, J, T = [(p[0] * aspect, p[1]) for p in chain]
    l1, l2 = math.dist(R, J), math.dist(J, T)
    rest = _angles(R, J, T)
    d = math.dist(R, T) * (1 - close)
    ang = math.atan2(T[1] - R[1], T[0] - R[0]) - lift
    target = (R[0] + d * math.cos(ang), R[1] + d * math.sin(ang))
    J2 = two_bone(R, target, l1, l2, 1.0)
    ux, uy = target[0] - J2[0], target[1] - J2[1]
    n = math.hypot(ux, uy)
    T2 = (J2[0] + ux / n * l2, J2[1] + uy / n * l2)
    new = _angles(R, J2, T2)
    wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    err = abs(math.dist(R, J2) - l1) + abs(math.dist(J2, T2) - l2)
    return wrap(new[0] - rest[0]), wrap(new[1] - rest[1]), err


def spring_track(target, fps, zeta, freq, sub=10):
    w = 2 * math.pi * freq
    dt = 1 / fps / sub
    x = v = 0.0
    out = []
    for value in target:
        for _ in range(sub):
            v += (w * w * (value - x) - 2 * zeta * w * v) * dt
            x += v * dt
        out.append(x)
    return out


def curl_target(rig, delay):
    rows = []
    for f in range(rig["frames"]):
        close = smooth((f - delay - rig["start"]) / rig["ramp"])
        kick = sum(p * math.exp(-max(0, f - c) / 2.2) for c, p in rig["impacts"] if f >= c)
        rows.append(close - rig["impact_open"] * kick)
    return rows


def build(rig):
    a = rig["aspect"]
    poses = [cup_pose(c, a, rig["close"][i], rig["lift"][i]) for i, c in enumerate(rig["fingers"])]
    tracks = [spring_track(curl_target(rig, rig["roll_delay"][i]), rig["fps"], rig["zeta"], rig["freq"])
              for i in range(len(poses))]
    thumb = None
    if rig.get("thumb"):
        tp = cup_pose(rig["thumb"], a, rig["thumb_close"], rig["thumb_lift"])
        tt = spring_track(curl_target(rig, rig["thumb_delay"]), rig["fps"], .8, rig["freq"])
    rows = []
    for f in range(rig["frames"]):
        row = {"f": [[round(p[0] * tr[f], 6), round(p[1] * tr[f], 6)] for p, tr in zip(poses, tracks)],
               "roll": [round(tr[f], 6) for tr in tracks]}
        if rig.get("thumb"):
            row["thumb"] = [round(tp[0] * tt[f], 6), round(tp[1] * tt[f], 6)]
        rows.append(row)
    worst = max([p[2] for p in poses] + ([tp[2]] if rig.get("thumb") else []))
    return rows, worst


def finger_warp(x, y, chains, aspect, radius=.0125, gain=1.0):
    """Displacement (dx, dy) in normalized UV for numpy grids x, y.
    chains: [((knuckle, pip, tip), (d_mcp, d_pip)), ...]. gain compensates camera zoom."""
    import numpy as np
    X = x * aspect
    tot = np.zeros_like(x)
    ox = np.zeros_like(x)
    oy = np.zeros_like(x)

    def sm(s):
        s = np.clip(s, 0, 1)
        return s * s * (3 - 2 * s)

    def rot(px, py, cx, cy, ang):
        c, s = np.cos(ang), np.sin(ang)
        return cx + (px - cx) * c - (py - cy) * s, cy + (px - cx) * s + (py - cy) * c

    for (R, J, T), (a1, a2) in chains:
        R = (R[0] * aspect, R[1]); J = (J[0] * aspect, J[1]); T = (T[0] * aspect, T[1])
        vx, vy = T[0] - R[0], T[1] - R[1]
        L2 = vx * vx + vy * vy
        s = ((X - R[0]) * vx + (y - R[1]) * vy) / L2
        sc = np.clip(s, 0, 1)
        d = np.hypot(X - R[0] - sc * vx, y - R[1] - sc * vy)
        m = np.exp(-(d / radius) ** 4) * sm((s + .18) / .18) * sm((1.22 - s) / .12)
        if m.max() < 1e-4:
            continue
        sj = ((J[0] - R[0]) * vx + (J[1] - R[1]) * vy) / L2
        w1 = sm((s + .04) / .16)
        w2 = sm((s - sj + .07) / .14)
        px, py = rot(X, y, R[0], R[1], a1 * w1)
        jx, jy = rot(J[0], J[1], R[0], R[1], a1)
        px, py = rot(px, py, jx, jy, a2 * w2)
        ox += m * (px - X)
        oy += m * (py - y)
        tot += m
    n = np.maximum(1, tot)
    return ox / n / aspect * gain, oy / n * gain


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rig", nargs="?")
    ap.add_argument("--out", default="fingers.json")
    ap.add_argument("--example", action="store_true", help="print the StarParcel V6 rig and exit")
    a = ap.parse_args()
    if a.example or not a.rig:
        print(json.dumps(EXAMPLE, indent=1))
        return 0
    rig = {**EXAMPLE, **json.load(open(a.rig))}
    rows, err = build(rig)
    if err > 1e-9:
        raise SystemExit(f"IK changed a bone length by {err}")
    json.dump(rows, open(a.out, "w"))
    order = [next((i for i, r in enumerate(rows) if r["roll"][j] > .5), None) for j in range(len(rig["fingers"]))]
    print(json.dumps({"rows": len(rows), "bone_error": err, "close_onset_frames": order,
                      "max_pip_rad": max(abs(c[1]) for r in rows for c in r["f"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
