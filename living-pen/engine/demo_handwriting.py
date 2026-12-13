"""Demo: handwriting animation of 'السلام' in Amiri (tegaki model).

Renders a 6-panel contact sheet (t = 0..100% of the timeline), a short
MP4 (24 fps, every frame a pure function of t), and a JSON report with
the bundle summary, the timeline, the dot-deferral proof on 'بسم', and
a cross-check that the bundle's strokes tile film_pipeline's existing
stroke_reveal_time_plan frame budget.

Run: python3 demo_handwriting.py   (from the engine directory)
Outputs: handwriting_out/handwriting_sheet.png
         handwriting_out/handwriting_demo.mp4
         handwriting_out/handwriting_report.json
"""

import hashlib
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_pipeline import stroke_reveal_time_plan
from handwriting_strokes import (
    bundle_to_reveal_rows,
    extract_handwriting_strokes,
    handwriting_check,
    handwriting_frame,
    handwriting_report,
    handwriting_timeline,
    render_handwriting_frame,
)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "handwriting_out")
FPS = 24
HOLD_S = 0.75


def _sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _label_font(size=22):
    for cand in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if os.path.isfile(cand):
            return ImageFont.truetype(cand, size)
    return ImageFont.load_default()


def _contact_sheet(bundle, timeline, path):
    """6 panels: t = 0, 20, 40, 60, 80, 100% of the timeline."""
    times = [timeline["total_s"] * f for f in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    frames = [render_handwriting_frame(bundle, timeline, t) for t in times]
    w, h = frames[0].size
    label_h = 34
    cols, rows = 3, 2
    sheet = Image.new("RGB", (cols * w, rows * (h + label_h)), (240, 240, 240))
    draw = ImageDraw.Draw(sheet)
    font = _label_font()
    for i, (img, t) in enumerate(zip(frames, times)):
        cx, cy = (i % cols) * w, (i // cols) * (h + label_h)
        sheet.paste(img, (cx, cy + label_h))
        draw.text((cx + 12, cy + 6),
                  "t = %.2f s (%d%%)" % (t, round(100 * t / timeline["total_s"])),
                  font=font, fill=(20, 20, 20))
        draw.rectangle([cx, cy + label_h, cx + w - 1, cy + label_h + h - 1],
                       outline=(180, 180, 180), width=1)
    sheet.save(path)
    return _sha256(path)


def _render_mp4(bundle, timeline, path):
    """Frames as a pure function of t -> ffmpeg libx264 (local only)."""
    total = timeline["total_s"] + HOLD_S
    n = max(2, int(round(total * FPS)))
    tmp = os.path.join(OUT, "_frames")
    os.makedirs(tmp, exist_ok=True)
    for i in range(n):
        t = min(i / FPS, timeline["total_s"])
        render_handwriting_frame(bundle, timeline, t).save(
            os.path.join(tmp, "f%04d.png" % i))
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS),
           "-i", os.path.join(tmp, "f%04d.png"),
           "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", path]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg failed: " + proc.stderr.strip()[-300:])
    return _sha256(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    bundle = extract_handwriting_strokes("السلام")
    timeline = handwriting_timeline(bundle)
    check = handwriting_check(bundle, timeline)
    assert check["ok"], check["errors"]
    report = handwriting_report(bundle, timeline)

    # Dot deferral proof on a dotted word: every dot starts after its
    # word's last non-dot stroke ends.
    dot_bundle = extract_handwriting_strokes("بسم")
    dot_timeline = handwriting_timeline(dot_bundle)
    dot_rows = {r["id"]: r for r in dot_timeline["strokes"]}
    dot_ok = True
    for s in dot_bundle["strokes"]:
        if s["kind"] != "dot":
            continue
        mains = [dot_rows[o["id"]] for o in dot_bundle["strokes"]
                 if o["kind"] != "dot"
                 and o["word_index"] == s["word_index"]]
        if mains and dot_rows[s["id"]]["start_s"] < max(
                r["end_s"] for r in mains):
            dot_ok = False
    report["dot_proof"] = {
        "word": "بسم",
        "n_dots": sum(1 for s in dot_bundle["strokes"] if s["kind"] == "dot"),
        "dots_deferred_after_mains": dot_ok,
    }
    assert dot_ok, "dot deferral failed on 'بسم'"

    # Cross-check: the bundle's strokes tile film_pipeline's existing
    # reveal planner (no duplicated tiling logic).
    rows = bundle_to_reveal_rows(bundle)
    plan = stroke_reveal_time_plan(rows, total_frames=96)
    windows = plan["windows"]
    tiled = (len(windows) == len(rows)
             and windows[0]["start_frame"] == 0
             and windows[-1]["end_frame"] == 96
             and all(b["start_frame"] == a["end_frame"]
                     for a, b in zip(windows, windows[1:])))
    report["reveal_cross_check"] = {
        "planner": "film_pipeline.stroke_reveal_time_plan",
        "total_frames": 96, "n_windows": len(windows),
        "tiles_frame_budget": tiled,
    }
    assert tiled, "reveal windows do not tile the frame budget"

    sheet_path = os.path.join(OUT, "handwriting_sheet.png")
    report["proofs"] = {"sheet_png_sha256": _contact_sheet(bundle, timeline,
                                                            sheet_path)}
    mp4_path = os.path.join(OUT, "handwriting_demo.mp4")
    report["proofs"]["demo_mp4_sha256"] = _render_mp4(bundle, timeline,
                                                      mp4_path)
    # Frame-seek purity: the same t twice gives the same frame.
    a = render_handwriting_frame(bundle, timeline, 1.234)
    b = render_handwriting_frame(bundle, timeline, 1.234)
    assert np.array_equal(np.asarray(a), np.asarray(b))
    report["frame_seek_pure"] = True

    json_path = os.path.join(OUT, "handwriting_report.json")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print("handwriting demo OK: %d strokes, %.2f s, sheet %s, mp4 %s"
          % (len(bundle["strokes"]), timeline["total_s"],
             report["proofs"]["sheet_png_sha256"][:12],
             report["proofs"]["demo_mp4_sha256"][:12]))
    print("report: " + json_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
