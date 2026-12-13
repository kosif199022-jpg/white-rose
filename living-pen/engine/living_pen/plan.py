"""Stage 2/3 glue, real part: plan the drawing order and timing of strokes (how a hand would draw it).

Rules, in this order:

1. by kind: construction -> outline -> detail -> fill -> accent (a hand blocks in, then refines);
2. inside a kind, by reading direction for writing (``rtl`` for Arabic: the rightmost word first)
   or top-to-bottom for drawing;
3. then a greedy nearest-neighbour tour from where the pen is, reversing a stroke when its other end
   is nearer (not for writing, which keeps its direction), so pen-up travel stays short.

``timeline`` turns the order into start/end times from a drawing speed (px/s), a pen-up speed and a
lift pause, so the qalam / brush stages and the song engine can reveal strokes on time.

Not done: learnt stroke order from recorded drawings, per-letter Arabic ductus tables.
"""
from __future__ import annotations

import math

KIND_ORDER = {"construction": 0, "outline": 1, "detail": 2, "fill": 3, "accent": 4}


def _len(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def travel(strokes):
    """Total pen-up distance when drawing `strokes` (each {"points": [...]}) in the given order."""
    return sum(math.dist(a["points"][-1], b["points"][0]) for a, b in zip(strokes, strokes[1:]))


def order(strokes, mode="draw", start=(0.0, 0.0), band=None):
    """Return a new list of strokes (dicts with "points", optional "kind", "id"), possibly reversed
    (marked "reversed": True). mode: "draw" (top-down blocks, free direction) or "rtl" / "ltr"
    (writing: words in reading order, stroke direction kept)."""
    writing = mode in ("rtl", "ltr")
    groups = {}
    for s in strokes:
        groups.setdefault(KIND_ORDER.get(s.get("kind", "outline"), 1), []).append(s)
    out, pen = [], tuple(start)
    for k in sorted(groups):
        todo = list(groups[k])
        if writing:
            cx = lambda s: sum(p[0] for p in s["points"]) / len(s["points"])    # noqa: E731
            todo.sort(key=cx, reverse=(mode == "rtl"))
            out += [dict(s) for s in todo]
            pen = tuple(out[-1]["points"][-1]) if out else pen
            continue
        # drawing: bands from the top (band = 1/4 of the height by default), nearest-neighbour inside a band
        ys = [p[1] for s in todo for p in s["points"]]
        b = band or max(1.0, (max(ys) - min(ys)) / 4.0)
        y0 = min(ys)
        bands = {}
        for s in todo:
            top = min(p[1] for p in s["points"])
            bands.setdefault(int((top - y0) // b), []).append(s)
        for key in sorted(bands):
            left = bands[key]
            while left:
                best, rev, dist = None, False, float("inf")
                for s in left:
                    d0, d1 = math.dist(pen, s["points"][0]), math.dist(pen, s["points"][-1])
                    if d0 < dist:
                        best, rev, dist = s, False, d0
                    if d1 < dist:
                        best, rev, dist = s, True, d1
                left.remove(best)
                s = dict(best)
                if rev:
                    s["points"] = list(reversed(best["points"]))
                    s["reversed"] = True
                out.append(s)
                pen = tuple(s["points"][-1])
    return out


def timeline(strokes, speed=600.0, pen_up_speed=1500.0, lift=0.08, t0=0.0):
    """[{id, start, end, length}] with drawing at `speed` px/s and moving between strokes at
    `pen_up_speed` px/s plus a `lift` pause. Total time is the last end."""
    t, out, prev = t0, [], None
    for i, s in enumerate(strokes):
        if prev is not None:
            t += lift + math.dist(prev, s["points"][0]) / pen_up_speed
        L = _len(s["points"])
        out.append(dict(id=s.get("id", i), start=round(t, 4), end=round(t + L / speed, 4), length=round(L, 2)))
        t += L / speed
        prev = s["points"][-1]
    return out
