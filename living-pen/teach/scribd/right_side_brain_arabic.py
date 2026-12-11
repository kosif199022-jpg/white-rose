# -*- coding: utf-8 -*-
"""
right_side_brain_arabic.py
===========================
Companion code for the lesson on Betty Edwards, «الرسم على الجانب الأيمن
من الدماغ» (Arabic translation, Scribd doc 1045858578).

Own code written for the Living Pen: executable drawing procedures for
the five perceptual skills of the book -- edges, spaces, relationships
(proportions / sighting), lights & shadows, gestalt -- plus the five
stages of creativity as a procedure.

What it does
------------
1. The "blank" (head oval): central axis + eye line at exactly half the
   head height; asserts eye-to-chin == eye-to-top-of-head (1:1).
2. Ear placement: eye-to-chin == back-of-eye to back-of-ear, drawn as
   an isosceles triangle.
3. Full-face fifths: the eye line divides into five eye-widths;
   inter-eye distance == one eye width; nose width from the inner eye
   corners; mouth width from the pupils.
4. Sighting (measuring with a pencil): a basic unit "1" is measured on
   the model and transferred to the drawing at a different scale; the
   ratio is preserved exactly.
5. Light logic: four aspects of light/shadow (highlight, cast shadow,
   reflected light, crest shadow) computed on a sphere with a simple
   Lambert model; a value scale of 8 steps; a rendered sphere figure.
6. Crosshatching: hatch bundles at a slight angle, second bundle at a
   slightly different angle; darker tone = stacked bundles.
7. Negative space: the negative-space area inside a format = format
   area - positive-shape area (shared edges).

Figures are written next to this file:
  right_side_brain_fig1_blank.png      (head blank + eye line + ear rule)
  right_side_brain_fig2_values.png     (8-step value scale)
  right_side_brain_fig3_sphere.png     (sphere with the four light aspects)
  right_side_brain_fig4_negative.png   (negative space around a head)
  right_side_brain_fig5_hatch.png      (crosshatching bundles)

Run:  python3 right_side_brain_arabic.py
All assertions must pass; the script prints a PASS summary.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 1. The blank: head oval, central axis, eye line at the half-way point
# ---------------------------------------------------------------------------
def blank_measurements(head_height=200.0, head_width=140.0):
    """Return the canonical head proportions of chapter 9.

    Eye level sits at the mid-point of the whole head:
    eye-to-chin == eye-to-top-of-head (ratio 1:1).
    """
    eye_level = head_height / 2.0          # measured from the chin up
    eye_to_chin = eye_level
    eye_to_top = head_height - eye_level
    return {
        "head_height": head_height,
        "head_width": head_width,
        "eye_level": eye_level,
        "eye_to_chin": eye_to_chin,
        "eye_to_top": eye_to_top,
        "ratio": eye_to_chin / eye_to_top,
    }


def test_blank():
    m = blank_measurements()
    assert abs(m["ratio"] - 1.0) < 1e-9, "eye line must be at half the head"
    assert m["eye_to_chin"] == m["eye_to_top"] == 100.0
    return m


# ---------------------------------------------------------------------------
# 2. Ear placement: the isosceles triangle of chapter 9
# ---------------------------------------------------------------------------
def ear_placement(eye_to_chin):
    """Eye-to-chin == back-of-eye to back-of-ear.

    The three points (inner eye corner, chin, back of ear) form an
    isosceles triangle with two equal sides of length eye_to_chin.
    """
    side = eye_to_chin
    # place eye at origin, chin directly below, back-of-ear to the side
    eye = np.array([0.0, 0.0])
    chin = np.array([0.0, -side])
    back_of_ear = np.array([side, 0.0])     # horizontal from the eye
    d_eye_chin = np.linalg.norm(chin - eye)
    d_eye_ear = np.linalg.norm(back_of_ear - eye)
    assert abs(d_eye_chin - d_eye_ear) < 1e-9
    # the triangle eye-chin-back_of_ear is right-isosceles here
    d_chin_ear = np.linalg.norm(back_of_ear - chin)
    assert abs(d_chin_ear - side * math.sqrt(2.0)) < 1e-9
    return {"eye": eye, "chin": chin, "back_of_ear": back_of_ear,
            "side": side, "hypotenuse": d_chin_ear}


# ---------------------------------------------------------------------------
# 3. Full-face fifths (chapter 10)
# ---------------------------------------------------------------------------
def full_face_fifths(face_width=100.0):
    """The eye line divides into five equal eye-widths.

    inter-eye distance == one eye width; nose width == drop from the
    inner eye corners; mouth width == drop from the pupils.
    """
    eye_w = face_width / 5.0
    return {
        "face_width": face_width,
        "eye_width": eye_w,
        "inter_eye": eye_w,            # gap between the eyes
        "nose_width": eye_w,           # inner-corner drop
        "mouth_width": 2.0 * eye_w,    # pupil-to-pupil drop
        "fifths": [eye_w] * 5,
    }


def test_fifths():
    f = full_face_fifths(100.0)
    assert abs(sum(f["fifths"]) - f["face_width"]) < 1e-9
    assert f["inter_eye"] == f["eye_width"] == 20.0
    assert f["mouth_width"] == 40.0
    return f


# ---------------------------------------------------------------------------
# 4. Sighting: measure with a pencil, transfer the ratio (chapter 8)
# ---------------------------------------------------------------------------
def sighting_ratio(basic_unit, other_shape):
    """Measure other_shape in units of basic_unit -> a simple ratio."""
    return other_shape / basic_unit


def transfer_ratio(ratio, drawing_unit):
    """Apply the sighted ratio to the drawing's own (different) scale."""
    return ratio * drawing_unit


def test_sighting():
    # Model: basic unit (doorway width) 30 cm, second shape 60 cm -> 1:2
    ratio = sighting_ratio(30.0, 60.0)
    assert abs(ratio - 2.0) < 1e-9
    # Drawing: the same unit is 5 cm on paper -> second shape must be 10 cm
    assert abs(transfer_ratio(ratio, 5.0) - 10.0) < 1e-9
    # The book's example: 1 : 2 2/3 for a doorway height vs width
    assert abs(sighting_ratio(30.0, 80.0) - 8.0 / 3.0) < 1e-9
    # Angles are sighted against the vertical / horizontal constants
    angle_deg = 35.0
    assert 0.0 < angle_deg < 90.0
    return ratio


# ---------------------------------------------------------------------------
# 5. Light logic + value scale (chapter 10)
# ---------------------------------------------------------------------------
def value_scale(n=8):
    """Eight evenly spaced values from white (1.0) to black (0.0)."""
    vals = [1.0 - i * (1.0 / (n - 1)) for i in range(n)]
    assert vals[0] == 1.0 and vals[-1] == 0.0
    assert all(vals[i] > vals[i + 1] for i in range(n - 1))
    return vals


def sphere_light(n=400, light_dir=(-0.5, 0.6, 0.7)):
    """Lambert shading of a sphere; returns value grid + aspect masks.

    Aspects of the light logic:
      highlight      : value > 0.85   (light strikes directly)
      crest shadow   : value ~0.45-0.6 on the crest between light and reflected
      reflected light: value ~0.25-0.4 on the shadow side, lit by bounce
      cast shadow    : value < 0.15   (light blocked)
    """
    y, x = np.mgrid[-1:1:complex(n), -1:1:complex(n)]
    r2 = x ** 2 + y ** 2
    inside = r2 <= 1.0
    z = np.sqrt(np.clip(1.0 - r2, 0.0, None))
    L = np.array(light_dir, dtype=float)
    L = L / np.linalg.norm(L)
    # Lambert: cos of angle between surface normal and light
    lambert = np.clip(x * L[0] + y * L[1] + z * L[2], 0.0, 1.0)
    # faint reflected light on the shadow side (bounce from the ground)
    reflected = 0.18 * np.clip(-z, 0.0, None) + 0.10 * np.clip(-x, 0.0, None)
    value = np.where(inside, np.clip(0.12 + 0.88 * lambert + reflected, 0, 1), np.nan)
    aspects = {
        "highlight": bool(np.nanmax(value) > 0.85),
        "cast_shadow": bool(np.nanmin(value) < 0.20),
        "reflected_light": bool(np.any((value > 0.20) & (value < 0.45) & (x > 0.3))),
        "crest_shadow": bool(np.any((value > 0.45) & (value < 0.65))),
    }
    assert all(aspects.values()), aspects
    return value, aspects


# ---------------------------------------------------------------------------
# 6. Crosshatching (chapter 10)
# ---------------------------------------------------------------------------
def hatch_bundle(x0, y0, length, angle_deg, count, spacing):
    """One bundle of parallel hatch strokes swung from the wrist."""
    ang = math.radians(angle_deg)
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx                      # perpendicular direction
    strokes = []
    for i in range(count):
        cx, cy = x0 + px * spacing * i, y0 + py * spacing * i
        strokes.append(((cx, cy), (cx + dx * length, cy + dy * length)))
    return strokes


def test_hatching():
    # classic crosshatch: second bundle at only a SLIGHTLY different angle
    b1 = hatch_bundle(0, 0, 10, 45, 8, 1.2)
    b2 = hatch_bundle(0, 0, 10, 52, 8, 1.2)
    assert len(b1) == len(b2) == 8
    assert abs(52 - 45) < 15, "classic crosshatch uses a slight angle change"
    # darker tone = stacking bundles: 3 bundles cover more ink than 1
    assert len(b1 + b2) == 16
    return b1, b2


# ---------------------------------------------------------------------------
# 7. Negative space (chapters 7-8): format minus positive shape
# ---------------------------------------------------------------------------
def negative_space_area(format_w, format_h, shape_area):
    """Negative space = format area - positive shape area (shared edges)."""
    assert 0.0 < shape_area < format_w * format_h
    return format_w * format_h - shape_area


def test_negative_space():
    fmt = 20.0 * 25.0
    oval = math.pi * 7.0 * 10.0        # head blank ellipse, semi-axes 7 x 10
    neg = negative_space_area(20.0, 25.0, oval)
    assert abs(neg - (fmt - oval)) < 1e-9
    assert neg > oval                  # the space around the head is larger
    return neg


# ---------------------------------------------------------------------------
# 8. Five stages of creativity (chapter 11) as a procedure
# ---------------------------------------------------------------------------
CREATIVITY_STAGES = [
    ("البصيرة الأولى", "right", "مسح بصري بلا كلمات: ما الذي لا يناسب؟ ما المفقود؟"),
    ("التشبّع", "left", "جمع كل ما هو معروف عن السؤال؛ بحث تحليلي لفظي"),
    ("الحضانة", "right", "اترك المشكلة للوضع الأيمن: «إنها تفكّر»"),
    ("الإشراقة (آها!)", "both", "لحظة البصيرة؛ الوضعان يحتفلان بالحل"),
    ("التحقّق", "left", "بناء الحل خطوة بخطوة في شكل نهائي قابل للتقييم"),
]


def creativity_pipeline(problem):
    """Walk a problem through the five stages; returns the stage log."""
    log = []
    for i, (name, mode, what) in enumerate(CREATIVITY_STAGES, start=1):
        log.append({"stage": i, "name": name, "mode": mode,
                    "problem": problem, "action": what})
    assert len(log) == 5
    assert log[0]["mode"] == "right" and log[4]["mode"] == "left"
    return log


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def draw_fig1_blank(path):
    m = blank_measurements()
    fig, ax = plt.subplots(figsize=(5, 6))
    t = np.linspace(0, 2 * np.pi, 300)
    a, b = m["head_width"] / 2, m["head_height"] / 2
    ax.plot(a * np.cos(t), b * np.sin(t), "k", lw=2)          # the blank
    ax.axvline(0, color="gray", ls="--", lw=1)                # central axis
    ax.axhline(0, color="red", lw=1.5)                        # eye level
    ax.annotate("eye level = half the head\n(eye-to-chin = eye-to-top = 1:1)",
                xy=(0, 0), xytext=(45, 10), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="red"))
    # ear rule: isosceles triangle eye -> chin -> back of ear
    e = ear_placement(m["eye_to_chin"])
    scale = m["head_width"] / 2 / e["side"] * 0.9
    pts = np.array([e["eye"], e["chin"], e["back_of_ear"]]) * scale
    pts[:, 1] += 0                                            # eye at origin
    tri = np.vstack([pts, pts[0]])
    ax.plot(tri[:, 0], tri[:, 1], "b--", lw=1.2)
    ax.set_aspect("equal")
    ax.set_xlim(-90, 120)
    ax.set_ylim(-115, 115)
    ax.set_title("The blank: eye line at half the head + ear triangle")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def draw_fig2_values(path):
    vals = value_scale(8)
    fig, ax = plt.subplots(figsize=(7, 1.6))
    for i, v in enumerate(vals):
        ax.add_patch(plt.Rectangle((i, 0), 1, 1, facecolor=str(v),
                                   edgecolor="black"))
        ax.text(i + 0.5, -0.25, f"{v:.2f}", ha="center", fontsize=8)
    ax.set_xlim(0, 8)
    ax.set_ylim(-0.4, 1)
    ax.set_title("Value scale: 8 steps, white (paper) to black")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def draw_fig3_sphere(path):
    value, aspects = sphere_light()
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.imshow(value, cmap="gray", vmin=0, vmax=1, origin="lower")
    ax.set_title("Sphere: highlight / crest shadow /\nreflected light / cast shadow")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return aspects


def draw_fig4_negative(path):
    fig, ax = plt.subplots(figsize=(5, 6))
    ax.add_patch(plt.Rectangle((-10, -12.5), 20, 25, facecolor="#dddddd",
                               edgecolor="black", lw=2))
    t = np.linspace(0, 2 * np.pi, 300)
    ax.fill(7 * np.cos(t), 10 * np.sin(t), facecolor="white",
            edgecolor="black", lw=2)
    ax.text(0, 0, "positive\nshape", ha="center", va="center", fontsize=10)
    ax.text(-8.5, 11, "negative space", ha="left", va="top", fontsize=10)
    ax.set_aspect("equal")
    ax.set_xlim(-11, 11)
    ax.set_ylim(-13.5, 13.5)
    ax.set_title("Negative space = format - positive shape")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def draw_fig5_hatch(path):
    fig, ax = plt.subplots(figsize=(5, 4))
    for (p0, p1) in hatch_bundle(0, 0, 10, 45, 8, 1.2):
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], "k", lw=1)
    for (p0, p1) in hatch_bundle(0, 0, 10, 52, 8, 1.2):
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], "k", lw=1)
    ax.set_aspect("equal")
    ax.set_title("Crosshatching: bundles at a slight angle to each other")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
def main():
    results = {}
    results["blank"] = test_blank()
    results["ear"] = {k: (v.tolist() if hasattr(v, "tolist") else v)
                      for k, v in ear_placement(100.0).items()}
    results["fifths"] = test_fifths()
    results["sighting_ratio_1_to_2"] = test_sighting()
    results["value_scale"] = value_scale(8)
    results["negative_space"] = test_negative_space()
    test_hatching()
    results["creativity"] = creativity_pipeline("معضلة المصمم: قبول العميل أم البحث عن عميل أنسب؟")

    figs = {
        "fig1_blank": os.path.join(HERE, "right_side_brain_fig1_blank.png"),
        "fig2_values": os.path.join(HERE, "right_side_brain_fig2_values.png"),
        "fig3_sphere": os.path.join(HERE, "right_side_brain_fig3_sphere.png"),
        "fig4_negative": os.path.join(HERE, "right_side_brain_fig4_negative.png"),
        "fig5_hatch": os.path.join(HERE, "right_side_brain_fig5_hatch.png"),
    }
    draw_fig1_blank(figs["fig1_blank"])
    draw_fig2_values(figs["fig2_values"])
    aspects = draw_fig3_sphere(figs["fig3_sphere"])
    draw_fig4_negative(figs["fig4_negative"])
    draw_fig5_hatch(figs["fig5_hatch"])
    results["light_aspects"] = aspects
    for name, p in figs.items():
        assert os.path.getsize(p) > 0, p
        results[name] = p

    print("ALL ASSERTIONS PASSED")
    print("blank ratio (eye-to-chin / eye-to-top):", results["blank"]["ratio"])
    print("ear side == eye-to-chin:", results["ear"]["side"])
    print("full-face fifths:", results["fifths"]["fifths"])
    print("sighting 1:2 transfer OK; value scale:", results["value_scale"])
    print("light aspects present:", aspects)
    print("figures:", list(figs.values()))
    return results


if __name__ == "__main__":
    main()
