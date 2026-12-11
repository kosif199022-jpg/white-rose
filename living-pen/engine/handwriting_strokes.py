"""Handwriting strokes: skeleton-stroke extraction + frame-exact timeline.

Model: gkurt/tegaki (MIT) — handwriting animation for any font, in two
halves: an offline generator (font -> stroke bundle) and a renderer
(bundle -> animation as a pure function of time).  This module ports the
MODEL and its numbers to Python (Pillow + NumPy + SciPy); no tegaki code
is copied.  The seven generator stages are:

1. Extract  -- glyph outlines from the font (Pillow + raqm shaping, so
   Arabic joining, positional forms, ligatures and RTL come out exactly
   as the browser sets them; shaping happens BEFORE stroke extraction).
2. Flatten  -- the shaped word is rasterised to a binary bitmap.
3. Rasterize -- per-word bitmaps (words never join across a space, so
   per-word rendering is shaping-safe) placed on one canvas.
4. Skeletonize -- Zhang-Suen thinning to a 1px skeleton (pure NumPy;
   no OpenCV dependency, so the output is identical everywhere).
5. Trace   -- skeleton pixels -> polylines, short spurs pruned,
   Ramer-Douglas-Peucker simplify.
6. Width   -- Euclidean distance transform = stroke width at each
   skeleton point.
7. Stroke order -- components ordered top-to-bottom, and within a row
   band right-to-left for Arabic, left-to-right otherwise; dots and
   small marks are deferred to the end of their word (tegaki dot
   deferral).

Timing (tegaki ``computeTimeline`` equivalent): per-stroke start/end in
seconds from glyph/word/line gaps + stagger + easing; ``handwriting_frame``
is a pure function of t, so any frame can be sought in either direction
— the same contract the Pen's film pipeline already uses (every frame a
pure function of t).  Durations are allocated in proportion to
sqrt(stroke length), the same weighting ``film_pipeline.
stroke_reveal_time_plan`` uses for reveal windows.

Fonts: Amiri first (SIL OFL, bundled with the Pen's dua assets), then
Noto Naskh Arabic.  The font actually used is recorded in the bundle.
"""

from __future__ import annotations

import hashlib
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

__all__ = [
    "AMIRI_CANDIDATES",
    "DOT_MAX_FRAC",
    "EASINGS",
    "bundle_to_reveal_rows",
    "extract_handwriting_strokes",
    "handwriting_check",
    "handwriting_frame",
    "handwriting_report",
    "handwriting_timeline",
    "is_arabic_text",
    "rasterize_text",
    "render_handwriting_frame",
    "resolve_font",
    "skeletonize",
    "stroke_widths",
    "trace_skeleton",
]

# ---------------------------------------------------------------------------
# Constants (tegaki model numbers, adapted to px/s for a raster pipeline)
# ---------------------------------------------------------------------------

#: a component counts as a dot/mark when both bbox sides are under this
#: fraction of the font size (Arabic dots, hamza, shadda, vowel marks).
DOT_MAX_FRAC = 0.22
#: spurs shorter than this (px) are pruned from the skeleton trace.
DEFAULT_MIN_SPUR_PX = 6.0
#: Ramer-Douglas-Peucker tolerance (px) for traced polylines.
DEFAULT_RDP_EPS_PX = 1.2
#: default write speed (ink px per second) for the timeline.
DEFAULT_WRITE_SPEED_PX_S = 260.0
#: default gaps between strokes (s): same word / next word / next line.
DEFAULT_GLYPH_GAP_S = 0.06
DEFAULT_WORD_GAP_S = 0.18
DEFAULT_LINE_GAP_S = 0.35
#: default stagger: fraction of a stroke's duration the next stroke
#: starts early (0 = strictly sequential, tegaki ``--stagger``).
DEFAULT_STAGGER = 0.0
#: minimum duration of any single stroke (s) so a dot is still visible.
MIN_STROKE_DURATION_S = 0.05

EASINGS = ("linear", "ease-in-out-cubic", "ease-out-quad", "ease-in-out-quad")

AMIRI_CANDIDATES = (
    # First: the font shipped with the engine (engine/fonts/), so every
    # tree — build, skill, program — resolves Amiri identically.  The
    # attachment paths below are the legacy locations it was copied from.
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts",
                 "Amiri-Bold.ttf"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                 "attachments", "dua_video_generator", "fonts", "Amiri-Bold.ttf"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                 "attachments", "film_project", "film", "fonts", "Amiri-Bold.ttf"),
    os.path.expanduser("~/.local/share/fonts/NotoNaskhArabic-Regular.ttf"),
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _ease(name, u):
    """Easing curve on u in [0, 1]; tegaki's CLI default is ease-in-out-cubic."""
    u = min(1.0, max(0.0, float(u)))
    if name == "linear":
        return u
    if name == "ease-out-quad":
        return 1.0 - (1.0 - u) * (1.0 - u)
    if name == "ease-in-out-quad":
        return 2.0 * u * u if u < 0.5 else 1.0 - (-2.0 * u + 2.0) ** 2 / 2.0
    if name == "ease-in-out-cubic":
        return 4.0 * u * u * u if u < 0.5 else 1.0 - (-2.0 * u + 2.0) ** 3 / 2.0
    raise ValueError("unknown easing %r (want one of %s)" % (name, EASINGS))


def is_arabic_text(text):
    """True when the text holds any Arabic-script character."""
    return any(
        "\u0600" <= ch <= "\u06ff"
        or "\u0750" <= ch <= "\u077f"
        or "\ufb50" <= ch <= "\ufdff"
        or "\ufe70" <= ch <= "\ufeff"
        for ch in text
    )


def resolve_font(font_path=None):
    """Return (path, display_name) for the font to shape with.

    Amiri first (SIL OFL, the Pen's dua/lyric font), then Noto Naskh
    Arabic.  Raises ValueError when nothing usable is found.
    """
    candidates = []
    if font_path:
        candidates.append(font_path)
    candidates.extend(AMIRI_CANDIDATES)
    for path in candidates:
        path = os.path.abspath(os.path.expanduser(path))
        if os.path.isfile(path):
            return path, os.path.splitext(os.path.basename(path))[0]
    raise ValueError(
        "no handwriting font found (tried Amiri-Bold.ttf and "
        "NotoNaskhArabic-Regular.ttf)"
    )


def _label_components(bitmap):
    """8-connected components of a bool bitmap -> (labels, count).

    SciPy fast path, pure-NumPy flood fill fallback (same result).
    """
    try:
        from scipy import ndimage

        labels, count = ndimage.label(bitmap, structure=np.ones((3, 3), dtype=int))
        return labels, int(count)
    except Exception:
        h, w = bitmap.shape
        labels = np.zeros((h, w), dtype=np.int32)
        count = 0
        seen = np.zeros((h, w), dtype=bool)
        for y in range(h):
            for x in range(w):
                if not bitmap[y, x] or seen[y, x]:
                    continue
                count += 1
                stack = [(y, x)]
                seen[y, x] = True
                while stack:
                    cy, cx = stack.pop()
                    labels[cy, cx] = count
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if (0 <= ny < h and 0 <= nx < w and bitmap[ny, nx]
                                    and not seen[ny, nx]):
                                seen[ny, nx] = True
                                stack.append((ny, nx))
        return labels, count


def _distance_transform(bitmap):
    """Euclidean distance (px) from every ink pixel to the background."""
    try:
        from scipy import ndimage

        return ndimage.distance_transform_edt(bitmap).astype(float)
    except Exception:
        # Chamfer 3-4 two-pass fallback (vectorised per row).
        h, w = bitmap.shape
        inf = 1e9
        d = np.where(bitmap, inf, 0.0)
        for y in range(h):
            row = d[y]
            if y > 0:
                prev = d[y - 1]
                row = np.minimum(row, np.minimum(
                    np.roll(prev, 1) + 4.0, np.minimum(prev + 3.0,
                    np.roll(prev, -1) + 4.0)))
                row[0] = min(row[0], prev[0] + 3.0)
                row[-1] = min(row[-1], prev[-1] + 3.0)
            row[1:] = np.minimum(row[1:], row[:-1] + 3.0)
            row[:-1] = np.minimum(row[:-1], row[1:] + 3.0)
            d[y] = row
        for y in range(h - 1, -1, -1):
            row = d[y]
            if y < h - 1:
                nxt = d[y + 1]
                row = np.minimum(row, np.minimum(
                    np.roll(nxt, 1) + 4.0, np.minimum(nxt + 3.0,
                    np.roll(nxt, -1) + 4.0)))
                row[0] = min(row[0], nxt[0] + 3.0)
                row[-1] = min(row[-1], nxt[-1] + 3.0)
            row[:-1] = np.minimum(row[:-1], row[1:] + 3.0)
            row[1:] = np.minimum(row[1:], row[:-1] + 3.0)
            d[y] = row
        return d / 3.0


# ---------------------------------------------------------------------------
# Stages 1-3: shape + rasterize (Pillow + raqm == HarfBuzz shaping)
# ---------------------------------------------------------------------------

def rasterize_text(text, font_path=None, size=160, padding=24, line_gap_px=40,
                   word_gap_px=36):
    """Rasterize shaped text to a binary bitmap, one bitmap per word.

    Words are rendered separately (Arabic never joins across a space, so
    this is shaping-safe) and placed right-to-left for Arabic,
    left-to-right otherwise.  Returns a dict with the bitmap, canvas
    size, font used, and one entry per word with its canvas origin.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text required")
    if not isinstance(size, (int, float)) or size <= 0:
        raise ValueError("size must be positive")
    path, name = resolve_font(font_path)
    font = ImageFont.truetype(path, int(size))
    rtl = is_arabic_text(text)
    lines = text.split("\n")
    # Measure every word first, so the canvas fits exactly.
    words = []
    max_w = 0
    total_h = 0
    for li, line in enumerate(lines):
        parts = [w for w in line.split(" ") if w]
        line_words = []
        line_w = 0
        line_h = 0
        for word in parts:
            bbox = ImageDraw.Draw(Image.new("L", (8, 8))).textbbox(
                (0, 0), word, font=font)
            ww, wh = bbox[2] - bbox[0], bbox[3] - bbox[1]
            line_words.append({"word": word, "w": ww, "h": wh,
                               "bx": bbox[0], "by": bbox[1]})
            line_w += ww
            line_h = max(line_h, wh)
        line_w += word_gap_px * max(0, len(line_words) - 1)
        words.append(line_words)
        max_w = max(max_w, line_w)
        total_h += line_h + (line_gap_px if li else 0)
    width = int(max_w + 2 * padding)
    height = int(total_h + 2 * padding)
    canvas = Image.new("L", (width, height), 255)
    draw = ImageDraw.Draw(canvas)
    placed = []
    y = padding
    for li, line_words in enumerate(words):
        line_h = max((w["h"] for w in line_words), default=0)
        if rtl:
            x = width - padding
            for wi, w in enumerate(line_words):
                x -= w["w"]
                draw.text((x - w["bx"], y - w["by"]), w["word"],
                          font=font, fill=0)
                placed.append({"word": w["word"], "word_index": wi,
                               "line": li, "x0": x, "y0": y,
                               "w": w["w"], "h": w["h"]})
                x -= word_gap_px
        else:
            x = padding
            for wi, w in enumerate(line_words):
                draw.text((x - w["bx"], y - w["by"]), w["word"],
                          font=font, fill=0)
                placed.append({"word": w["word"], "word_index": wi,
                               "line": li, "x0": x, "y0": y,
                               "w": w["w"], "h": w["h"]})
                x += w["w"] + word_gap_px
        y += line_h + line_gap_px
    bitmap = np.asarray(canvas) < 128
    return {"bitmap": bitmap, "width": width, "height": height,
            "font_path": path, "font": name, "size": int(size),
            "rtl": rtl, "words": placed,
            "ink_px": int(bitmap.sum())}


# ---------------------------------------------------------------------------
# Stages 4-6: skeletonize, trace, width
# ---------------------------------------------------------------------------

def skeletonize(bitmap):
    """Zhang-Suen thinning to a 1px skeleton (pure NumPy, deterministic).

    Input: bool array (True = ink).  Output: bool array, same shape.
    """
    img = np.pad(np.asarray(bitmap, dtype=bool), 1, mode="constant")
    changing = True
    while changing:
        changing = False
        for step in (0, 1):
            p = img
            p2 = np.roll(p, 1, axis=0)   # N
            p3 = np.roll(np.roll(p, 1, axis=0), -1, axis=1)  # NE
            p4 = np.roll(p, -1, axis=1)  # E
            p5 = np.roll(np.roll(p, -1, axis=0), -1, axis=1)  # SE
            p6 = np.roll(p, -1, axis=0)  # S
            p7 = np.roll(np.roll(p, -1, axis=0), 1, axis=1)  # SW
            p8 = np.roll(p, 1, axis=1)   # W
            p9 = np.roll(np.roll(p, 1, axis=0), 1, axis=1)  # NW
            neighbours = (p2.astype(int) + p3 + p4 + p5 + p6 + p7 + p8 + p9)
            # 0->1 transitions in the ordered ring P2..P9,P2.
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            trans = np.zeros_like(p, dtype=int)
            for a, b in zip(seq, seq[1:]):
                trans += ((~a) & b).astype(int)
            if step == 0:
                m1 = p2 & p4 & p6
                m2 = p4 & p6 & p8
            else:
                m1 = p2 & p4 & p8
                m2 = p2 & p6 & p8
            kill = (p & (neighbours >= 2) & (neighbours <= 6)
                    & (trans == 1) & (~m1) & (~m2))
            kill[0, :] = kill[-1, :] = kill[:, 0] = kill[:, -1] = False
            if kill.any():
                img = img & (~kill)
                changing = True
    return img[1:-1, 1:-1]


def _rdp(points, eps):
    """Ramer-Douglas-Peucker simplify; points are (x, y) float pairs."""
    if len(points) <= 2:
        return list(points)
    (x0, y0), (x1, y1) = points[0], points[-1]
    dx, dy = x1 - x0, y1 - y0
    norm = math.hypot(dx, dy) or 1.0
    dmax, idx = 0.0, -1
    for i in range(1, len(points) - 1):
        x, y = points[i]
        d = abs((x - x0) * dy - (y - y0) * dx) / norm
        if d > dmax:
            dmax, idx = d, i
    if dmax > eps:
        return (_rdp(points[:idx + 1], eps)[:-1]
                + _rdp(points[idx:], eps))
    return [points[0], points[-1]]


def trace_skeleton(skeleton, min_spur=DEFAULT_MIN_SPUR_PX,
                   rdp_eps=DEFAULT_RDP_EPS_PX):
    """Skeleton pixels -> ordered polylines.

    Walks the skeleton graph from endpoints and junctions; a path that
    starts at an endpoint and ends at a junction shorter than
    ``min_spur`` is a thinning spur and is dropped.  Closed loops are
    kept as closed polylines.  Returns a list of polylines, each a list
    of (x, y) float pairs.
    """
    skel = np.asarray(skeleton, dtype=bool)
    h, w = skel.shape
    ys, xs = np.nonzero(skel)
    pixels = set(zip(xs.tolist(), ys.tolist()))
    if not pixels:
        return []
    # 8-neighbourhood degree per pixel.
    offsets = [(-1, -1), (0, -1), (1, -1), (-1, 0),
               (1, 0), (-1, 1), (0, 1), (1, 1)]

    def neighbours(pt):
        x, y = pt
        return [(x + dx, y + dy) for dx, dy in offsets
                if (x + dx, y + dy) in pixels]

    degree = {pt: len(neighbours(pt)) for pt in pixels}
    visited = set()
    polylines = []

    def walk(start, first_step):
        """Walk from start along unvisited pixels; return the path."""
        path = [start]
        prev, cur = start, first_step
        while True:
            path.append(cur)
            visited.add(cur)
            nxts = [n for n in neighbours(cur)
                    if n != prev and n not in visited]
            if not nxts:
                break
            # Prefer straight-ahead at junctions, else take the first.
            px, py = prev
            cx, cy = cur
            dx, dy = cx - px, cy - py
            straight = (cx + dx, cy + dy)
            nxt = straight if straight in nxts else nxts[0]
            prev, cur = cur, nxt
            if cur == start:  # closed loop
                break
        return path

    # 1. Paths starting at endpoints.
    endpoints = sorted([pt for pt in pixels if degree[pt] == 1])
    for pt in endpoints:
        if pt in visited:
            continue
        visited.add(pt)
        nbrs = neighbours(pt)
        if not nbrs:
            continue
        path = walk(pt, nbrs[0])
        start_junction = degree[path[-1]] >= 3
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1])
                     for a, b in zip(path, path[1:]))
        if start_junction and length < min_spur:
            continue  # thinning spur, not a stroke
        polylines.append([(float(x), float(y)) for x, y in path])
    # 2. Paths starting at junctions (arms not covered above).
    junctions = sorted([pt for pt in pixels if degree[pt] >= 3])
    for pt in junctions:
        for nb in neighbours(pt):
            if nb in visited:
                continue
            # Walk outward from the junction through nb.
            chain = [pt, nb]
            visited.add(nb)
            prev, cur = pt, nb
            while True:
                nxts = [n for n in neighbours(cur)
                        if n != prev and n not in visited]
                if not nxts:
                    break
                px, py = prev
                cx, cy = cur
                dx, dy = cx - px, cy - py
                straight = (cx + dx, cy + dy)
                nxt = straight if straight in nxts else nxts[0]
                prev, cur = cur, nxt
                chain.append(cur)
                visited.add(cur)
                if degree[cur] >= 3 or degree[cur] == 1:
                    break
            length = sum(math.hypot(b[0] - a[0], b[1] - a[1])
                         for a, b in zip(chain, chain[1:]))
            if length >= min_spur or degree[chain[-1]] == 1:
                polylines.append([(float(x), float(y)) for x, y in chain])
    # 3. Leftover loops / isolated pixels.
    for pt in sorted(pixels):
        if pt in visited:
            continue
        visited.add(pt)
        nbrs = [n for n in neighbours(pt) if n not in visited]
        if not nbrs:
            continue  # single isolated pixel: no visible stroke
        path = walk(pt, nbrs[0])
        polylines.append([(float(x), float(y)) for x, y in path])
    out = []
    for poly in polylines:
        if len(poly) < 2:
            continue
        simp = _rdp(poly, rdp_eps)
        if len(simp) >= 2:
            out.append(simp)
    return out


def stroke_widths(skeleton, bitmap):
    """Stroke width (px) at every skeleton point: 2x distance transform."""
    dist = _distance_transform(np.asarray(bitmap, dtype=bool))
    ys, xs = np.nonzero(np.asarray(skeleton, dtype=bool))
    return {(int(x), int(y)): max(1.0, 2.0 * float(dist[y, x]))
            for x, y in zip(xs.tolist(), ys.tolist())}


# ---------------------------------------------------------------------------
# Stage 7: bundle — order + metadata
# ---------------------------------------------------------------------------

def extract_handwriting_strokes(text, font_path=None, size=160,
                                min_spur=DEFAULT_MIN_SPUR_PX,
                                rdp_eps=DEFAULT_RDP_EPS_PX):
    """Full pipeline: text -> ordered stroke bundle (tegaki generator).

    Returns a dict: text, font, size, rtl, canvas width/height, ink_px,
    words, and ``strokes`` — each stroke has id, word_index, word, kind
    (``stroke`` or ``dot``), points [(x, y)...], widths [px...],
    length_px, bbox, centroid, and sequence (draw order).
    """
    rast = rasterize_text(text, font_path=font_path, size=size)
    bitmap = rast["bitmap"]
    dot_max = max(8.0, DOT_MAX_FRAC * size)
    strokes = []
    dropped_points = 0
    for word in rast["words"]:
        x0, y0, ww, wh = word["x0"], word["y0"], word["w"], word["h"]
        sub = bitmap[y0:y0 + wh, x0:x0 + ww]
        if not sub.any():
            continue
        labels, count = _label_components(sub)
        for ci in range(1, count + 1):
            comp = labels == ci
            ys, xs = np.nonzero(comp)
            cw, ch = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
            kind = "dot" if (cw <= dot_max and ch <= dot_max) else "stroke"
            skel = skeletonize(comp)
            if not skel.any():
                dropped_points += 1
                continue
            widths_map = stroke_widths(skel, comp)
            for poly in trace_skeleton(skel, min_spur=min_spur,
                                       rdp_eps=rdp_eps):
                pts = [(x0 + x, y0 + y) for x, y in poly]
                widths = [widths_map.get((int(round(x)), int(round(y))), 2.0)
                          for x, y in poly]
                length = sum(math.hypot(b[0] - a[0], b[1] - a[1])
                             for a, b in zip(pts, pts[1:]))
                xs_p = [p[0] for p in pts]
                ys_p = [p[1] for p in pts]
                strokes.append({
                    "id": "s%03d" % (len(strokes) + 1),
                    "word_index": word["word_index"],
                    "line": word["line"],
                    "word": word["word"],
                    "kind": kind,
                    "points": [(float(x), float(y)) for x, y in pts],
                    "widths": [float(v) for v in widths],
                    "length_px": float(length),
                    "bbox": [float(min(xs_p)), float(min(ys_p)),
                             float(max(xs_p)), float(max(ys_p))],
                    "centroid": [float(sum(xs_p) / len(xs_p)),
                                 float(sum(ys_p) / len(ys_p))],
                })
    if not strokes:
        raise ValueError("no strokes extracted from %r" % text)
    # Order: row bands top-to-bottom (band height = 0.8 * size), within a
    # band right-to-left for Arabic, left-to-right otherwise; within one
    # component, strokes keep trace order (walk order from the skeleton).
    band_h = max(1.0, 0.8 * size)
    for s in strokes:
        s["_band"] = int(s["centroid"][1] // band_h)
    strokes.sort(key=lambda s: (s["_band"],
                                -s["centroid"][0] if rast["rtl"]
                                else s["centroid"][0],
                                s["word_index"]))
    for i, s in enumerate(strokes):
        s["sequence"] = i
        del s["_band"]
    bundle = {"text": text, "font": rast["font"], "font_path": rast["font_path"],
              "size": int(size), "rtl": bool(rast["rtl"]),
              "width": rast["width"], "height": rast["height"],
              "ink_px": rast["ink_px"], "words": rast["words"],
              "strokes": strokes, "dropped_points": dropped_points,
              "model": "tegaki-7-stage (MIT, model only)",
              "local_only": True, "paid_routes": False,
              "network_routes": False}
    return bundle


# ---------------------------------------------------------------------------
# Timeline: computeTimeline equivalent (pure function of t)
# ---------------------------------------------------------------------------

def handwriting_timeline(bundle, write_speed_px_s=DEFAULT_WRITE_SPEED_PX_S,
                         glyph_gap_s=DEFAULT_GLYPH_GAP_S,
                         word_gap_s=DEFAULT_WORD_GAP_S,
                         line_gap_s=DEFAULT_LINE_GAP_S,
                         stagger=DEFAULT_STAGGER,
                         easing="ease-in-out-cubic", defer_dots=True,
                         dot_delay_s=0.0):
    """Per-stroke start/end in seconds for a bundle.

    Durations are allocated in proportion to sqrt(length) — the same
    weighting ``stroke_reveal_time_plan`` uses — so the total writing
    time equals total ink length / write speed.  Gaps apply between
    strokes (glyph / word / line); ``stagger`` lets the next stroke
    start early by that fraction of the previous stroke's duration;
    dots start after the last non-dot stroke of their word when
    ``defer_dots`` is set (tegaki dot deferral).
    """
    strokes = bundle.get("strokes") or []
    if not strokes:
        raise ValueError("bundle has no strokes")
    if easing not in EASINGS:
        raise ValueError("unknown easing %r (want one of %s)" % (easing, EASINGS))
    if not (0.0 <= stagger < 1.0):
        raise ValueError("stagger must be in [0, 1)")
    for name, val in (("write_speed_px_s", write_speed_px_s),
                      ("glyph_gap_s", glyph_gap_s), ("word_gap_s", word_gap_s),
                      ("line_gap_s", line_gap_s), ("dot_delay_s", dot_delay_s)):
        if not isinstance(val, (int, float)) or isinstance(val, bool) or val < 0:
            raise ValueError("%s must be a non-negative number" % name)
    if write_speed_px_s <= 0:
        raise ValueError("write_speed_px_s must be positive")
    total_len = sum(s["length_px"] for s in strokes)
    total_write = total_len / write_speed_px_s
    weights = [math.sqrt(max(s["length_px"], 1.0)) for s in strokes]
    wsum = sum(weights) or 1.0
    durations = [max(MIN_STROKE_DURATION_S, total_write * w / wsum)
                 for w in weights]
    rows = []
    t = 0.0
    for i, s in enumerate(strokes):
        start = t
        rows.append({"id": s["id"], "word_index": s["word_index"],
                     "line": s["line"], "kind": s["kind"],
                     "start_s": start, "end_s": start + durations[i],
                     "duration_s": durations[i]})
        if i + 1 < len(strokes):
            nxt = strokes[i + 1]
            if nxt["line"] != s["line"]:
                gap = line_gap_s
            elif nxt["word_index"] != s["word_index"]:
                gap = word_gap_s
            else:
                gap = glyph_gap_s
            t = max(start + 0.02,
                    start + durations[i] + gap - stagger * durations[i])
    if defer_dots:
        # Dots wait for their word's last non-dot stroke, then write.
        by_word = {}
        for r in rows:
            by_word.setdefault((r["line"], r["word_index"]), []).append(r)
        for key, rs in by_word.items():
            mains = [r for r in rs if r["kind"] != "dot"]
            dots = [r for r in rs if r["kind"] == "dot"]
            if not mains or not dots:
                continue
            floor = max(r["end_s"] for r in mains) + dot_delay_s
            for r in dots:
                shift = floor - r["start_s"]
                if shift > 0:
                    r["start_s"] += shift
                    r["end_s"] += shift
    total_s = max(r["end_s"] for r in rows)
    return {"strokes": rows, "total_s": float(total_s),
            "easing": easing, "write_speed_px_s": float(write_speed_px_s),
            "glyph_gap_s": float(glyph_gap_s), "word_gap_s": float(word_gap_s),
            "line_gap_s": float(line_gap_s), "stagger": float(stagger),
            "defer_dots": bool(defer_dots)}


def handwriting_frame(bundle, timeline, t):
    """Progress (0..1) of every stroke at time t — a pure function of t.

    t < 0 draws nothing, t >= total draws everything; seeking backwards
    works, so a video frame, a slider or a scroll position can drive it.
    """
    total = float(timeline["total_s"])
    easing = timeline.get("easing", "ease-in-out-cubic")
    out = {}
    rows = {r["id"]: r for r in timeline["strokes"]}
    for s in bundle["strokes"]:
        r = rows[s["id"]]
        dur = r["end_s"] - r["start_s"]
        u = 0.0 if dur <= 0 else (float(t) - r["start_s"]) / dur
        out[s["id"]] = _ease(easing, u)
    return {"t": float(t), "total_s": total, "progress": out}


# ---------------------------------------------------------------------------
# Check / report / render
# ---------------------------------------------------------------------------

def handwriting_check(bundle, timeline=None):
    """Validate a bundle (+ optional timeline). Errors stop a render."""
    errors, warnings = [], []
    strokes = bundle.get("strokes") or []
    if not bundle.get("text"):
        errors.append("empty text")
    if not strokes:
        errors.append("no strokes extracted")
    for s in strokes:
        if len(s["points"]) < 2:
            errors.append("stroke %s has fewer than 2 points" % s["id"])
        if s["length_px"] <= 0:
            errors.append("stroke %s has zero length" % s["id"])
        if max(s["widths"]) > 0.5 * bundle.get("size", 160):
            warnings.append("stroke %s unusually wide (%.1f px)"
                            % (s["id"], max(s["widths"])))
    if timeline is not None:
        rows = timeline["strokes"]
        if len(rows) != len(strokes):
            errors.append("timeline covers %d strokes, bundle has %d"
                          % (len(rows), len(strokes)))
        for a, b in zip(rows, rows[1:]):
            if b["start_s"] < a["start_s"]:
                errors.append("timeline not monotonic at %s" % b["id"])
        for r in rows:
            if r["end_s"] <= r["start_s"]:
                errors.append("stroke %s has no duration" % r["id"])
    return {"ok": not errors, "errors": errors, "warnings": warnings}


def handwriting_report(bundle, timeline=None):
    """JSON-serialisable summary of a bundle (+ optional timeline)."""
    strokes = bundle["strokes"]
    check = handwriting_check(bundle, timeline)
    report = {
        "text": bundle["text"], "font": bundle["font"],
        "size": bundle["size"], "rtl": bundle["rtl"],
        "canvas": [bundle["width"], bundle["height"]],
        "ink_px": bundle["ink_px"],
        "n_strokes": len(strokes),
        "n_dots": sum(1 for s in strokes if s["kind"] == "dot"),
        "n_words": len(bundle["words"]),
        "total_length_px": round(sum(s["length_px"] for s in strokes), 1),
        "width_px": {
            "min": round(min(min(s["widths"]) for s in strokes), 1),
            "max": round(max(max(s["widths"]) for s in strokes), 1),
        },
        "dropped_points": bundle.get("dropped_points", 0),
        "check": check,
    }
    if timeline is not None:
        report["timeline"] = {
            "total_s": round(timeline["total_s"], 3),
            "easing": timeline["easing"],
            "strokes": [{k: (round(v, 3) if isinstance(v, float) else v)
                         for k, v in r.items()}
                        for r in timeline["strokes"]],
        }
    return report


def _resample_polyline(pts, widths, step=2.0):
    """Arc-length resample of a polyline to ~step px spacing, widths
    interpolated, so a stroke renders as smooth discs, not stepped
    rectangles."""
    if len(pts) < 2:
        return list(pts), list(widths)
    seg_lens = [math.hypot(b[0] - a[0], b[1] - a[1])
                for a, b in zip(pts, pts[1:])]
    total = sum(seg_lens)
    n = max(2, int(total / step) + 1)
    out_pts, out_w = [], []
    acc = 0.0
    seg_i = 0
    for k in range(n + 1):
        target = min(total, k * total / n)
        while seg_i < len(seg_lens) - 1 and acc + seg_lens[seg_i] < target:
            acc += seg_lens[seg_i]
            seg_i += 1
        seg = seg_lens[seg_i] or 1.0
        f = (target - acc) / seg
        f = min(1.0, max(0.0, f))
        a, b = pts[seg_i], pts[seg_i + 1]
        out_pts.append((a[0] + (b[0] - a[0]) * f,
                        a[1] + (b[1] - a[1]) * f))
        out_w.append(widths[seg_i] + (widths[seg_i + 1] - widths[seg_i]) * f)
    return out_pts, out_w


def render_handwriting_frame(bundle, timeline, t, ink=(25, 25, 25),
                             paper=(255, 255, 255)):
    """Render the bundle as drawn up to time t (PIL Image, RGB).

    Each stroke is drawn as smooth discs along its resampled centreline
    (width from the distance transform), so tapering reads as a pen,
    not as stacked rectangles.
    """
    frame = handwriting_frame(bundle, timeline, t)
    img = Image.new("RGB", (bundle["width"], bundle["height"]), paper)
    draw = ImageDraw.Draw(img)
    by_id = {s["id"]: s for s in bundle["strokes"]}
    for row in timeline["strokes"]:
        s = by_id[row["id"]]
        p = frame["progress"][row["id"]]
        if p <= 0.0:
            continue
        pts = s["points"]
        widths = s["widths"]
        seg_lens = [math.hypot(b[0] - a[0], b[1] - a[1])
                    for a, b in zip(pts, pts[1:])]
        total = sum(seg_lens)
        target = p * total
        # Resample the drawn prefix densely and stamp discs.
        cut, cut_w = [], []
        acc = 0.0
        for i, seg in enumerate(seg_lens):
            if acc >= target:
                break
            a, b = pts[i], pts[i + 1]
            if acc + seg <= target:
                cut.append(a)
                cut_w.append(widths[i])
            else:
                f = (target - acc) / seg if seg > 0 else 0.0
                cut.append(a)
                cut_w.append(widths[i])
                cut.append((a[0] + (b[0] - a[0]) * f,
                            a[1] + (b[1] - a[1]) * f))
                cut_w.append(widths[i] + (widths[i + 1] - widths[i]) * f)
            acc += seg
        if len(cut) < 2:
            if cut:
                r = max(1.0, cut_w[0] / 2.0)
                x, y = cut[0]
                draw.ellipse([x - r, y - r, x + r, y + r], fill=ink)
            continue
        dense_pts, dense_w = _resample_polyline(cut, cut_w)
        for (x, y), w in zip(dense_pts, dense_w):
            r = max(1.0, w / 2.0)
            draw.ellipse([x - r, y - r, x + r, y + r], fill=ink)
    return img


def bundle_to_reveal_rows(bundle):
    """Adapter: bundle strokes -> rows for film_pipeline
    ``stroke_reveal_time_plan`` (kind ``text``, one region per word).

    Lets the film pipeline's existing reveal planner schedule a
    handwriting bundle without duplicating its tiling logic.
    """
    rows = []
    for s in bundle["strokes"]:
        mean_w = sum(s["widths"]) / max(1, len(s["widths"]))
        rows.append({"id": s["id"], "kind": "text",
                     "region": "word-%d" % s["word_index"],
                     "pixels": max(1, int(round(s["length_px"] * mean_w))),
                     "closed": False, "endpoints": 2})
    return rows


def selftest():
    """Bundle + timeline + frame checks on 'السلام' (Amiri)."""
    bundle = extract_handwriting_strokes("السلام")
    timeline = handwriting_timeline(bundle)
    check = handwriting_check(bundle, timeline)
    assert check["ok"], check["errors"]
    assert len(bundle["strokes"]) >= 2
    assert bundle["rtl"] is True
    assert bundle["font"].lower().startswith("amiri")
    frame0 = handwriting_frame(bundle, timeline, -1.0)
    assert all(v == 0.0 for v in frame0["progress"].values())
    frame_end = handwriting_frame(bundle, timeline, timeline["total_s"] + 5)
    assert all(v == 1.0 for v in frame_end["progress"].values())
    # Sample the middle of the longest stroke's window: total/2 can fall
    # in a gap between strokes, where no stroke is partial.
    longest = max(timeline["strokes"], key=lambda r: r["duration_s"])
    t_mid = (longest["start_s"] + longest["end_s"]) / 2.0
    mid = handwriting_frame(bundle, timeline, t_mid)
    assert 0.0 < mid["progress"][longest["id"]] < 1.0
    assert handwriting_frame(bundle, timeline, 0.5) == \
        handwriting_frame(bundle, timeline, 0.5)
    img = render_handwriting_frame(bundle, timeline, timeline["total_s"])
    arr = np.asarray(img).mean(axis=2)
    assert (arr < 200).sum() > 1000
    report = handwriting_report(bundle, timeline)
    print(json.dumps(report, ensure_ascii=False, indent=1)[:1200])
    print("handwriting selftest OK: %d strokes, %.2f s"
          % (len(bundle["strokes"]), timeline["total_s"]))
    return True


if __name__ == "__main__":
    selftest()
