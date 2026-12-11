"""Demo: live-lyrics scroll (motionboard lyrics-animation recipe) +
kashida justification (textsynth Kashida model) + ASS karaoke
export (karaoke-video-maker triples model).

Renders the scroll at nine sampled times as a 3x3 contact sheet
(360x640 thumbnails of the 1080x1920 frame) plus a JSON report with
the plan, the sampled frames and the check result; and a kashida
sheet with three Arabic lyric lines before/after justification
(Amiri Bold, shaped via RAQM) plus a JSON report with the plans,
the model-vs-real widths and the check results; and an ASS karaoke
export of two Arabic lyric lines (one hand-locked word, one
automatic re-timing pass) plus a JSON report with the triples,
the export stats and the check result.

Out:  film_demo_out/live_lyrics_scroll_sheet.png
       film_demo_out/live_lyrics_scroll_report.json
       film_demo_out/kashida_justify_sheet.png
       film_demo_out/kashida_justify_report.json
       film_demo_out/karaoke_ass_export.ass
       film_demo_out/karaoke_ass_report.json
"""

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from film_typography import (
    KASHIDA_DOT_SHIFT,
    LYRICS_ACCENT,
    apply_karaoke_update,
    ass_export_check,
    ass_karaoke_export,
    justify_arabic_check,
    justify_arabic_line,
    karaoke_triples,
    live_lyrics_check,
    live_lyrics_frame,
    live_lyrics_plan,
    measure_arabic_width,
)
from living_pen.calligraphy import find_font

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "film_demo_out")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG = (23, 19, 31, 255)
CORAL = (255, 91, 121, 255)
GREY = (150, 150, 160, 255)

KASHIDA_LINES = ["وحبك قد عنيا", "الخط العربي", "من وجودك انت وبس"]
ASS_WORDS = [("وحبك", 0.0, 0.42), ("قد", 0.42, 0.61),
             ("عنيا", 0.61, 1.05), ("حتى", 2.25, 2.50),
             ("أكتر", 2.50, 2.78), ("منها", 2.78, 3.10),
             ("شوية", 3.10, 3.55)]
ASS_SOURCES = {1: "manual"}   # "قد" was timed by hand, the rest by Whisper
ASS_LOCKED = {1}               # ... and the hand timing stays locked
ASS_RETIME = [  # automatic re-timing pass: moves only unlocked words
    {"key": "قد@420", "start_ms": 500, "end_ms": 700,
     "source": "whisper"},
    {"key": "عنيا@610", "start_ms": 650, "end_ms": 1100,
     "source": "whisper"},
]
KASHIDA_TARGET_FACTOR = 1.3  # justify to 1.3x the natural model width
KASHIDA_FONT_PX = 64
SHEET_W, SHEET_H = 1080, 1920
RIGHT_X = 1020  # shared right edge: justified lines extend left

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "film_demo_out")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG = (23, 19, 31, 255)
CORAL = (255, 91, 121, 255)
GREY = (150, 150, 160, 255)

LINES = ["Hold on", "Stay with me", "Through the night",
         "We will find", "The morning light", "Together"]
SAMPLE_TIMES = [0.5, 1.6, 1.85, 2.1, 2.8, 4.0, 5.05, 6.4, 7.0]
THUMB_W, THUMB_H = 360, 640


def _font(px):
    try:
        return ImageFont.truetype(FONT_PATH, max(8, int(px)))
    except OSError:
        return ImageFont.load_default()


def _heart_positions(count, width, height):
    """Deterministic scatter for the burst (demo placement only)."""
    return [((i * 97) % (width - 60) + 30,
             50 + (i * 53) % 130) for i in range(count)]


def render_frame(plan, t):
    """One 360x640 thumbnail of the scroll at time ``t``."""
    frame = live_lyrics_frame(plan, t)
    img = Image.new("RGBA", (THUMB_W, THUMB_H), BG)
    d = ImageDraw.Draw(img)
    s = THUMB_W / plan["frame_width"]  # 1/3 at 1080x1920
    # Coral anchor rule at the active line's y.
    ay = int(plan["active_y_px"] * s)
    d.line([(20, ay), (THUMB_W - 20, ay)], fill=(255, 91, 121, 90), width=2)
    for row in frame["rows"]:
        layer = Image.new("RGBA", (THUMB_W, THUMB_H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        size = 64 * row["scale"] * s
        font = _font(size)
        words = row["words"]
        widths = [ld.textlength(w["word"], font=font) for w in words]
        gap = ld.textlength(" ", font=font)
        total = sum(widths) + gap * max(0, len(words) - 1)
        x = (THUMB_W - total) / 2.0
        y = row["y"] * s - size / 2.0
        for w, wd in zip(words, widths):
            alpha = int(round(w["opacity"] * 255))
            ld.text((x, y), w["word"], font=font,
                    fill=(255, 255, 255, alpha))
            x += wd + gap
        if row["blur_px"] > 0:
            layer = layer.filter(
                ImageFilter.GaussianBlur(row["blur_px"] * s))
        img.alpha_composite(layer)
    if frame["hearts_visible"]:
        hd = ImageDraw.Draw(img)
        for (hx, hy), size in zip(
                _heart_positions(len(frame["hearts"]), THUMB_W, THUMB_H),
                frame["hearts"]):
            r = max(3.0, size * s / 2.0)
            hd.ellipse([hx - r, hy - r, hx + r, hy + r], fill=CORAL)
    label = f"t={t:.2f}s · active {frame['active_index']} · " \
            f"beat {frame['beat_phase']:.2f}"
    d.text((12, 12), label, font=_font(20), fill=GREY)
    return img.convert("RGB")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    plan = live_lyrics_plan(LINES)
    violations = live_lyrics_check(plan)
    sheet = Image.new("RGB", (THUMB_W * 3, THUMB_H * 3), (10, 8, 14))
    sampled = []
    for k, t in enumerate(SAMPLE_TIMES):
        frame = live_lyrics_frame(plan, t)
        thumb = render_frame(plan, t)
        sheet.paste(thumb, ((k % 3) * THUMB_W, (k // 3) * THUMB_H))
        sampled.append({
            "t": t,
            "active_index": frame["active_index"],
            "beat_phase": frame["beat_phase"],
            "hearts_visible": frame["hearts_visible"],
            "rows": [{"index": r["index"], "y": round(r["y"], 1),
                      "scale": r["scale"], "opacity": r["opacity"],
                      "blur_px": r["blur_px"],
                      "word_opacities": [w["opacity"]
                                         for w in r["words"]]}
                     for r in frame["rows"]],
        })
    sheet_path = os.path.join(OUT_DIR, "live_lyrics_scroll_sheet.png")
    sheet.save(sheet_path)
    with open(sheet_path, "rb") as fh:
        sheet_sha = hashlib.sha256(fh.read()).hexdigest()
    report = {
        "lines": plan["lines"],
        "step_times": plan["step_times"],
        "duration_s": plan["duration_s"],
        "active_y_px": plan["active_y_px"],
        "travel_px": plan["travel_px"],
        "accent": LYRICS_ACCENT,
        "sampled_times": SAMPLE_TIMES,
        "samples": sampled,
        "violations": violations,
        "ok": not violations,
        "sheet": "live_lyrics_scroll_sheet.png",
        "sheet_sha256": sheet_sha,
    }
    report_path = os.path.join(OUT_DIR, "live_lyrics_scroll_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
    print(f"sheet: {sheet_path} sha256 {sheet_sha[:8]}...")
    print(f"report: {report_path}")
    print(f"steps: {plan['step_times']} duration: {plan['duration_s']}s")
    print(f"check: {'OK' if not violations else violations}")

    # ---- kashida justification sheet --------------------------------
    amiri_path = find_font()
    if amiri_path is None:
        raise FileNotFoundError(
            "no Arabic font for the kashida sheet: install fonts-hosny-amiri")
    amiri = ImageFont.truetype(
        amiri_path, KASHIDA_FONT_PX,
        layout_engine=ImageFont.Layout.RAQM)
    ksheet = Image.new("RGB", (SHEET_W, SHEET_H), (10, 8, 14))
    kd = ImageDraw.Draw(ksheet)
    kd.text((60, 36), "kashida justification · textsynth model",
            font=_font(30), fill=(255, 255, 255, 255))
    kd.text((60, 82),
            "target = 1.3x natural model width · Amiri Bold 64 · "
            "shaped (RAQM) · dot shift 0.5",
            font=_font(22), fill=GREY)
    kd.line([(60, 130), (RIGHT_X, 130)], fill=(255, 91, 121, 120),
            width=2)
    krows, kall_ok = [], True
    for i, line in enumerate(KASHIDA_LINES):
        natural = measure_arabic_width(line, KASHIDA_FONT_PX)
        target = round(natural * KASHIDA_TARGET_FACTOR)
        kplan = justify_arabic_line(line, target, KASHIDA_FONT_PX)
        issues = justify_arabic_check(kplan)
        real_before = amiri.getlength(line, direction="rtl")
        real_after = amiri.getlength(kplan["text"], direction="rtl")
        ok = kplan["justified"] and not issues
        kall_ok = kall_ok and ok
        y0 = 160 + i * 560
        kd.text((60, y0),
                f"line {i + 1} — {kplan['kashida_count']} tatweels · "
                f"model {kplan['natural_width_px']:.1f} -> "
                f"{kplan['width_px']:.1f} px (target {target})",
                font=_font(24), fill=(255, 255, 255, 255))
        kd.text((60, y0 + 52), "original", font=_font(22), fill=GREY)
        kd.text((RIGHT_X, y0 + 84), line, font=amiri, anchor="ra",
                direction="rtl", fill=(255, 255, 255, 255))
        kd.text((60, y0 + 226), "justified", font=_font(22), fill=GREY)
        kd.text((RIGHT_X, y0 + 258), kplan["text"], font=amiri,
                anchor="ra", direction="rtl", fill=(255, 228, 94, 255))
        kd.text((60, y0 + 400),
                f"real Amiri {real_before:.1f} -> {real_after:.1f} px · "
                f"check {'OK' if not issues else issues}",
                font=_font(22), fill=GREY)
        kd.line([(60, y0 + 500), (RIGHT_X, y0 + 500)],
                fill=(120, 120, 130, 255), width=1)
        krows.append({
            "line": line, "target_width_px": target,
            "font_px": KASHIDA_FONT_PX,
            "natural_model_px": round(kplan["natural_width_px"], 1),
            "justified_model_px": round(kplan["width_px"], 1),
            "real_before_px": round(real_before, 1),
            "real_after_px": round(real_after, 1),
            "kashida_count": kplan["kashida_count"],
            "per_word": kplan["per_word"],
            "dot_shift": kplan["dot_shift"],
            "justified": kplan["justified"],
            "violations": issues,
        })
    ksheet_path = os.path.join(OUT_DIR, "kashida_justify_sheet.png")
    ksheet.save(ksheet_path)
    with open(ksheet_path, "rb") as fh:
        ksheet_sha = hashlib.sha256(fh.read()).hexdigest()
    kreport = {"font": amiri_path, "font_px": KASHIDA_FONT_PX,
               "target_factor": KASHIDA_TARGET_FACTOR,
               "dot_shift": KASHIDA_DOT_SHIFT,
               "rows": krows, "ok": kall_ok,
               "sheet": "kashida_justify_sheet.png",
               "sheet_sha256": ksheet_sha}
    kreport_path = os.path.join(OUT_DIR, "kashida_justify_report.json")
    with open(kreport_path, "w", encoding="utf-8") as fh:
        json.dump(kreport, fh, indent=2, ensure_ascii=False)
    print(f"kashida sheet: {ksheet_path} sha256 {ksheet_sha[:8]}...")
    print(f"kashida report: {kreport_path}")
    print(f"kashida check: {'OK' if kall_ok else 'VIOLATIONS'}")

    # ---- ASS karaoke export (triples model) -------------------------
    triples = karaoke_triples(ASS_WORDS, sources=ASS_SOURCES,
                              locked=ASS_LOCKED)
    retimed, skipped, orphaned = apply_karaoke_update(triples,
                                                      ASS_RETIME)
    export = ass_karaoke_export(retimed, title="وحبك قد عنيا")
    ass_issues = ass_export_check(export, retimed)
    ass_ok = (not ass_issues and skipped == ["قد@420"]
              and orphaned == []
              and retimed[1]["start_ms"] == 420
              and retimed[2]["start_ms"] == 650)
    ass_path = os.path.join(OUT_DIR, "karaoke_ass_export.ass")
    with open(ass_path, "w", encoding="utf-8") as fh:
        fh.write(export["ass_text"])
    with open(ass_path, "rb") as fh:
        ass_sha = hashlib.sha256(fh.read()).hexdigest()
    areport = {
        "words": [{"word": t["word"], "start_ms": t["start_ms"],
                   "end_ms": t["end_ms"], "source": t["source"],
                   "locked": t["locked"]}
                  for t in retimed],
        "retime_skipped_locked": skipped,
        "retime_orphaned_locks": orphaned,
        "dialogue_count": export["dialogue_count"],
        "word_count": export["word_count"],
        "max_drift_ms": export["max_drift_ms"],
        "violations": ass_issues,
        "ok": ass_ok,
        "ass_file": "karaoke_ass_export.ass",
        "ass_sha256": ass_sha,
    }
    areport_path = os.path.join(OUT_DIR, "karaoke_ass_report.json")
    with open(areport_path, "w", encoding="utf-8") as fh:
        json.dump(areport, fh, indent=2, ensure_ascii=False)
    print(f"ass export: {ass_path} sha256 {ass_sha[:8]}...")
    print(f"ass report: {areport_path}")
    print(f"ass check: {'OK' if ass_ok else ass_issues} "
          f"({export['dialogue_count']} dialogues, "
          f"max drift {export['max_drift_ms']} ms)")
    return 0 if (not violations and kall_ok and ass_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
