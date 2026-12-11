# -*- coding: utf-8 -*-
"""Demo: Director mode directs a portrait of the owner, then critiques a
deliberately violating result and revises the prompt; then it plans a
What If episode (kelano86/what-if-animation seven-beat formula, MIT
model) and runs the formula check + the 11-point storyboard self-check.

Run:  python3 demo_pen_director.py
Exit code 0. No network, no image generation — the Pen writes the prompt
and the critique; an external image model would do the painting. The
What If part writes its plan + report JSON and a title-card PNG to
film_demo_out/.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from film_check import check_report, what_if_stills_check  # noqa: E402
from film_pipeline import Shot, Storyboard  # noqa: E402
from pen_director import (  # noqa: E402
    direct, critique, what_if_check, what_if_episode_plan,
)


def _what_if_demo(out_dir):
    """Plan the source's worked copy-paste episode and check it."""
    plan = what_if_episode_plan(
        "What if you could copy and paste anything?", "Copy",
        ["Copy a cookie. Paste. Free cookies, forever.",
         "Copy your homework. Paste. Done.",
         "Copy your best friend. Paste. Okay, that's weird."],
        "One catch: a copy can't come from nothing. One cookie, made "
        "from pure energy, needs every power plant on Earth running "
        "for over ten minutes. That's real.",
        fact={
            "claim": "One cookie made from pure energy needs every "
                     "power plant on Earth running for over ten "
                     "minutes.",
            "working": "A 30 g cookie: E = mc^2 = 2.70e15 J. World "
                       "electricity, 29,925 TWh in 2023 = 3.4e12 W on "
                       "average. 2.70e15 / 3.4e12 = about 13 minutes.",
            "source": "mass-energy equivalence; Ember, Global "
                      "Electricity Review 2024",
        })
    findings = what_if_check(plan)
    board = Storyboard(title="copy-paste", shots=[
        Shot(shot_id=s["shot_id"], description=s["description"],
             duration=s["duration"], transition=s["transition"],
             camera=dict(s["camera"]), notes=s["notes"],
             poster=s["poster"]) for s in plan["shots"]])
    stills = what_if_stills_check(board)
    report = check_report(board, what_if=True)
    print("== WHAT IF EPISODE (copy-paste) ==")
    print("  title card: %s / %s" % tuple(plan["title_card"]))
    print("  words: %d, duration: %.1f s, shots: %d"
          % (plan["words"], plan["duration_s"], len(plan["shots"])))
    print("  formula check: %s"
          % ("PASS (0 findings)" if not findings
             else "%d findings" % len(findings)))
    for finding in findings:
        print("    [%s] %s: %s" % (finding["level"], finding["rule"],
                                   finding["message"]))
    print("  stills self-check: %s (%d data checks, %d manual points)"
          % ("PASS" if stills["passed"] else "FAIL",
             len(stills["checks"]), len(stills["manual"])))
    for check in stills["checks"]:
        print("    [point %d] %s: %s" % (check["point"], check["level"],
                                         check["message"]))
    print("  storyboard QA (what_if=True): passed=%s, errors=%d, "
          "warnings=%d" % (report["passed"], report["errors"],
                           report["warnings"]))
    os.makedirs(out_dir, exist_ok=True)
    plan_path = os.path.join(out_dir, "what_if_episode_plan.json")
    with open(plan_path, "w", encoding="utf-8") as fh:
        json.dump(plan, fh, indent=2, sort_keys=True, ensure_ascii=False)
    report_path = os.path.join(out_dir, "what_if_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump({"findings": findings, "stills": stills,
                   "report": report}, fh, indent=2, sort_keys=True,
                  ensure_ascii=False)
    # Title card: dusk gradient (purple to orange), title in capitals.
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        u = y / (h - 1)
        r = int(58 + (232 - 58) * u)
        g = int(32 + (118 - 32) * u)
        b = int(96 + (38 - 96) * u)
        for x in range(w):
            px[x, y] = (r, g, b)
    draw = ImageDraw.Draw(img)
    font_dir = "/usr/share/fonts/truetype/dejavu"
    small = ImageFont.truetype(os.path.join(font_dir, "DejaVuSans.ttf"),
                               64)
    big = ImageFont.truetype(os.path.join(font_dir, "DejaVuSans-Bold.ttf"),
                             120)
    line1, line2 = plan["title_card"]
    for text, font, y in ((line1, small, 820), (line2, big, 920)):
        box = draw.textbbox((0, 0), text, font=font)
        draw.text(((w - (box[2] - box[0])) / 2, y), text, font=font,
                  fill=(255, 244, 214))
    card_path = os.path.join(out_dir, "what_if_title_card.png")
    img.save(card_path)
    print("  wrote: %s" % plan_path)
    print("  wrote: %s" % report_path)
    print("  wrote: %s" % card_path)
    if findings or not stills["passed"] or not report["passed"]:
        raise SystemExit("what-if demo failed its own checks")
    return 0


def main():
    # 1. Direct: a portrait of the owner, as he usually appears.
    direction = direct(
        "the owner, a man with curly dark hair, in his everyday grey shirt",
    )
    print("== SHOT PLAN (Collier rules) ==")
    for key in ("view", "framing", "light", "palette", "background",
                "style", "mood", "subject"):
        print("  %s: %s" % (key, direction["shot_plan"][key]))
    print("  rules applied: %s" % ", ".join(direction["rules_applied"]))
    print()
    print("== IMAGE PROMPT ==")
    print(direction["image_prompt"])
    print()
    print("== NEGATIVE PROMPT ==")
    print(direction["negative_prompt"])
    print()

    # 2. Critique: observations of a generated image that violates the
    # direction on purpose (frontal, harsh flash, busy background,
    # caricature, flat black shadows) while keeping the likeness.
    observations = {
        "likeness": "recognizable, faithful likeness of the sitter",
        "usual_appearance": "grey shirt, as usual",
        "view": "frontal, front view",
        "background": "busy patterned wall with objects in the background",
        "light": "harsh flash from the front",
        "caricature": "exaggerated nose, caricature-like",
        "shadow": "flat black shadow, solid black mass",
    }
    result = critique(observations, direction)
    print("== CRITIQUE ==")
    print("verdict: %s" % result["verdict"])
    for check in result["checks"]:
        print("  [%s] %-16s %-7s %s" % (check["rule"], check["aspect"],
                                        check["status"], check["note"]))
    print()
    print("== REVISED PROMPT ==")
    print(result["revised_prompt"])
    print()
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "film_demo_out")
    return _what_if_demo(out_dir)


if __name__ == "__main__":
    sys.exit(main())
