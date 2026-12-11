"""Living Pen -- film_wireframe_reveal: the wireframe-reveal cluster.

Extracted from film_pipeline.py 2026-12-09 (dev-10min run 2 of the new
cycle): a deterministic wireframe-draws-itself interface reveal -- the
reveal plan, the source-intake plan, the frame draw, the frame hash
and the MP4 render. The small shared helpers the cluster needs travel
with it through the film_word_timeline import: the JSON-number guard,
the reading font (for element labels and the UI REVEAL caption), the
frame-hash helper and the reel-output guard. film_pipeline re-exports
everything here, so ``from film_pipeline import wireframe_reveal_plan``
style imports keep working.
"""

from __future__ import annotations

from film_word_timeline import (_frame_sha256, _reading_font_for,
                                _scene_json_number,
                                _validate_reel_output)

__all__ = [
    "wireframe_reveal_plan",
    "reveal_source_plan",
    "draw_wireframe_reveal_frame",
    "wireframe_reveal_frame_hash",
    "render_wireframe_reveal",
]

def wireframe_reveal_plan(elements, fps=60, width=1920, height=1080,
                          draw_seconds=3.0, land_seconds=2.0,
                          hold_seconds=3.0):
    """Plan a deterministic wireframe-draws-itself interface reveal.

    Model only, original code: each element outline draws on in a
    declared order, its glass piece lands only after that outline
    completes, and the finished interface holds at the end so the
    viewer can read it. Frame counts are exact at the declared fps.
    Elements carry their geometry plus an optional label, a dense
    glass fill in the element's own colour, and a kind: "panel"
    holds still, "button" takes a light sweep across it in the
    hold, and "progress" fills left to right in the hold. The plan
    keeps the full element list and a fingerprint over it, so a
    renderer can recompute the plan from its inputs and refuse a
    tampered one. Plan only; nothing is rendered here.
    """
    import hashlib
    import json

    if fps not in (24, 25, 30, 60):
        raise ValueError("fps must be 24/25/30/60")
    if width <= 0 or height <= 0 or width % 2 or height % 2:
        raise ValueError("width/height must be positive even numbers")
    if draw_seconds <= 0 or land_seconds <= 0:
        raise ValueError("draw/land seconds must be positive")
    if hold_seconds < 1.0:
        raise ValueError("finished interface must hold at least 1s")
    if not elements:
        raise ValueError("at least one element is required")
    default_fills = [(232, 236, 244), (255, 176, 92),
                     (120, 180, 220), (150, 220, 170),
                     (230, 150, 190)]
    rows, seen = [], set()
    n = len(elements)
    for i, e in enumerate(elements):
        if not isinstance(e, dict):
            raise ValueError("elements must be dicts")
        eid = str(e.get("id", "")).strip()
        if not eid or eid in seen:
            raise ValueError("element ids must be unique and non-empty")
        seen.add(eid)
        x, y = float(e.get("x", -1)), float(e.get("y", -1))
        w, h = float(e.get("w", 0)), float(e.get("h", 0))
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > width or y + h > height:
            raise ValueError(f"element {eid} must lie inside the frame")
        label = str(e.get("label", "") or "")
        kind = str(e.get("kind", "panel") or "panel")
        if kind not in ("panel", "button", "progress"):
            raise ValueError(
                f"element {eid} kind must be panel/button/progress")
        fill = e.get("fill", default_fills[i % len(default_fills)])
        try:
            fill = tuple(int(c) for c in fill)
        except (TypeError, ValueError):
            raise ValueError(f"element {eid} fill must be three ints")
        if len(fill) != 3 or any(not 0 <= c <= 255 for c in fill):
            raise ValueError(
                f"element {eid} fill must be three ints 0..255")
        draw_start = draw_seconds * i / n
        draw_end = draw_seconds * (i + 1) / n
        land_start = draw_seconds + land_seconds * i / n
        land_end = draw_seconds + land_seconds * (i + 1) / n
        rows.append({"id": eid, "x": x, "y": y, "w": w, "h": h,
                     "label": label, "kind": kind,
                     "fill": list(fill),
                     "draw_start": round(draw_start, 3),
                     "draw_end": round(draw_end, 3),
                     "land_start": round(land_start, 3),
                     "land_end": round(land_end, 3)})
    total = draw_seconds + land_seconds + hold_seconds
    fingerprint = hashlib.sha256(json.dumps(
        {"elements": rows, "fps": fps, "width": width,
         "height": height, "draw_seconds": draw_seconds,
         "land_seconds": land_seconds, "hold_seconds": hold_seconds},
        sort_keys=True).encode("utf-8")).hexdigest()
    return {"ok": True, "elements": rows, "fps": fps,
            "width": width, "height": height,
            "draw_seconds": draw_seconds,
            "land_seconds": land_seconds,
            "hold_seconds": hold_seconds,
            "hold_start": round(draw_seconds + land_seconds, 3),
            "total_seconds": round(total, 3),
            "total_frames": int(round(total * fps)),
            "fingerprint": fingerprint,
            "deterministic": True, "local_only": True,
            "paid_routes": False}


def reveal_source_plan(source_kind, local_path, rebuilt_as_html=False):
    """Plan the source intake for a wireframe reveal.

    Model only, original code: a design frame or a screenshot is a
    local file; a screenshot is first rebuilt as editable HTML so
    the reveal draws real elements, never a flat picture. Remote
    sources are rejected. Plan only.
    """
    if source_kind not in ("design_frame", "screenshot", "html_spec"):
        raise ValueError("source_kind must be design_frame/screenshot/html_spec")
    path = str(local_path or "").strip()
    if not path or path.startswith(("http://", "https://")):
        raise ValueError("source must be a local file")
    if source_kind == "screenshot" and not rebuilt_as_html:
        raise ValueError("screenshot must be rebuilt as HTML first")
    return {"ok": True, "source_kind": source_kind, "local_path": path,
            "rebuilt_as_html": bool(rebuilt_as_html or source_kind == "html_spec"),
            "editable_elements": True, "local_only": True,
            "paid_routes": False}

def draw_wireframe_reveal_frame(plan, t):
    """One frame of a wireframe-draws-itself interface reveal at time ``t``.

    willphan ui-wireframe-reveal model (MIT, studied 2026-12-07),
    Pen-original local PIL render -- no Chrome, no Figma, no
    network. The ground is darker than the UI in its own colours
    and the finished UI lies on it in a thin metal frame with a
    soft, close, faint shadow. Each element draws in declared
    order: its outline reveals along the perimeter, its label
    shows as dashes until the glass lands, then the dense glass
    piece -- in the element's own fill colour -- rises from a
    hover offset with an ease-out and melts into the finished UI.
    In the hold the finished UI stays alive: a "progress" element
    fills left to right, a "button" takes one light sweep across
    it, and a gold progress line rides the bottom of the frame.
    A pure function of ``(plan, t)`` -- the same ``t`` always
    draws the same frame.
    """
    from PIL import Image, ImageDraw, ImageFilter

    if not isinstance(plan, dict) or not plan.get("ok") \
            or "fingerprint" not in plan:
        raise ValueError("wireframe reveal plan must be an ok plan")
    if not _scene_json_number(t) or not 0.0 <= float(t) \
            <= plan["total_seconds"]:
        raise ValueError("t must be within the reveal duration")
    t = float(t)
    width, height = plan["width"], plan["height"]
    total = plan["total_seconds"]
    hold_start = plan["hold_start"]
    ground = (14, 18, 26)
    wire = (200, 210, 225)
    dim = (120, 128, 145)
    gold = (255, 176, 92)
    frame = Image.new("RGBA", (width, height), ground + (255,))
    # The finished UI lies on the ground in a thin metal frame
    # with a soft, close, faint shadow (willphan rule).
    xs = [e["x"] for e in plan["elements"]]
    ys = [e["y"] for e in plan["elements"]]
    xe = [e["x"] + e["w"] for e in plan["elements"]]
    ye = [e["y"] + e["h"] for e in plan["elements"]]
    pad = max(10, round(min(width, height) * 0.02))
    box = [min(xs) - pad, min(ys) - pad, max(xe) + pad, max(ye) + pad]
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    # Outline only: a filled plate would darken the ground
    # inside the frame, under every element. The shadow is a
    # soft halo hugging the frame's edge, close and faint.
    ImageDraw.Draw(shadow).rounded_rectangle(
        [box[0] + 6, box[1] + 8, box[2] + 6, box[3] + 8],
        radius=18, outline=(0, 0, 0, 90), width=14)
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    frame = Image.alpha_composite(frame, shadow)
    draw = ImageDraw.Draw(frame, "RGBA")
    draw.rounded_rectangle(box, radius=18,
                           outline=(150, 158, 175), width=2)

    def _clamp01(v):
        return 0.0 if v < 0.0 else 1.0 if v > 1.0 else v

    def _ease_out_cubic(p):
        return 1.0 - (1.0 - p) ** 3

    def _outline_segments(x, y, w, h, p):
        # Perimeter path, clockwise from the top-left corner.
        per = 2.0 * (w + h)
        target = p * per
        pts = [(x, y), (x + w, y), (x + w, y + h),
               (x, y + h), (x, y)]
        segs, remaining = [], target
        for a, b in zip(pts, pts[1:]):
            if remaining <= 0:
                break
            seg_len = abs(b[0] - a[0]) + abs(b[1] - a[1])
            take = min(seg_len, remaining)
            f = take / seg_len
            end = (a[0] + (b[0] - a[0]) * f,
                   a[1] + (b[1] - a[1]) * f)
            segs.append((a, end))
            remaining -= take
        return segs

    def _contrast(fill):
        lum = 0.299 * fill[0] + 0.587 * fill[1] + 0.114 * fill[2]
        return (20, 24, 32) if lum > 140 else (245, 245, 240)

    for e in plan["elements"]:
        x, y, w, h = e["x"], e["y"], e["w"], e["h"]
        fill = tuple(e["fill"])
        radius = max(6, round(min(w, h) * 0.08))
        lw = max(2, round(min(w, h) * 0.02))
        p_draw = _clamp01((t - e["draw_start"])
                          / (e["draw_end"] - e["draw_start"]))
        if p_draw > 0:
            for a, b in _outline_segments(x, y, w, h, p_draw):
                draw.line([a, b], fill=wire, width=lw)
        p_land = _clamp01((t - e["land_start"])
                          / (e["land_end"] - e["land_start"]))
        label = e["label"]
        if label and p_draw >= 1.0 and p_land <= 0.0:
            # The words as dashes, until the glass lands.
            n_dash = len(label)
            dash_w = max(3, min(8, int((w - 16) / max(1, n_dash)) - 4))
            step = dash_w + 4
            dx = x + 8
            dy = y + h / 2
            for _ in range(n_dash):
                draw.line([(dx, dy), (dx + dash_w, dy)],
                          fill=dim, width=3)
                dx += step
        if p_land > 0:
            # Dense glass in the piece's own colour, rising
            # from a hover offset with an ease-out and melting
            # into the page. PIL's ImageDraw does not
            # alpha-blend on an RGBA image, so the landing
            # glass goes on its own layer and is composited in.
            ease = _ease_out_cubic(p_land)
            hover = max(10, round(h * 0.22)) * (1.0 - ease)
            layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            ImageDraw.Draw(layer).rounded_rectangle(
                [x, y - hover, x + w, y + h - hover],
                radius=radius, fill=fill + (round(255 * ease),))
            frame = Image.alpha_composite(frame, layer)
            draw = ImageDraw.Draw(frame, "RGBA")
        if p_land >= 1.0 and label:
            size = max(12, round(h * 0.30))
            font = _reading_font_for(label, size, bold=True)
            while size > 10 and draw.textlength(label, font=font) \
                    > w - 16:
                size -= 2
                font = _reading_font_for(label, size, bold=True)
            draw.text((x + w / 2, y + h / 2), label, font=font,
                      fill=_contrast(fill), anchor="mm")
        if t >= hold_start:
            if e["kind"] == "progress":
                frac = _clamp01((t - hold_start)
                                / plan["hold_seconds"])
                if frac > 0:
                    inset = max(4, round(min(w, h) * 0.12))
                    draw.rounded_rectangle(
                        [x + inset, y + inset,
                         x + inset + frac * (w - 2 * inset),
                         y + h - inset],
                        radius=max(3, inset // 2), fill=gold)
            elif e["kind"] == "button":
                sweep = _clamp01((t - hold_start)
                                 / plan["hold_seconds"])
                bx = x - 30 + sweep * (w + 60)
                layer = Image.new("RGBA", (width, height),
                                  (0, 0, 0, 0))
                ImageDraw.Draw(layer).rectangle(
                    [bx, y, bx + 24, y + h],
                    fill=(255, 255, 255, 110))
                mask = Image.new("L", (width, height), 0)
                ImageDraw.Draw(mask).rounded_rectangle(
                    [x, y, x + w, y + h], radius=radius, fill=255)
                r, g, b, a = layer.split()
                a = Image.composite(
                    a, Image.new("L", (width, height), 0), mask)
                layer.putalpha(a)
                frame = Image.alpha_composite(frame, layer)
                draw = ImageDraw.Draw(frame, "RGBA")
    # Clip progress line along the bottom of the frame.
    margin = max(18, round(width * 0.04))
    bar_y = height - max(14, round(height * 0.02))
    draw.rectangle([margin, bar_y, width - margin, bar_y + 6],
                   fill=(90, 95, 110))
    fill_w = (width - 2 * margin) * (t / total)
    if fill_w > 0:
        draw.rectangle([margin, bar_y, margin + fill_w, bar_y + 6],
                       fill=gold)
    caption_font = _reading_font_for("UI REVEAL", max(12, round(width * 0.022)),
                                     bold=True)
    draw.text((margin, bar_y - max(20, round(width * 0.03))),
              "UI REVEAL", font=caption_font, fill=dim)
    return frame.convert("RGB")


def wireframe_reveal_frame_hash(plan, t):
    """SHA-256 of one wireframe-reveal frame's raw pixels."""
    return _frame_sha256(draw_wireframe_reveal_frame(plan, t))


def render_wireframe_reveal(plan, out_dir,
                            filename="wireframe_reveal.mp4",
                            overwrite=False):
    """Render a wireframe-draws-itself interface reveal to MP4.

    The render is refused unless the plan is ``ok`` and a fresh
    recomputation from its inputs reproduces its fingerprint.
    Before encoding, the mid-time frame hash is computed twice
    and compared, proving the render path is deterministic.
    Frames stream to a local ffmpeg (libx264, yuv420p, 4 Mbps,
    faststart, no audio). Returns a JSON-serialisable report.
    Refuses to overwrite an existing MP4 unless
    ``overwrite=True``.
    """
    import hashlib
    import os
    import shutil
    import subprocess

    import numpy as np

    if not isinstance(plan, dict) or not plan.get("ok") \
            or "fingerprint" not in plan:
        errors = plan.get("errors") \
            if isinstance(plan, dict) \
            else ["wireframe reveal plan must be a dict"]
        raise ValueError("wireframe reveal plan not ok: "
                         + "; ".join(errors))
    expect = wireframe_reveal_plan(
        plan["elements"], fps=plan["fps"], width=plan["width"],
        height=plan["height"], draw_seconds=plan["draw_seconds"],
        land_seconds=plan["land_seconds"],
        hold_seconds=plan["hold_seconds"])
    if not expect["ok"] or expect["fingerprint"] \
            != plan["fingerprint"]:
        raise ValueError(
            "wireframe reveal plan fingerprint mismatch: "
            "the embedded inputs do not match the plan")
    if expect["elements"] != plan["elements"]:
        raise ValueError(
            "wireframe reveal plan elements mismatch: "
            "the embedded element list does not match the plan")
    _validate_reel_output(out_dir, filename)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH")

    width = plan["width"]
    height = plan["height"]
    fps = plan["fps"]
    duration = plan["total_seconds"]
    total_frames = int(round(duration * fps))
    out_mp4 = os.path.join(out_dir, filename)
    if os.path.exists(out_mp4) and not overwrite:
        raise ValueError(str(out_mp4) + " exists; pass overwrite=True")
    os.makedirs(out_dir, exist_ok=True)

    def _draw(t):
        arr = np.asarray(draw_wireframe_reveal_frame(plan, t))
        if arr.shape != (height, width, 3) \
                or arr.dtype != np.uint8:
            raise ValueError(
                "draw_wireframe_reveal_frame must return a uint8 "
                "array of shape (" + str(height) + ", " + str(width)
                + ", 3), got shape " + str(arr.shape)
                + " dtype " + str(arr.dtype))
        return arr

    mid = duration / 2
    # The hash helper is the determinism proof, as in every other
    # renderer in this module: the same frame drawn twice must hash
    # the same, so a drifting draw is caught here instead of in the
    # encoded bytes.
    deterministic = (wireframe_reveal_frame_hash(plan, mid)
                     == wireframe_reveal_frame_hash(plan, mid))
    # One encoder thread: libx264's threaded lookahead /
    # rate-control decisions vary with thread scheduling on a
    # shared-CPU machine, so a multi-threaded encode of the
    # same frames can land on different bytes run to run.
    # The Pen promises same input = same bytes, so every
    # render in this module encodes single-threaded.
    cmd = [ffmpeg, "-y", "-v", "error", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", str(width) + "x" + str(height),
           "-r", str(fps), "-i", "-", "-an",
           "-threads", "1",
           "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-b:v", "4000k", "-maxrate", "8000k",
           "-bufsize", "8000k",
           "-movflags", "+faststart", out_mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    try:
        for frame_i in range(total_frames):
            t = frame_i / fps
            proc.stdin.write(_draw(t).tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read()
        if proc.wait() != 0:
            raise RuntimeError(
                "ffmpeg failed: " + stderr.decode(
                    "utf-8", "replace").strip()[-500:])
    except BaseException:
        if proc.poll() is None:
            proc.kill()
        if os.path.exists(out_mp4):
            os.remove(out_mp4)
        raise

    digest = hashlib.sha256()
    with open(out_mp4, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return {"ok": True, "out_mp4": str(out_mp4),
            "sha256": digest.hexdigest(),
            "bytes": os.path.getsize(out_mp4),
            "frames": total_frames,
            "duration": float(duration), "fps": fps,
            "width": width, "height": height,
            "element_count": len(plan["elements"]),
            "deterministic": bool(deterministic),
            "fingerprint": plan["fingerprint"],
            "local_only": True, "paid_routes": False,
            "network_routes": False}
