#!/usr/bin/env python3
"""kosif_studio_demo.py — companion demo for the kosif-studio lesson.

ORIGINAL CODE, written from scratch for this lesson. It re-implements the
IDEAS learned from kosif-studio (KOSIF Studio, kosif199022-jpg/kosif-studio)
in our own words and our own code. No code was copied from that repository.

Ideas re-implemented:
  1. Painter's reveal orders — sweep / grow / rise / down / sparkle.
  2. Three-stage exact repaint: block-in (largest colour regions first) ->
     refine (shadows -> mid-tones -> lights) -> final touches ordered by
     visible difference (Delta-E bands), ending pixel-identical.
  3. Plan choice measured on a reduced copy, with a deterministic rule
     fallback (fewest visibly-off pixels, each extra step costing a little).
  4. AI-bridge fallback chain: CLI -> API -> none (simulated backends).
  5. A measured realism gate (flat share / hard edges / distinct colours /
     tonal range) with calibrated thresholds, PASS or REVISE.
  6. A local edit program: recolour that keeps shading (ratio-preserving).
  7. Film: the drawing as frames piped to FFmpeg (MP4 of the painting).

Run:  python3 kosif_studio_demo.py
Writes: kosif_studio_demo.png (the test picture) and kosif_studio_demo.mp4
        (the painting film, if ffmpeg is present).
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent

# --------------------------------------------------------------------------
# 0. A small test picture, painted by us: sky gradient, sun, ground, figure.
# --------------------------------------------------------------------------

def make_picture(w: int = 96, h: int = 64) -> np.ndarray:
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=(
            int(135 + (20 - 135) * t), int(206 + (40 - 206) * t), int(235 + (90 - 235) * t)))
    d.ellipse([w - 28, 6, w - 8, 26], fill=(255, 214, 90))          # sun
    d.rectangle([0, 44, w, h], fill=(58, 122, 62))                  # ground
    d.rectangle([18, 30, 30, 44], fill=(178, 84, 48))               # figure body
    d.ellipse([20, 20, 28, 28], fill=(232, 190, 150))               # figure head
    d.rectangle([0, 58, w, h], fill=(34, 84, 40))                   # shadow band
    return np.asarray(img)


# --------------------------------------------------------------------------
# 1. Painter's reveal orders.
# --------------------------------------------------------------------------

def reveal_order(idx: np.ndarray, width: int, order: str,
                 origin: tuple[float, float] | None = None, seed: int = 0) -> np.ndarray:
    """Sort changed pixel indices the way a painter lays them down.

    sweep   : horizontal brush strokes, back and forth, band by band.
    grow    : outward from an origin (default: canvas centre).
    rise    : bottom to top (a figure rising from its feet).
    down    : top to bottom.
    sparkle : scattered, in random order (sparks last).
    A little jitter keeps the strokes from looking mechanical.
    """
    rng = np.random.default_rng(seed)
    y, x = idx // width, idx % width
    jitter = rng.random(idx.size).astype(np.float32)
    if order == "sparkle":
        key = jitter
    elif order == "grow":
        ox, oy = origin or (width / 2, 32.0)
        key = np.hypot(x - ox, y - oy) + jitter * 9
    elif order == "rise":
        key = -y + jitter * 7
    elif order == "down":
        key = y + jitter * 7
    elif order in ("right", "left"):
        key = (x if order == "right" else -x) + jitter * 7
    else:  # sweep
        band_h = 7
        band = y // band_h
        xx = np.where(band % 2 == 0, x, width - 1 - x)
        key = band * (width + 64.0) + xx + jitter * 26
    return idx[np.argsort(key, kind="stable")]


# --------------------------------------------------------------------------
# 2. Colour difference the eye can judge (simple Delta-E style measure).
# --------------------------------------------------------------------------

def _srgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    """sRGB -> CIE Lab (float), small self-contained conversion."""
    a = rgb.astype(np.float32) / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805],
                  [0.2126, 0.7152, 0.0722],
                  [0.0193, 0.1192, 0.9505]], dtype=np.float32)
    xyz = a @ m.T
    xyz /= np.array([0.95047, 1.0, 1.08883], dtype=np.float32)
    f = np.where(xyz > 0.008856, xyz ** (1 / 3), 7.787 * xyz + 16 / 116)
    lab = np.empty_like(f)
    lab[..., 0] = 116 * f[..., 1] - 16
    lab[..., 1] = 500 * (f[..., 0] - f[..., 1])
    lab[..., 2] = 200 * (f[..., 1] - f[..., 2])
    return lab


def delta_e(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Per-pixel visible difference (CIE76 Delta-E) between two RGB arrays."""
    return np.linalg.norm(_srgb_to_lab(a) - _srgb_to_lab(b), axis=-1)


# --------------------------------------------------------------------------
# 3. Three-stage exact repaint.
# --------------------------------------------------------------------------

def block_in_map(rgb: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Cluster the picture into k flat colours (deterministic, seeded).

    Returns (label per pixel, palette). Uses a small deterministic k-means
    on a fixed seed so the demo is reproducible.
    """
    flat = rgb.reshape(-1, 3).astype(np.float32)
    rng = np.random.default_rng(0)
    centres = flat[rng.choice(len(flat), size=min(k, len(flat)), replace=False)]
    for _ in range(12):
        d = ((flat[:, None, :] - centres[None, :, :]) ** 2).sum(-1)
        labels = d.argmin(1)
        new = np.array([flat[labels == j].mean(0) if (labels == j).any() else centres[j]
                        for j in range(k)])
        if np.allclose(new, centres):
            break
        centres = new
    return labels.reshape(rgb.shape[:2]), np.clip(np.round(centres), 0, 255).astype(np.uint8)


def exact_repaint(rgb: np.ndarray, block_k: int = 5) -> list[dict]:
    """Paint the picture from a blank canvas in three stages.

    Yields paint jobs: {label, order, indices, colours}. After the last job
    the canvas equals the picture exactly (asserted by the caller).
    """
    h, w = rgb.shape[:2]
    target = rgb.reshape(-1, 3).astype(np.uint8)
    cur = np.zeros_like(target)
    jobs, count = [], [0]

    def ordered(label: str, idx: np.ndarray, order: str, origin=None):
        count[0] += 1
        o = reveal_order(idx.astype(np.int32), w, order, origin, seed=count[0])
        return {"label": label, "order": order, "indices": o}

    # Stage 1 — blocking in: largest colour regions first, growing from centre.
    labels, pal = block_in_map(rgb, block_k)
    flat_labels = labels.reshape(-1)
    for k in sorted(range(len(pal)), key=lambda j: -(flat_labels == j).sum()):
        idx = np.flatnonzero(flat_labels == k)
        if not idx.size:
            continue
        job = ordered(f"block-in colour {k} ({pal[k].tolist()})", idx, "grow",
                      origin=(float((idx % w).mean()), float((idx // w).mean())))
        job["colours"] = np.repeat(pal[k][None, :], len(job["indices"]), 0)
        cur[job["indices"]] = job["colours"]
        jobs.append(job)

    # Stage 2 — refining: shadows, then mid-tones, then lights (by luminance).
    # Refining paints APPROXIMATE tones (a 24-tone palette), never the exact
    # pixel values — the exact values are reserved for stage 3.
    fine_labels, fine_pal = block_in_map(rgb, 24)
    fine_cols = fine_pal[fine_labels.reshape(-1)]
    diff = np.flatnonzero(np.any(cur != target, axis=1))
    if diff.size:
        approx = fine_cols
        move = diff[np.abs(approx[diff].astype(np.int16) - cur[diff].astype(np.int16)).sum(1) > 12]
        lum = (0.2126 * target[:, 0] + 0.7152 * target[:, 1] + 0.0722 * target[:, 2])
        cuts = np.quantile(lum[move], [1 / 3, 2 / 3]) if move.size else (0, 0)
        for b, name in enumerate(("refine: shadows", "refine: mid-tones", "refine: lights")):
            sel = move[(lum[move] >= (cuts[b - 1] if b else -1)) &
                       (lum[move] < (cuts[b] if b < 2 else 999))]
            if sel.size:
                job = ordered(name, sel, "sparkle")
                job["colours"] = approx[job["indices"]]
                cur[job["indices"]] = job["colours"]
                jobs.append(job)

    # Stage 3 — final touches, most visible first (Delta-E bands).
    diff = np.flatnonzero(np.any(cur != target, axis=1))
    if diff.size:
        de = delta_e(cur[diff], target[diff])
        for lo, hi, name, order in ((12, 1e9, "final: visible details", "sweep"),
                                    (4, 12, "final: light corrections", "sparkle"),
                                    (0, 4, "final: invisible differences", "sparkle")):
            sel = diff[(de >= lo) & (de < hi)]
            if sel.size:
                job = ordered(name, sel, order)
                job["colours"] = target[job["indices"]]
                cur[job["indices"]] = job["colours"]
                jobs.append(job)
    assert np.array_equal(cur, target), "repaint did not reach the original exactly"
    return jobs


# --------------------------------------------------------------------------
# 4. Plan choice measured on a reduced copy + deterministic rule fallback.
# --------------------------------------------------------------------------

PLANS = {"A": 3, "B": 5, "C": 8, "D": 12}   # block-in colours per plan


def measure_plan(rgb: np.ndarray, block_k: int) -> dict:
    """How good is this plan? First impression Delta-E and steps, on a small copy."""
    small = np.asarray(Image.fromarray(rgb).resize((48, 32), Image.LANCZOS))
    labels, pal = block_in_map(small, block_k)
    approx = pal[labels.reshape(-1)].reshape(small.shape)
    de = delta_e(approx.reshape(-1, 3), small.reshape(-1, 3))
    layers = int(len(np.unique(labels)))
    return {"block_colours": block_k, "first_impression_dE": round(float(de.mean()), 2),
            "visibly_off_pct": round(float((de > 10).mean() * 100), 1),
            "steps": layers + 3 + 3}


def choose_plan_rule(rgb: np.ndarray) -> tuple[str, dict]:
    """Deterministic rule: fewest visibly-off pixels, each extra step costing a little."""
    cands = {n: measure_plan(rgb, k) for n, k in PLANS.items()}
    pick = min(cands, key=lambda n: cands[n]["visibly_off_pct"] + 0.4 * cands[n]["steps"])
    return pick, cands


# --------------------------------------------------------------------------
# 5. AI-bridge fallback chain (simulated backends — no real AI is called).
# --------------------------------------------------------------------------

class Bridge:
    """CLI -> API -> none. Each backend is a callable; the first that works wins.
    When none works, ask() raises and the caller falls back to local work
    (colour edits) or a copy-paste package."""

    def __init__(self, cli=None, api=None):
        self.cli, self.api = cli, api

    def backend(self) -> str | None:
        if self.cli is not None:
            return "cli"
        if self.api is not None:
            return "api"
        return None

    def ask(self, prompt: str) -> str:
        if self.cli is not None:
            return self.cli(prompt)
        if self.api is not None:
            return self.api(prompt)
        raise RuntimeError("no AI connected: use local edits or the copy-paste path")


def edit_package(description: str, request: str, program: str) -> dict:
    """The package sent to any AI: instructions + picture description + request + program."""
    return {"instructions": "Edit the picture by editing the program, not the pixels.",
            "picture": description, "request": request, "program": program}


# --------------------------------------------------------------------------
# 6. Local edit program: recolour that keeps shading.
# --------------------------------------------------------------------------

def recolour_keep_shading(rgb: np.ndarray, src: tuple, dst: tuple, tol: float = 40.0) -> np.ndarray:
    """Change colour `src` to `dst`, keeping folds/shadows/highlights.

    Each matching pixel keeps its own brightness ratio to the source colour,
    so shading survives the colour change. Pixels far from `src` are untouched.
    """
    out = rgb.astype(np.float32).copy()
    src_a = np.array(src, dtype=np.float32)
    dist = np.linalg.norm(out - src_a, axis=-1)
    mask = dist < tol
    if not mask.any():
        return rgb.copy()
    src_lum = 0.2126 * src_a[0] + 0.7152 * src_a[1] + 0.0722 * src_a[2]
    pix_lum = 0.2126 * out[..., 0] + 0.7152 * out[..., 1] + 0.0722 * out[..., 2]
    ratio = np.where(src_lum > 1, pix_lum / max(src_lum, 1e-6), 1.0)
    dst_a = np.array(dst, dtype=np.float32)
    for c in range(3):
        out[..., c] = np.where(mask, np.clip(dst_a[c] * ratio, 0, 255), out[..., c])
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


# --------------------------------------------------------------------------
# 7. Measured realism gate.
# --------------------------------------------------------------------------

THRESH = {"flat_share": 0.30, "hard_edge_share": 0.55,
          "distinct_colours": 60, "tonal_range": 80}


def measure_realism(rgb: np.ndarray) -> dict:
    """Flat fills, one-pixel edges, distinct colours, tonal range — measured, not guessed."""
    g = (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]).astype(np.float32)
    subject = (g > 12) & (g < 243)
    n = max(1, int(subject.sum()))
    gx = np.abs(np.diff(g, axis=1, append=g[:, -1:]))
    gy = np.abs(np.diff(g, axis=0, append=g[-1:, :]))
    mag = np.hypot(gx, gy)
    flat = float(((mag < 0.5) & subject).sum() / n)
    edges = (mag > 60) & subject
    hard = float(((mag > 220) & edges).sum() / max(1, int(edges.sum())))
    small = np.asarray(Image.fromarray(rgb).resize((48, 32), Image.LANCZOS))
    keep = (small.mean(-1) > 12) & (small.mean(-1) < 243)
    distinct = int(len(np.unique((small[keep] // 8).reshape(-1, 3), axis=0))) if keep.any() else 0
    lo, hi = np.percentile(g, [2, 98])
    return {"flat_share": round(flat, 3), "hard_edge_share": round(hard, 3),
            "distinct_colours": distinct, "tonal_range": int(hi - lo)}


def verdict(m: dict) -> tuple[str, list[str]]:
    reasons = []
    if m["flat_share"] > THRESH["flat_share"]:
        reasons.append(f"flat fills: {m['flat_share']:.0%} of the subject is perfectly flat")
    if m["hard_edge_share"] > THRESH["hard_edge_share"]:
        reasons.append(f"outline look: {m['hard_edge_share']:.0%} of edges are one-pixel jumps")
    if m["distinct_colours"] < THRESH["distinct_colours"]:
        reasons.append(f"few distinct colours ({m['distinct_colours']})")
    if m["tonal_range"] < THRESH["tonal_range"]:
        reasons.append(f"tonal range {m['tonal_range']}: no deep blacks or bright lights")
    return ("PASS" if not reasons else "REVISE"), reasons


# --------------------------------------------------------------------------
# 8. Film: frames of the painting, piped to FFmpeg.
# --------------------------------------------------------------------------

def film_drawing(rgb: np.ndarray, jobs: list[dict], out: Path, fps: int = 12) -> int:
    """Record the painting as an MP4: one frame per paint job, plus a hold frame."""
    h, w = rgb.shape[:2]
    canvas = np.full((h, w, 3), 243, dtype=np.uint8)   # paper
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
         "-preset", "ultrafast", "-crf", "23", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(out)],
        stdin=subprocess.PIPE)
    frames = 0
    for job in jobs:
        canvas.reshape(-1, 3)[job["indices"]] = job["colours"]
        proc.stdin.write(np.ascontiguousarray(canvas).tobytes())
        frames += 1
    proc.stdin.write(np.ascontiguousarray(canvas).tobytes())  # hold the finished picture
    frames += 1
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError(f"ffmpeg exited with code {proc.returncode}")
    return frames


# --------------------------------------------------------------------------
# Main: run everything, print the results, assert the invariants.
# --------------------------------------------------------------------------

def main() -> None:
    pic = make_picture()
    Image.fromarray(pic).save(HERE / "kosif_studio_demo.png")
    h, w = pic.shape[:2]
    print(f"picture: {w}x{h}, {w*h} pixels")

    # 1. Reveal orders behave as named.
    idx = np.arange(w * h, dtype=np.int32)
    sweep = reveal_order(idx, w, "sweep", seed=1)
    grow = reveal_order(idx, w, "grow", seed=1)
    rise = reveal_order(idx, w, "rise", seed=1)
    sparkle = reveal_order(idx, w, "sparkle", seed=1)
    ys, xs = sweep // w, sweep % w
    assert ys[0] <= 6, "sweep must start at the top"
    assert np.all(np.diff(ys) >= -6), "sweep must move down band by band"
    centre = np.hypot(xs - w / 2, ys - h / 2)
    assert centre[grow[:50]].mean() < centre[grow[-50:]].mean(), "grow must start near the centre"
    assert (rise // w)[0] > (rise // w)[-1], "rise must go bottom to top"
    assert len(set(sparkle.tolist())) == len(sparkle), "sparkle must visit every pixel once"
    print("reveal orders: sweep/grow/rise/sparkle OK")

    # 2. Exact repaint, three stages, pixel-identical at the end.
    jobs = exact_repaint(pic, block_k=5)
    stages = [j["label"].split(":")[0] for j in jobs]
    assert stages[0].startswith("block-in"), "stage 1 must be blocking in"
    assert any(s.startswith("refine") for s in stages), "stage 2 must refine"
    assert any(s.startswith("final") for s in stages), "stage 3 must be final touches"
    canvas = np.zeros((h * w, 3), dtype=np.uint8)
    for j in jobs:
        canvas[j["indices"]] = j["colours"]
    assert np.array_equal(canvas, pic.reshape(-1, 3)), "final canvas must equal the original"
    print(f"exact repaint: {len(jobs)} jobs, stages {sorted(set(stages))}, "
          f"final canvas pixel-identical: True")

    # 3. Plan choice on a reduced copy (rule fallback).
    pick, cands = choose_plan_rule(pic)
    for n, c in cands.items():
        print(f"  plan {n}: {c['block_colours']} colours, first impression dE "
              f"{c['first_impression_dE']}, visibly off {c['visibly_off_pct']}%, steps {c['steps']}")
    print(f"plan chosen by rule: {pick}")
    assert pick in PLANS

    # 4. AI bridge: CLI -> API -> none, and the copy-paste fallback.
    b1 = Bridge(cli=lambda p: "CLI answer", api=lambda p: "API answer")
    b2 = Bridge(api=lambda p: "API answer")
    b3 = Bridge()
    assert b1.backend() == "cli" and b1.ask("x") == "CLI answer"
    assert b2.backend() == "api" and b2.ask("x") == "API answer"
    assert b3.backend() is None
    try:
        b3.ask("x")
        raise AssertionError("ask() with no backend must raise")
    except RuntimeError as e:
        print(f"bridge: cli -> api -> none OK ({e})")
    pkg = edit_package("sky, sun, ground, figure", "make the sun bigger",
                       "draw(ellipse, sun, bigger)")
    assert set(pkg) == {"instructions", "picture", "request", "program"}
    print("edit package keys:", sorted(pkg))

    # 5. Local recolour keeps shading: the ground's two green tones stay two
    #    distinct tones after the change, and only the target tone changes.
    ground = (58, 122, 62)
    recoloured = recolour_keep_shading(pic, ground, (40, 80, 200))
    before = sorted(set(map(tuple, pic[46:64].reshape(-1, 3))))
    after = sorted(set(map(tuple, recoloured[46:64].reshape(-1, 3))))
    assert before == [(34, 84, 40), (58, 122, 62)], f"unexpected ground tones {before}"
    assert len(after) == 2, "recolour must keep the two ground tones distinct"
    assert (34, 84, 40) in after, "the shadow band must be untouched"
    assert after[1][2] > after[1][0], "ground must now read blue, not green"
    assert np.array_equal(recoloured[:44], pic[:44]), "recolour must not touch other regions"
    print(f"recolour: ground tones {before} -> {after}, shading kept")

    # 6. Realism gate measures and judges.
    m = measure_realism(pic)
    v, reasons = verdict(m)
    print(f"realism: {m} -> {v} {reasons}")
    assert v in ("PASS", "REVISE")
    flat = np.full((16, 16, 3), 200, dtype=np.uint8)
    vm, _ = verdict(measure_realism(flat))
    assert vm == "REVISE", "a perfectly flat picture must fail the gate"

    # 7. Film the painting.
    out = HERE / "kosif_studio_demo.mp4"
    try:
        n = film_drawing(pic, jobs, out)
        assert out.stat().st_size > 0
        print(f"film: {n} frames -> {out.name} ({out.stat().st_size} bytes)")
    except FileNotFoundError:
        print("film: ffmpeg not found, skipped")

    print("checks passed")


if __name__ == "__main__":
    main()
