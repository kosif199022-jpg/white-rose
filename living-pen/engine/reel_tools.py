"""Reel QA tools for the Living Pen engine.

Re-implements the *ideas* of ``reel_tools_v32`` from
kosif199022-jpg/golden-dragon-alloy-private (``red-rose/``; no LICENSE
file declared in that repo) as original, from-scratch code. No code is
copied from the source repository; the structure, sampling and statistics
here are our own, built on standard colour science (sRGB <-> CIELAB)
and on ffmpeg/ffprobe as external frame sources.

Tools (all read-only except the one .cube write, which needs approval):

- ``flat_check``   — find blank / flat frames (near-uniform luma) that a
                     black-frame detector misses, e.g. a grey frame inside
                     a transition or a zoom into a plain wall.
- ``color_stats``  — mean CIELAB colour and chroma (saturation) of a video
                     window: L is brightness, a runs green..red,
                     b runs blue..yellow.
- ``color_match``  — build a 33-point ``.cube`` 3D LUT that moves a clip's
                     colour towards a reference video (or a measured target
                     preset) by Lab mean / standard-deviation transfer,
                     blended by ``strength``. ``lift`` brightens the target.
- ``line_times``   — on/off times of bright on-screen text inside a crop
                     box, so a reference caption rhythm can be copied.

Only the standard library plus NumPy are used; ffmpeg/ffprobe must be on
PATH (they are only *run* as subprocesses with a fixed argument list, and
never with shell=True). Inputs are never modified.

Run:  PYTHONPATH=engine python3 engine/reel_tools.py
Output: builds three tiny test videos in a temp dir and prints PASS lines.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

# Sampling geometry for the frame statistics: small is plenty and fast.
SAMPLE_W, SAMPLE_H = 90, 160
LUT_SIZE = 33
FLAT_STD_DEFAULT = 25.0

# sRGB (D65) matrices — standard colour-science constants.
_RGB2XYZ = np.array(
    [[0.4124, 0.3576, 0.1805],
     [0.2126, 0.7152, 0.0722],
     [0.0193, 0.1192, 0.9505]], dtype=np.float64)
_XYZ2RGB = np.array(
    [[3.2406, -1.5372, -0.4986],
     [-0.9689, 1.8758, 0.0415],
     [0.0557, -0.2040, 1.0570]], dtype=np.float64)
_WHITE = np.array([0.95047, 1.0, 1.08883], dtype=np.float64)


def _require_tool(name: str) -> None:
    """Fail loudly (not silently) when an external frame tool is absent."""
    import shutil

    if shutil.which(name) is None:
        raise RuntimeError(f"{name} was not found on PATH; reel_tools is unavailable")


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=False, timeout=600)


def _duration(path: Path) -> float:
    """Media duration in seconds via ffprobe, or ValueError."""
    _require_tool("ffprobe")
    out = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "csv=p=0", str(path)])
    try:
        return float(out.stdout.decode("utf-8", "replace").strip())
    except ValueError:
        raise ValueError(f"cannot read duration: {path}") from None


def _fps(path: Path) -> float:
    """Video frame rate via ffprobe, or ValueError."""
    _require_tool("ffprobe")
    out = _run(["ffprobe", "-v", "error", "-select_streams", "v",
                "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0",
                str(path)])
    text = out.stdout.decode("utf-8", "replace").strip()
    num, _, den = text.partition("/")
    try:
        return float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"cannot read frame rate: {path}") from None


def _check_video(path) -> Path:
    p = Path(path).expanduser()
    if not p.is_file():
        raise FileNotFoundError(str(p))
    return p


def _sample_rgb(path: Path, step: float, start: float = 0.0,
                duration: float | None = None) -> list[np.ndarray]:
    """Sampled RGB frames as small uint8 arrays, one ffmpeg call."""
    _require_tool("ffmpeg")
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", f"{start:.3f}"]
    if duration:
        cmd += ["-t", f"{duration:.3f}"]
    cmd += ["-i", str(path), "-vf",
            f"fps=1/{step},scale={SAMPLE_W}:{SAMPLE_H}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = _run(cmd).stdout
    frame_bytes = SAMPLE_W * SAMPLE_H * 3
    frames = []
    for i in range(0, len(raw) - frame_bytes + 1, frame_bytes):
        frames.append(
            np.frombuffer(raw[i:i + frame_bytes], dtype=np.uint8)
            .reshape(SAMPLE_H, SAMPLE_W, 3))
    return frames


def _sample_gray_box(path: Path, x: int, y: int, w: int, h: int) -> np.ndarray:
    """Every frame of the crop box as grey bytes, one ffmpeg call."""
    _require_tool("ffmpeg")
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf",
           f"crop={w}:{h}:{x}:{y},format=gray", "-f", "rawvideo", "-"]
    raw = _run(cmd).stdout
    size = w * h
    n = len(raw) // size
    if n == 0:
        return np.zeros((0, size), dtype=np.uint8)
    return np.frombuffer(raw[:n * size], dtype=np.uint8).reshape(n, size)


def _srgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    """uint8 sRGB pixels (..., 3) -> CIELAB (..., 3), float64."""
    srgb = rgb.astype(np.float64) / 255.0
    lin = np.where(srgb <= 0.04045, srgb / 12.92,
                   ((srgb + 0.055) / 1.055) ** 2.4)
    xyz = lin @ _RGB2XYZ.T / _WHITE
    eps, kappa = 0.008856, 7.787
    f = np.where(xyz > eps, xyz ** (1.0 / 3.0), kappa * xyz + 16.0 / 116.0)
    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    return np.stack([116.0 * fy - 16.0, 500.0 * (fx - fy),
                     200.0 * (fy - fz)], axis=-1)


def _lab_to_srgb(lab: np.ndarray) -> np.ndarray:
    """CIELAB (..., 3) -> sRGB floats in [0, 1]."""
    fy = (lab[..., 0] + 16.0) / 116.0
    fx = fy + lab[..., 1] / 500.0
    fz = fy - lab[..., 2] / 200.0
    eps, kappa = 0.008856, 7.787
    g = lambda t: np.where(t ** 3 > eps, t ** 3, (t - 16.0 / 116.0) / kappa)
    xyz = np.stack([g(fx) * _WHITE[0], g(fy), g(fz) * _WHITE[2]], axis=-1)
    lin = np.clip(xyz @ _XYZ2RGB.T, 0.0, 1.0)
    return np.where(lin <= 0.0031308, 12.92 * lin,
                    1.055 * lin ** (1.0 / 2.4) - 0.055)


def _lab_moments(frames: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray, float]:
    """Mean Lab, std Lab and mean chroma over sampled pixels (every 2nd)."""
    if not frames:
        raise ValueError("no frames read")
    labs = [_srgb_to_lab(fr[::2, ::2]) for fr in frames]
    all_lab = np.concatenate([lab.reshape(-1, 3) for lab in labs], axis=0)
    mean = all_lab.mean(axis=0)
    std = all_lab.std(axis=0)
    chroma = float(np.hypot(all_lab[:, 1], all_lab[:, 2]).mean())
    return mean, std, chroma


def _public(stats: dict) -> dict:
    return {k: v for k, v in stats.items() if not k.startswith("_")}


def flat_check(video, step: float = 0.3,
               threshold: float = FLAT_STD_DEFAULT) -> dict:
    """Times (seconds) of sampled frames whose luma is nearly uniform.

    A frame counts as flat when the standard deviation of its grey values
    falls below ``threshold`` (measured on real work: genuine shots sit
    at 32 and above, blank/grey frames far below).
    """
    if not 0.05 <= step <= 5:
        raise ValueError("step must be in 0.05..5 seconds")
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    path = _check_video(video)
    # Sampled grey frames at the requested step (small size, fast).
    _require_tool("ffmpeg")
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf",
           f"fps=1/{step},scale={SAMPLE_W}:{SAMPLE_H}",
           "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    raw = _run(cmd).stdout
    size = SAMPLE_W * SAMPLE_H
    gray = np.frombuffer(raw[:len(raw) // size * size], dtype=np.uint8)
    gray = gray.reshape(-1, size).astype(np.float64)
    flat = []
    for k, row in enumerate(gray):
        mean = float(row.mean())
        std = float(row.std())
        if std < threshold:
            flat.append({"t": round(k * step, 2), "std": round(std, 1),
                         "mean": round(mean, 1)})
    return {"ok": not flat, "checked_frames": int(len(gray)), "step": step,
            "threshold": threshold, "flat": flat,
            "hint": None if not flat else
            "look at these moments; a zoom transition into a plain wall does this"}


def color_stats(video, start: float = 0.0, duration: float | None = None,
                samples: int = 12) -> dict:
    """Mean Lab colour of a video window. L = brightness, a = green..red,
    b = blue..yellow, chroma = saturation."""
    if samples < 1:
        raise ValueError("samples must be >= 1")
    if start < 0 or (duration is not None and duration <= 0):
        raise ValueError("start must be >= 0 and duration positive")
    path = _check_video(video)
    span = duration if duration is not None else _duration(path) - start
    if span <= 0:
        raise ValueError("window is empty (start past end of video?)")
    step = max(0.1, span / samples)
    mean, std, chroma = _lab_moments(_sample_rgb(path, step, start, span))
    return {"ok": True, "L": round(float(mean[0]), 1),
            "a": round(float(mean[1]), 1), "b": round(float(mean[2]), 1),
            "chroma": round(chroma, 1),
            "std": [round(float(v), 1) for v in std],
            "_mean": [float(v) for v in mean],
            "_std": [float(v) for v in std]}


def color_match(reference, clip, out_cube=None, start: float = 0.0,
                duration: float | None = None, strength: float = 0.9,
                lift: float = 0.0, approve_write: bool = False,
                target: dict | None = None) -> dict:
    """Build a .cube LUT moving ``clip`` towards the reference's colour.

    Lab mean/std transfer, blended by ``strength`` (1 = full match).
    ``lift`` adds brightness to the target L. Pass a measured style preset
    as ``target`` (``{'mean': [L, a, b], 'std': [L, a, b]}``) instead of a
    reference video. Without ``out_cube`` nothing is written and the
    measured numbers are returned; with one, the write needs approval.
    Use in ffmpeg as ``lut3d=file=<path relative to ffmpeg cwd>``.
    """
    if not 0 < strength <= 1:
        raise ValueError("strength must be in (0, 1]")
    if target is not None:
        ref_mean = np.array(target["mean"], dtype=np.float64)
        ref_std = np.array(target["std"], dtype=np.float64)
        ref = {"ok": True, "L": round(float(ref_mean[0]), 1),
               "a": round(float(ref_mean[1]), 1),
               "b": round(float(ref_mean[2]), 1),
               "chroma": target.get("chroma"),
               "std": [round(float(v), 1) for v in ref_std]}
    else:
        ref_full = color_stats(reference)
        ref_mean = np.array(ref_full["_mean"], dtype=np.float64)
        ref_std = np.array(ref_full["_std"], dtype=np.float64)
        ref = _public(ref_full)
    src_full = color_stats(clip, start, duration, samples=6)
    src_mean = np.array(src_full["_mean"], dtype=np.float64)
    src_std = np.array(src_full["_std"], dtype=np.float64)
    target_mean = ref_mean.copy()
    target_mean[0] += lift
    # Per-channel spread ratio, clamped so one flat channel cannot explode.
    ratio = np.clip(ref_std / np.maximum(src_std, 1e-3), 0.5, 2.2)
    res = {"reference": ref, "clip_before": _public(src_full),
           "strength": strength, "lift": lift}
    if not out_cube:
        res.update(ok=True, note="pass an output .cube path to write the LUT")
        return res
    out = Path(out_cube).expanduser()
    if not approve_write:
        return {"ok": False, "outcome": "approval_required",
                "would_write": [str(out)],
                "hint": "rerun with --approve-write after the owner says yes",
                **res}
    # 33^3 grid, red fastest (the .cube convention).
    grid = np.linspace(0, 255, LUT_SIZE)
    r, g, b = np.meshgrid(grid, grid, grid, indexing="ij")
    rgb = np.stack([r.ravel(), g.ravel(), b.ravel()], axis=1)
    lab = _srgb_to_lab(rgb.astype(np.uint8))
    moved = (lab - src_mean) * ratio + target_mean
    blended = lab + strength * (moved - lab)
    out_rgb = _lab_to_srgb(blended)
    lines = [f"LUT_3D_SIZE {LUT_SIZE}", "DOMAIN_MIN 0 0 0", "DOMAIN_MAX 1 1 1"]
    lines += [f"{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}" for p in out_rgb]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="ascii")
    res.update(ok=True, saved=[str(out)],
               use="lut3d=file=<path relative to ffmpeg cwd>")
    return res


def line_times(video, x: int, y: int, w: int, h: int, bright: int = 238,
               min_frames: int = 6) -> dict:
    """On/off times of bright on-screen text inside a crop box.

    A line is 'on' while the share of pixels brighter than ``bright`` stays
    above a quarter of its peak. Use it to copy a reference's caption
    rhythm exactly. Coordinates are pixels of the source video.
    """
    if w <= 0 or h <= 0 or x < 0 or y < 0:
        raise ValueError("crop box must have positive size and origin >= 0")
    if not 0 <= bright <= 255:
        raise ValueError("bright must be in 0..255")
    if min_frames < 1:
        raise ValueError("min_frames must be >= 1")
    path = _check_video(video)
    fps = _fps(path)
    frames = _sample_gray_box(path, x, y, w, h)
    if len(frames) == 0:
        raise ValueError("no frames read (check the crop box)")
    share = (frames > bright).mean(axis=1)
    peak = float(share.max())
    if peak <= 0:
        return {"ok": True, "fps": fps, "lines": [], "count": 0,
                "cuts_between_lines": []}
    thr = peak * 0.25
    segs, start_idx = [], None
    for i, v in enumerate(list(share) + [0.0]):
        if v > thr and start_idx is None:
            start_idx = i
        elif v <= thr and start_idx is not None:
            if i - 1 - start_idx >= min_frames:
                segs.append({"t0": round(start_idx / fps, 2),
                             "t1": round((i - 1) / fps, 2)})
            start_idx = None
    cuts = [round((segs[k]["t1"] + segs[k + 1]["t0"]) / 2, 3)
            for k in range(len(segs) - 1)]
    return {"ok": True, "fps": fps, "lines": segs, "count": len(segs),
            "cuts_between_lines": cuts}


def _make_video(path: Path, source_filter: str, seconds: float = 2.0) -> None:
    """Build a tiny synthetic test video with ffmpeg (demo only)."""
    cmd = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
           f"{source_filter},format=yuv420p", "-t", str(seconds),
           "-r", "25", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           str(path)]
    proc = _run(cmd)
    if proc.returncode != 0 or not path.is_file():
        raise RuntimeError(f"ffmpeg failed to build demo video {path}")


def _demo() -> int:
    import shutil

    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("SKIP: ffmpeg/ffprobe not on PATH; reel_tools needs them")
        return 0
    checks = []
    with tempfile.TemporaryDirectory(prefix="reel_tools_demo_") as tmp:
        tmp = Path(tmp)
        solid = tmp / "solid.mp4"
        busy = tmp / "busy.mp4"
        blink = tmp / "blink.mp4"
        _make_video(solid, "color=c=0x808080:s=160x90")
        _make_video(busy, "testsrc=s=160x90")
        _make_video(blink,
                    "color=c=0x000000:s=160x90,"
                    "drawbox=x=60:y=30:w=40:h=30:color=white:t=fill:"
                    "enable='between(t,0.5,1.5)'")
        flat = flat_check(solid)
        checks.append(("flat_check finds the solid-grey video flat",
                       flat["ok"] is False and len(flat["flat"]) >= 5))
        busy_flat = flat_check(busy)
        checks.append(("flat_check finds no flat frames in testsrc",
                       busy_flat["ok"] is True))
        stats = color_stats(busy)
        checks.append(("color_stats returns L/a/b/chroma",
                       stats["ok"] and 0 <= stats["L"] <= 100
                       and stats["chroma"] >= 0))
        match = color_match(solid, busy, out_cube=tmp / "match.cube",
                            approve_write=True)
        cube = tmp / "match.cube"
        lines = cube.read_text(encoding="ascii").splitlines() if cube.is_file() else []
        checks.append(("color_match writes a 33^3 .cube LUT",
                       match["ok"] and len(lines) == 3 + LUT_SIZE ** 3
                       and lines[0] == f"LUT_3D_SIZE {LUT_SIZE}"))
        refused = color_match(solid, busy, out_cube=tmp / "nope.cube")
        checks.append(("color_match refuses to write without approval",
                       refused["ok"] is False
                       and refused["outcome"] == "approval_required"
                       and not (tmp / "nope.cube").exists()))
        times = line_times(blink, 55, 25, 50, 40)
        checks.append(("line_times finds the white box ~0.5-1.5s",
                       times["count"] == 1
                       and abs(times["lines"][0]["t0"] - 0.5) <= 0.12
                       and abs(times["lines"][0]["t1"] - 1.5) <= 0.12))
        try:
            flat_check(busy, step=0.01)
            checks.append(("flat_check rejects step < 0.05", False))
        except ValueError:
            checks.append(("flat_check rejects step < 0.05", True))
        try:
            color_match(solid, busy, strength=1.5)
            checks.append(("color_match rejects strength > 1", False))
        except ValueError:
            checks.append(("color_match rejects strength > 1", True))
    failed = 0
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
        failed += 0 if ok else 1
    print(f"reel_tools demo: {len(checks) - failed}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(_demo())
