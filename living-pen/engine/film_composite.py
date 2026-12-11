"""Living Pen — film_composite: layer compositing and transitions.

Stack RGBA layers over an RGB frame in depth order, key out a
green screen, and wipe between shots. The API is the same whether
OpenCV is installed or not: cv2 is used for resize / blur when it
imports, and a pure NumPy / Pillow fallback covers the same calls
otherwise. ``HAS_CV2`` reports which path is active.

Functions
---------
- ``alpha_over`` — composite one RGBA layer over an RGB(A) base at
  (x, y); the classic Porter-Duff "over" in straight alpha.
- ``composite_layers`` — sort layers by depth (far first) and stack
  them all.
- ``green_screen_key`` — turn a near-key-colour area transparent and
  despill the green fringe from the remaining edge pixels.
- ``wipe_transition`` / ``crossfade`` — travelling-matte wipe and
  dissolve between two frames at a progress in [0, 1].
- ``procedural_noise`` — sine-free lattice hash, smoothstep value
  noise and 4-octave fbm with rotated octaves: the shared
  procedural-texture base for code-drawn film plates.
- ``terrain_height_plan`` / ``terrain_heightmap`` /
  ``terrain_shaded_relief`` — seeded terrain heightfields (dune,
  terrace, crater, badlands) with a hillshade render.
"""

from __future__ import annotations

import hashlib
import math

import numpy as np
from PIL import Image, ImageFilter

try:
    import cv2  # noqa: F401  (optional: resize/blur accelerator only)
    HAS_CV2 = True
except Exception:  # pragma: no cover
    cv2 = None
    HAS_CV2 = False

__all__ = [
    "HAS_CV2",
    "alpha_over",
    "composite_layers",
    "green_screen_key",
    "despill",
    "wipe_transition",
    "crossfade",
    "resize_frame",
    # Ink / composer / alpha-cutout (huashu-art-motion + open-3d studies).
    "INK_WIDTH_NEAR_PX",
    "INK_WIDTH_FAR_PX",
    "COMPOSER_ORDER",
    "GRAIN_ENABLED",
    "BLOOM_STRENGTH",
    "STACKED_ALPHA",
    "ink_width_px",
    "tonemap_neutral",
    "composer_pipeline",
    "under_layer_bloom",
    "measure_plate",
    "edge_unmix",
    "stacked_alpha_frame",
    "stacked_alpha_plan",
    "chunk_plan",
    "resolution_scale_plan",
    "lut_cube_plan",
    "track_mix_plan",
    "proxy_plan",
    "snap_plan",
    "property_keyframe_plan",
    "project_validation_plan",
    "transition_clip_plan",
    "linked_clip_move_plan",
    "edit_graph_plan",
    "frame_increment_move_plan",
    "transactional_edit_plan",
    "asset_licence_plan",
    "roto_matte_plan",
    "temporal_fill_plan",
    # Procedural noise + terrain heightfields (glsl-studies model).
    "FBM_WEIGHTS",
    "TERRAIN_KINDS",
    "procedural_noise",
    "terrain_height_plan",
    "terrain_heightmap",
    "terrain_shaded_relief",
]


def _as_rgba(arr):
    a = np.asarray(arr)
    if a.ndim != 3 or a.shape[2] not in (3, 4):
        raise ValueError("layer must be an HxWx3 or HxWx4 array")
    if a.shape[2] == 3:
        alpha = np.full(a.shape[:2] + (1,), 255, dtype=np.uint8)
        a = np.concatenate([a, alpha], axis=2)
    # float32 is plenty for uint8 blending and halves the memory
    # (and time) of full-HD compositing vs float64.
    return a.astype(np.float32)


def alpha_over(base, overlay, x=0, y=0):
    """Composite RGBA *overlay* over RGB(A) *base* at pixel (x, y).

    Straight-alpha Porter-Duff "over". The overlay may stick out of
    the frame; the overhang is clipped. Returns an array in the base's
    channel count (3 or 4).
    """
    base_arr = np.asarray(base)
    if base_arr.ndim != 3 or base_arr.shape[2] not in (3, 4):
        raise ValueError("base must be an HxWx3 or HxWx4 array")
    out = _as_rgba(base_arr)
    ov = _as_rgba(overlay)
    bh, bw = out.shape[:2]
    oh, ow = ov.shape[:2]
    x0, y0 = int(x), int(y)
    x1, y1 = x0 + ow, y0 + oh
    ox0, oy0 = max(0, -x0), max(0, -y0)
    ox1, oy1 = ow - max(0, x1 - bw), oh - max(0, y1 - bh)
    if ox1 <= ox0 or oy1 <= oy0:
        return base_arr.copy()
    bx0, by0 = max(0, x0), max(0, y0)
    alpha = ov[oy0:oy1, ox0:ox1, 3:4] / 255.0
    region = out[by0:by0 + (oy1 - oy0), bx0:bx0 + (ox1 - ox0)]
    region[..., :3] = (ov[oy0:oy1, ox0:ox1, :3] * alpha
                       + region[..., :3] * (1.0 - alpha))
    region[..., 3] = np.maximum(region[..., 3],
                                ov[oy0:oy1, ox0:ox1, 3])
    if base_arr.shape[2] == 3:
        return np.clip(np.round(out[..., :3]), 0, 255).astype(np.uint8)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def composite_layers(base, layers):
    """Stack *layers* over *base* in depth order (far first).

    Each layer is a dict ``{"image": RGBA array, "x": px, "y": px,
    "depth": float}`` — larger depth is further away, so it is drawn
    first. Returns the composited frame.
    """
    frame = np.asarray(base).copy()
    for layer in sorted(layers, key=lambda l: float(l.get("depth", 0.0)),
                        reverse=True):
        frame = alpha_over(frame, layer["image"],
                           layer.get("x", 0), layer.get("y", 0))
    return frame


def despill(rgba, key=(0, 255, 0)):
    """Remove a green fringe from semi-transparent edge pixels.

    Where the key colour still dominates a pixel, pull its green
    channel down toward the larger of red / blue (the spill is green
    light bouncing onto the subject).
    """
    arr = np.asarray(rgba, dtype=np.float32)
    if arr.ndim != 3 or arr.shape[2] != 4:
        raise ValueError("despill needs an RGBA array")
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    spill = np.clip(g - np.maximum(r, b), 0, None)
    arr[..., 1] = g - 0.5 * spill
    return np.clip(np.round(arr), 0, 255).astype(np.uint8)


def green_screen_key(frame, key=(0, 200, 0), threshold=80.0,
                     softness=40.0, despill_amount=True):
    """Key out a near-*key* background, returning an RGBA array.

    Pixels within *threshold* (Euclidean RGB distance) of the key
    colour become fully transparent; pixels within
    ``threshold + softness`` fade out smoothly. Optionally despills
    the remaining edge.
    """
    arr = np.asarray(frame, dtype=np.float32)
    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise ValueError("frame must be an HxWx3 or HxWx4 array")
    rgb = arr[..., :3]
    key_v = np.asarray(key, dtype=np.float32)
    dist = np.sqrt(((rgb - key_v) ** 2).sum(axis=2))
    alpha = np.clip((dist - float(threshold)) / max(float(softness), 1.0),
                    0.0, 1.0) * 255.0
    out = np.zeros(arr.shape[:2] + (4,), dtype=np.float32)
    out[..., :3] = rgb
    out[..., 3] = alpha
    result = np.clip(np.round(out), 0, 255).astype(np.uint8)
    if despill_amount:
        result = despill(result, key)
    return result


def wipe_transition(frame_a, frame_b, progress, direction="left"):
    """Travelling-matte wipe from *frame_a* to *frame_b*.

    *progress* in [0, 1]: 0 shows only A, 1 shows only B. The wipe
    edge travels across the frame; *direction* is where the new shot
    comes *from* (``left`` / ``right`` / ``up`` / ``down``). A 4-px
    soft edge is blended at the boundary.
    """
    a = np.asarray(frame_a, dtype=np.float32)
    b = np.asarray(frame_b, dtype=np.float32)
    if a.shape != b.shape:
        raise ValueError("wipe frames must have the same shape")
    p = max(0.0, min(1.0, float(progress)))
    if p <= 0.0:
        return np.asarray(frame_a).copy()
    if p >= 1.0:
        return np.asarray(frame_b).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    if direction == "left":
        pos = xx / w
    elif direction == "right":
        pos = 1.0 - xx / w
    elif direction == "up":
        pos = yy / h
    elif direction == "down":
        pos = 1.0 - yy / h
    else:
        raise ValueError(f"unknown wipe direction: {direction!r}")
    # Soft edge: 4 px wide in the travel direction.
    edge = 4.0 / (w if direction in ("left", "right") else h)
    mask = np.clip((pos - (1.0 - p)) / edge + 0.5, 0.0, 1.0)
    out = a * (1.0 - mask[..., None]) + b * mask[..., None]
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def crossfade(frame_a, frame_b, progress):
    """Dissolve from *frame_a* to *frame_b* at *progress* in [0, 1]."""
    a = np.asarray(frame_a, dtype=np.float32)
    b = np.asarray(frame_b, dtype=np.float32)
    if a.shape != b.shape:
        raise ValueError("crossfade frames must have the same shape")
    p = max(0.0, min(1.0, float(progress)))
    return np.clip(np.round(a * (1.0 - p) + b * p), 0, 255).astype(np.uint8)


def resize_frame(frame, width, height):
    """Resize a frame to (width, height); cv2 when available, PIL else."""
    arr = np.asarray(frame)
    if HAS_CV2:
        return cv2.resize(arr, (int(width), int(height)),
                          interpolation=cv2.INTER_AREA
                          if width < arr.shape[1] else cv2.INTER_LINEAR)
    img = Image.fromarray(arr.astype(np.uint8))
    return np.asarray(img.resize((int(width), int(height)),
                                 Image.LANCZOS))


# ---------------------------------------------------------------------------
# Ink by distance, composer order, alpha cutout.
#
# From the huashu-art-motion study (ink width by depth; composer order
# ink -> blur -> bloom -> NEUTRAL tonemap -> grade, grain OFF) and the
# open-3d-skills alpha-cutout study (per-frame plate measurement, edge
# unmixing, stacked-alpha MP4). All numbers are the studies' numbers;
# the implementation is the Pen's own.
# ---------------------------------------------------------------------------

# Ink width by distance: 5.1 px near, 3.3 px far (linear in depth 0..1).
INK_WIDTH_NEAR_PX = 5.1
INK_WIDTH_FAR_PX = 3.3
# Composer order: ink -> blur -> bloom -> NEUTRAL tonemap -> grade.
COMPOSER_ORDER = ("ink", "blur", "bloom", "tonemap-neutral", "grade")
# Grain is OFF in the composer (no film grain added).
GRAIN_ENABLED = False
# Under-layer bloom strength: 0.5.
BLOOM_STRENGTH = 0.5
# Stacked-alpha export is on: colour on top, alpha below, one MP4
# (plays in Safari).
STACKED_ALPHA = True


def ink_width_px(depth, near=INK_WIDTH_NEAR_PX, far=INK_WIDTH_FAR_PX):
    """Ink (outline) width in px for a depth in [0, 1].

    Near (depth 0) -> 5.1 px, far (depth 1) -> 3.3 px, linear between.
    Depth is clamped to [0, 1].
    """
    d = max(0.0, min(1.0, float(depth)))
    return float(near) + (float(far) - float(near)) * d


def tonemap_neutral(arr):
    """NEUTRAL tonemap: no curve, just clamp to [0, 255].

    The composer's tonemap step is deliberately a no-op curve — the
    grade step after it owns the look, so nothing is crushed or
    lifted here. Returns a float array.
    """
    return np.clip(np.asarray(arr, dtype=np.float64), 0, 255)


def _ink_pass(arr):
    """Ink pass: darken the picture's edges (the drawn line)."""
    img = Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8))
    edges = np.asarray(img.convert("L").filter(ImageFilter.FIND_EDGES),
                       dtype=np.float64) / 255.0
    edges = np.clip(edges * 2.0, 0, 1)
    return arr * (1.0 - edges[..., None] * 0.7)


def _bloom_pass(arr, threshold=200.0, strength=BLOOM_STRENGTH,
                blur_radius=12):
    """Bloom pass: blur the bright areas and add them back at 0.5."""
    bright = np.clip(arr - float(threshold), 0, 255)
    img = Image.fromarray(bright.astype(np.uint8))
    blurred = np.asarray(
        img.filter(ImageFilter.GaussianBlur(float(blur_radius))),
        dtype=np.float64)
    return arr + blurred * float(strength)


def composer_pipeline(frame, blur_radius=1.0, bloom_threshold=200.0,
                      grade_strength=0.15):
    """Run the composer in order: ink -> blur -> bloom -> NEUTRAL
    tonemap -> grade. Grain is OFF (no noise is added anywhere).

    *grade* is a mild S-curve at *grade_strength* (shadows down,
    highlights up). Returns a uint8 RGB array, same shape as input.
    Deterministic: same frame in, same frame out.
    """
    arr = np.asarray(frame, dtype=np.float64)
    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise ValueError("frame must be an HxWx3 or HxWx4 array")
    rgb = arr[..., :3]
    alpha = arr[..., 3:4] if arr.shape[2] == 4 else None
    for step in COMPOSER_ORDER:
        if step == "ink":
            rgb = _ink_pass(rgb)
        elif step == "blur":
            img = Image.fromarray(
                np.clip(np.round(rgb), 0, 255).astype(np.uint8))
            rgb = np.asarray(
                img.filter(ImageFilter.GaussianBlur(float(blur_radius))),
                dtype=np.float64)
        elif step == "bloom":
            rgb = _bloom_pass(rgb, threshold=bloom_threshold)
        elif step == "tonemap-neutral":
            rgb = tonemap_neutral(rgb)
        elif step == "grade":
            # Mild S-curve: shadows down, highlights up.
            norm = np.clip(rgb / 255.0, 0, 1)
            curved = norm * norm * (3 - 2 * norm)
            rgb = np.clip(
                rgb * (1 - grade_strength) + curved * 255.0 * grade_strength,
                0, 255)
    out = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    if alpha is not None:
        out = np.concatenate([out, np.clip(np.round(alpha), 0, 255)
                              .astype(np.uint8)], axis=2)
    return out


def under_layer_bloom(frame, under, bloom_threshold=200.0,
                      strength=BLOOM_STRENGTH):
    """Under-layer + bloom 0.5: solid volumes are drawn into the
    *under* layer (below the content, exempt from bloom), then the
    bright parts of the composited frame bloom at 0.5.

    *frame* is RGB(A), *under* is an RGB(A) layer placed beneath it.
    Returns the composited RGB frame.
    """
    base = np.asarray(under)
    if base.ndim != 3 or base.shape[2] not in (3, 4):
        raise ValueError("under layer must be an HxWx3 or HxWx4 array")
    comp = alpha_over(base, np.asarray(frame), 0, 0)
    arr = np.asarray(comp, dtype=np.float64)
    rgb = arr[..., :3]
    bloomed = _bloom_pass(rgb, threshold=bloom_threshold,
                          strength=strength)
    out = np.clip(np.round(bloomed), 0, 255).astype(np.uint8)
    return out


def measure_plate(frame, mask=None):
    """Measure the key plate: the median colour of the plate region.

    For alpha cutout, the plate is the background the subject was shot
    against. With no *mask*, the whole frame is the plate; with a
    boolean *mask* (same HxW), only masked pixels are measured.
    Returns the plate colour ``(r, g, b)`` as floats.
    """
    arr = np.asarray(frame, dtype=np.float64)
    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise ValueError("frame must be an HxWx3 or HxWx4 array")
    rgb = arr[..., :3]
    if mask is None:
        sel = rgb.reshape(-1, 3)
    else:
        m = np.asarray(mask, dtype=bool)
        if m.shape != rgb.shape[:2]:
            raise ValueError("mask must match the frame's HxW")
        sel = rgb[m]
        if sel.size == 0:
            raise ValueError("mask selects no pixels")
    return tuple(float(v) for v in np.median(sel, axis=0))


def edge_unmix(composited, key_colour, alpha):
    """Edge unmixing: recover the foreground F from the composite C.

    ``F = (C - (1 - a) * K) / a`` where C is the composited colour,
    K the measured plate (key) colour and a the alpha in [0, 1].
    Where a is 0 the pixel is pure plate, so F is returned as C (no
    foreground to recover). Returns a uint8 RGB array.
    """
    c = np.asarray(composited, dtype=np.float64)
    if c.ndim != 3 or c.shape[2] != 3:
        raise ValueError("composited must be an HxWx3 array")
    a = np.asarray(alpha, dtype=np.float64)
    if a.shape != c.shape[:2]:
        raise ValueError("alpha must match the frame's HxW")
    k = np.asarray(key_colour, dtype=np.float64)
    a3 = np.clip(a, 0.0, 1.0)[..., None]
    f = np.where(a3 > 1e-6, (c - (1.0 - a3) * k) / np.maximum(a3, 1e-6), c)
    return np.clip(np.round(f), 0, 255).astype(np.uint8)


def stacked_alpha_frame(rgb, alpha):
    """Stacked-alpha frame: colour on top, alpha below, one array.

    Returns an ``(2H, W, 3)`` uint8 array: the top half is the RGB
    picture, the bottom half is the alpha channel as greyscale. This
    is the stacked-alpha MP4 layout (plays in Safari).
    """
    rgb_arr = np.asarray(rgb)
    a_arr = np.asarray(alpha)
    if rgb_arr.ndim != 3 or rgb_arr.shape[2] != 3:
        raise ValueError("rgb must be an HxWx3 array")
    if a_arr.shape != rgb_arr.shape[:2]:
        raise ValueError("alpha must match rgb's HxW")
    grey = np.repeat(a_arr[..., None], 3, axis=2)
    return np.concatenate([rgb_arr.astype(np.uint8),
                           grey.astype(np.uint8)], axis=0)


def stacked_alpha_plan(width, height, fps=24):
    """Stacked-alpha export plan: layout + doubled height + flag.

    The exported video is *width* x *2*height* (colour above alpha);
    ``STACKED_ALPHA`` is True.
    """
    w, h = int(width), int(height)
    if w <= 0 or h <= 0:
        raise ValueError("width and height must be positive")
    return {"stacked_alpha": STACKED_ALPHA, "layout": "top-bottom",
            "width": w, "height": 2 * h, "content_height": h,
            "fps": int(fps), "plays_in": "Safari"}


def chunk_plan(total_frames, chunk_frames, overlap_frames=0):
    """Split a long job into bounded chunks (RotoAI model, from scratch).

    Heavy per-frame work (matting, compositing) must never hold a whole
    clip in memory: process *chunk_frames* at a time, optionally
    re-reading *overlap_frames* at each seam so temporal state (a mask
    tracker, a filter) can warm up. Returns chunks with half-open
    ``[start, end)`` output ranges that tile ``[0, total_frames)``
    exactly once, plus ``read_start`` (start minus overlap, clamped).
    """
    total, chunk, overlap = int(total_frames), int(chunk_frames), int(overlap_frames)
    if total <= 0 or chunk <= 0:
        raise ValueError("total_frames and chunk_frames must be positive")
    if overlap < 0 or overlap >= chunk:
        raise ValueError("overlap_frames must be in [0, chunk_frames)")
    chunks = []
    start = 0
    while start < total:
        end = min(start + chunk, total)
        chunks.append({"index": len(chunks), "start": start, "end": end,
                       "frames": end - start,
                       "read_start": max(0, start - overlap) if start else 0,
                       "warmup_frames": (start - max(0, start - overlap)) if start else 0})
        start = end
    return {"total_frames": total, "chunk_frames": chunk,
            "overlap_frames": overlap, "chunks": chunks,
            "chunk_count": len(chunks),
            "peak_frames_held": max(c["frames"] + c["warmup_frames"] for c in chunks)}


def resolution_scale_plan(width, height, max_pixels, min_scale=0.25):
    """Scale a frame down to a pixel budget (RotoAI model, from scratch).

    When a frame is too big for the memory/compute budget, shrink it by
    the largest factor <= 1 that fits *max_pixels*, keeping aspect and
    even dimensions (codec-friendly); never below *min_scale* — if even
    that busts the budget, say so (``fits`` False) instead of silently
    destroying the picture. Upscaling is never invented.
    """
    import math
    w, h, budget = int(width), int(height), int(max_pixels)
    if w <= 0 or h <= 0 or budget <= 0:
        raise ValueError("width, height and max_pixels must be positive")
    if not (0 < float(min_scale) <= 1):
        raise ValueError("min_scale must be in (0, 1]")
    scale = min(1.0, math.sqrt(budget / (w * h)))
    clamped = scale < float(min_scale)
    if clamped:
        scale = float(min_scale)
    out_w = max(2, int(w * scale) // 2 * 2)
    out_h = max(2, int(h * scale) // 2 * 2)
    return {"width": out_w, "height": out_h, "scale": round(scale, 6),
            "pixels": out_w * out_h, "max_pixels": budget,
            "fits": out_w * out_h <= budget, "clamped_to_min_scale": clamped,
            "upscaled": False}


def lut_cube_plan(size, intensity=1.0):
    """Plan a .cube 3D LUT application (OpenRend model, from scratch).

    A cube LUT of *size* N holds N**3 RGB entries (red varying fastest);
    applying it at *intensity* blends graded and original colour:
    ``out = (1-intensity)*in + intensity*lut(in)``. The plan validates
    the table shape up front so a truncated LUT fails before rendering,
    not halfway through a film.
    """
    n, k = int(size), float(intensity)
    if not 2 <= n <= 64:
        raise ValueError("LUT size must be in [2, 64]")
    if not 0.0 <= k <= 1.0:
        raise ValueError("intensity must be in [0, 1]")
    return {"size": n, "entries": n ** 3, "data_lines": n ** 3,
            "order": "red-fastest", "domain_min": (0.0, 0.0, 0.0),
            "domain_max": (1.0, 1.0, 1.0), "intensity": k,
            "identity_at_zero_intensity": k == 0.0,
            "full_grade": k == 1.0}


def track_mix_plan(tracks):
    """Resolve track mute/solo/gain/pan/opacity (OpenRend model).

    Each track: name, gain (>=0), pan in [-1, 1], opacity in [0, 1],
    mute, solo. If any track is soloed, every non-solo track is
    silenced regardless of its mute flag. Pan uses constant-power law
    (L^2 + R^2 = gain^2), so centre is -3 dB per side, not -6.
    """
    import math
    seen, rows = set(), []
    any_solo = any(bool(t.get("solo")) for t in tracks)
    for t in tracks:
        name = t["name"]
        if name in seen:
            raise ValueError(f"duplicate track {name!r}")
        seen.add(name)
        gain, pan = float(t.get("gain", 1.0)), float(t.get("pan", 0.0))
        opacity = float(t.get("opacity", 1.0))
        if gain < 0 or not -1.0 <= pan <= 1.0 or not 0.0 <= opacity <= 1.0:
            raise ValueError(f"bad gain/pan/opacity on {name!r}")
        audible = not t.get("mute") and (bool(t.get("solo")) or not any_solo)
        eff = gain if audible else 0.0
        angle = (pan + 1.0) * math.pi / 4.0
        rows.append({"name": name, "audible": audible,
                     "effective_gain": eff, "opacity": opacity,
                     "left": round(eff * math.cos(angle), 6),
                     "right": round(eff * math.sin(angle), 6)})
    return {"tracks": rows, "any_solo": any_solo,
            "audible_count": sum(r["audible"] for r in rows)}


def proxy_plan(width, height, threshold=1920):
    """Plan a session-only editing proxy (videoh model, from scratch).

    Sources whose longest side exceeds *threshold* get a downscaled
    proxy for preview/scrubbing only; export always reads the original,
    so proxy softness can never leak into the master. Small sources
    need no proxy. Dimensions stay even (codec-friendly), aspect kept,
    never upscaled.
    """
    w, h, t = int(width), int(height), int(threshold)
    if w <= 0 or h <= 0 or t <= 0:
        raise ValueError("width, height and threshold must be positive")
    longest = max(w, h)
    if longest <= t:
        return {"needs_proxy": False, "width": w, "height": h,
                "scale": 1.0, "session_only": True,
                "export_source": "original"}
    scale = t / longest
    out_w = max(2, int(w * scale) // 2 * 2)
    out_h = max(2, int(h * scale) // 2 * 2)
    return {"needs_proxy": True, "width": out_w, "height": out_h,
            "scale": round(scale, 6), "session_only": True,
            "export_source": "original"}


def snap_plan(position, targets, threshold):
    """Snap a dragged edge to the nearest target (videoh model).

    *targets* maps names (playhead, clip edges, markers) to positions.
    The nearest target within *threshold* (inclusive) wins; ties break
    by target name for determinism. Outside the threshold the position
    is returned unchanged and ``snapped_to`` is None — snapping must
    never pull an edit further than the editor asked.
    """
    pos, thr = float(position), float(threshold)
    if thr < 0:
        raise ValueError("threshold must be >= 0")
    best = None
    for name in sorted(targets):
        dist = abs(float(targets[name]) - pos)
        if dist <= thr and (best is None or dist < best[1]):
            best = (name, dist, float(targets[name]))
    if best is None:
        return {"position": pos, "snapped_to": None, "distance": None}
    return {"position": best[2], "snapped_to": best[0],
            "distance": round(best[1], 6)}

_PROPERTY_RANGES = {"volume_db": (-60.0, 12.0), "opacity": (0.0, 1.0),
                    "scale": (0.01, 100.0)}


def property_keyframe_plan(keys, time_s, property_name="opacity"):
    """Value of an animated property at a time (FrameTrellis model).

    *keys* is a list of (time_s, value) for one animatable property
    (volume in dB, opacity, position, scale, rotation). Values are
    clamped to the property's sane range and the clamp is reported;
    between keys the value interpolates linearly, outside the keyed
    range it holds the nearest key. Duplicate key times are an error
    (ambiguous value), never silently merged.
    """
    if not keys:
        raise ValueError("at least one keyframe is required")
    pts = sorted((float(t), float(v)) for t, v in keys)
    if any(pts[i][0] == pts[i + 1][0] for i in range(len(pts) - 1)):
        raise ValueError("duplicate keyframe time")
    lo_hi = _PROPERTY_RANGES.get(property_name)
    clamped = False
    clean = []
    for t, v in pts:
        if lo_hi and not lo_hi[0] <= v <= lo_hi[1]:
            v, clamped = min(max(v, lo_hi[0]), lo_hi[1]), True
        clean.append((t, v))
    t = float(time_s)
    if t <= clean[0][0]:
        value = clean[0][1]
    elif t >= clean[-1][0]:
        value = clean[-1][1]
    else:
        for (t0, v0), (t1, v1) in zip(clean, clean[1:]):
            if t0 <= t <= t1:
                value = v0 + (v1 - v0) * (t - t0) / (t1 - t0)
                break
    return {"property": property_name, "time_s": t,
            "value": round(value, 6), "clamped": clamped,
            "keys": len(clean)}


def project_validation_plan(tracks, media_paths):
    """Validate timeline identifiers before render (FrameTrellis model).

    Track ids and names must each be unique and non-empty, and every
    referenced media path must be a non-empty string; problems are
    listed, never silently repaired, so a broken project fails loud
    before a long render instead of halfway through it.
    """
    problems = []
    seen_ids, seen_names = set(), set()
    for tr in tracks:
        tid, name = str(tr.get("id", "")).strip(), str(tr.get("name", "")).strip()
        if not tid:
            problems.append("track with empty id")
        elif tid in seen_ids:
            problems.append(f"duplicate track id: {tid}")
        seen_ids.add(tid)
        if not name:
            problems.append(f"track {tid or '?'} with empty name")
        elif name in seen_names:
            problems.append(f"duplicate track name: {name}")
        seen_names.add(name)
    for path in media_paths:
        if not isinstance(path, str) or not path.strip():
            problems.append("empty media path")
    return {"ok": not problems, "problems": problems,
            "tracks": len(tracks), "media": len(media_paths)}



def transition_clip_plan(cut_s, duration_s, prev_handle_s, next_handle_s,
                         alignment="center"):
    """Plan a transition as its own timeline clip (Concat model).

    A transition clip sits on the timeline spanning the cut and can be
    moved/trimmed like any clip, but it can only show frames the two
    neighbours actually have: *prev_handle_s* / *next_handle_s* are the
    unused source beyond the cut on each side.  ``alignment`` places
    the clip centred on the cut, ending at it, or starting at it.
    Short handles are reported as exact shortfalls, never stretched.
    """
    cut, dur = float(cut_s), float(duration_s)
    ph, nh = float(prev_handle_s), float(next_handle_s)
    if dur <= 0 or ph < 0 or nh < 0:
        raise ValueError("duration must be > 0 and handles >= 0")
    if alignment == "center":
        start = cut - dur / 2.0
    elif alignment == "end":
        start = cut - dur
    elif alignment == "start":
        start = cut
    else:
        raise ValueError(f"unknown alignment: {alignment}")
    end = start + dur
    need_prev = max(0.0, end - cut)    # prev frames shown past its out point
    need_next = max(0.0, cut - start)  # next frames shown before its in point
    short_prev = max(0.0, need_prev - ph)
    short_next = max(0.0, need_next - nh)
    return {"start_s": round(start, 6), "end_s": round(end, 6),
            "cut_s": cut, "duration_s": dur, "alignment": alignment,
            "need_prev_handle_s": round(need_prev, 6),
            "need_next_handle_s": round(need_next, 6),
            "shortfall_prev_s": round(short_prev, 6),
            "shortfall_next_s": round(short_next, 6),
            "ok": short_prev == 0.0 and short_next == 0.0}


def linked_clip_move_plan(clips, main_id, delta_s):
    """Move a main clip and everything linked to it (Concat model).

    Captions, titles, overlays and sounds linked to a main clip move
    by exactly the same delta so their offsets never drift.  *clips*
    is a list of dicts with id/start_s/end_s and optional linked_to.
    Links to unknown clips, self-links, duplicate ids and any clip
    that would start before zero are errors, reported not repaired.
    """
    delta = float(delta_s)
    by_id = {}
    for c in clips:
        cid = str(c.get("id", "")).strip()
        if not cid or cid in by_id:
            raise ValueError(f"empty or duplicate clip id: {cid!r}")
        if float(c["end_s"]) <= float(c["start_s"]):
            raise ValueError(f"clip {cid} ends before it starts")
        by_id[cid] = c
    if main_id not in by_id:
        raise ValueError(f"unknown main clip: {main_id}")
    moved = {}
    for cid, c in by_id.items():
        link = c.get("linked_to")
        if link is not None:
            if link == cid:
                raise ValueError(f"clip {cid} links to itself")
            if link not in by_id:
                raise ValueError(f"clip {cid} links to unknown {link}")
        if cid == main_id or link == main_id:
            start = float(c["start_s"]) + delta
            if start < 0:
                raise ValueError(f"clip {cid} would start before zero")
            moved[cid] = {"start_s": round(start, 6),
                          "end_s": round(float(c["end_s"]) + delta, 6)}
    return {"main": main_id, "delta_s": delta, "moved": moved,
            "moved_count": len(moved),
            "unmoved": sorted(set(by_id) - set(moved))}


def edit_graph_plan(nodes, edges):
    """Validate a shared edit graph and order it (Editkin model).

    Human and agent edit the same graph: *nodes* are dicts with id/kind,
    *edges* are (from_id, to_id) dependencies (from must run before to).
    Returns a deterministic topological order (ready nodes taken in
    declaration order); duplicate ids, unknown endpoints, self-edges
    and cycles are errors, reported not repaired.
    """
    ids, kinds = [], {}
    for n in nodes:
        nid = str(n.get("id", "")).strip()
        if not nid or nid in kinds:
            raise ValueError(f"empty or duplicate node id: {nid!r}")
        ids.append(nid)
        kinds[nid] = str(n.get("kind", "")).strip() or "edit"
    deps = {nid: set() for nid in ids}
    for a, b in edges:
        if a not in kinds or b not in kinds:
            raise ValueError(f"edge to unknown node: {a!r}->{b!r}")
        if a == b:
            raise ValueError(f"node {a} depends on itself")
        deps[b].add(a)
    order, done = [], set()
    while len(order) < len(ids):
        ready = [n for n in ids if n not in done and deps[n] <= done]
        if not ready:
            raise ValueError("edit graph has a cycle: "
                             + ",".join(sorted(set(ids) - done)))
        order.extend(ready)
        done.update(ready)
    return {"order": order, "kinds": kinds, "node_count": len(ids),
            "edge_count": len(edges),
            "roots": [n for n in ids if not deps[n]],
            "shared": True}


def frame_increment_move_plan(start_frame, delta_frames, anchors=(),
                             snap_frames=0):
    """Move a clip by whole frames with anchor snapping (Editkin model).

    Timeline moves are frame-incremented, never fractional: the target
    is start+delta (integers only), then pulled to the nearest anchor
    within *snap_frames* if one is that close. Landing before frame 0
    is an error, not a silent clamp.
    """
    if int(start_frame) != start_frame or int(delta_frames) != delta_frames:
        raise ValueError("frames must be whole numbers")
    start, delta, snap = int(start_frame), int(delta_frames), int(snap_frames)
    if start < 0 or snap < 0:
        raise ValueError("start_frame and snap_frames must be >= 0")
    target = start + delta
    snapped_to = None
    if snap:
        near = [int(a) for a in anchors if abs(int(a) - target) <= snap]
        if near:
            snapped_to = min(near, key=lambda a: (abs(a - target), a))
            target = snapped_to
    if target < 0:
        raise ValueError("clip would start before frame 0")
    return {"start_frame": start, "delta_frames": delta,
            "target_frame": target, "snapped_to": snapped_to,
            "moved_frames": target - start}


def transactional_edit_plan(current_revision, base_revision, operations):
    """Validate a revisioned edit plan as all-or-nothing (Timeline Studio model).

    A headless runner inspects the project, validates a revisioned JSON
    edit plan, then applies it transactionally: a plan written against a
    stale *base_revision* is rejected whole, never partially applied.
    Each operation needs a unique id and a known kind; the plan either
    applies in order, advancing the revision by one, or not at all.
    """
    if int(current_revision) != current_revision or current_revision < 0:
        raise ValueError("current_revision must be a whole number >= 0")
    if base_revision != current_revision:
        raise ValueError(
            f"stale plan: base {base_revision!r} != current {current_revision}")
    kinds = {"move", "trim", "split", "delete", "insert", "grade",
             "caption", "mask", "keyframe", "transition"}
    seen, order = set(), []
    for op in operations:
        oid = str(op.get("id", "")).strip()
        kind = str(op.get("kind", "")).strip()
        if not oid or oid in seen:
            raise ValueError(f"empty or duplicate operation id: {oid!r}")
        if kind not in kinds:
            raise ValueError(f"unknown operation kind: {kind!r}")
        seen.add(oid)
        order.append(oid)
    if not order:
        raise ValueError("edit plan has no operations")
    return {"base_revision": int(current_revision),
            "new_revision": int(current_revision) + 1,
            "operations": order, "operation_count": len(order),
            "atomic": True, "applied": True}


def asset_licence_plan(assets):
    """Check upstream licences before redistributing (Timeline Studio model).

    Source code may be MIT while model weights, fonts and stock media
    keep their own upstream licences. Every asset must name its licence;
    unknown/unstated licences block redistribution (reported, never
    assumed permissive), copyleft is flagged lesson-only.
    """
    permissive = {"mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause",
                  "cc0", "public-domain", "ofl-1.1"}
    copyleft = {"gpl-2.0", "gpl-3.0", "agpl-3.0", "lgpl-2.1", "lgpl-3.0"}
    rows, blocked, flagged = [], [], []
    seen = set()
    for a in assets:
        name = str(a.get("name", "")).strip()
        if not name or name in seen:
            raise ValueError(f"empty or duplicate asset name: {name!r}")
        seen.add(name)
        lic = str(a.get("licence", "")).strip().lower()
        if lic in permissive:
            status = "redistributable"
        elif lic in copyleft:
            status = "copyleft-do-not-embed"
            flagged.append(name)
        else:
            status = "unknown-licence"
            blocked.append(name)
        rows.append({"name": name, "kind": str(a.get("kind", "asset")),
                     "licence": lic or None, "status": status})
    return {"assets": rows, "asset_count": len(rows),
            "blocked": blocked, "copyleft": flagged,
            "redistributable": not blocked and not flagged}

def roto_matte_plan(prompts, frame_count, quality="balanced",
                    expand_px=0, feather_px=0, invert=False):
    """Plan a local rotoscope matte from click prompts (openRoto model).

    Left-clicks mark the subject, right-clicks mark exclusions, and
    correction points land on difficult frames; the matte is then
    expanded/contracted, feathered and optionally inverted before a
    non-destructive apply. Planning only: no model runs here, footage
    never leaves the machine, and a prompt set with no positive point
    (nothing to track) is rejected rather than guessed.
    """
    if int(frame_count) != frame_count or frame_count <= 0:
        raise ValueError("frame_count must be a positive whole number")
    if quality not in {"fast", "balanced", "high"}:
        raise ValueError(f"unknown quality tier: {quality!r}")
    if int(expand_px) != expand_px or abs(expand_px) > 64:
        raise ValueError("expand_px must be a whole number in [-64, 64]")
    if int(feather_px) != feather_px or not 0 <= feather_px <= 64:
        raise ValueError("feather_px must be a whole number in [0, 64]")
    pos, neg, frames = 0, 0, set()
    for pr in prompts:
        kind = str(pr.get("kind", "")).strip().lower()
        frame = pr.get("frame", 0)
        if kind not in {"positive", "negative"}:
            raise ValueError(f"unknown prompt kind: {kind!r}")
        if int(frame) != frame or not 0 <= frame < frame_count:
            raise ValueError(f"prompt frame out of range: {frame!r}")
        for axis in ("x", "y"):
            v = pr.get(axis)
            if not isinstance(v, (int, float)) or not 0.0 <= v <= 1.0:
                raise ValueError(f"prompt {axis} must be in [0, 1]: {v!r}")
        pos += kind == "positive"
        neg += kind == "negative"
        frames.add(int(frame))
    if pos == 0:
        raise ValueError("no positive prompt: nothing to track")
    return {"frame_count": int(frame_count), "quality": quality,
            "positive_prompts": pos, "negative_prompts": neg,
            "correction_frames": sorted(frames),
            "expand_px": int(expand_px), "feather_px": int(feather_px),
            "invert": bool(invert), "local_only": True,
            "non_destructive": True}


def temporal_fill_plan(frame_count, occluded_frames, search_radius=12):
    """Plan object removal by temporal fill (openRoto model).

    The built-in fallback reconstructs covered background from nearby
    frames where it is visible: each occluded frame takes the nearest
    unoccluded donor within *search_radius*; frames with no donor in
    range are reported uncovered (a learned backend would be needed),
    never silently filled from a far frame.
    """
    if int(frame_count) != frame_count or frame_count <= 0:
        raise ValueError("frame_count must be a positive whole number")
    if int(search_radius) != search_radius or search_radius <= 0:
        raise ValueError("search_radius must be a positive whole number")
    occ = set()
    for f in occluded_frames:
        if int(f) != f or not 0 <= f < frame_count:
            raise ValueError(f"occluded frame out of range: {f!r}")
        occ.add(int(f))
    donors, uncovered = {}, []
    for f in sorted(occ):
        best = None
        for d in range(1, search_radius + 1):
            for cand in (f - d, f + d):
                if 0 <= cand < frame_count and cand not in occ:
                    best = cand
                    break
            if best is not None:
                break
        if best is None:
            uncovered.append(f)
        else:
            donors[f] = best
    return {"frame_count": int(frame_count),
            "occluded": sorted(occ), "donors": donors,
            "uncovered": uncovered,
            "coverage": (len(donors) / len(occ)) if occ else 1.0,
            "backend": "temporal-fill", "local_only": True}


# ---------------------------------------------------------------------------
# Procedural noise + terrain heightfields (gokayfem/glsl-studies model, MIT).
#
# The Pen re-implements the maths in its own words; no shader code is
# copied. The study's terrain collection exposes ``float height(vec2 p)``
# per study, built from a sine-free integer lattice hash, smoothstep
# value noise, and a 4-octave fbm whose octaves are rotated so no axis
# survives; its dune study shapes the field with an asymmetric
# stoss/lee cross-section (gentle windward rise, steep 33 deg lee
# face, crisp crest band). The Pen port keeps exactly that shape as
# pure NumPy so a film plate can be drawn with code alone — no GPU,
# no textures, no downloads.
# ---------------------------------------------------------------------------

# fbm octave weights from the study: .54 / .27 / .13 / .06 (sum to 1).
FBM_WEIGHTS = (0.54, 0.27, 0.13, 0.06)
TERRAIN_KINDS = ("dune", "terrace", "crater", "badlands")
# Rotation applied per fbm octave so the octaves do not share an axis.
_OCTAVE_ROT = 0.5  # radians
# Dune cross-section: crest at s = 0.76, lee face ends at s = 0.90.
_DUNE_CREST = 0.76
_DUNE_LEE_END = 0.90
_DUNE_STOSS_POWER = 1.38


def _hash2i(ix, iy, seed):
    """Deterministic lattice hash in [0, 1) — sine-free integer mix.

    Works on scalars or NumPy integer arrays (uint32 arithmetic wraps
    exactly like the shader's). Same (ix, iy, seed) always gives the
    same value; a different seed decorrelates the whole lattice.
    """
    # uint64 wrap is intended here (the mix relies on it); silence the
    # overflow warning that scalar uint64 arithmetic raises.
    with np.errstate(over="ignore"):
        x = (np.asarray(ix, dtype=np.uint64) * np.uint64(374761393)
             + np.asarray(iy, dtype=np.uint64) * np.uint64(668265263)
             + np.uint64(int(seed)) * np.uint64(974634211))
        h = (x & np.uint64(0xFFFFFFFF)).astype(np.uint64)
        h ^= h >> np.uint64(13)
        h = (h * np.uint64(1274126177)) & np.uint64(0xFFFFFFFF)
        h ^= h >> np.uint64(16)
    return (h & np.uint64(0xFFFFFFFF)).astype(np.float64) / 4294967295.0


def _smoothstep(t):
    """3t^2 - 2t^3 easing on [0, 1]."""
    t = np.clip(np.asarray(t, dtype=np.float64), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _value_noise_grid(x, y, seed):
    """Smoothstep value noise on the lattice, arrays in, arrays out."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    xi = np.floor(x).astype(np.int64)
    yi = np.floor(y).astype(np.int64)
    xf = x - xi
    yf = y - yi
    u = _smoothstep(xf)
    v = _smoothstep(yf)
    h00 = _hash2i(xi, yi, seed)
    h10 = _hash2i(xi + 1, yi, seed)
    h01 = _hash2i(xi, yi + 1, seed)
    h11 = _hash2i(xi + 1, yi + 1, seed)
    lo = h00 + (h10 - h00) * u
    hi = h01 + (h11 - h01) * u
    return lo + (hi - lo) * v


def procedural_noise(x, y, seed=0, octaves=4):
    """Seeded value-noise fbm in [0, 1] — the Pen's procedural base.

    ``x`` / ``y`` are scalars or arrays of the same shape; the result
    keeps that shape (a scalar in gives a float out). Octave *i* runs
    at frequency 2**i, is rotated by 0.5 rad per octave, uses seed+i,
    and is weighted by FBM_WEIGHTS[i]; with octaves=1 the result is
    plain value noise. Deterministic: same inputs, same output.
    """
    if int(octaves) != octaves or not 1 <= octaves <= len(FBM_WEIGHTS):
        raise ValueError(f"octaves must be a whole number in "
                         f"[1, {len(FBM_WEIGHTS)}]: {octaves!r}")
    if int(seed) != seed or seed < 0:
        raise ValueError(f"seed must be a non-negative whole number: {seed!r}")
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    if x.shape != y.shape:
        raise ValueError(f"x and y shapes differ: {x.shape} vs {y.shape}")
    scalar = x.ndim == 0
    weights = FBM_WEIGHTS[:int(octaves)]
    total = sum(weights)
    acc = np.zeros(x.shape, dtype=np.float64)
    angle = 0.0
    freq = 1.0
    for i, w in enumerate(weights):
        ca, sa = math.cos(angle), math.sin(angle)
        xr = x * ca - y * sa
        yr = x * sa + y * ca
        acc += w * _value_noise_grid(xr * freq, yr * freq, int(seed) + i)
        angle += _OCTAVE_ROT
        freq *= 2.0
    out = acc / total
    return float(out) if scalar else out


def _dune_profile(s):
    """Asymmetric dune cross-section for a phase s in [0, 1].

    Stoss (windward) side rises gently as (s/0.76)**1.38 up to the
    crest at s = 0.76; the lee face then falls steeply and linearly to
    0 at s = 0.90 (the study's 33 deg face, flattened to a straight
    drop in plan view). The crest band 0.735-0.775 sits at ~0.95-1.0.
    """
    s = np.clip(np.asarray(s, dtype=np.float64), 0.0, 1.0)
    stoss = np.power(s / _DUNE_CREST, _DUNE_STOSS_POWER)
    lee = 1.0 - (s - _DUNE_CREST) / (_DUNE_LEE_END - _DUNE_CREST)
    return np.where(s < _DUNE_CREST, stoss, np.clip(lee, 0.0, 1.0))


def _norm01(arr):
    """Min-max normalise an array to [0, 1]; a flat field stays 0."""
    arr = np.asarray(arr, dtype=np.float64)
    lo, hi = float(arr.min()), float(arr.max())
    if hi <= lo:
        return np.zeros(arr.shape, dtype=np.float32)
    return ((arr - lo) / (hi - lo)).astype(np.float32)


def terrain_heightmap(plan):
    """Build the float32 heightmap in [0, 1] for a terrain plan.

    Kinds (all from one fbm base, so kinds at the same seed share
    their large-scale shape): ``dune`` sends a wind-warped wave phase
    through the stoss/lee profile with a second fbm varying dune
    height; ``terrace`` quantises the base into *steps* treads with short
    smooth risers; ``crater`` subtracts deterministic seeded bowls
    with raised rims; ``badlands`` sharpens a ridged fbm.
    """
    kind = plan["kind"]
    width, height = int(plan["width"]), int(plan["height"])
    seed = int(plan["seed"])
    scale = float(plan["scale"])
    xs = np.linspace(0.0, scale, width, dtype=np.float64)
    ys = np.linspace(0.0, scale * height / width, height, dtype=np.float64)
    gx, gy = np.meshgrid(xs, ys)
    base = procedural_noise(gx, gy, seed=seed)
    if kind == "dune":
        # Prevailing-wind ridges: a wave advancing along y, warped by
        # a low-frequency fbm so the crests wander instead of running
        # straight; the wave phase goes through the stoss/lee profile.
        warp = procedural_noise(gx * 0.4, gy * 0.4, seed=seed + 3)
        phase = (gy * 1.2 + 0.45 * warp) % 1.0
        vary = procedural_noise(gx * 0.5 + 13.7, gy * 0.5 + 7.3,
                                seed=seed + 5)
        field = _dune_profile(phase) * (0.55 + 0.45 * vary)
    elif kind == "terrace":
        steps = int(plan["steps"])
        cell = base * steps
        tread = np.floor(cell)
        riser = _smoothstep((cell - tread - 0.15) / 0.7)
        field = (tread + riser) / steps
    elif kind == "crater":
        field = base * 0.3
        for i in range(int(plan["craters"])):
            cx = float(_hash2i(i, 0, seed + 101))
            cy = float(_hash2i(i, 1, seed + 101))
            radius = 0.08 + 0.10 * float(_hash2i(i, 2, seed + 101))
            depth = 0.5 + 0.5 * float(_hash2i(i, 3, seed + 101))
            d = np.sqrt((gx / scale - cx) ** 2
                        + (gy / scale - cy) ** 2) / radius
            bowl = -depth * np.clip(1.0 - d * d, 0.0, 1.0)
            rim = 0.35 * depth * np.exp(-((d - 1.0) ** 2) / 0.08)
            field = field + bowl + rim
    elif kind == "badlands":
        ridged = 1.0 - np.abs(2.0 * base - 1.0)
        detail = procedural_noise(gx * 2.0, gy * 2.0, seed=seed + 9)
        field = (ridged ** 2) * (0.6 + 0.4 * detail)
    else:  # pragma: no cover - plan() already validates kind
        raise ValueError(f"unknown terrain kind: {kind!r}")
    return _norm01(field)


def terrain_height_plan(width, height, kind="dune", seed=0, scale=4.0,
                        steps=6, craters=7):
    """Plan a seeded terrain heightfield for a film plate.

    Returns a JSON-able plan (no arrays): kind, size, seed, scale,
    height statistics, and a fingerprint — sha256 of the heightmap
    bytes plus the parameters, so a tampered or regenerated plate is
    caught. The heightmap itself comes from ``terrain_heightmap``.
    """
    if int(width) != width or not 1 <= width <= 4096:
        raise ValueError(f"width must be a whole number in [1, 4096]: {width!r}")
    if int(height) != height or not 1 <= height <= 4096:
        raise ValueError(f"height must be a whole number in [1, 4096]: {height!r}")
    if kind not in TERRAIN_KINDS:
        raise ValueError(f"unknown terrain kind: {kind!r}")
    if int(seed) != seed or seed < 0:
        raise ValueError(f"seed must be a non-negative whole number: {seed!r}")
    if not isinstance(scale, (int, float)) or not math.isfinite(scale) \
            or scale <= 0:
        raise ValueError(f"scale must be a positive finite number: {scale!r}")
    if int(steps) != steps or not 2 <= steps <= 32:
        raise ValueError(f"steps must be a whole number in [2, 32]: {steps!r}")
    if int(craters) != craters or not 0 <= craters <= 64:
        raise ValueError(f"craters must be a whole number in [0, 64]: {craters!r}")
    plan = {"kind": kind, "width": int(width), "height": int(height),
            "seed": int(seed), "scale": float(scale),
            "steps": int(steps), "craters": int(craters),
            "model": "glsl-studies terrain (MIT, model only)"}
    hmap = terrain_heightmap(plan)
    digest = hashlib.sha256(hmap.tobytes())
    digest.update(repr(sorted(plan.items())).encode("utf-8"))
    plan.update({"min": float(hmap.min()), "max": float(hmap.max()),
                 "mean": float(hmap.mean()),
                 "fingerprint": digest.hexdigest()})
    return plan


def terrain_shaded_relief(height, sun_elevation=45.0, sun_azimuth=315.0,
                          vertical_exaggeration=1.0, tint="hypsometric"):
    """Render a heightmap as an RGB hillshade (uint8).

    Central-difference normals, Lambertian shading against a sun at
    *sun_elevation* degrees above the horizon and *sun_azimuth*
    degrees clockwise from +x in screen coordinates (the same
    convention as ``shadow_throw_plan``), plus a 0.25 ambient floor so
    shadowed slopes stay readable. ``tint="hypsometric"`` colours by
    height (sand low, rock mid, pale crest); ``"gray"`` renders height
    as grey. Deterministic and pure NumPy.
    """
    h = np.asarray(height, dtype=np.float64)
    if h.ndim != 2 or h.shape[0] < 2 or h.shape[1] < 2:
        raise ValueError(f"height must be a 2D array of at least 2x2: {h.shape}")
    if not np.all(np.isfinite(h)):
        raise ValueError("height must be finite")
    if not 0.0 < sun_elevation <= 90.0:
        raise ValueError(f"sun_elevation must be in (0, 90]: {sun_elevation!r}")
    if not 0.0 <= sun_azimuth < 360.0:
        raise ValueError(f"sun_azimuth must be in [0, 360): {sun_azimuth!r}")
    if not isinstance(vertical_exaggeration, (int, float)) \
            or not math.isfinite(vertical_exaggeration) \
            or vertical_exaggeration <= 0:
        raise ValueError("vertical_exaggeration must be a positive "
                         f"finite number: {vertical_exaggeration!r}")
    if tint not in {"hypsometric", "gray"}:
        raise ValueError(f"unknown tint: {tint!r}")
    dzdx = np.gradient(h, axis=1) * vertical_exaggeration
    dzdy = np.gradient(h, axis=0) * vertical_exaggeration
    nx, ny, nz = -dzdx, -dzdy, np.ones_like(h)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / norm, ny / norm, nz / norm
    el = math.radians(sun_elevation)
    az = math.radians(sun_azimuth)
    lx = math.cos(el) * math.cos(az)
    ly = math.cos(el) * math.sin(az)
    lz = math.sin(el)
    shade = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    shade = 0.25 + 0.75 * shade
    if tint == "gray":
        base = np.repeat((h * 255.0)[..., None], 3, axis=2)
    else:
        stops = np.array([[198.0, 169.0, 110.0],   # sand
                          [168.0, 128.0, 84.0],    # rock
                          [232.0, 222.0, 200.0]])  # pale crest
        t = np.clip(h, 0.0, 1.0)
        lo = np.clip(np.floor(t * 2.0), 0, 1).astype(int)
        frac = np.clip(t * 2.0 - lo, 0.0, 1.0)
        base = stops[lo] * (1.0 - frac[..., None]) \
            + stops[lo + 1] * frac[..., None]
    out = np.clip(base * shade[..., None], 0, 255).astype(np.uint8)
    return out
