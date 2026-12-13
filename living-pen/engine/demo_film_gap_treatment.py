"""Demo: lyric-gap treatment classification (lyric-video-director gap
table, MIT model).

Builds a 40 s song with six lyric lines, classifies every instrumental
gap (intro / finish-in-shot / compact-answer / multi-shot / mini-shot /
closure), renders the timeline as a strip (lyric blocks on top, gap
blocks coloured by class below) plus a JSON report with the plan and
the film_check verdicts for a good plan and for a plan missing one
long-gap field. Arabic line text is kept in the JSON report; the strip
labels blocks L1..L6 because bare Pillow cannot shape Arabic.

Out:  film_demo_out/gap_treatment_sheet.png
       film_demo_out/gap_treatment_report.json
"""

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

from film_check import check_report
from film_pipeline import (gap_treatment_plan, lyric_gap_coverage_plan,
                           make_shot, make_storyboard)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "film_demo_out")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG = (23, 19, 31, 255)
LYRIC_FILL = (47, 158, 135, 255)
GAP_COLOURS = {
    "finish-in-shot": (120, 120, 130, 255),
    "compact-answer": (232, 180, 60, 255),
    "mini-shot": (150, 110, 220, 255),
    "multi-shot": (220, 80, 90, 255),
    "closure": (70, 90, 120, 255),
}
WHITE = (240, 240, 240, 255)
GREY = (150, 150, 160, 255)

DURATION = 40.0
LINES = [
    {"text": "وحبك قد عنيا", "start_seconds": 2.0, "end_seconds": 5.0},
    {"text": "حتى أكتر منها شوية", "start_seconds": 5.8, "end_seconds": 8.8},
    {"text": "واسألها انت وحلفها", "start_seconds": 10.8, "end_seconds": 13.8},
    {"text": "على طول هتقولك هي", "start_seconds": 23.8, "end_seconds": 26.8},
    {"text": "انت وبس اللي حبيبي", "start_seconds": 29.8, "end_seconds": 32.8},
    {"text": "من وجودك", "start_seconds": 35.8, "end_seconds": 38.8},
]
LONG_FIELDS = [
    None, None, None,
    {"inherited_question": "هل تصدقها حين تحلف؟",
     "audible_drivers": ["عود", "إيقاع خفيف"],
     "cue_times": [15.0, 18.5, 21.0],
     "visual_mechanism": "غرفة مصغرة تتبدل إضاءتها مع كل إيقاع",
     "motif_reuse": "الوردة الحمراء تعود في كل مشهد"},
    {"inherited_question": "من هو حبيبها الوحيد؟",
     "audible_drivers": ["صوت المغني وحده"],
     "cue_times": [28.0],
     "visual_mechanism": "اقتراب بطيء من الوجهين",
     "motif_reuse": "الوشاح القرمزي"},
    {"inherited_question": "هل يبقى معها؟",
     "audible_drivers": ["وتر أخير"],
     "cue_times": [34.0],
     "visual_mechanism": "الكاميرا تدور حولهما",
     "motif_reuse": "الوشاح القرمزي"},
    None,
]


def _font(px):
    return ImageFont.truetype(FONT_PATH, px)


def render_sheet(plan):
    """Timeline strip: lyric blocks above, gap blocks below."""
    width, height = 1080, 360
    img = Image.new("RGBA", (width, height), BG)
    draw = ImageDraw.Draw(img)
    left, right = 40, 1040
    scale = (right - left) / DURATION

    def x(t):
        return left + t * scale

    title = _font(28)
    draw.text((left, 16), "Lyric-gap treatments — 40 s song", font=title,
              fill=WHITE)
    small = _font(16)
    for i, line in enumerate(plan["lines"]):
        x0, x1 = x(line["start_seconds"]), x(line["end_seconds"])
        draw.rectangle([x0, 70, x1, 130], fill=LYRIC_FILL)
        draw.text(((x0 + x1) / 2 - 10, 92), "L%d" % (i + 1),
                  font=_font(20), fill=WHITE)
    # Greedy two-row label placement: a label goes on the first row
    # whose last label it does not overlap, so narrow neighbouring
    # gaps never collide.
    row_end = [left, left]
    for treatment in plan["treatments"]:
        x0 = x(treatment["start_seconds"])
        x1 = x(treatment["end_seconds"])
        colour = GAP_COLOURS[treatment["class"]]
        draw.rectangle([x0, 170, x1, 230], fill=colour)
        label = "%s %.1fs" % (treatment["class"],
                              treatment["duration_seconds"])
        tw = draw.textlength(label, font=small)
        lx = min(max((x0 + x1) / 2 - tw / 2, left), right - tw)
        row = 0 if lx >= row_end[0] else 1
        if lx < row_end[row]:
            lx = min(row_end[row] + 6, right - tw)
        draw.text((lx, 240 if row == 0 else 262), label,
                  font=small, fill=WHITE)
        row_end[row] = lx + tw
    for t in range(0, int(DURATION) + 1, 5):
        draw.line([x(t), 290, x(t), 300], fill=GREY, width=2)
        draw.text((x(t) - 8, 306), "%ds" % t, font=small, fill=GREY)
    draw.text((left, 330), "lyric lines (top)  |  gaps coloured by class (bottom)",
              font=small, fill=GREY)
    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    coverage = lyric_gap_coverage_plan(LINES, DURATION)
    plan = gap_treatment_plan(coverage, treatments=LONG_FIELDS)
    assert plan["ok"] is True, plan["violations"]
    assert [t["class"] for t in plan["treatments"]] == [
        "compact-answer", "finish-in-shot", "compact-answer", "multi-shot",
        "mini-shot", "mini-shot", "closure"]

    board = make_storyboard(
        "gap song", [make_shot("s1", "singer and listener", DURATION)])
    good = check_report(board, lyric_gap_plan=plan)
    assert good["passed"] is True, good["findings"]

    broken_fields = list(LONG_FIELDS)
    broken_fields[3] = {k: v for k, v in LONG_FIELDS[3].items()
                        if k != "motif_reuse"}
    bad_plan = gap_treatment_plan(coverage, treatments=broken_fields)
    assert bad_plan["ok"] is False
    bad = check_report(board, lyric_gap_plan=bad_plan)
    assert bad["passed"] is False
    hits = [f for f in bad["findings"]
            if f["rule"] == "lyric_gap_treatment"]
    assert hits and hits[0]["start_s"] == 13.8 and hits[0]["end_s"] == 23.8
    assert any("motif_reuse" in f["message"] for f in hits)

    sheet = render_sheet(plan)
    sheet_path = os.path.join(OUT_DIR, "gap_treatment_sheet.png")
    sheet.save(sheet_path)
    with open(sheet_path, "rb") as fh:
        sheet_sha = hashlib.sha256(fh.read()).hexdigest()
    report = {
        "duration_seconds": DURATION,
        "lines": LINES,
        "treatments": [
            {"gap_index": t["gap_index"], "kind": t["kind"],
             "start_seconds": t["start_seconds"],
             "end_seconds": t["end_seconds"],
             "duration_seconds": t["duration_seconds"],
             "class": t["class"], "new_scene": t["new_scene"],
             "phases": list(t["phases"])}
            for t in plan["treatments"]],
        "coverage": plan["coverage"],
        "plan_ok": plan["ok"],
        "check_good_passed": good["passed"],
        "check_bad_passed": bad["passed"],
        "check_bad_findings": bad["findings"],
        "sheet": "gap_treatment_sheet.png",
        "sheet_sha256": sheet_sha,
    }
    report_path = os.path.join(OUT_DIR, "gap_treatment_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    print("sheet:", sheet_path, sheet_sha)
    print("report:", report_path)
    print("classes:", [t["class"] for t in plan["treatments"]])
    print("check good passed:", good["passed"],
          "| check bad passed:", bad["passed"],
          "| bad findings:", len(bad["findings"]))


if __name__ == "__main__":
    main()
