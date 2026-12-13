"""Demo: promo-post copywriting from the AI Gemini Prompts field study.

Builds three promo plans — one good, one deliberately bad firing
several checks, one seasonal Christmas post — and renders a proof:
a three-panel contact sheet with the three titles and their verdicts,
plus a JSON report with the plans and the film_check verdicts.
English titles only on the sheet (bare Pillow cannot shape Arabic);
the JSON report carries the Arabic study note.

Out:  film_demo_out/promo_writing_sheet.png
       film_demo_out/promo_writing_report.json
"""

import hashlib
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

from film_check import check_report
from film_pipeline import make_shot, make_storyboard
from promo_writing import (promo_check_report, promo_post_check,
                           promo_post_plan, render_promo_post)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "film_demo_out")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BG = (23, 19, 31, 255)
PANEL = (38, 32, 52, 255)
GREEN = (60, 200, 120, 255)
RED = (220, 80, 90, 255)
WHITE = (240, 240, 240, 255)
GREY = (150, 150, 160, 255)
SHEET_W, PANEL_H = 1080, 360


def build_plans():
    """The three demo posts. Example wording is written fresh here;
    nothing is copied from the studied posts or comments."""
    good = promo_post_plan(
        "Try this rainy cafe \U0001f447",
        image_description="Rain on the window, a warm cup on wood.",
        value="full image prompt, shared in the first comment",
        gate="comment", gate_keyword="RAIN",
        hashtags=["#aiphotography", "#coffeetime"],
        signature_hashtag="#aiphotography")
    bad = promo_post_plan(
        "This title keeps going and going past the hook and past the cap",
        image_description="",
        value="the whole prompt pasted here in the body",
        gate="comment", gate_keyword="snow fall",
        hashtags=["#everyone"],
        value_location="body", has_image=False,
        body_extra=("more details in the #flash post, see "
                    "https://example.invalid for $9 today, and the "
                    "full text goes on and on with no image at all "
                    "to carry it, line after line after line"))
    bad["extra_asks"] = ("follow", "share")
    bad["repost_of"] = "last week's cabin post"
    bad["body"] = render_promo_post(bad)
    bad["violations"] = promo_post_check(bad)
    bad["ok"] = not [v for v in bad["violations"]
                     if v["severity"] == "error"]
    christmas = promo_post_plan(
        "Try this Christmas cabin \U0001f447",
        image_description="A wooden cabin glows amber on Christmas night.",
        value="full image prompt, shared in the first comment",
        gate="comment", gate_keyword="SNOW",
        hashtags=["#aiphotography", "#christmas", "#winterlight"],
        seasonal_tie="Christmas",
        signature_hashtag="#aiphotography")
    return [("good", good), ("bad", bad), ("christmas", christmas)]


def _fit(draw, text, font, max_w):
    """Truncate text with an ellipsis so it fits max_w pixels."""
    if draw.textlength(text, font=font) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=font) > max_w:
        text = text[:-1]
    return text + "…"


def render_sheet(plans):
    """Three stacked panels: title, gate, verdict, fired rules.
    Titles render with ↓ (DejaVu has no 👇 glyph) and are truncated
    to the panel width so even the deliberately long title stays
    legible."""
    sheet = Image.new("RGB", (SHEET_W, PANEL_H * len(plans)), BG[:3])
    draw = ImageDraw.Draw(sheet)
    title_font = ImageFont.truetype(FONT_PATH, 44)
    line_font = ImageFont.truetype(FONT_PATH, 30)
    small_font = ImageFont.truetype(FONT_REG, 24)
    max_w = SHEET_W - 72
    for i, (name, plan) in enumerate(plans):
        y0 = i * PANEL_H
        draw.rectangle([0, y0, SHEET_W, y0 + PANEL_H - 8],
                       fill=PANEL[:3])
        ok = plan["ok"]
        colour = GREEN[:3] if ok else RED[:3]
        draw.rectangle([0, y0, 14, y0 + PANEL_H - 8], fill=colour)
        report = promo_check_report(plan)
        title = plan["title"].replace("\U0001f447", "\u2193")
        shown_title = _fit(draw, "%s — %s" % (name.upper(), title),
                           title_font, max_w)
        draw.text((36, y0 + 28), shown_title,
                  font=title_font, fill=WHITE[:3])
        draw.text((36, y0 + 104),
                  "gate: %s / %s" % (plan["gate"], plan["gate_keyword"]),
                  font=line_font, fill=GREY[:3])
        draw.text((36, y0 + 152),
                  "%s — %d errors, %d warnings"
                  % ("PASS" if ok else "FAIL",
                     report["errors"], report["warnings"]),
                  font=line_font, fill=colour)
        fired = [f["rule"] for f in report["findings"]]
        shown = ", ".join(fired[:4])
        if len(fired) > 4:
            shown += " +%d more" % (len(fired) - 4)
        draw.text((36, y0 + 210),
                  _fit(draw, shown or "no findings", small_font, max_w),
                  font=small_font, fill=GREY[:3])
        tags = " ".join(plan["hashtags"])
        draw.text((36, y0 + 252), _fit(draw, tags, small_font, max_w),
                  font=small_font, fill=GREY[:3])
    buf = io.BytesIO()
    sheet.save(buf, format="PNG")
    return buf.getvalue()


def build_proof():
    """Build the sheet bytes and the report dict (deterministic: no
    timestamps, no absolute paths)."""
    plans = build_plans()
    png = render_sheet(plans)
    board = make_storyboard("promo demo",
                            [make_shot("s1", "promo post card", 3.0)])
    entries = []
    for name, plan in plans:
        report = promo_check_report(plan)
        wired = check_report(board, promo=plan)
        wired_hits = [f for f in wired["findings"]
                      if f["rule"] == "promo_post"]
        entries.append({
            "name": name,
            "title": plan["title"],
            "gate": plan["gate"],
            "gate_keyword": plan["gate_keyword"],
            "hashtags": list(plan["hashtags"]),
            "seasonal_tie": plan["seasonal_tie"],
            "has_image": plan["has_image"],
            "body": plan["body"],
            "ok": plan["ok"],
            "errors": report["errors"],
            "warnings": report["warnings"],
            "findings": report["findings"],
            "wired_findings": len(wired_hits),
            "wired_passed": wired["passed"],
        })
    report = {
        "study": ("AI Gemini Prompts field study: 64 posts, 143 "
                  "comments, 2026-11-02 to 2026-12-08"),
        "sheet_sha256": hashlib.sha256(png).hexdigest(),
        "posts": entries,
    }
    return png, report


def main():
    png, report = build_proof()
    os.makedirs(OUT_DIR, exist_ok=True)
    sheet_path = os.path.join(OUT_DIR, "promo_writing_sheet.png")
    with open(sheet_path, "wb") as fh:
        fh.write(png)
    report_path = os.path.join(OUT_DIR, "promo_writing_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    for entry in report["posts"]:
        print("%s: ok=%s errors=%d warnings=%d wired=%d" % (
            entry["name"], entry["ok"], entry["errors"],
            entry["warnings"], entry["wired_findings"]))
    print("sheet:", sheet_path,
          "sha256", hashlib.sha256(png).hexdigest())
    print("report:", report_path,
          "sha256",
          hashlib.sha256(json.dumps(
              report, ensure_ascii=False, indent=2).encode("utf-8")
          ).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
