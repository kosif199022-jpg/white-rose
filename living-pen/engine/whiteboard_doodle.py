"""Whiteboard doodle renderer for the Living Pen (whiteboard-animation-prompt skill).

Draws whiteboard doodles as deterministic stroke polylines — the Pen's own
hand-drawn line language — and rasterizes them on a white board with PIL.

Design (from the skill's rules):
  - One drawable idea per scene: lightbulb, arrow, stick figure, bar chart,
    check mark, heart, scale, ladder — 8 kinds.
  - Drawing verbs only: every doodle is a list of strokes (move/draw polylines),
    never a pasted image.
  - Colour discipline: black for everything; accent only for emphasis —
    red = problems/warnings, blue = facts/data, green = solutions/positive;
    at most 2 accent colours per scene.
  - Hand-drawn wobble: a deterministic seeded wobble perpendicular to each
    stroke, so the same scene always renders byte-identical (Pen principle:
    same input -> same output), while the line stays imperfect like a marker.
  - Pressure ink taper (quickdraw model, MIT — model only, no code copied):
    a marker pressed lightly at the start/end of a stroke and firmly in the
    middle — width ramps w_min -> w_max over the first quarter of the
    stroke's length and back to w_min at the end, arc-length parameterized
    so a wobbled stroke still tapers at its true ends, with a small seeded
    jitter for hand feel. Per-scene `taper: True` in render_board; the
    default flat width is unchanged, so existing boards render byte-identical.
  - Whitespace rule: 30-40% of the board stays empty white; render_board
    reports the ink coverage so the caller can check it.

No network, no fonts, no engine imports: numpy + Pillow only.
Self-test: python3 whiteboard_doodle.py  (exit 0)

JSON-ops whiteboard protocol (molly554/whiteboard-ai-tutor model, MIT —
model + numbers only, no code copied): an LLM never touches a canvas, it
streams JSON ops and a player renders them as handwriting. The Pen's
contract is the same 6 ops (``write``, ``line``, ``rect``, ``ellipse``,
``path``, ``erase``) on a 1600x900 board; one step = narration line + ops
list; every object carries an id, a type, a bbox and its text, so a later
step can erase or annotate by id (board state on interrupt). Ops draw at
500 px/s of stroke (write: 0.06 s/char, min 0.5 s; erase: 0.3 s), and
``wb_ops_frame(plan, t)`` is a pure function of time, like every Pen
frame function.

Figure-agrees-with-text gate (the tutor benchmark's #1 failure mode:
12 of 20 failed boards had words right and pictures wrong): a ``write``
op may anchor its label to a point on a figure (``anchor: {target, point}``)
and ``wb_ops_check`` measures the point's distance to that figure —
within 20 px passes, 20-35 px warns, beyond 35 px fails. A label that
names a figure it does not sit on is the error this gate exists to catch.

Whiteboard painting order (whiteboard-animation-vi model, CC0-1.0 —
model + numbers only, no code copied): an illustration is painted in
a deliberate order — characters first, then props, then background
clusters left to right — one Lab-space colour group at a time, with
ink boundaries splitting connected regions, and the hand's route
refined to the shorter of the input order and a greedy nearest-
neighbour walk. Draw/hold split 70/30, ink/fill within the drawing
45/55 (the model's defaults, tunable per plan).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BLACK = (20, 20, 20)
RED = (200, 40, 40)
BLUE = (40, 90, 200)
GREEN = (40, 160, 70)
ACCENTS = {"red": RED, "blue": BLUE, "green": GREEN}
WHITE = (255, 255, 255)

# --- JSON-ops whiteboard protocol (whiteboard-ai-tutor model) -------------
WB_BOARD_W = 1600
WB_BOARD_H = 900
WB_OPS = ("write", "line", "rect", "ellipse", "path", "erase")
WB_STROKE_PX_PER_S = 500.0
WB_WRITE_S_PER_CHAR = 0.06
WB_WRITE_MIN_S = 0.5
WB_ERASE_S = 0.3
WB_LABEL_OK_PX = 20.0
WB_LABEL_FAIL_PX = 35.0
WB_OPS_FORMAT = "living-pen-wb-ops/1"


def _wobble(points, seed, amp=1.6):
    """Deterministic perpendicular wobble (seeded by the doodle id)."""
    rng = np.random.default_rng(seed)
    pts = np.asarray(points, dtype=float)
    out = [tuple(pts[0])]
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        L = float(np.hypot(*d))
        if L < 1:
            out.append(tuple(b))
            continue
        n = max(2, int(L / 14))
        perp = np.array([-d[1], d[0]]) / L
        for i in range(1, n):
            t = i / n
            p = a + d * t + perp * rng.normal(0, amp)
            out.append((float(p[0]), float(p[1])))
        out.append(tuple(b))
    return out


def _smoothstep(t):
    """0 -> 0, 1 -> 1, smooth S-curve in between (clamped)."""
    t = min(1.0, max(0.0, float(t)))
    return t * t * (3 - 2 * t)


def tapered_widths(points, w_min=2, w_max=7, taper_frac=0.25, seed=0, jitter=0.10):
    """Widths (one per vertex) along a polyline, arc-length parameterized.

    Pressure model: the marker starts at w_min, swells to w_max across the
    middle of the stroke, and tapers back to w_min at the end — the ramp
    covers the first/last taper_frac of the stroke's LENGTH (not vertex
    count), so a wobbled stroke with uneven vertices still tapers at its
    true ends. A small seeded jitter (proportional to the envelope, so the
    ends stay pinned at w_min) keeps the hand-drawn feel; jitter=0 gives
    the exact envelope. Deterministic for a given seed.

    Raises ValueError on w_min < 1, w_max < w_min, taper_frac outside
    (0, 0.5], or a polyline with fewer than 2 points.
    """
    if w_min < 1:
        raise ValueError(f"w_min must be >= 1, got {w_min}")
    if w_max < w_min:
        raise ValueError(f"w_max ({w_max}) must be >= w_min ({w_min})")
    if not 0 < taper_frac <= 0.5:
        raise ValueError(f"taper_frac must be in (0, 0.5], got {taper_frac}")
    pts = np.asarray(points, dtype=float)
    if len(pts) < 2:
        raise ValueError("tapered_widths needs at least 2 points")
    seg = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1]))
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    total = float(cum[-1])
    if total <= 0:
        return [float(w_min)] * len(pts)
    t = cum / total
    up = np.array([_smoothstep(v / taper_frac) for v in t])
    down = np.array([_smoothstep((1 - v) / taper_frac) for v in t])
    env = np.minimum(up, down)
    if jitter:
        rng = np.random.default_rng(seed)
        env = np.clip(env + rng.normal(0, jitter, size=len(env)) * env, 0.0, 1.0)
    return (w_min + (w_max - w_min) * env).tolist()


def _resample(points, step=8.0):
    """Densify a polyline so no segment is longer than ~step px.

    The taper is sampled per vertex, so a 2-point stroke would otherwise
    carry only its two end widths; resampling makes the width profile
    follow the stroke's length for any input density."""
    pts = np.asarray(points, dtype=float)
    out = [tuple(pts[0])]
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        length = float(np.hypot(*d))
        if length < 1e-9:
            continue
        n = max(1, int(math.ceil(length / step)))
        for i in range(1, n + 1):
            out.append(tuple(a + d * (i / n)))
    return out


def draw_tapered_stroke(draw, stroke, colour, w_min=2, w_max=7, taper_frac=0.25,
                        seed=0, jitter=0.10):
    """Draw one stroke polyline with pressure-tapered width on a PIL ImageDraw.

    The polyline is resampled first (see _resample), so the width profile
    follows the stroke's length even for a 2-point input. Each segment is
    drawn at its own width and a filled circle caps every vertex, so joints
    never gap and the line visibly starts thin, swells, and ends thin.
    Returns the widths used (one per resampled vertex).
    """
    stroke = _resample(stroke)
    widths = tapered_widths(stroke, w_min, w_max, taper_frac, seed, jitter)
    for a, b, w in zip(stroke[:-1], stroke[1:], widths[:-1]):
        draw.line([tuple(a), tuple(b)], fill=colour, width=max(1, int(round(w))))
    for p, w in zip(stroke, widths):
        r = max(1, int(round(w))) / 2.0
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=colour)
    return widths


def _circle(cx, cy, r, n=48):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n))
            for i in range(n + 1)]


def doodle_strokes(kind, x, y, s=1.0, seed=0):
    """Return a list of stroke polylines (each a list of (x, y)) for one doodle
    centred near (x, y), scaled by s. Kinds: bulb, arrow, stick, bars, check,
    heart, scale, ladder."""
    S = lambda v: v * s
    if kind == "bulb":
        cx, cy, r = x, y, S(60)
        strokes = [_circle(cx, cy, r)]
        strokes.append([(cx - S(18), cy + r + S(6)), (cx + S(18), cy + r + S(6))])
        strokes.append([(cx - S(13), cy + r + S(20)), (cx + S(13), cy + r + S(20))])
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            strokes.append([(cx + (r + S(12)) * math.cos(a), cy + (r + S(12)) * math.sin(a)),
                            (cx + (r + S(26)) * math.cos(a), cy + (r + S(26)) * math.sin(a))])
        return [_wobble(p, seed + i) for i, p in enumerate(strokes)]
    if kind == "arrow":
        return [_wobble([(x - S(90), y), (x + S(70), y)], seed),
                _wobble([(x + S(70), y), (x + S(40), y - S(18))], seed + 1),
                _wobble([(x + S(70), y), (x + S(40), y + S(18))], seed + 2)]
    if kind == "stick":
        hx, hy = x, y - S(55)
        return [_wobble(_circle(hx, hy, S(16), 32), seed),
                _wobble([(hx, hy + S(16)), (hx, hy + S(75))], seed + 1),
                _wobble([(hx, hy + S(35)), (hx - S(30), hy + S(65))], seed + 2),
                _wobble([(hx, hy + S(35)), (hx + S(30), hy + S(60))], seed + 3),
                _wobble([(hx, hy + S(75)), (hx - S(25), hy + S(130))], seed + 4),
                _wobble([(hx, hy + S(75)), (hx + S(25), hy + S(130))], seed + 5)]
    if kind == "bars":
        strokes = [[(x - S(110), y + S(70)), (x + S(110), y + S(70))]]
        for i, h in enumerate((45, 80, 60, 105)):
            bx = x - S(95) + i * S(55)
            strokes.append([(bx, y + S(70)), (bx, y + S(70) - h),
                            (bx + S(35), y + S(70) - h), (bx + S(35), y + S(70))])
        return [_wobble(p, seed + i) for i, p in enumerate(strokes)]
    if kind == "check":
        return [_wobble([(x - S(60), y), (x - S(15), y + S(45)), (x + S(70), y - S(55))], seed)]
    if kind == "heart":
        pts = []
        for t in np.linspace(0, 2 * math.pi, 64):
            px = 16 * math.sin(t) ** 3
            py = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((x + S(3.2) * px, y - S(3.2) * py))
        return [_wobble(pts, seed)]
    if kind == "scale":
        return [_wobble([(x, y - S(70)), (x, y + S(70))], seed),
                _wobble([(x - S(70), y - S(70)), (x + S(70), y - S(70))], seed + 1),
                _wobble([(x - S(70), y - S(70)), (x - S(95), y - S(20)), (x - S(45), y - S(20))], seed + 2),
                _wobble([(x + S(70), y - S(70)), (x + S(45), y - S(20)), (x + S(95), y - S(20))], seed + 3)]
    if kind == "ladder":
        return [_wobble([(x - S(35), y - S(80)), (x - S(35), y + S(80))], seed),
                _wobble([(x + S(35), y - S(80)), (x + S(35), y + S(80))], seed + 1),
                *[_wobble([(x - S(35), y - S(60) + i * S(40)), (x + S(35), y - S(60) + i * S(40))],
                          seed + 2 + i) for i in range(4)]]
    raise ValueError(f"unknown doodle kind: {kind}")


def render_board(scenes, path, width=1280, height=720):
    """scenes: list of dicts {kind, x, y, s, accent (None|'red'|'blue'|'green'),
    seed, taper (bool), w_min, w_max, taper_frac}. Draws the board, returns
    (ink_coverage, sha256). Tapered scenes draw with pressure ink taper;
    flat scenes (the default) render exactly as before."""
    img = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, width - 8, height - 8], outline=BLACK, width=4)
    for sc in scenes:
        colour = ACCENTS.get(sc.get("accent") or "", BLACK)
        for j, stroke in enumerate(doodle_strokes(sc["kind"], sc["x"], sc["y"],
                                                  s=sc.get("s", 1.0), seed=sc.get("seed", 0))):
            if sc.get("taper"):
                draw_tapered_stroke(d, stroke, colour,
                                    w_min=sc.get("w_min", 2), w_max=sc.get("w_max", 7),
                                    taper_frac=sc.get("taper_frac", 0.25),
                                    seed=sc.get("seed", 0) + j)
            else:
                d.line(stroke, fill=colour, width=5, joint="curve")
    arr = np.asarray(img)
    ink = float((arr.mean(axis=2) < 200).mean())
    img.save(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return ink, digest


# --- JSON-ops whiteboard protocol ----------------------------------------
# Ops (whiteboard-ai-tutor's 6-op vocabulary, same names and board):
#   write:   {"op": "write", "id": "t1", "text": "E", "at": [x, y],
#             "size": 28, "anchor": {"target": "l1", "point": [x, y]}}
#            "at" is the top-left of the text box; "anchor" says the label
#            marks that point on the target figure (see wb_ops_check).
#   line:    {"op": "line", "id": "l1", "from": [x1, y1], "to": [x2, y2]}
#   rect:    {"op": "rect", "id": "r1", "at": [x, y], "w": w, "h": h}
#   ellipse: {"op": "ellipse", "id": "e1", "at": [cx, cy], "rx": rx, "ry": ry}
#   path:    {"op": "path", "id": "p1", "points": [[x, y], ...]}
#   erase:   {"op": "erase", "id": "x1", "target": "l1"}
# A step is {"title": ..., "say": ..., "ops": [...]} — narration + ops.
# "colour"/"accent" is optional on any drawing op (black default).


def _wb_point(v, what):
    if (not isinstance(v, (list, tuple)) or len(v) != 2
            or not all(isinstance(c, (int, float)) and math.isfinite(c) for c in v)):
        raise ValueError(f"{what} must be [x, y] numbers, got {v!r}")
    x, y = float(v[0]), float(v[1])
    if not (0 <= x <= WB_BOARD_W and 0 <= y <= WB_BOARD_H):
        raise ValueError(f"{what} {v!r} is outside the {WB_BOARD_W}x{WB_BOARD_H} board")
    return [x, y]


def _wb_positive(v, what):
    if not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
        raise ValueError(f"{what} must be a positive number, got {v!r}")
    return float(v)


def _wb_op_bbox(op):
    """[x0, y0, x1, y1] board bbox of one op (erase: its target's, else None)."""
    kind = op["op"]
    if kind == "write":
        size = op.get("size", 28)
        w = len(op["text"]) * size * 0.55
        return [op["at"][0], op["at"][1], op["at"][0] + w, op["at"][1] + size]
    if kind == "line":
        return [min(op["from"][0], op["to"][0]), min(op["from"][1], op["to"][1]),
                max(op["from"][0], op["to"][0]), max(op["from"][1], op["to"][1])]
    if kind == "rect":
        return [op["at"][0], op["at"][1], op["at"][0] + op["w"], op["at"][1] + op["h"]]
    if kind == "ellipse":
        return [op["at"][0] - op["rx"], op["at"][1] - op["ry"],
                op["at"][0] + op["rx"], op["at"][1] + op["ry"]]
    if kind == "path":
        xs = [p[0] for p in op["points"]]
        ys = [p[1] for p in op["points"]]
        return [min(xs), min(ys), max(xs), max(ys)]
    return None


def _wb_op_length(op):
    """Stroke length in px (write: characters drive time instead)."""
    kind = op["op"]
    if kind == "line":
        return math.hypot(op["to"][0] - op["from"][0], op["to"][1] - op["from"][1])
    if kind == "rect":
        return 2.0 * (op["w"] + op["h"])
    if kind == "ellipse":
        a, b = op["rx"], op["ry"]
        return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
    if kind == "path":
        pts = op["points"]
        return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:]))
    return 0.0


def _wb_op_duration(op):
    """Seconds one op takes to draw (500 px/s; write 0.06 s/char, min 0.5 s)."""
    if op["op"] == "write":
        return max(WB_WRITE_MIN_S, WB_WRITE_S_PER_CHAR * len(op["text"]))
    if op["op"] == "erase":
        return WB_ERASE_S
    return max(0.1, _wb_op_length(op) / WB_STROKE_PX_PER_S)


def wb_ops_parse(steps):
    """Validate JSON ops steps into a timed plan; raises ValueError on
    malformed ops (unknown op, missing fields, bad numbers, out-of-board
    coordinates, duplicate ids). Reference problems (an anchor or erase
    naming an id that does not exist) are NOT raised here — they are
    findings of :func:`wb_ops_check`, so the gate can report them.

    Returns {"format", "board", "steps": [{title, say, ops, start_s,
    duration_s}], "objects": {id: {type, bbox, text}}, "duration_s"}.
    Op dicts are normalised with id, start_s and duration_s filled in."""
    if not isinstance(steps, list) or not steps:
        raise ValueError("wb_ops_parse needs a non-empty list of steps")
    objects = {}
    plan_steps = []
    t = 0.0
    for si, step in enumerate(steps):
        if not isinstance(step, dict) or not isinstance(step.get("ops"), list):
            raise ValueError(f"step {si} must be a dict with an 'ops' list")
        title = step.get("title", "")
        say = step.get("say", "")
        if not isinstance(title, str) or not isinstance(say, str):
            raise ValueError(f"step {si}: 'title' and 'say' must be strings")
        ops = []
        step_start = t
        for oi, raw in enumerate(step["ops"]):
            where = f"step {si} op {oi}"
            if not isinstance(raw, dict) or raw.get("op") not in WB_OPS:
                raise ValueError(f"{where}: unknown op {raw!r} (want one of {WB_OPS})")
            op = dict(raw)
            op.setdefault("id", f"op-{si}-{oi}")
            if not isinstance(op["id"], str) or not op["id"]:
                raise ValueError(f"{where}: 'id' must be a non-empty string")
            if op["id"] in objects:
                raise ValueError(f"{where}: duplicate op id {op['id']!r}")
            kind = op["op"]
            if kind == "write":
                if not isinstance(op.get("text"), str):
                    raise ValueError(f"{where}: write needs a 'text' string")
                op["at"] = _wb_point(op.get("at"), f"{where} 'at'")
                if "size" in op:
                    op["size"] = _wb_positive(op["size"], f"{where} 'size'")
                else:
                    op["size"] = 28
                if "anchor" in op:
                    anchor = op["anchor"]
                    if not isinstance(anchor, dict) or not isinstance(anchor.get("target"), str):
                        raise ValueError(f"{where}: anchor needs a 'target' id string")
                    if "point" in anchor:
                        anchor["point"] = _wb_point(anchor["point"], f"{where} anchor 'point'")
            elif kind == "line":
                op["from"] = _wb_point(op.get("from"), f"{where} 'from'")
                op["to"] = _wb_point(op.get("to"), f"{where} 'to'")
            elif kind == "rect":
                op["at"] = _wb_point(op.get("at"), f"{where} 'at'")
                op["w"] = _wb_positive(op.get("w"), f"{where} 'w'")
                op["h"] = _wb_positive(op.get("h"), f"{where} 'h'")
            elif kind == "ellipse":
                op["at"] = _wb_point(op.get("at"), f"{where} 'at'")
                op["rx"] = _wb_positive(op.get("rx"), f"{where} 'rx'")
                op["ry"] = _wb_positive(op.get("ry"), f"{where} 'ry'")
            elif kind == "path":
                pts = op.get("points")
                if not isinstance(pts, list) or len(pts) < 2:
                    raise ValueError(f"{where}: path needs at least 2 points")
                op["points"] = [_wb_point(p, f"{where} path point") for p in pts]
            elif kind == "erase":
                if not isinstance(op.get("target"), str) or not op["target"]:
                    raise ValueError(f"{where}: erase needs a 'target' id string")
            op["start_s"] = t
            op["duration_s"] = _wb_op_duration(op)
            t += op["duration_s"]
            op["bbox"] = _wb_op_bbox(op)
            objects[op["id"]] = {"type": kind, "bbox": op["bbox"],
                                 "text": op.get("text", "") if kind == "write" else ""}
            ops.append(op)
        plan_steps.append({"title": title, "say": say, "ops": ops,
                           "start_s": step_start, "duration_s": t - step_start})
    for op in (o for s in plan_steps for o in s["ops"]):
        if op["op"] == "erase" and op["target"] in objects:
            op["bbox"] = objects[op["target"]]["bbox"]
            objects[op["id"]]["bbox"] = op["bbox"]
    return {"format": WB_OPS_FORMAT, "board": [WB_BOARD_W, WB_BOARD_H],
            "steps": plan_steps, "objects": objects, "duration_s": t}


def _wb_seg_dist(px, py, ax, ay, bx, by):
    """Distance from a point to a segment."""
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - ax, py - ay)
    u = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + u * dx), py - (ay + u * dy))


def _wb_dist_to_geom(op, x, y):
    """Distance in px from a point to the op's drawn geometry (0 = on it)."""
    kind = op["op"]
    if kind == "line":
        return _wb_seg_dist(x, y, op["from"][0], op["from"][1], op["to"][0], op["to"][1])
    if kind == "rect":
        x0, y0, x1, y1 = op["at"][0], op["at"][1], op["at"][0] + op["w"], op["at"][1] + op["h"]
        if x0 <= x <= x1 and y0 <= y <= y1:
            return min(x - x0, x1 - x, y - y0, y1 - y)
        return min(_wb_seg_dist(x, y, x0, y0, x1, y0), _wb_seg_dist(x, y, x1, y0, x1, y1),
                   _wb_seg_dist(x, y, x1, y1, x0, y1), _wb_seg_dist(x, y, x0, y1, x0, y0))
    if kind == "ellipse":
        dx, dy = (x - op["at"][0]) / op["rx"], (y - op["at"][1]) / op["ry"]
        return abs(math.hypot(dx, dy) - 1.0) * min(op["rx"], op["ry"])
    if kind == "path":
        pts = op["points"]
        return min(_wb_seg_dist(x, y, a[0], a[1], b[0], b[1])
                   for a, b in zip(pts[:-1], pts[1:]))
    if kind == "write":
        x0, y0, x1, y1 = op["bbox"]
        dx = max(x0 - x, 0.0, x - x1)
        dy = max(y0 - y, 0.0, y - y1)
        return math.hypot(dx, dy)
    return None


def wb_ops_check(plan):
    """Figure-agrees-with-text gate over a parsed ops plan.

    Every ``write`` op with an ``anchor`` must sit on the figure it names:
    within 20 px passes, 20-35 px warns, beyond 35 px fails (the tutor
    benchmark's strict band). An anchor naming an unknown id, an anchor
    with no point, an erase naming an unknown id, and an anchor on an
    erase op are errors; an empty write text is a warning. Returns
    {"findings": [{severity, kind, step, op_id, message, distance_px,
    ways}], "passed": bool}."""
    findings = []
    by_id = {}
    for si, step in enumerate(plan["steps"]):
        for op in step["ops"]:
            by_id[op["id"]] = (si, op)
    for si, step in enumerate(plan["steps"]):
        for op in step["ops"]:
            if op["op"] == "write" and not op["text"].strip():
                findings.append({"severity": "warning", "kind": "write-empty",
                                 "step": si, "op_id": op["id"],
                                 "message": f"write op {op['id']!r} has empty text",
                                 "distance_px": None,
                                 "ways": ["give the write op its text, or drop the op"]})
            if op["op"] == "erase" and op["target"] not in by_id:
                findings.append({"severity": "error", "kind": "erase-unknown-target",
                                 "step": si, "op_id": op["id"],
                                 "message": f"erase op {op['id']!r} targets unknown id {op['target']!r}",
                                 "distance_px": None,
                                 "ways": ["erase an id drawn by an earlier op, or drop the erase"]})
            anchor = op.get("anchor") if op["op"] == "write" else None
            if anchor is None:
                continue
            target_id = anchor.get("target")
            if target_id not in by_id:
                findings.append({"severity": "error", "kind": "label-unknown-target",
                                 "step": si, "op_id": op["id"],
                                 "message": f"label {op['id']!r} anchors to unknown id {target_id!r}",
                                 "distance_px": None,
                                 "ways": ["anchor the label to an id drawn by an earlier op"]})
                continue
            tsi, target = by_id[target_id]
            if target["op"] == "erase":
                findings.append({"severity": "error", "kind": "label-target-not-drawable",
                                 "step": si, "op_id": op["id"],
                                 "message": f"label {op['id']!r} anchors to erase op {target_id!r}, which draws nothing",
                                 "distance_px": None,
                                 "ways": ["anchor the label to a line, rect, ellipse, path or write op"]})
                continue
            if "point" not in anchor:
                findings.append({"severity": "error", "kind": "label-no-point",
                                 "step": si, "op_id": op["id"],
                                 "message": f"label {op['id']!r} anchors to {target_id!r} with no point",
                                 "distance_px": None,
                                 "ways": ["give the anchor its point: {'target': ..., 'point': [x, y]}"]})
                continue
            px, py = anchor["point"]
            d = _wb_dist_to_geom(target, px, py)
            if d <= WB_LABEL_OK_PX:
                continue
            level = "warning" if d <= WB_LABEL_FAIL_PX else "error"
            findings.append({"severity": level, "kind": "label-off-figure",
                             "step": si, "op_id": op["id"],
                             "message": (f"label-off-figure: label {op['id']!r} marks "
                                         f"({px:.0f}, {py:.0f}) "
                                         f"{d:.1f} px off {target['op']} {target_id!r} "
                                         f"(pass <= {WB_LABEL_OK_PX:.0f} px, fail > {WB_LABEL_FAIL_PX:.0f} px)"),
                             "distance_px": round(d, 1),
                             "ways": [f"move the anchor point onto {target_id!r}, or move {target_id!r} under the label"]})
    return {"findings": findings, "passed": not any(f["severity"] == "error" for f in findings)}


def wb_ops_frame(plan, t):
    """Board state at time t — a pure function of time. Returns {"t",
    "duration_s", "drawn": [{op_id, op, progress}], "visible": [ids],
    "erased": [ids]}. An op is drawn once its start passes; an erase
    hides its target once the erase completes."""
    t = min(max(0.0, float(t)), plan["duration_s"])
    drawn, erased = [], []
    for step in plan["steps"]:
        for op in step["ops"]:
            if t <= op["start_s"]:
                continue
            if t >= op["start_s"] + op["duration_s"] - 1e-9:
                progress = 1.0  # snap: float sums like 2.4 + 0.3 != 2.7
            else:
                progress = (t - op["start_s"]) / op["duration_s"]
            drawn.append({"op_id": op["id"], "op": op, "progress": progress})
            if op["op"] == "erase" and progress >= 1.0:
                erased.append(op["target"])
    visible = [d["op_id"] for d in drawn
               if d["op"]["op"] != "erase" and d["op_id"] not in erased]
    return {"t": t, "duration_s": plan["duration_s"], "drawn": drawn,
            "visible": visible, "erased": erased}


def wb_ops_text(plan):
    """One line per step: title, narration, op count, seconds."""
    lines = []
    for i, step in enumerate(plan["steps"], 1):
        lines.append(f"Step {i} {step['title']!r} — {len(step['ops'])} ops, "
                     f"{step['duration_s']:.1f} s — says: {step['say']!r}")
    return "\n".join(lines)


def wb_ops_report(plan):
    """JSON-able report: counts, timing, objects, and the gate result."""
    check = wb_ops_check(plan)
    return {"format": WB_OPS_FORMAT, "board": plan["board"],
            "steps": len(plan["steps"]),
            "ops": sum(len(s["ops"]) for s in plan["steps"]),
            "duration_s": round(plan["duration_s"], 2),
            "objects": plan["objects"], "check": check,
            "passed": check["passed"]}


def _wb_partial_polyline(points, progress):
    """Prefix of a polyline by arc length (progress 0..1)."""
    if progress >= 1.0:
        return [tuple(p) for p in points]
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points[:-1], points[1:]))
    want = progress * total
    out = [tuple(points[0])]
    walked = 0.0
    for a, b in zip(points[:-1], points[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if walked + seg <= want:
            out.append(tuple(b))
            walked += seg
        else:
            rest = want - walked
            u = rest / seg if seg > 0 else 0.0
            out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
            break
    return out


def _wb_op_strokes(op, progress):
    """Stroke polylines for one op at a draw progress (0..1)."""
    kind = op["op"]
    if kind == "line":
        a, b = op["from"], op["to"]
        end = (a[0] + (b[0] - a[0]) * progress, a[1] + (b[1] - a[1]) * progress)
        return [[tuple(a), end]]
    if kind == "rect":
        x, y, w, h = op["at"][0], op["at"][1], op["w"], op["h"]
        corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
        return [_wb_partial_polyline(corners, progress)]
    if kind == "ellipse":
        cx, cy, rx, ry = op["at"][0], op["at"][1], op["rx"], op["ry"]
        n = max(2, int(48 * progress))
        pts = [(cx + rx * math.cos(-math.pi / 2 + 2 * math.pi * i / 48),
                cy + ry * math.sin(-math.pi / 2 + 2 * math.pi * i / 48))
               for i in range(n + 1)]
        return [pts]
    if kind == "path":
        return [_wb_partial_polyline(op["points"], progress)]
    return []


def _wb_font(size):
    try:
        return ImageFont.load_default(size=int(size))
    except TypeError:
        return ImageFont.load_default()


def render_ops_board(plan, path, t=None, width=WB_BOARD_W, height=WB_BOARD_H):
    """Render the ops board at time t (default: the end) with tapered
    hand-drawn strokes; write ops reveal character by character, erase
    ops white out their target once complete. Returns (ink_coverage,
    sha256); same plan + t renders byte-identical."""
    frame = wb_ops_frame(plan, plan["duration_s"] if t is None else t)
    img = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, width - 8, height - 8], outline=BLACK, width=4)
    erased = set(frame["erased"])
    for item in frame["drawn"]:
        op, progress = item["op"], item["progress"]
        if op["id"] in erased or op["op"] == "erase":
            continue
        colour = ACCENTS.get(op.get("accent") or "", BLACK)
        if op["op"] == "write":
            shown = op["text"][:max(1, int(math.ceil(progress * len(op["text"]))))] \
                if op["text"] else ""
            if shown:
                d.text(tuple(op["at"]), shown, fill=colour, font=_wb_font(op.get("size", 28)))
            continue
        for j, stroke in enumerate(_wb_op_strokes(op, progress)):
            # stable seed: zlib.crc32, never hash() — string hashing is
            # randomised per process and would break determinism.
            seed = zlib.crc32(op["id"].encode("utf-8")) % 1000 + j
            draw_tapered_stroke(d, _wobble(stroke, seed),
                                colour, w_min=2, w_max=6, seed=seed)
    for target_id in erased:
        target = plan["objects"].get(target_id)
        if target and target["bbox"]:
            x0, y0, x1, y1 = target["bbox"]
            d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill=WHITE)
    arr = np.asarray(img)
    ink = float((arr.mean(axis=2) < 200).mean())
    img.save(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return ink, digest


# --- Whiteboard painting order (whiteboard-animation-vi model) ---------
# Model only, original code (letuandat131/whiteboard-animation-vi,
# CC0-1.0 — EMBEDDABLE ADAPTER; the repo's own code is public domain,
# its hand images / demo art / model weights are NOT covered and are
# never used here): an illustration is painted character-first, one
# Lab-space colour group at a time, ink boundaries splitting connected
# regions, the hand's route refined to the shorter walk. Draw/hold
# 70/30, ink/fill within the drawing 45/55.

WB_PAINT_DRAW_PERCENT = 0.70
WB_PAINT_INK_PERCENT = 0.45
WB_PAINT_DELTA_E = 18.0
WB_PAINT_KINDS = ("character", "prop", "background")
WB_PAINT_FORMAT = "living-pen-wb-paint/1"
WB_PAINT_ENTRY = (80.0, WB_BOARD_H / 2.0)


def _wb_rgb_to_lab(rgb):
    """sRGB (0-255) -> CIELAB (D65), pure Python, deterministic."""
    def _lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (_lin(c) for c in rgb)
    x = r * 0.4124 + g * 0.3576 + b * 0.1805
    y = r * 0.2126 + g * 0.7152 + b * 0.0722
    z = r * 0.0193 + g * 0.1192 + b * 0.9505
    x, y, z = x / 0.95047, y / 1.0, z / 1.08883

    def _f(t):
        return t ** (1.0 / 3.0) if t > 0.008856 else 7.787 * t + 16.0 / 116.0
    fx, fy, fz = _f(x), _f(y), _f(z)
    return (116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz))


def _wb_lab_dist(a, b):
    """CIE76 delta-E: Euclidean distance in Lab space."""
    return math.sqrt(sum((u - v) ** 2 for u, v in zip(a, b)))


def _wb_paint_region(raw, index):
    """Validate + normalise one paint region; raises ValueError."""
    where = f"region {index}"
    if not isinstance(raw, dict):
        raise ValueError(f"{where} must be a dict, got {raw!r}")
    rid = raw.get("id")
    if not isinstance(rid, str) or not rid.strip():
        raise ValueError(f"{where}: 'id' must be a non-empty string")
    kind = raw.get("kind")
    if kind not in WB_PAINT_KINDS:
        raise ValueError(f"{where}: 'kind' must be one of {WB_PAINT_KINDS}, got {kind!r}")
    color = raw.get("color")
    if (not isinstance(color, (list, tuple)) or len(color) != 3
            or not all(isinstance(c, int) and 0 <= c <= 255 for c in color)):
        raise ValueError(f"{where}: 'color' must be (r, g, b) ints 0..255, got {color!r}")
    center = _wb_point(raw.get("center"), f"{where} 'center'")
    area = raw.get("area")
    if (not isinstance(area, (int, float)) or not math.isfinite(area)
            or area <= 0):
        raise ValueError(f"{where}: 'area' must be a positive number, got {area!r}")
    lab = _wb_rgb_to_lab(tuple(color))
    return {"id": rid, "kind": kind, "color": [int(c) for c in color],
            "center": center, "area": float(area),
            "ink_boundary": bool(raw.get("ink_boundary", False)),
            "lab": [round(v, 3) for v in lab], "index": index}


def whiteboard_paint_plan(regions, duration_s, draw_percent=WB_PAINT_DRAW_PERCENT,
                         ink_percent=WB_PAINT_INK_PERCENT, delta_e=WB_PAINT_DELTA_E):
    """Plan the painting order for an illustration's regions.

    ``regions`` is a list of dicts {id, kind ("character"|"prop"|
    "background"), color (r, g, b), center [x, y], area, ink_boundary
    (True when the region is bounded by ink lines)}. Regions join one
    colour group when their Lab distance is within ``delta_e`` AND
    they share kind and ink_boundary — an ink line splits a group even
    when the colour matches. Groups paint character-first, then props,
    then background clusters left to right; inside a group the hand
    walks the shorter of the input order and a greedy nearest-neighbour
    route from the entry point (or the previous group's last region).
    ``duration_s`` splits draw/hold (default 70/30) and, inside the
    drawing, ink/fill (default 45/55); each group and region gets time
    proportional to its area. Raises ValueError on bad input.
    Returns the timed plan (groups, paint_order, travel in px)."""
    if not isinstance(regions, list) or not regions:
        raise ValueError("whiteboard_paint_plan needs a non-empty list of regions")
    duration_s = float(duration_s)
    if not math.isfinite(duration_s) or duration_s <= 0:
        raise ValueError(f"duration_s must be positive, got {duration_s!r}")
    for name, value in (("draw_percent", draw_percent),
                        ("ink_percent", ink_percent)):
        if not isinstance(value, (int, float)) or not math.isfinite(value) \
                or not 0 < value < 1:
            raise ValueError(f"{name} must be in (0, 1), got {value!r}")
    if not isinstance(delta_e, (int, float)) or not math.isfinite(delta_e) \
            or delta_e <= 0:
        raise ValueError(f"delta_e must be positive, got {delta_e!r}")
    norm, seen = [], set()
    for i, raw in enumerate(regions):
        reg = _wb_paint_region(raw, i)
        if reg["id"] in seen:
            raise ValueError(f"duplicate region id {reg['id']!r}")
        seen.add(reg["id"])
        norm.append(reg)
    # Lab-space colour groups, split on kind and on ink boundaries.
    groups = []
    for reg in norm:
        placed = None
        for g in groups:
            if g["kind"] != reg["kind"] \
                    or g["ink_boundary"] != reg["ink_boundary"]:
                continue
            if _wb_lab_dist(reg["lab"], g["lab"]) <= delta_e:
                placed = g
                break
        if placed is None:
            groups.append({"kind": reg["kind"],
                           "ink_boundary": reg["ink_boundary"],
                           "lab": list(reg["lab"]), "regions": [reg],
                           "first_seen": reg["index"]})
        else:
            placed["regions"].append(reg)
            n = len(placed["regions"])
            placed["lab"] = [round(sum(r["lab"][k] for r in placed["regions"]) / n, 3)
                             for k in range(3)]
    # Character-first, props next, background clusters left to right.
    rank = {"character": 0, "prop": 1, "background": 2}

    def _group_key(g):
        cx = sum(r["center"][0] for r in g["regions"]) / len(g["regions"])
        return (rank[g["kind"]],
                cx if g["kind"] == "background" else g["first_seen"])
    groups.sort(key=_group_key)
    total_area = sum(r["area"] for r in norm)
    draw_s = duration_s * draw_percent
    hold_s = duration_s - draw_s
    hand = list(WB_PAINT_ENTRY)
    t = 0.0
    travel_total = travel_unrefined_total = 0.0
    out_groups, paint_order = [], []
    for gi, g in enumerate(groups):
        members = list(g["regions"])

        def _route(order, start):
            pts = [start] + [r["center"] for r in order]
            return sum(math.hypot(b[0] - a[0], b[1] - a[1])
                       for a, b in zip(pts[:-1], pts[1:]))
        unrefined = _route(members, hand)
        remaining, greedy, pos = list(members), [], list(hand)
        while remaining:
            nxt = min(remaining,
                      key=lambda r: (math.hypot(r["center"][0] - pos[0],
                                                r["center"][1] - pos[1]),
                                     r["index"]))
            greedy.append(nxt)
            pos = nxt["center"]
            remaining.remove(nxt)
        refined = _route(greedy, hand)
        order = greedy if refined <= unrefined else members
        travel = min(refined, unrefined)
        g_area = sum(r["area"] for r in members)
        g_duration = draw_s * g_area / total_area
        g_ink = g_duration * ink_percent
        rt = t
        out_regions = []
        for r in order:
            r_duration = g_duration * r["area"] / g_area
            r_ink = r_duration * ink_percent
            out_regions.append(
                {k: v for k, v in r.items() if k != "index"} |
                {"start_s": round(rt, 4), "duration_s": round(r_duration, 4),
                 "ink_s": round(r_ink, 4),
                 "fill_s": round(r_duration - r_ink, 4)})
            paint_order.append(r["id"])
            rt += r_duration
        cx = sum(r["center"][0] for r in members) / len(members)
        out_groups.append({"id": f"g{gi}", "kind": g["kind"],
                           "lab": g["lab"],
                           "ink_boundary": g["ink_boundary"],
                           "regions": out_regions,
                           "start_s": round(t, 4),
                           "duration_s": round(g_duration, 4),
                           "ink_s": round(g_ink, 4),
                           "fill_s": round(g_duration - g_ink, 4),
                           "centroid_x": round(cx, 1),
                           "travel_px": round(travel, 1),
                           "travel_unrefined_px": round(unrefined, 1),
                           "travel_saved_px": round(unrefined - travel, 1)})
        travel_total += travel
        travel_unrefined_total += unrefined
        t += g_duration
        hand = list(order[-1]["center"])
    return {"format": WB_PAINT_FORMAT, "board": [WB_BOARD_W, WB_BOARD_H],
            "duration_s": round(duration_s, 4),
            "draw_s": round(draw_s, 4), "hold_s": round(hold_s, 4),
            "draw_percent": draw_percent, "ink_percent": ink_percent,
            "delta_e": delta_e, "groups": out_groups,
            "regions": len(norm), "paint_order": paint_order,
            "travel_px": round(travel_total, 1),
            "travel_unrefined_px": round(travel_unrefined_total, 1),
            "travel_saved_px": round(travel_unrefined_total - travel_total, 1)}


def whiteboard_paint_check(plan):
    """Gate over a paint plan (built or hand-written).

    Errors: a group painted before a group of an earlier kind
    (background/prop before character), a group mixing ink-boundary
    regions, a refined route longer than the input order, timing
    splits that do not add up, a region painted twice or never.
    Warnings: background groups not left-to-right, a group's colour
    spread wider than delta_e. Returns {"findings", "errors",
    "warnings", "ok"}; a finding is {"severity", "code", "message",
    "hint"}."""
    findings = []

    def _add(severity, code, message, hint):
        findings.append({"severity": severity, "code": code,
                         "message": message, "hint": hint})
    if not isinstance(plan, dict):
        _add("error", "bad-plan", "paint plan must be a dict",
             "build the plan with whiteboard_paint_plan")
        return {"findings": findings, "errors": 1, "warnings": 0,
                "ok": False}
    groups = plan.get("groups")
    if not isinstance(groups, list) or not groups:
        _add("error", "no-groups", "paint plan has no groups",
             "give the plan at least one region")
        return {"findings": findings, "errors": 1, "warnings": 0,
                "ok": False}
    rank = {"character": 0, "prop": 1, "background": 2}
    delta_e = plan.get("delta_e", WB_PAINT_DELTA_E)
    prev_rank, order_reported = -1, False
    seen_ids = []
    for g in groups:
        kind = g.get("kind")
        if kind not in rank:
            _add("error", "bad-kind",
                 f"group {g.get('id')!r} has unknown kind {kind!r}",
                 "kind must be character, prop or background")
            continue
        if rank[kind] < prev_rank and not order_reported:
            _add("error", "paint-order",
                 f"group {g.get('id')!r} ({kind}) is painted before an "
                 "earlier-kind group",
                 "paint characters first, then props, then background")
            order_reported = True
        prev_rank = max(prev_rank, rank[kind])
        members = g.get("regions") or []
        flags = {bool(r.get("ink_boundary")) for r in members}
        if len(flags) > 1:
            _add("error", "ink-split",
                 f"group {g.get('id')!r} mixes ink-boundary and open regions",
                 "split the group on its ink lines: one group per side of the ink")
        if g.get("travel_px", 0) > g.get("travel_unrefined_px", 0) + 1e-9:
            _add("error", "travel-not-refined",
                 f"group {g.get('id')!r} refined route "
                 f"({g.get('travel_px')} px) is longer than the input order "
                 f"({g.get('travel_unrefined_px')} px)",
                 "keep the shorter of the input order and the greedy walk")
        if abs((g.get("ink_s", 0) + g.get("fill_s", 0))
               - g.get("duration_s", 0)) > 0.01:
            _add("error", "timing-split",
                 f"group {g.get('id')!r} ink + fill does not equal its duration",
                 "ink_s + fill_s must equal duration_s")
        seen_ids.extend(r.get("id") for r in members)
        centroid = g.get("lab")
        if centroid:
            spread = max((_wb_lab_dist(r.get("lab", centroid), centroid)
                          for r in members if r.get("lab")), default=0.0)
            if spread > delta_e + 1e-9:
                _add("warning", "lab-spread",
                     f"group {g.get('id')!r} spans {spread:.1f} Lab units, "
                     f"wider than delta_e {delta_e}",
                     "split the group: one Lab cluster per group")
    bg = [g for g in groups if g.get("kind") == "background"]
    xs = [g.get("centroid_x") for g in bg]
    if xs != sorted(xs):
        _add("warning", "background-order",
             "background groups are not left-to-right",
             "paint background clusters left to right")
    if abs((plan.get("draw_s", 0) + plan.get("hold_s", 0))
           - plan.get("duration_s", 0)) > 0.01:
        _add("error", "timing-split",
             "draw + hold does not equal the plan duration",
             "draw_s + hold_s must equal duration_s")
    order = plan.get("paint_order") or []
    if sorted(order) != sorted(seen_ids) or len(order) != len(set(order)):
        _add("error", "region-coverage",
             "paint_order does not list every region exactly once",
             "list each region id once, in paint order")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"findings": findings, "errors": errors, "warnings": warnings,
            "ok": errors == 0}


def whiteboard_paint_frame(plan, t):
    """Board state at time t — a pure function of time. Returns {"t",
    "duration_s", "phase", "group", "region", "progress", "hand",
    "painted"}. Phase is "ink" (outlines), "fill" (colour), "hold"
    (hand lifted, board complete) or "done". During ink the hand
    travels from the previous region's centre to the current one;
    during fill it rests on the region."""
    duration = float(plan.get("duration_s") or 0)
    t = min(max(0.0, float(t)), duration)
    groups = plan.get("groups") or []
    painted = []
    if t >= duration - 1e-9:
        for g in groups:
            painted.extend(r["id"] for r in g.get("regions") or [])
        return {"t": t, "duration_s": duration, "phase": "done",
                "group": None, "region": None, "progress": 1.0,
                "hand": None, "painted": painted}
    draw_s = float(plan.get("draw_s") or duration)
    if t >= draw_s:
        for g in groups:
            painted.extend(r["id"] for r in g.get("regions") or [])
        return {"t": t, "duration_s": duration, "phase": "hold",
                "group": None, "region": None, "progress": 1.0,
                "hand": None, "painted": painted}
    prev_center = list(WB_PAINT_ENTRY)
    for g in groups:
        g_start = float(g.get("start_s") or 0)
        g_end = g_start + float(g.get("duration_s") or 0)
        members = g.get("regions") or []
        if t >= g_end:
            painted.extend(r["id"] for r in members)
            if members:
                prev_center = list(members[-1]["center"])
            continue
        if t < g_start:
            break
        for ri, r in enumerate(members):
            r_start = float(r.get("start_s") or 0)
            r_end = r_start + float(r.get("duration_s") or 0)
            if t < r_start:
                break
            if t >= r_end:
                painted.append(r["id"])
                prev_center = list(r["center"])
                continue
            progress = (t - r_start) / float(r.get("duration_s") or 1)
            ink_end = r_start + float(r.get("ink_s") or 0)
            if t < ink_end:
                phase = "ink"
                p = (t - r_start) / float(r.get("ink_s") or 1)
                start = members[ri - 1]["center"] if ri else prev_center
                hand = [start[0] + (r["center"][0] - start[0]) * p,
                        start[1] + (r["center"][1] - start[1]) * p]
            else:
                phase = "fill"
                hand = list(r["center"])
            return {"t": t, "duration_s": duration, "phase": phase,
                    "group": g.get("id"), "region": r["id"],
                    "progress": round(progress, 4),
                    "hand": [round(hand[0], 1), round(hand[1], 1)],
                    "painted": painted}
        break
    return {"t": t, "duration_s": duration, "phase": "hold",
            "group": None, "region": None, "progress": 1.0,
            "hand": None, "painted": painted}


def whiteboard_paint_text(plan):
    """One line per group: kind, regions, seconds, travel saved."""
    lines = []
    for g in plan["groups"]:
        lines.append(f"{g['id']} {g['kind']} — {len(g['regions'])} region(s), "
                     f"{g['duration_s']:.1f} s (ink {g['ink_s']:.1f} s, "
                     f"fill {g['fill_s']:.1f} s), travel "
                     f"{g['travel_px']:.0f} px "
                     f"(saved {g['travel_saved_px']:.0f} px)")
    lines.append(f"draw {plan['draw_s']:.1f} s + hold {plan['hold_s']:.1f} s = "
                 f"{plan['duration_s']:.1f} s; travel "
                 f"{plan['travel_px']:.0f} px "
                 f"(saved {plan['travel_saved_px']:.0f} px)")
    return "\n".join(lines)


def whiteboard_paint_report(plan):
    """JSON-able report: counts, timing, travel, and the gate result."""
    check = whiteboard_paint_check(plan)
    return {"format": plan.get("format", WB_PAINT_FORMAT),
            "board": plan.get("board", [WB_BOARD_W, WB_BOARD_H]),
            "regions": plan.get("regions", 0),
            "groups": len(plan.get("groups") or []),
            "duration_s": plan.get("duration_s"),
            "draw_s": plan.get("draw_s"), "hold_s": plan.get("hold_s"),
            "travel_px": plan.get("travel_px"),
            "travel_unrefined_px": plan.get("travel_unrefined_px"),
            "travel_saved_px": plan.get("travel_saved_px"),
            "paint_order": plan.get("paint_order"),
            "group_kinds": [g.get("kind") for g in plan.get("groups") or []],
            "check": check, "passed": check["ok"]}


def selftest():
    """Render the example board twice; assert determinism, ink in every doodle
    region, and the whitespace rule (ink coverage < 70%, > 1%). Also renders
    the pressure-taper proof (whiteboard_doodle_out/taper_board.png +
    taper_proof.json): a long horizontal stroke measured from the raster —
    thin at both ends, thick in the middle — plus a tapered-scenes board."""
    scenes = [
        {"kind": "bulb", "x": 250, "y": 220, "s": 1.0, "seed": 1},
        {"kind": "arrow", "x": 500, "y": 220, "s": 1.0, "accent": "blue", "seed": 2},
        {"kind": "stick", "x": 700, "y": 260, "s": 1.0, "seed": 3},
        {"kind": "bars", "x": 1000, "y": 300, "s": 1.0, "accent": "blue", "seed": 4},
        {"kind": "check", "x": 250, "y": 560, "s": 1.0, "accent": "green", "seed": 5},
        {"kind": "scale", "x": 550, "y": 540, "s": 0.9, "seed": 6},
        {"kind": "ladder", "x": 850, "y": 540, "s": 0.9, "seed": 7},
        {"kind": "heart", "x": 1100, "y": 560, "s": 1.0, "accent": "red", "seed": 8},
    ]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "whiteboard_doodle_board.png")
    cov1, h1 = render_board(scenes, out)
    cov2, h2 = render_board(scenes, out)
    checks = []
    checks.append(("deterministic: identical sha256 on re-render", h1 == h2, h1[:12]))
    checks.append(("ink coverage %.1f%% < 70%% (whitespace rule)" % (cov1 * 100), cov1 < 0.70, round(cov1, 4)))
    checks.append(("ink coverage > 1%% (board is not empty)", cov1 > 0.01, round(cov1, 4)))
    # ink present in every doodle's region
    arr = np.asarray(Image.open(out))
    regions = {"bulb": (150, 120, 350, 320), "arrow": (400, 200, 600, 240),
               "stick": (620, 150, 780, 400), "bars": (880, 180, 1120, 380),
               "check": (170, 480, 330, 620), "scale": (440, 440, 660, 640),
               "ladder": (760, 440, 940, 640), "heart": (1020, 480, 1180, 640)}
    for name, (x0, y0, x1, y1) in regions.items():
        region = arr[y0:y1, x0:x1].mean(axis=2)
        frac = float((region < 200).mean())
        checks.append((f"ink in {name} region ({frac:.3f})", frac > 0.005, round(frac, 4)))
    # accent colours present (blue arrow/bars, green check, red heart)
    px = arr.reshape(-1, 3).astype(int)
    blue = ((np.abs(px[:, 2] - 200) < 40) & (px[:, 0] < 100)).sum()
    green = ((np.abs(px[:, 1] - 160) < 40) & (px[:, 0] < 100)).sum()
    red = ((np.abs(px[:, 0] - 200) < 40) & (px[:, 2] < 100)).sum()
    checks.append(("blue accent pixels present", blue > 100, int(blue)))
    checks.append(("green accent pixels present", green > 100, int(green)))
    checks.append(("red accent pixels present", red > 50, int(red)))
    # pressure taper proof: one long horizontal stroke, measured from the raster
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "whiteboard_doodle_out")
    os.makedirs(out_dir, exist_ok=True)
    taper_img = Image.new("RGB", (1280, 720), WHITE)
    td = ImageDraw.Draw(taper_img)
    widths = draw_tapered_stroke(td, [(140.0, 360.0), (1140.0, 360.0)], BLACK,
                                  w_min=2, w_max=9, taper_frac=0.25, seed=7, jitter=0.0)
    taper_path = os.path.join(out_dir, "taper_board.png")
    taper_img.save(taper_path)
    tdigest = hashlib.sha256(open(taper_path, "rb").read()).hexdigest()
    tarr = np.asarray(taper_img).mean(axis=2)

    def _col_height(x):
        return int((tarr[:, x] < 200).sum())

    heights = {"x190_t0.05": _col_height(190), "x640_t0.50": _col_height(640),
               "x1090_t0.95": _col_height(1090)}
    checks.append(("taper: mid column height %d >= 8" % heights["x640_t0.50"],
                   heights["x640_t0.50"] >= 8, heights))
    checks.append(("taper: end columns <= 4",
                   heights["x190_t0.05"] <= 4 and heights["x1090_t0.95"] <= 4, heights))
    checks.append(("taper: mid wider than ends by >= 3",
                   heights["x640_t0.50"] - max(heights["x190_t0.05"], heights["x1090_t0.95"]) >= 3,
                   heights))
    checks.append(("taper: endpoint widths are w_min",
                   widths[0] == 2.0 and widths[-1] == 2.0, widths))
    # tapered scenes through render_board: determinism + sane ink
    taper_scenes = [
        {"kind": "arrow", "x": 640, "y": 200, "s": 5.0, "seed": 11, "taper": True},
        {"kind": "check", "x": 640, "y": 500, "s": 2.0, "seed": 12, "taper": True, "accent": "green"},
    ]
    taper_board = os.path.join(out_dir, "taper_scenes_board.png")
    tcov1, th1 = render_board(taper_scenes, taper_board)
    tcov2, th2 = render_board(taper_scenes, taper_board)
    checks.append(("tapered board deterministic", th1 == th2, th1[:12]))
    checks.append(("tapered board ink %.1f%% in (1%%, 70%%)" % (tcov1 * 100),
                   0.01 < tcov1 < 0.70, round(tcov1, 4)))
    proof = {"format": "living-pen-whiteboard-taper-proof/1",
             "stroke": {"from": [140, 360], "to": [1140, 360],
                        "w_min": 2, "w_max": 9, "taper_frac": 0.25, "seed": 7, "jitter": 0.0},
             "column_heights_px": heights,
             "endpoint_widths": widths,
             "taper_board_png": "taper_board.png", "taper_board_sha256": tdigest,
             "taper_scenes_board_png": "taper_scenes_board.png",
             "taper_scenes_board_sha256": th1,
             "taper_scenes_ink_coverage": round(tcov1, 4)}
    with open(os.path.join(out_dir, "taper_proof.json"), "w") as f:
        json.dump(proof, f, indent=2)
    # JSON-ops proof: two crossing lines (supply meets demand at E) —
    # the good board's label sits exactly on the intersection, the bad
    # board's labels sit 25 px (warn) and ~131 px (error) off the line.
    good_steps = [
        {"title": "Supply meets demand", "say": "The curves cross at E.",
         "ops": [
             {"op": "line", "id": "supply", "from": [200, 700], "to": [1400, 200]},
             {"op": "line", "id": "demand", "from": [200, 200], "to": [1400, 700]},
             {"op": "write", "id": "label-e", "text": "E", "at": [812, 428], "size": 36,
              "anchor": {"target": "supply", "point": [800, 450]}},
         ]},
    ]
    bad_steps = [
        {"title": "Supply meets demand", "say": "The curves cross at E.",
         "ops": [
             {"op": "line", "id": "supply", "from": [200, 700], "to": [1400, 200]},
             {"op": "line", "id": "demand", "from": [200, 200], "to": [1400, 700]},
             {"op": "write", "id": "label-near", "text": "E?", "at": [820, 450], "size": 36,
              "anchor": {"target": "supply", "point": [810, 473]}},
             {"op": "write", "id": "label-far", "text": "E!", "at": [912, 528], "size": 36,
              "anchor": {"target": "supply", "point": [900, 550]}},
         ]},
    ]
    good_plan = wb_ops_parse(good_steps)
    bad_plan = wb_ops_parse(bad_steps)
    good_check = wb_ops_check(good_plan)
    bad_check = wb_ops_check(bad_plan)
    checks.append(("ops: good board passes the figure gate", good_check["passed"]
                   and good_check["findings"] == [], good_check["findings"]))
    bad_kinds = [(f["severity"], f["kind"]) for f in bad_check["findings"]]
    checks.append(("ops: bad board 1 error + 1 warning",
                   bad_kinds == [("warning", "label-off-figure"), ("error", "label-off-figure")]
                   or sorted(bad_kinds) == sorted([("warning", "label-off-figure"),
                                                   ("error", "label-off-figure")]),
                   bad_kinds))
    far = [f for f in bad_check["findings"] if f["op_id"] == "label-far"][0]
    checks.append(("ops: far label distance %.1f px > 35" % far["distance_px"],
                   far["distance_px"] > WB_LABEL_FAIL_PX, far["distance_px"]))
    frame0 = wb_ops_frame(good_plan, 0.0)
    frame_end = wb_ops_frame(good_plan, good_plan["duration_s"])
    checks.append(("ops: frame at t=0 draws nothing", frame0["drawn"] == [], len(frame0["drawn"])))
    checks.append(("ops: frame at end draws all 3 ops",
                   len(frame_end["drawn"]) == 3 and frame_end["visible"] == ["supply", "demand", "label-e"],
                   frame_end["visible"]))
    checks.append(("ops: frame is a pure function of t",
                   wb_ops_frame(good_plan, 1.0) == wb_ops_frame(good_plan, 1.0), True))
    good_png = os.path.join(out_dir, "ops_good.png")
    bad_png = os.path.join(out_dir, "ops_bad.png")
    gcov1, gh1 = render_ops_board(good_plan, good_png)
    gcov2, gh2 = render_ops_board(good_plan, good_png)
    bcov, bh = render_ops_board(bad_plan, bad_png)
    checks.append(("ops: good board deterministic", gh1 == gh2, gh1[:12]))
    checks.append(("ops: good board ink %.1f%% in (1%%, 70%%)" % (gcov1 * 100),
                   0.01 < gcov1 < 0.70, round(gcov1, 4)))
    checks.append(("ops: bad board renders (ink %.1f%%)" % (bcov * 100),
                   0.01 < bcov < 0.70, round(bcov, 4)))
    ops_report = {"format": WB_OPS_FORMAT,
                  "good": {"duration_s": round(good_plan["duration_s"], 2),
                           "check": good_check, "png": "ops_good.png",
                           "png_sha256": gh1, "ink_coverage": round(gcov1, 4)},
                  "bad": {"duration_s": round(bad_plan["duration_s"], 2),
                          "check": bad_check, "png": "ops_bad.png",
                          "png_sha256": bh, "ink_coverage": round(bcov, 4)}}
    with open(os.path.join(out_dir, "ops_report.json"), "w") as f:
        json.dump(ops_report, f, indent=2)
    failed = 0
    for name, ok, detail in checks:
        print(("  PASS " if ok else "  FAIL ") + name + " — " + str(detail))
        failed += 0 if ok else 1
    print("whiteboard_doodle self-test: %d/%d passed (board %s)" % (len(checks) - failed, len(checks), out))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(selftest())
