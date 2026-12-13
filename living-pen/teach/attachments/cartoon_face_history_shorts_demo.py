#!/usr/bin/env python3
"""Original demo for the cartoon-face history shorts lesson.

A small parametric 2.5D cartoon-face builder, written from scratch for the
Living Pen teaching program. It does NOT reuse the source engine's code: it
re-implements the distilled ideas in its own way -- a face defined by one
size unit, eyes and a mouth placed from that unit, and an expression table
that reshapes the eyes and mouth.

It draws a contact sheet of seven expressions with PIL and saves it as a PNG
next to this script. Usage: python3 cartoon_face_history_shorts_demo.py
"""
import math
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cartoon_face_history_shorts_demo.png")

# --- palette (own choices) -------------------------------------------------
SKIN = (245, 205, 160, 255)
SKIN_SHADE = (228, 178, 128, 255)
WHITE = (252, 252, 250, 255)
INK = (18, 16, 16, 255)
PUPIL = (14, 12, 12, 255)
TONGUE = (232, 110, 108, 255)
MOUTH_DARK = (22, 18, 20, 255)
PARCHMENT = (244, 232, 205, 255)
LABEL_INK = (60, 45, 30, 255)


def face_geometry(cx, cy, r):
    """Return landmark positions derived from a single size unit r.

    The head is about 3.4r wide and 4.2r tall. Eyes sit a little above the
    centre line, the mouth a little below it; every feature scales with r,
    so the same face works at any size.
    """
    left_eye = (cx - int(0.95 * r), cy - int(0.55 * r))
    right_eye = (cx + int(0.95 * r), cy - int(0.55 * r))
    mouth = (cx, cy + int(1.05 * r))
    return {"left_eye": left_eye, "right_eye": right_eye, "mouth": mouth}


def draw_eye(draw, cx, cy, r, mood, side, look=(0.0, 0.0)):
    """Draw one eye. Shape changes with mood; pupils shift with the look."""
    ew, eh = int(0.62 * r), int(0.68 * r)
    if mood in ("panic", "worried"):
        # Tall eye, outer edge lifted: build it from a sampled outline so the
        # tilt is part of the shape, not a pasted rectangle.
        pts = []
        for deg in range(0, 360, 10):
            a = math.radians(deg)
            px = math.cos(a) * ew * 1.05
            py = math.sin(a) * eh * 1.18
            if py < 0:
                lean = (-0.20 if side == "left" else 0.20) * (px / max(1, ew))
                py = py * (1.0 - lean)
            pts.append((cx + px, cy + py))
        draw.polygon(pts, fill=WHITE)
        draw.line(pts + [pts[0]], fill=INK, width=3, joint="curve")
    elif mood == "angry":
        # Flat, slanted top edge: clip the top of the outline along a slope.
        pts = []
        for deg in range(0, 360, 10):
            a = math.radians(deg)
            px = math.cos(a) * ew
            py = math.sin(a) * eh
            top = -eh * 0.30 + ((0.42 if side == "left" else -0.42) * px)
            if py < top:
                py = top
            pts.append((cx + px, cy + py))
        draw.polygon(pts, fill=WHITE)
        draw.line(pts + [pts[0]], fill=INK, width=3, joint="curve")
    elif mood == "deadpan":
        # Half-open eye: flat top, rounded bottom.
        pts = []
        for deg in range(0, 360, 10):
            a = math.radians(deg)
            px = math.cos(a) * ew
            py = math.sin(a) * eh * 0.95
            if py < -eh * 0.12:
                py = -eh * 0.12
            pts.append((cx + px, cy + py))
        draw.polygon(pts, fill=WHITE)
        draw.line(pts + [pts[0]], fill=INK, width=3, joint="curve")
    else:
        # Round / bright eye; smug makes one eye slightly larger.
        scale = 1.0
        if mood == "smug":
            scale = 0.94 if side == "left" else 1.06
        draw.ellipse([cx - ew * scale, cy - eh * scale,
                      cx + ew * scale, cy + eh * scale],
                     fill=WHITE, outline=INK, width=3)
    pr = max(3, int(0.26 * r))
    px = int(cx + look[0] * ew * 0.35)
    py = int(cy + look[1] * eh * 0.35)
    draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=PUPIL)


def draw_mouth(draw, cx, cy, r, mood, mouth_open=0.0):
    """Draw the mouth for one mood. speaking uses mouth_open 0..1."""
    mw = int(0.85 * r)
    if mood == "speaking":
        mh = max(8, int(r * (0.55 + 0.95 * mouth_open)))
        draw.rounded_rectangle([cx - mw, cy - int(mh * 0.7),
                                cx + mw, cy + int(mh * 0.8)],
                               radius=int(mh * 0.6), fill=MOUTH_DARK,
                               outline=INK, width=3)
        # Two top teeth, then a tongue crescent at the bottom.
        tw, th = int(mw * 0.55), max(4, int(mh * 0.4))
        draw.rectangle([cx - tw, cy - int(mh * 0.7),
                        cx + tw, cy - int(mh * 0.7) + th],
                       fill=WHITE, outline=INK, width=2)
        draw.line([(cx, cy - int(mh * 0.7)), (cx, cy - int(mh * 0.7) + th)],
                  fill=INK, width=2)
        draw.chord([cx - int(mw * 0.55), cy + int(mh * 0.1),
                    cx + int(mw * 0.55), cy + int(mh * 0.85)],
                   start=180, end=360, fill=TONGUE, outline=INK, width=2)
    elif mood in ("laugh", "smug"):
        mh = int(r * (1.15 if mood == "laugh" else 0.9))
        pts = [(cx - mw, cy - int(mh * 0.25)), (cx, cy - int(mh * 0.05)),
               (cx + mw, cy - int(mh * 0.3)),
               (cx + int(mw * 0.85), cy + int(mh * 0.5)),
               (cx + int(mw * 0.3), cy + int(mh * 0.9)),
               (cx - int(mw * 0.3), cy + int(mh * 0.9)),
               (cx - int(mw * 0.85), cy + int(mh * 0.5))]
        draw.polygon(pts, fill=MOUTH_DARK)
        draw.line(pts + [pts[0]], fill=INK, width=3, joint="curve")
        draw.chord([cx - int(mw * 0.45), cy + int(mh * 0.3),
                    cx + int(mw * 0.5), cy + int(mh * 0.95)],
                   start=180, end=360, fill=TONGUE, outline=INK, width=2)
    elif mood in ("panic", "worried"):
        # Upside-down arch: flat at the bottom, curved at the top, with two
        # square front teeth hanging from the top edge.
        mh = int(r * (1.1 if mood == "panic" else 0.9))
        pts = [(cx - mw, cy + int(mh * 0.6)),
               (cx - int(mw * 0.9), cy - int(mh * 0.3)),
               (cx - int(mw * 0.45), cy - int(mh * 0.7)),
               (cx + int(mw * 0.45), cy - int(mh * 0.7)),
               (cx + int(mw * 0.9), cy - int(mh * 0.3)),
               (cx + mw, cy + int(mh * 0.6))]
        draw.polygon(pts, fill=MOUTH_DARK)
        draw.line(pts + [pts[0]], fill=INK, width=3, joint="curve")
        tw, th = int(mw * 0.45), max(5, int(mh * 0.45))
        draw.rectangle([cx - tw, cy - int(mh * 0.68),
                        cx + tw, cy - int(mh * 0.68) + th],
                       fill=WHITE, outline=INK, width=2)
        draw.line([(cx, cy - int(mh * 0.68)), (cx, cy - int(mh * 0.68) + th)],
                  fill=INK, width=2)
        draw.chord([cx - int(mw * 0.45), cy + int(mh * 0.2),
                    cx + int(mw * 0.45), cy + int(mh * 0.7)],
                   start=180, end=360, fill=TONGUE, outline=INK, width=2)
    elif mood == "angry":
        mh = int(r * 0.8)
        draw.rounded_rectangle([cx - mw, cy - int(mh * 0.5),
                                cx + mw, cy + int(mh * 0.5)],
                               radius=8, fill=WHITE, outline=INK, width=3)
        draw.line([(cx - mw, cy), (cx + mw, cy)], fill=INK, width=2)
        for gx in (-mw // 2, 0, mw // 2):
            draw.line([(cx + gx, cy - int(mh * 0.5)),
                       (cx + gx, cy + int(mh * 0.5))], fill=INK, width=2)
    else:  # neutral / deadpan: a plain flat line
        draw.line([(cx - int(mw * 0.65), cy), (cx + int(mw * 0.65), cy)],
                  fill=INK, width=4)


def draw_face(draw, cx, cy, r, mood, mouth_open=0.0, blink=False):
    """Draw one whole head: shaded oval, two eyes, one mouth, no patches."""
    # Head with a simple shaded rim (darker edge, lighter centre).
    draw.ellipse([cx - int(1.7 * r), cy - int(2.1 * r),
                  cx + int(1.7 * r), cy + int(2.1 * r)],
                 fill=SKIN_SHADE, outline=INK, width=3)
    draw.ellipse([cx - int(1.55 * r), cy - int(1.95 * r),
                  cx + int(1.55 * r), cy + int(1.95 * r)], fill=SKIN)
    geom = face_geometry(cx, cy, r)
    if blink:
        for ex, ey in (geom["left_eye"], geom["right_eye"]):
            draw.arc([ex - int(0.6 * r), ey - int(0.3 * r),
                      ex + int(0.6 * r), ey + int(0.3 * r)],
                     start=10, end=170, fill=INK, width=4)
    else:
        draw_eye(draw, *geom["left_eye"], r, mood, "left")
        draw_eye(draw, *geom["right_eye"], r, mood, "right")
    draw_mouth(draw, *geom["mouth"], r, mood, mouth_open=mouth_open)


def main():
    expressions = ["neutral", "laugh", "smug", "panic",
                   "worried", "angry", "speaking"]
    cell_w, cell_h = 320, 400
    cols, rows = 4, 2
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), PARCHMENT)
    draw = ImageDraw.Draw(sheet)
    r = 52
    for i, mood in enumerate(expressions):
        col, row = i % cols, i // cols
        cx = col * cell_w + cell_w // 2
        cy = row * cell_h + cell_h // 2 - 20
        open_amt = 0.7 if mood == "speaking" else 0.0
        draw_face(draw, cx, cy, r, mood, mouth_open=open_amt)
        label = mood + (" (open 0.7)" if mood == "speaking" else "")
        tw = draw.textlength(label)
        draw.text((cx - tw / 2, row * cell_h + cell_h - 42),
                  label, fill=LABEL_INK)
    sheet.convert("RGB").save(OUT)
    print(f"expressions: {len(expressions)}")
    print(f"faces: {', '.join(expressions)}")
    print(f"size: {sheet.width}x{sheet.height}")
    print(f"saved: {OUT}")
    print(f"bytes: {os.path.getsize(OUT)}")


if __name__ == "__main__":
    main()
