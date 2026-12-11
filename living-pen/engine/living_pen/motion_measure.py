"""Measure a reference reel's camera: pan / zoom per second, and whether the people move.

Learnt on «الدنيا بنعيشا مرّة» (2026-11-26): the reel looked like video but was ONE still photo
panned at +4.85 px/s (720 wide). After undoing the pan the frames differed by ~2/255 (codec
noise), so the exact remake needed one image and the same pan, not an image-to-video model.

    from living_pen.motion_measure import measure
    m = measure("ref.mp4")          # {"samples": [...], "pan_px_s": [vx, vy], "zoom_per_s": z,
                                    #  "residual": r, "still_photo": True/False, "width": .., ...}

Needs numpy + opencv (cv2) and ffmpeg on PATH. Reads frames only, writes nothing.
"""
from __future__ import annotations

import json
import shutil
import subprocess

import numpy as np

STILL_RESIDUAL = 4.0     # mean |diff| /255 after alignment; codec noise is ~1.5-3


def _probe(video):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:format=duration", "-of", "json", video])
    d = json.loads(out)
    return int(d["streams"][0]["width"]), int(d["streams"][0]["height"]), float(d["format"]["duration"])


def _frames(video, step, width):
    """Grey frames every `step` seconds, scaled to `width` (keeps it fast)."""
    w0, h0, dur = _probe(video)
    h = int(round(h0 * width / w0)) // 2 * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=1/{step},scale={width}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, width).astype(np.float32)
    return f, (w0, h0, dur), width / w0


def _ecc(a, b, init=None):
    import cv2
    warp = np.eye(2, 3, dtype=np.float32) if init is None else init.copy()
    try:
        _, warp = cv2.findTransformECC(a, b, warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5), None, 5)
        return warp, True
    except cv2.error:
        return warp, False


def measure(video, step=1.0, width=360, mask=None):
    """Affine camera motion between the first frame and one frame every `step` s.

    mask: optional (x0, y0, x1, y1) fraction box that is IGNORED for the residual (put the
    caption band there so burnt-in text that comes and goes is not taken for moving people).
    Returns pixel values in the source resolution.
    """
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not on PATH")
    import cv2
    fr, (w0, h0, dur), s = _frames(video, step, width)
    if len(fr) < 2:
        raise ValueError("video too short to measure")
    a = fr[0]
    h, w = a.shape
    keep = np.ones_like(a, bool)
    m = 12                                             # warped borders are not evidence
    keep[:m] = keep[-m:] = False
    keep[:, :m] = keep[:, -m:] = False
    if mask:
        x0, y0, x1, y1 = mask
        keep[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = False
    samples, res = [], []
    last = None                                        # start each sample from the previous one: drift stays small
    for k, b in enumerate(fr):
        warp, ok = _ecc(a, b, last)
        if ok:
            last = warp
        scale = float(np.sqrt(abs(np.linalg.det(warp[:, :2]))))
        aligned = cv2.warpAffine(a, warp, (w, h), flags=cv2.INTER_LINEAR)
        seen = cv2.warpAffine(np.ones_like(a), warp, (w, h), flags=cv2.INTER_NEAREST) > .5
        sel = keep & seen                                  # only what frame 0 also showed
        r = float(np.abs(aligned - b)[sel].mean()) if ok and sel.any() else float("nan")
        res.append(r)
        samples.append(dict(t=round(k * step, 3), ok=ok, scale=round(scale, 5),
                            dx=round(float(warp[0, 2]) / s, 2), dy=round(float(warp[1, 2]) / s, 2),
                            residual=round(r, 2)))
    good = [p for p in samples if p["ok"]]
    t = np.array([p["t"] for p in good])
    vx = float(np.polyfit(t, [p["dx"] for p in good], 1)[0]) if len(good) > 1 else 0.0
    vy = float(np.polyfit(t, [p["dy"] for p in good], 1)[0]) if len(good) > 1 else 0.0
    vz = float(np.polyfit(t, [p["scale"] for p in good], 1)[0]) if len(good) > 1 else 0.0
    rr = float(np.nanmedian(res[1:])) if len(res) > 1 else 0.0
    return dict(width=w0, height=h0, duration=round(dur, 3), step=step, samples=samples,
                pan_px_s=[round(vx, 3), round(vy, 3)], zoom_per_s=round(vz, 6), residual=round(rr, 2),
                still_photo=bool(rr < STILL_RESIDUAL),
                note="still_photo: one picture moved by the camera; otherwise the content itself moves "
                     "(people, cuts) and a still remake will not match")


def pan_crop(t, start_x, pan_px_s, scale=1.0):
    """Crop x (in the remake's pixels) at time t that reproduces a measured pan.

    Content moving right (+vx) means the crop window moves left, so x falls with time.
    """
    return start_x - pan_px_s * scale * t
