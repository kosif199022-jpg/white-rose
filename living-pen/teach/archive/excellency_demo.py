#!/usr/bin/env python3
"""excellency_demo.py — executable procedures from The Excellency of the
Pen and Pencil (London, 1668, anonymous), re-implemented from scratch.

The book is the earliest technique text in the archive.org drawing slice:
five books — I. Drawing with pen and pastils, II. Etching (Hollar's
ground) and graving, III. Limning in water-colours, IV. Painting in
oils, V. Washing maps and printed pictures, plus cleansing old paintings.

Rules encoded (see lesson excellency-of-pen-and-pencil-1668.md):
  R1  three-stage drawing: charcoal touch-out, black-lead second pass,
      raven-quill pen finish (pen cannot be altered); willow charcoal,
      sharp point, light touch — Book I ch. III
  R2  pastils: colour + plaster of Paris, stiff as clay, rolled to the
      bigness of a tobacco-pipe shank, dried in sun or wind — I.III
  R6  face in thirds: forehead / brow-to-nose / nose-to-chin; eyes one
      eye apart; nostril under the inner corner of the eye — I.V
  R8  body = 8 heads tall; arm span = whole body; hand = face length;
      child = 5 heads (Lomantius); draw the weight-bearing leg first
      — I.V
  R9  shadows always one way through the whole work; shadows grow
      fainter with distance; circular bodies take circular shadows —
      I.VI
  R10 drapery: outlines first, great folds first, then break great
      folds into lesser; close-fitting cloth takes no folds — I.VII
  R11 landscape: fair horizon, sun from a hill, moon/stars only in
      night-pieces; lessen bodies with distance till sky meets earth
      — I.VIII
  R12 Hollar's ground: 3 parts virgin wax, 1 asphaltum, 1 best
      mastic (or swap 1/3 asphaltum for clear refined rosin) — II.I
  R13 copper: scour with burnt charcoal + clean water, chalk it, never
      touch with fingers before the ground is on — II.I
  R14 lay the ground on warm copper, smooth with a duck's wing
      feather; if the ground smokes the moisture is burnt away and
      the ground will fly up — II.I
  R15 whiten with white-lead + gum-water; transfer with red chalk on
      the back + blunt needle — II.I
  R18 etch: wax wall round the plate; fine work = 1 part fresh aqua
      fortis to 2 parts used; coarse work = fresh only — II.I
  R17 never let the ground lie 3-4 months, and keep the plate from
      frost, or the ground rises and the bite fails — II.I
  R20 gravers: square = broad shallow stroke; lozenge = deep narrow
      stroke; a middle size gives life and force — II.II
  R21 hold the graver: haft against the ball of the thumb, fore-finger
      guides; for winding strokes hold hand still and turn the plate
      on the sand cushion — II.II
  R22 a graver that breaks often is tempered too hard: heat till
      yellowish, quench in water — II.II
  R24 limning: two gum-waters always by you, strong and weak; a
      third mixed at pleasure — III.I
  R27 tempering test: colour dry in the shell — if it rubs off, more
      gum; if it glitters, too much gum; hard colours (lake, umber)
      get sugar-candy so they do not crack — III.II
  R28 brush test: wet the pencil, draw through the lips; a good one
      comes to a point as small as a hair — III.II
  R29 light: fair, large, clear sky-light from above, northerly not
      southerly; begin and end by the same light; desk so the left
      arm is to the light; sitter no more than two yards off — III.III
  R30 three sittings: 1st dead-colour ~2 h; 2nd sweeten ~4-5 h;
      3rd finish ~3 h; deep shadows (eyes, brows, hair, ears) last;
      flesh-colour always lighter than the sitter — III.IV
  R33 oil: grind most colours in linseed oil; white lead for linen
      in walnut oil (linseed turns it yellow) — IV.I
  R35 palette order: vermilion, lake, burnt ochre, India red, pink,
      umber, blacks, smalt; white next the thumb — IV.III
  R36 four complexions: fair (white + 2x vermilion + lake), swarthy
      (+ burnt ochre), tawny (umber + burnt ochre shadows), black
      (heighten by degrees from white + burnt ochre + lake + black)
      — IV.III
  R38 paint a face light to dark: lightest parts, then mean parts,
      then reddest; faint green shadows where red is not required;
      trace features with lake; sweeten with a great fitch pencil
      — IV.V
  R40 oil colours skin over if unused: keep ground colours 3-4 inches
      under fair water — IV.VII
  R41 cleanse old paintings gently with sifted white wood-ash or
      smalt and a sponge; never soap, ash and a brush; varnish only
      with what can be washed off again (gum-water, size-jelly, egg
      white) — IV, Discovery
  R43 wash maps: wet the paper first with alum-water (quarter pint
      alum to a quart of water) so colours do not sink in — V.I
  R45 every colour shadows itself: take the thinnest of the colour
      for the light, the thickest bottom for the shadow — V.II
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Rectangle, Wedge

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    assert os.path.isfile(path) and os.path.getsize(path) > 0
    with open(path, "rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n", name
    print(f"figure OK: {name} ({os.path.getsize(path)} bytes)")
    return path


# ---------------------------------------------------------------- fig 1
# Pen vs pencil: three stages + face thirds + 8-head proportion.
def fig1():
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    fig.suptitle("Book I — Drawing: charcoal, black-lead, pen (three stages)",
                 fontsize=13, fontweight="bold")

    # --- panel A: three strokes of increasing permanence
    ax = axes[0]
    ax.set_title("A. Three stages, one draught", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    # stage 1: charcoal, light, erasable (duck feather / bread crumbs)
    t = np.linspace(0, 1, 60)
    x = 1 + 8 * t
    y = 8 - 1.5 * np.sin(np.pi * t) - 0.4 * t
    ax.plot(x, y, color="#9a9a9a", lw=5, alpha=0.45,
            solid_capstyle="round", label="1 charcoal — touch lightly")
    # stage 2: black-lead, more exact
    ax.plot(x, y - 1.8, color="#555555", lw=2.2, alpha=0.85,
            label="2 black-lead — go over more exactly")
    # stage 3: raven quill pen, neat, no altering
    ax.plot(x, y - 3.6, color="#111111", lw=1.1,
            label="3 raven-quill pen — finish, no altering")
    ax.text(5, 9.4, "charcoal: wipe out with a duck's wing feather",
            ha="center", fontsize=8, color="#666666")
    ax.text(5, 7.3, "black-lead: thicker than the pen line —",
            ha="center", fontsize=8, color="#666666")
    ax.text(5, 6.9, "rub off crumbs of white bread when dry",
            ha="center", fontsize=8, color="#666666")
    ax.text(5, 5.4, "pen: a raven's quill strikes a neater",
            ha="center", fontsize=8, color="#111111")
    ax.text(5, 5.0, "stroke than the common quill",
            ha="center", fontsize=8, color="#111111")
    ax.text(5, 1.2, "pastils: colour + plaster of Paris,\nrolled to a tobacco-pipe shank,\ndried in sun or wind",
            ha="center", fontsize=8, style="italic", color="#444444")

    # --- panel B: face in thirds (oval divided in three equal parts)
    ax = axes[1]
    ax.set_title("B. Fore-right face: oval in three equal thirds",
                 fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
    cx, cy, w, h = 5.0, 5.0, 3.2, 4.2
    ax.add_patch(Ellipse((cx, cy), w * 2, h * 2, fill=False, ec="#111111", lw=1.4))
    thirds = [cy + h / 3, cy - h / 3]
    for yy in thirds:
        ax.plot([cx - w, cx + w], [yy, yy], color="#888888", lw=0.8, ls="--")
    # eyes in the first third, one eye apart
    eye_w, eye_h = 0.62, 0.22
    for ex in (cx - 0.85, cx + 0.85):
        ax.add_patch(Ellipse((ex, cy + h / 3 + 0.55), eye_w * 2, eye_h * 2,
                             fill=False, ec="#111111", lw=1.2))
        ax.plot([ex - 0.12, ex + 0.12], [cy + h / 3 + 0.55] * 2,
                color="#111111", lw=1.0)
    ax.plot([cx - 0.85, cx + 0.85], [cy + h / 3 + 0.55] * 2,
            color="#c0392b", lw=0.7, ls=":")
    ax.text(cx, cy + h / 3 + 1.35, "eyes: one eye apart", ha="center",
            fontsize=8, color="#c0392b")
    # nose: nostrils under the inner corners of the eyes
    ax.plot([cx, cx], [cy + h / 3, cy - h / 3 + 0.5], color="#111111", lw=1.0)
    ax.plot([cx - 0.35, cx + 0.35], [cy - h / 3 + 0.5] * 2, color="#111111", lw=1.0)
    ax.plot([cx - 0.85, cx - 0.85], [cy + h / 3 + 0.55, cy - h / 3 + 0.5],
            color="#c0392b", lw=0.7, ls=":")
    ax.plot([cx + 0.85, cx + 0.85], [cy + h / 3 + 0.55, cy - h / 3 + 0.5],
            color="#c0392b", lw=0.7, ls=":")
    ax.text(cx + 2.6, cy - 0.6, "nostril exactly\nunder inner eye corner",
            fontsize=8, color="#c0392b", va="center")
    # mouth in the third third
    ax.plot([cx - 0.7, cx + 0.7], [cy - h + 1.15] * 2, color="#111111", lw=1.2)
    ax.text(cx, cy + h - 0.55, "1 forehead", ha="center", fontsize=8)
    ax.text(cx, cy + 0.15, "2 brow to nose", ha="center", fontsize=8)
    ax.text(cx + 2.55, cy - h + 0.75, "3 nose\nto chin", ha="center", fontsize=8)
    ax.text(cx, 0.15, "smile: mouth corners turn up;\nfrown: brow bends and wrinkles",
            ha="center", fontsize=7.5, style="italic", color="#444444")

    # --- panel C: eight heads; span = height; hand = face
    ax = axes[2]
    ax.set_title("C. Man = 8 heads; span = height; hand = face",
                 fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
    head = 1.0
    total = 8 * head
    y0 = 0.6
    # head units
    for i in range(8):
        yy = y0 + i * head
        ax.add_patch(Rectangle((3.6, yy), 2.8, head, fill=False,
                               ec="#bbbbbb", lw=0.6))
        ax.text(3.45, yy + 0.5, str(i + 1), ha="right", va="center",
                fontsize=8, color="#888888")
    # stick figure, 8 heads tall, arms extended = height
    ax.add_patch(Circle((5.0, y0 + 7.5), 0.5, fill=False, ec="#111111", lw=1.4))
    ax.plot([5.0, 5.0], [y0 + 7.0, y0 + 3.0], color="#111111", lw=1.4)
    ax.plot([5.0, 1.2], [y0 + 6.4, y0 + 6.4], color="#111111", lw=1.4)
    ax.plot([5.0, 8.8], [y0 + 6.4, y0 + 6.4], color="#111111", lw=1.4)
    ax.plot([5.0, 4.2], [y0 + 3.0, y0 + 0.0], color="#c0392b", lw=2.0)
    ax.plot([5.0, 5.8], [y0 + 3.0, y0 + 0.0], color="#111111", lw=1.4)
    ax.text(5.0, y0 + 8.35, "head = 1/8", ha="center", fontsize=8)
    ax.plot([1.2, 8.8], [y0 + 9.0, y0 + 9.0], color="#2e7d32", lw=1.0, ls="--")
    ax.text(5.0, 9.25, "arms extended = whole body", ha="center",
            fontsize=8, color="#2e7d32")
    ax.text(5.0, 0.15, "draw the weight-bearing leg first,\nor the figure falls",
            ha="center", fontsize=8, style="italic", color="#c0392b")
    ax.text(8.95, y0 + 4.0, "child =\n5 heads\n(Lomantinus)",
            fontsize=8, color="#444444", va="center")

    fig.tight_layout()
    return save(fig, "excellency-fig1-pen-pencil.png")


# ---------------------------------------------------------------- fig 2
# Etching (Hollar's ground, wax wall, aqua fortis) + graving.
def fig2():
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    fig.suptitle("Book II — Etching with aqua fortis, and graving",
                 fontsize=13, fontweight="bold")

    # --- panel A: Hollar's ground recipe (3 : 1 : 1)
    ax = axes[0]
    ax.set_title("A. Mr Hollar's ground — 3 : 1 : 1", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    parts = [("Virgin wax", 3, "#f4d35e"), ("Asphaltum", 1, "#3d2b1f"),
             ("Mastic", 1, "#c98f4e")]
    x = 1.0
    for name, n, col in parts:
        wdt = n * 1.7
        ax.add_patch(Rectangle((x, 4.0), wdt, 3.2, facecolor=col,
                               edgecolor="#111111", lw=1.0))
        ax.text(x + wdt / 2, 5.6, f"{n}", ha="center", va="center",
                fontsize=14, fontweight="bold",
                color="white" if col == "#3d2b1f" else "#111111")
        ax.text(x + wdt / 2, 3.4, name, ha="center", fontsize=9)
        x += wdt + 0.25
    ax.text(5, 8.6, "melt wax in a clean pipkin, stir in the powders,\n"
            "pour into clean water (not the dregs), work into a ball",
            ha="center", fontsize=8.5, color="#444444")
    ax.text(5, 2.1, "or: take away a third of the asphaltum and\n"
            "put clear refined rosin instead —\nthe ground is easier to see through",
            ha="center", fontsize=8, style="italic", color="#444444")
    ax.text(5, 0.7, "strain the ground through a doubled rag\ntied with thread — no dregs or knots",
            ha="center", fontsize=8.5, color="#444444")

    # --- panel B: copper plate, wax wall, aqua fortis bath
    ax = axes[1]
    ax.set_title("B. Wax wall + aqua fortis", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((1.5, 2.5), 7.0, 5.0, facecolor="#b87333",
                           edgecolor="#7a4a1f", lw=2))
    ax.add_patch(Rectangle((1.5, 2.5), 7.0, 5.0, fill=False,
                           edgecolor="#2e7d32", lw=5))
    # etched lines in the copper
    rng = np.random.default_rng(7)
    for _ in range(14):
        xs = np.sort(rng.uniform(2.0, 8.0, 4))
        ys = 3.2 + rng.uniform(0, 3.6, 4)
        ax.plot(xs, ys, color="#5d3a1a", lw=0.9, alpha=0.8)
    ax.text(5, 8.3, "green-wax wall keeps the aqua fortis in",
            ha="center", fontsize=9, color="#2e7d32")
    ax.text(5, 1.7, "fine work: 1 part fresh aqua fortis\nto 2 parts used (or wine-vinegar)",
            ha="center", fontsize=8.5, color="#444444")
    ax.text(5, 0.7, "coarse work: fresh aqua fortis only",
            ha="center", fontsize=8.5, color="#444444")
    ax.text(5, 9.3, "stop-out faint parts with candle-grease\n+ a little ground, then bite again",
            ha="center", fontsize=8.5, style="italic", color="#444444")

    # --- panel C: square vs lozenge graver strokes
    ax = axes[2]
    ax.set_title("C. Gravers: square vs lozenge", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    # square graver: broad shallow hatch
    for i, yy in enumerate(np.linspace(8.2, 6.6, 5)):
        ax.plot([1.0, 4.2], [yy, yy], color="#111111", lw=4.5, alpha=0.75,
                solid_capstyle="butt")
    ax.add_patch(Rectangle((1.0, 5.9), 3.2, 0.5, fill=False, ec="#111111", lw=1))
    ax.text(2.6, 6.2, "square", ha="center", fontsize=9)
    ax.text(2.6, 5.4, "broad, shallow stroke", ha="center", fontsize=8.5,
            color="#444444")
    # lozenge graver: deep narrow hatch
    for i, yy in enumerate(np.linspace(4.6, 3.0, 5)):
        ax.plot([1.0, 4.2], [yy, yy], color="#111111", lw=1.1, alpha=0.9)
    ax.add_patch(Rectangle((1.0, 2.3), 3.2, 0.5, fill=False, ec="#111111", lw=1))
    ax.text(2.6, 2.6, "lozenge", ha="center", fontsize=9)
    ax.text(2.6, 1.8, "deep, narrow stroke", ha="center", fontsize=8.5,
            color="#444444")
    ax.text(7.0, 8.2, "a graver between\nthe two gives life\nand force", ha="center",
            fontsize=9, style="italic", color="#444444")
    ax.text(7.0, 5.6, "haft against the ball\nof the thumb;\nfore-finger guides",
            ha="center", fontsize=8.5, color="#444444")
    ax.text(7.0, 3.4, "winding strokes:\nhold the hand still,\nturn the plate on\nthe sand cushion",
            ha="center", fontsize=8.5, color="#444444")
    ax.text(7.0, 0.9, "breaks often = too hard:\nheat till yellowish,\nquench in water",
            ha="center", fontsize=8.5, color="#c0392b")

    fig.tight_layout()
    return save(fig, "excellency-fig2-etching-engraving.png")


# ---------------------------------------------------------------- fig 3
# Limning: three sittings, gum-water test, north light, flesh-colour ladder.
def fig3():
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    fig.suptitle("Book III — Limning in water-colours: three sittings",
                 fontsize=13, fontweight="bold")

    # --- panel A: three sittings timeline
    ax = axes[0]
    ax.set_title("A. Three sittings to finish a face", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    sittings = [("1st sitting", "dead-colour", "~2 hours", "#f2c9a0", 2.0),
                ("2nd sitting", "sweeten, drive\ncolours together", "~4–5 h",
                 "#e8a06a", 4.5),
                ("3rd sitting", "finish: deep shadows,\nscars, moles", "~3 hours",
                 "#c97b4a", 3.0)]
    y = 8.6
    for name, what, hrs, col, h in sittings:
        ax.add_patch(FancyBboxPatch((1.0, y - 1.5), 8.0, 1.6,
                                    boxstyle="round,pad=0.08",
                                    facecolor=col, edgecolor="#111111", lw=1))
        ax.text(1.25, y - 0.7, name, fontsize=9, fontweight="bold",
                va="center", ha="left")
        ax.text(5.9, y - 0.7, what, fontsize=8, va="center", ha="center")
        ax.text(8.6, y - 0.7, hrs, fontsize=8.5, va="center", ha="right")
        y -= 2.2
    ax.text(5, 1.6, "deep shadows last: eyes, eye-brows,\nhair, ears — not till curtain\nand drapery are finished",
            ha="center", fontsize=8.5, style="italic", color="#444444")
    ax.text(5, 0.3, "same place, same posture, same light each sitting",
            ha="center", fontsize=8.5, color="#444444")

    # --- panel B: gum-water test + flesh-colour ladder
    ax = axes[1]
    ax.set_title("B. Tempering: the shell test", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.add_patch(Ellipse((5, 7.6), 8.2, 2.6, facecolor="#f7f3ea",
                         edgecolor="#111111", lw=1.2))
    ax.text(5, 8.3, "colour dry in the shell", ha="center", fontsize=9,
            fontweight="bold")
    ax.text(5, 7.6, "rubs off → add stronger gum-water", ha="center",
            fontsize=8, color="#c0392b")
    ax.text(5, 7.05, "glitters → too much gum: temper with water only",
            ha="center", fontsize=7.5, color="#2e7d32")
    ax.text(5, 5.9, "lake / umber crack when dry →\na little powdered sugar-candy",
            ha="center", fontsize=8.5, color="#444444")
    ax.text(5, 5.0, "two gum-waters always by you: strong and weak",
            ha="center", fontsize=8.5, style="italic", color="#444444")
    # flesh-colour ladder, lighter than the sitter
    ladder = ["#fbe3c8", "#f5cfa4", "#ecb183", "#dd9260", "#c97b4a"]
    for i, col in enumerate(ladder):
        ax.add_patch(Rectangle((1.2 + i * 1.56, 2.6), 1.4, 1.3,
                               facecolor=col, edgecolor="#111111", lw=0.8))
    ax.text(5, 4.35, "flesh-colour: temper LIGHTER than the sitter",
            ha="center", fontsize=9, fontweight="bold")
    ax.text(5, 2.0, "too light can be deepened by working;\ntoo dark has no remedy",
            ha="center", fontsize=8.5, color="#c0392b")
    ax.text(5, 0.8, "brush test: wet the pencil, draw it through\n"
            "the lips — a good one comes to a hair point",
            ha="center", fontsize=8.5, color="#444444")

    # --- panel C: north light + seating
    ax = axes[2]
    ax.set_title("C. Light and sitting", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    # room plan: window at top (north), desk, artist, sitter
    ax.add_patch(Rectangle((0.5, 8.2), 9.0, 1.3, facecolor="#dceaf5",
                           edgecolor="#2b5d8a", lw=1.5))
    ax.text(5, 8.85, "NORTH window — clear sky-light from above",
            ha="center", fontsize=9, color="#2b5d8a", fontweight="bold")
    ax.text(5, 8.35, "never southerly: sun on you, your work, or the sitter spoils it",
            ha="center", fontsize=8, color="#2b5d8a")
    for xx in (2.0, 5.0, 8.0):
        ax.plot([xx, xx], [8.2, 5.4], color="#f4d35e", lw=1.5, ls="--")
    ax.add_patch(Rectangle((3.6, 4.6), 2.8, 0.8, facecolor="#c9a06a",
                           edgecolor="#111111", lw=1))
    ax.text(5, 5.0, "desk", ha="center", fontsize=9)
    ax.add_patch(Circle((5.0, 3.6), 0.55, fill=False, ec="#111111", lw=1.4))
    ax.plot([5.0, 5.0], [3.05, 1.9], color="#111111", lw=1.4)
    ax.text(5, 1.35, "artist: LEFT arm to the light", ha="center",
            fontsize=8.5, fontweight="bold")
    ax.add_patch(Circle((5.0, 0.55), 0.35, fill=False, ec="#c0392b", lw=1.2))
    ax.text(9.9, 3.6, "sitter:\n≤ 2 yards,\nlevel with you", fontsize=8,
            color="#c0392b", va="center", ha="right")
    ax.text(9.9, 1.2, "posture:\nstand him at\n4–5 yards", fontsize=8,
            color="#444444", va="center", ha="right")
    ax.text(1.4, 3.6, "begin and end\nby the same\nlight", fontsize=8.5,
            color="#444444", va="center")

    fig.tight_layout()
    return save(fig, "excellency-fig3-limning.png")


# ---------------------------------------------------------------- fig 4
# Oil: palette order, four complexions, light-to-dark order.
def fig4():
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    fig.suptitle("Book IV — Painting in oils: palette, complexions, order",
                 fontsize=13, fontweight="bold")

    # --- panel A: palette layout
    ax = axes[0]
    ax.set_title("A. Palette order — white next the thumb",
                 fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.add_patch(Ellipse((5, 5), 8.6, 8.0, facecolor="#e8dcc3",
                         edgecolor="#8a6d3b", lw=2))
    palette = [("Vermilion", "#d43d2a"), ("Lake", "#8e1f3c"),
               ("Burnt ochre", "#a85b1e"), ("India red", "#7e2a1e"),
               ("Pink", "#d9a441"), ("Umber", "#6b4a2f"),
               ("Black", "#1a1a1a"), ("Smalt", "#3a5a9e")]
    angles = np.linspace(115, 425, len(palette), endpoint=False)
    for (name, col), ang in zip(palette, angles):
        r = math.radians(ang)
        x, y = 5 + 3.1 * math.cos(r), 5 + 3.1 * math.sin(r)
        ax.add_patch(Circle((x, y), 0.62, facecolor=col, edgecolor="#111111",
                            lw=0.8))
        ax.text(x, y + 0.85, name, ha="center", fontsize=7.5)
    ax.add_patch(Circle((5, 5), 0.85, facecolor="#ffffff", edgecolor="#111111",
                        lw=1.2))
    ax.text(5, 5.35, "WHITE", ha="center", fontsize=8, fontweight="bold")
    ax.text(5, 3.95, "by the thumb", ha="center", fontsize=7)
    ax.text(5, 3.15, "a stiff lake\nbeside the white", ha="center", fontsize=7.5,
            style="italic", color="#444444")
    ax.text(5, 0.9, "white lead for linen: grind in WALNUT oil\n"
            "— linseed oil turns it yellow",
            ha="center", fontsize=8.5, color="#c0392b")

    # --- panel B: four complexions
    ax = axes[1]
    ax.set_title("B. Four complexions, one palette", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    rows = [
        ("Fair", "white + 2× vermilion + lake",
         ["#fdf0e0", "#f6d3b3", "#eeb98f", "#dd9260"]),
        ("Swarthy", "fair + burnt ochre",
         ["#f3ddba", "#e6c191", "#d3a06c", "#b57e4a"]),
        ("Tawny", "umber + burnt ochre shadows",
         ["#e8c795", "#cfa06a", "#b07d42", "#8a5c2a"]),
        ("Black", "heighten by degrees:\nwhite + ochre + lake + black",
         ["#8a5a38", "#6b4426", "#4a2e18", "#2e1c0e"]),
    ]
    y = 8.9
    for name, recipe, shades in rows:
        ax.text(0.4, y, name, fontsize=9, fontweight="bold", va="center")
        ax.text(2.2, y, recipe, fontsize=8, va="center", color="#444444")
        for i, col in enumerate(shades):
            ax.add_patch(Rectangle((6.6 + i * 0.8, y - 0.42), 0.72, 0.84,
                                   facecolor=col, edgecolor="#111111", lw=0.6))
        y -= 2.0
    ax.text(5, 0.9, "faint shadows: smalt + white (eyes);\n"
            "deep shadows: lake + pink + black —\n"
            "add lake for redder, pink for yellower,\nblack for bluer or greyer",
            ha="center", fontsize=8.5, color="#444444")

    # --- panel C: light-to-dark painting order
    ax = axes[2]
    ax.set_title("C. Paint light to dark, then sweeten", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    steps = [("1", "lightest parts", "forehead, nose,\ncheek-bone (light side)", "#fdf6e3"),
             ("2", "mean parts", "cheek-bone (dark side),\nchin, upper lip", "#f3ddba"),
             ("3", "reddest parts", "cheeks, lips", "#e8a06a"),
             ("4", "green shadows", "never where red\nis required", "#cfe0b8"),
             ("5", "trace with lake", "eyes, nose, mouth,\ncompass of the ear", "#d9a0a8"),
             ("6", "sweeten", "great fitch pencil:\ndrive colours together", "#b9c4d6")]
    y = 9.3
    for num, name, what, col in steps:
        ax.add_patch(FancyBboxPatch((0.6, y - 0.95), 8.8, 1.15,
                                    boxstyle="round,pad=0.05",
                                    facecolor=col, edgecolor="#111111", lw=0.8))
        ax.text(1.3, y - 0.37, num, fontsize=11, fontweight="bold",
                va="center", ha="center")
        ax.text(2.2, y - 0.37, name, fontsize=9, fontweight="bold",
                va="center")
        ax.text(5.6, y - 0.37, what, fontsize=8, va="center")
        y -= 1.42
    ax.text(5, 0.35, "second sitting: same place, same light —\n"
            "amend defects, heighten or deepen as the life requires",
            ha="center", fontsize=8.5, style="italic", color="#444444")

    fig.tight_layout()
    return save(fig, "excellency-fig4-oil.png")


def main():
    # ---- numeric checks of the book's own measures ----
    # Hollar's ground: 3 : 1 : 1
    wax, asphaltum, mastic = 3, 1, 1
    assert wax + asphaltum + mastic == 5
    print(f"ground: {wax} wax : {asphaltum} asphaltum : {mastic} mastic "
          f"= {wax/5:.0%} wax")
    # face thirds: equal thirds of the face length
    # assumption (not in the book): a 6-inch face, i.e. a 6-foot man
    # with a 9-inch head; only the equal thirds are from the book
    face = 6.0
    thirds = [face / 3] * 3
    assert abs(sum(thirds) - face) < 1e-9
    print(f"face thirds: {thirds[0]:.1f} in each of 3 = {face:.1f} in face")
    # body = 8 heads; child = 5 heads (ratios from the book;
    # the 9-inch head itself is the same 6-foot-man assumption)
    head = 9.0
    print(f"body = 8 heads: {8*head:.0f} in; child = 5 heads: {5*head:.0f} in")
    # sittings: 2 + 4.5 + 3 hours
    print(f"sittings: 2 + 4.5 + 3 = {2 + 4.5 + 3} hours minimum")
    # aqua fortis dilution for fine work: 1 new : 2 used
    print(f"aqua fortis (fine): 1 new : 2 used = {1/3:.0%} new")
    # alum water: quarter pint alum in a quart of water
    # 1 quart = 2 pints, so 1/4 pint : 2 pints = 1:8
    assert abs(0.25 / 2 - 1 / 8) < 1e-9
    print(f"alum water: 1/4 pint alum in 1 quart water = 1:8")
    # fair carnation: white : vermilion = 1 : 2
    print(f"fair carnation: white 1 : vermilion 2, + lake")

    fig1()
    fig2()
    fig3()
    fig4()
    print("checks passed")


if __name__ == "__main__":
    main()
