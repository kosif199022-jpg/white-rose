#!/usr/bin/env python3
"""Maharat Al-Dua engine demo (lesson: maharat-al-dua-v2).

Original demo code written for the lesson. It exercises the REAL installed
engine modules (~/workspace/custom-skills/maharat-al-dua/scripts/dua_engine/)
on synthetic data — no video file needed:
  1. shots.detect on a synthetic 90-frame sequence (cut + dip to black),
  2. fontmatch.render_mask + iou on a real library font (same font = 1.0,
     different font < 1.0), library size from the 1,076-font index,
  3. build.leak_metrics white/black stray test on a clean sprite vs a sprite
     with one deliberate stray dot,
  4. common.sim_matrix / affine_to_sim round-trip (the tracking transform).

Run with the skill venv (it holds cv2):
  ~/workspace/custom-skills/maharat-al-dua/.venv/bin/python maharat_al_dua_demo.py
Exit 0. Figure: teach/attachments/maharat_al_dua_demo.png (white/black sheet).
"""
import os
import sys

import cv2
import numpy as np

SKILL = os.path.expanduser("~/workspace/custom-skills/maharat-al-dua")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
FONTS_ROOT = os.path.expanduser("~/workspace/red-rose-dua/library/fonts/fonts-library-v1")
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "maharat_al_dua_demo.png")

from dua_engine import build as buildmod
from dua_engine import common, fontmatch
from dua_engine import shots as shotmod

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok)))
    print(("  PASS " if ok else "  FAIL ") + name + ((" — " + str(detail)) if detail else ""))


def main():
    rng = np.random.default_rng(7)
    # --- 1. shot / transition detection on synthetic frames ----------------
    # 90 frames at 30 fps, 72x128: shot A warm, cut at 30 to shot B cool,
    # dip to black frames 60-74, shot C warm again.
    frames = []
    for f in range(90):
        base = np.zeros((72, 128, 3), np.uint8)
        if f < 30:
            base[:] = (40, 90, 180)      # warm (BGR)
        elif f < 60:
            base[:] = (170, 120, 40)     # cool
        else:
            base[:] = (50, 100, 190)
        if 60 <= f <= 74:                # dip to black
            g = abs(f - 67) / 7.0
            base = (base.astype(np.float32) * min(1.0, g)).astype(np.uint8)
        noise = rng.integers(0, 6, base.shape, dtype=np.uint8)
        frames.append(cv2.add(base, noise))
    small = np.stack(frames)
    found_shots, trans, _sig = shotmod.detect(small, 30)
    kinds = [(t["kind"], t["at"]) for t in trans]
    print("shots:", [(s["start"], s["end"]) for s in found_shots])
    print("transitions:", kinds)
    check("cut detected exactly at frame 30", any(k == "cut" and a == 30 for k, a in kinds), kinds)
    check("dip_black detected in the dip region 60-75", any(k == "dip_black" and 60 <= a <= 75 for k, a in kinds), kinds)
    # Observed behaviour (not a failure): a mid-shot dip is split — the steep
    # fall reads as a cut at the dip start (60) plus the dip at recovery (68),
    # so 4 shots, not 3. In the bench the dip straddles the cut, so no split.

    # --- 2. font matching: render + IoU -----------------------------------
    lib = fontmatch.load_library(FONTS_ROOT)
    lib_all = fontmatch.load_library(FONTS_ROOT, arabic_only=False)
    print("library fonts: arabic", len(lib), "| all", len(lib_all), "| index entries 1076")
    # Reconciliation (verified): index 1076 = 954 loadable + 81 files missing on
    # disk + 41 glyph fonts excluded by design (glyph_font=True).
    check("library loads 954 fonts (951 Arabic)", len(lib_all) == 954 and len(lib) == 951,
          (len(lib_all), len(lib)))
    text = "اللهم"
    f1 = next(f for f in lib if fontmatch.has_glyphs(f["path"], text))
    f2 = next(f for f in lib if f["path"] != f1["path"] and fontmatch.has_glyphs(f["path"], text))
    m1 = fontmatch.render_mask(f1["path"], text, 48, stroke_px=2.0)
    m1b = fontmatch.render_mask(f1["path"], text, 48, stroke_px=2.0)
    m2 = fontmatch.render_mask(f2["path"], text, 48, stroke_px=2.0)
    iou_same = fontmatch.iou(m1[0], m1b[0])
    # align different-font masks by centre-crop to the smaller shape
    a, b = m1[0], m2[0]
    h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
    iou_diff = fontmatch.iou(a[:h, :w], b[:h, :w])
    print("font 1:", f1["name"], "| font 2:", f2["name"])
    print("IoU same font:", round(iou_same, 4), "| IoU different font:", round(iou_diff, 4))
    check("same font, same text: IoU == 1.0", iou_same > 0.999, round(iou_same, 4))
    check("different font: IoU < 1.0", iou_diff < 0.999, round(iou_diff, 4))
    check("different font: IoU still high (same word)", iou_diff > 0.5, round(iou_diff, 4))

    # --- 3. white/black stray test ----------------------------------------
    h, w = 200, 400
    sprite = np.zeros((h, w, 4), np.float32)
    cv2.circle(sprite, (200, 100), 60, (255, 255, 255, 255), -1)  # body
    lm_clean = buildmod.leak_metrics(sprite)
    print("clean sprite stray:", lm_clean)
    check("clean sprite: 0 stray pieces", lm_clean["stray"] == 0, lm_clean)
    sprite2 = sprite.copy()
    cv2.circle(sprite2, (30, 30), 2, (255, 255, 255, 255), -1)    # stray dot, far away
    # (radius 2: ~12 px < 0.2% of the ~11,300 px body, so it counts as stray;
    #  a radius-4 dot is ~50 px and is above the tiny-piece threshold.)
    lm_stray = buildmod.leak_metrics(sprite2)
    print("stray-dot sprite:", lm_stray)
    check("stray dot detected (1 stray)", lm_stray["stray"] == 1, lm_stray)
    buildmod.white_black_sheet(sprite, FIG, "dua sprite white/black")
    check("white/black sheet written", os.path.getsize(FIG) > 1000, os.path.getsize(FIG))

    # --- 4. tracking transform round-trip ----------------------------------
    # NOTE: sim_matrix takes rotation in RADIANS about (cx, cy); affine_to_sim
    # returns (scale, rot_radians, tx, ty) of the ORIGIN, not the centre-based
    # translation — so compare scale/rotation and the origin translation from
    # the same formula.
    import math
    rot = math.radians(2.0)
    M = common.sim_matrix(1.05, 12.0, -7.0, rot=rot, cx=100.0, cy=100.0)
    s, r2, tx_o, ty_o = common.affine_to_sim(M)
    c, n = math.cos(rot) * 1.05, math.sin(rot) * 1.05
    exp_tx = 100.0 - c * 100.0 + n * 100.0 + 12.0
    exp_ty = 100.0 - n * 100.0 - c * 100.0 - 7.0
    print("recovered: s=%.4f rot=%.4f rad tx=%.2f ty=%.2f" % (s, r2, tx_o, ty_o))
    check("similarity round-trip: scale ~1.05", abs(s - 1.05) < 0.01, round(s, 4))
    check("similarity round-trip: rotation ~2 deg", abs(math.degrees(r2) - 2.0) < 0.05,
          round(math.degrees(r2), 3))
    check("similarity round-trip: origin translation", abs(tx_o - exp_tx) < 0.01
          and abs(ty_o - exp_ty) < 0.01, (round(tx_o, 2), round(ty_o, 2)))

    n_ok = sum(1 for _, ok in CHECKS if ok)
    print("checks: %d/%d passed" % (n_ok, len(CHECKS)))
    return 0 if n_ok == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
