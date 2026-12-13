"""Demo: Midjourney prompt craft from the Prompt Tricks field study.

Builds three prompts — one good narrative prompt with full
parameters, one deliberately bad raw prompt firing several checks
(negation in the text, missing --ar/--v, a procedural
instruction, --stylize out of range), one short two-word prompt
with a --profile — and renders a proof: a three-panel contact
sheet with the three prompts and their verdicts, plus a JSON
report with the plans and the film_check verdicts. All example
wording is written fresh here; nothing is copied from the studied
posts or comments.

Out:  film_demo_out/mj_prompt_sheet.png
       film_demo_out/mj_prompt_report.json
"""

import hashlib
import io
import json
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

from film_check import check_report
from film_pipeline import make_shot, make_storyboard
from mj_prompt import (mj_prompt_check, mj_prompt_plan, mj_prompt_report,
                       render_mj_prompt)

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


def build_prompts():
    """The three demo prompts. Example wording is written fresh here;
    nothing is copied from the studied posts or comments."""
    good = mj_prompt_plan(
        "a blacksmith at his forge",
        attributes=["soot on his forearms", "a glowing horseshoe"],
        place="in a stone workshop at night",
        lighting="orange firelight from the coals",
        style="in the style of an old illustration",
        camera="50mm lens, shallow depth of field",
        aspect_ratio="4:5", version="8.2", profiles=["8c4agcu"],
        stylize=400)
    bad = ("a lighthouse keeper, not photorealistic, use the "
           "reference photo for the jacket color --stylize 1500")
    short = mj_prompt_plan(
        "happy thanksgiving",
        aspect_ratio="9:16", version="8.2", profiles=["yn5ks8p"])
    return [("good", good), ("bad", bad), ("short", short)]


def _prompt_text(entry):
    if isinstance(entry, dict):
        return entry["prompt"]
    return entry


def _fit_lines(draw, text, font, max_w, max_lines=2):
    """Wrap text to max_lines lines, truncating with an ellipsis."""
    lines = []
    for chunk in textwrap.wrap(text, width=68):
        lines.append(chunk)
        if len(lines) >= max_lines:
            break
    if len(lines) == max_lines and len(textwrap.wrap(text, width=68)) \
            > max_lines:
        lines[-1] = lines[-1][:-1] + "…"
    return [ln for ln in lines if ln]


def render_sheet(prompts):
    """Three stacked panels: name, prompt lines, verdict, fired
    rules."""
    sheet = Image.new("RGB", (SHEET_W, PANEL_H * len(prompts)), BG[:3])
    draw = ImageDraw.Draw(sheet)
    title_font = ImageFont.truetype(FONT_PATH, 40)
    line_font = ImageFont.truetype(FONT_REG, 26)
    small_font = ImageFont.truetype(FONT_REG, 24)
    max_w = SHEET_W - 72
    for i, (name, entry) in enumerate(prompts):
        y0 = i * PANEL_H
        draw.rectangle([0, y0, SHEET_W, y0 + PANEL_H - 8],
                       fill=PANEL[:3])
        report = mj_prompt_report(entry)
        ok = report["passed"]
        colour = GREEN[:3] if ok else RED[:3]
        draw.rectangle([0, y0, 14, y0 + PANEL_H - 8], fill=colour)
        draw.text((36, y0 + 24), name.upper(),
                  font=title_font, fill=WHITE[:3])
        draw.text((36, y0 + 84),
                  "%s — %d errors, %d warnings"
                  % ("PASS" if ok else "FAIL",
                     report["errors"], report["warnings"]),
                  font=line_font, fill=colour)
        y = y0 + 140
        for line in _fit_lines(draw, _prompt_text(entry), line_font,
                               max_w):
            draw.text((36, y), line, font=line_font, fill=GREY[:3])
            y += 34
        fired = [f["rule"] for f in report["findings"]]
        shown = ", ".join(fired[:4])
        if len(fired) > 4:
            shown += " +%d more" % (len(fired) - 4)
        draw.text((36, y0 + 288), shown or "no findings",
                  font=small_font, fill=GREY[:3])
    buf = io.BytesIO()
    sheet.save(buf, format="PNG")
    return buf.getvalue()


def build_proof():
    """Build the sheet bytes and the report dict (deterministic: no
    timestamps, no absolute paths)."""
    prompts = build_prompts()
    png = render_sheet(prompts)
    board = make_storyboard("mj demo",
                            [make_shot("s1", "mj prompt card", 3.0)])
    entries = []
    for name, entry in prompts:
        report = mj_prompt_report(entry)
        wired = check_report(board, mj_prompt=entry)
        wired_hits = [f for f in wired["findings"]
                      if f["rule"] == "mj_prompt"]
        prompt_text = _prompt_text(entry)
        entries.append({
            "name": name,
            "prompt": prompt_text,
            "ok": report["passed"],
            "errors": report["errors"],
            "warnings": report["warnings"],
            "findings": report["findings"],
            "wired_findings": len(wired_hits),
            "wired_passed": wired["passed"],
        })
    report = {
        "study": ("Midjourney: Prompt Tricks field study: 62 posts, "
                  "81 comments, 2023-04-18 to 2026-12-05"),
        "sheet_sha256": hashlib.sha256(png).hexdigest(),
        "prompts": entries,
    }
    return png, report


def main():
    png, report = build_proof()
    os.makedirs(OUT_DIR, exist_ok=True)
    sheet_path = os.path.join(OUT_DIR, "mj_prompt_sheet.png")
    with open(sheet_path, "wb") as fh:
        fh.write(png)
    report_path = os.path.join(OUT_DIR, "mj_prompt_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    for entry in report["prompts"]:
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
