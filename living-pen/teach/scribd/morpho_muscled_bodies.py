"""
Morpho: Muscled Bodies — hypertrophied-muscle construction sheet.
Own code, in our own words, inspired by Michel Lauricella,
"Morpho: Muscled Bodies" (Rocky Nook, 2021; orig. French
"Morpho: Corps bodybuildes", Eyrolles 2020), Scribd doc 694743258.

Implements the Muscled-Bodies-specific rules of the lesson:
 R1  muscle/tendon ratio: short muscle + long tendon = fast contraction;
     long muscle = flexibility / range (Figs. 1-2, intro)
 R2  power = thickness + fibre count at the insertion (Fig. 3)
 R3  fasciae bundles: 2 = biceps, 3 = triceps, 4 = quadriceps (Figs. 6-7)
 R4  pinnate (feather) muscle = many short fibres in tiers on a tendon
 R5  hypertrophy: volume reinforces convexities, deepens concavities
     at attachments; skeleton does NOT scale with it (delicate bones
     by contrast) — torso becomes a V (latissimus)
 R6  six-pack: tendinous intersections cut the rectus abdominis;
     classically 3 segments, often asymmetrical, sometimes a 4th
 R7  pectoral fasciae cross when the arm is lowered, uncross when raised
 R8  arm elevation is a chain: trapezius + serratus tilt the scapula,
     deltoid relays; clavicle is the pivot
 R9  flexors are stronger than extensors (grasp > release); the ulna
     is the boundary between the two forearm groups; flexor volume
     is more convex than extensor volume
 R10 veins: a simplified canonical map only — dorsal arch, two branches
     framing the limb, capital M inside the elbow; they dilate and
     knot with sustained exertion
 R11 in the cutting phase the skin looks glued to the muscle: bone
     landmarks sink to the bottom of depressions / dimples / grooves,
     and fat loss erases sex and individual differences
 R12 draw the muscle by its fibre direction: the direction the fibres
     point in shows the function

Run: python3 morpho_muscled_bodies.py  -> writes morpho_muscled_bodies.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1400, 1000
BG = (253, 248, 239)
INK = (44, 62, 80)
RED = (192, 57, 43)
BLUE = (41, 98, 168)
GOLD = (176, 141, 58)
GREEN = (39, 120, 70)
GREY = (127, 140, 141)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
except OSError:
    font = font_s = font_b = ImageFont.load_default()


def muscle_profile(muscle_len, tendon_len):
    """R1: short muscle + long tendon -> fast; long muscle -> flexible.
    Returns the classification the book draws from this one parameter."""
    ratio = muscle_len / (muscle_len + tendon_len)
    if ratio < 0.45:
        return "fast contraction, short range (short muscle, long tendon)"
    if ratio > 0.65:
        return "flexible, wide range (long muscle, short tendon)"
    return "balanced"


def power_index(thickness, fibre_count):
    """R2: power grows with thickness and with fibres at the insertion."""
    return round(thickness * fibre_count, 1)


def bundle_name(n_fasciae):
    """R3: fasciae grouped around one tendon."""
    return {2: "biceps", 3: "triceps", 4: "quadriceps"}.get(
        n_fasciae, f"{n_fasciae}-fascia muscle")


def torso_v_shape(hypertrophy):
    """R5: hypertrophy widens the shoulders (latissimus fan) while the
    waist stays narrow -> the V torso. h in [0, 1]; skeleton unchanged."""
    assert 0.0 <= hypertrophy <= 1.0
    shoulder = 300 * (1 + 0.45 * hypertrophy)
    waist = 190 * (1 + 0.05 * hypertrophy)
    return {"shoulder_width": round(shoulder, 1),
            "waist_width": round(waist, 1),
            "v_ratio": round(shoulder / waist, 2),
            "skeleton_note": "skeleton does NOT scale with muscle (R5)"}


def six_pack(segments=3, asymmetric=False):
    """R6: tendinous intersections segment the rectus abdominis.
    Classical: 3 symmetrical segments; real bodies: often asymmetrical,
    sometimes a 4th segmentation."""
    assert segments in (3, 4)
    rows = []
    for i in range(segments):
        offset = (6 if (asymmetric and i % 2) else 0)
        rows.append({"row": i + 1, "y_offset_px": offset})
    return rows


def vein_map_elbow():
    """R10: canonical simplified map — capital M inside the elbow,
    two branches framing the forearm, one arch on the back of the hand."""
    return ["dorsal arch (back of hand)", "radial branch",
            "cubital branch", "capital M (inside elbow)",
            "basilic -> armpit", "cephalic -> under collarbone"]


# ---- checks (printed on run) ----
print("R1 fast :", muscle_profile(30, 70))
print("R1 flex :", muscle_profile(80, 20))
print("R1 bal  :", muscle_profile(50, 50))
print("R2 power: thin muscle", power_index(2, 10), "| thick muscle",
      power_index(6, 30))
print("R3 bundles:", {n: bundle_name(n) for n in (2, 3, 4)})
print("R5 torso h=0 :", torso_v_shape(0.0))
print("R5 torso h=1 :", torso_v_shape(1.0))
print("R6 six-pack classical:", six_pack(3, False))
print("R6 six-pack real (asym, 4th):", six_pack(4, True))
print("R10 veins:", vein_map_elbow())
assert torso_v_shape(1.0)["v_ratio"] > torso_v_shape(0.0)["v_ratio"]
assert len(six_pack(4, True)) == 4
assert bundle_name(3) == "triceps"

# ================= DRAWING =================
# --- Panel A: torso V, front (R5, R6, R7) ---
d.text((40, 30), "A. TORSO — the V, the six-pack, the pectoral (R5-R7)",
       fill=INK, font=font_b)
cx = 230
sh = torso_v_shape(1.0)
sw, ww = sh["shoulder_width"], sh["waist_width"]
# V torso outline: wide shoulders -> narrow waist -> pelvis
d.polygon([(cx - sw / 2, 90), (cx + sw / 2, 90),
           (cx + ww / 2, 300), (cx - ww / 2, 300)], outline=INK, width=3)
d.line([(cx - sw / 2, 90), (cx - ww / 2, 300)], fill=INK, width=3)
d.line([(cx + sw / 2, 90), (cx + ww / 2, 300)], fill=INK, width=3)
# pectorals: two masses, fasciae crossing (arm lowered) vs uncrossing
d.rounded_rectangle([cx - 130, 95, cx - 8, 165], radius=18, outline=RED, width=3)
d.rounded_rectangle([cx + 8, 95, cx + 130, 165], radius=18, outline=RED, width=3)
d.line([(cx - 120, 105), (cx - 20, 155)], fill=RED, width=2)  # crossed fasciae
d.line([(cx - 20, 105), (cx - 120, 155)], fill=RED, width=2)
d.line([(cx + 20, 105), (cx + 120, 155)], fill=RED, width=2)
d.line([(cx + 120, 105), (cx + 20, 155)], fill=RED, width=2)
d.text((cx - 215, 175), "pectoral fasciae cross\n(arm lowered, R7)", fill=GREY, font=font_s)
# rectus abdominis: asymmetrical six-pack, 4th segment (R6)
rows = six_pack(4, True)
for i, r in enumerate(rows):
    y0 = 205 + i * 24
    off = r["y_offset_px"]
    d.rounded_rectangle([cx - 62 + off, y0, cx - 4 + off, y0 + 22],
                        radius=5, outline=INK, width=2)
    d.rounded_rectangle([cx + 4 - off, y0, cx + 62 - off, y0 + 22],
                        radius=5, outline=INK, width=2)
d.text((cx - 140, 308), "rectus: 4 segments, asymmetrical (R6)", fill=GREY, font=font_s)
# external obliques: strips = rib insertions (R: torso)
for i in range(4):
    y = 210 + i * 22
    d.line([(cx - 95, y), (cx - 66, y + 14)], fill=GOLD, width=3)
    d.line([(cx + 95, y), (cx + 66, y + 14)], fill=GOLD, width=3)
d.text((cx + 175, 210), "external oblique\nstrips = rib\ninsertions", fill=GREY, font=font_s)

# --- Panel B: back — latissimus fan + spinals + trapezius (R5, R8) ---
d.text((560, 30), "B. BACK — latissimus fan, spinals, trapezius (R5, R8)",
       fill=INK, font=font_b)
cx2 = 830
# trapezius: kite from skull to shoulders
d.polygon([(cx2, 80), (cx2 - 120, 150), (cx2 - 40, 210),
           (cx2 + 40, 210), (cx2 + 120, 150)], outline=RED, width=3)
d.text((cx2 - 60, 130), "trapezius (14)", fill=RED, font=font_s)
# spinals: three bands down the centre
for k, dx in enumerate((-14, 0, 14)):
    d.line([(cx2 + dx, 215), (cx2 + dx, 330)], fill=INK, width=4)
d.text((cx2 + 185, 250), "spinals (10):\nspinalis / longissimus /\niliocostalis — one mass", fill=GREY, font=font_s)
# latissimus fan: wide wings to the waist, tendons to the spine (R5)
d.polygon([(cx2 - 30, 215), (cx2 - 170, 250), (cx2 - 110, 330),
           (cx2 - 30, 300)], outline=BLUE, width=3)
d.polygon([(cx2 + 30, 215), (cx2 + 170, 250), (cx2 + 110, 330),
           (cx2 + 30, 300)], outline=BLUE, width=3)
for i in range(5):  # fan fibres converging on the armpit
    d.line([(cx2 - 160 + i * 12, 255 + i * 6), (cx2 - 35, 225)], fill=BLUE, width=1)
    d.line([(cx2 + 160 - i * 12, 255 + i * 6), (cx2 + 35, 225)], fill=BLUE, width=1)
d.text((cx2 - 170, 345), "latissimus (19): fan -> V torso; fleshy wing,\ntendinous root to spine/kidneys", fill=GREY, font=font_s)

# --- Panel C: arm — biceps/triceps + forearm groups + elbow M veins ---
d.text((40, 400), "C. ARM — flexors vs extensors, elbow veins (R9, R10, R12)",
       fill=INK, font=font_b)
# upper arm cross-section: biceps front, triceps back (R3, R12)
d.ellipse([120, 460, 300, 580], outline=INK, width=3)
d.arc([135, 470, 285, 540], start=180, end=360, fill=RED, width=5)
d.text((125, 588), "biceps (24): 2 fasciae", fill=RED, font=font_s)
d.arc([135, 510, 285, 575], start=0, end=180, fill=BLUE, width=5)
d.text((125, 610), "triceps (22): 3 fasciae", fill=BLUE, font=font_s)
# forearm: ulna boundary, extensors outside, flexors inside (R9)
d.rounded_rectangle([360, 450, 560, 590], radius=30, outline=INK, width=3)
d.line([(460, 450), (460, 590)], fill=RED, width=3)  # ulna boundary
d.text((375, 470), "EXTENSORS\n(27) — flatter", fill=BLUE, font=font_s)
d.text((475, 470), "FLEXORS (28)\nmore convex,\nstronger", fill=RED, font=font_s)
d.text((360, 625), "ulna = boundary; flexors win (grasp > release)", fill=GREY, font=font_s)
# elbow M veins (R10)
d.text((620, 440), "veins: capital M inside elbow", fill=INK, font=font_s)
pts_m = [(640, 520), (665, 470), (690, 520), (715, 470), (740, 520)]
d.line(pts_m, fill=BLUE, width=3)
d.line([(650, 520), (650, 570)], fill=BLUE, width=2)
d.line([(730, 520), (730, 570)], fill=BLUE, width=2)
d.text((620, 600), "branches frame the limb;\ndilate + knot with exertion", fill=GREY, font=font_s)

# --- Panel D: fibre direction + pinnate + cutting phase (R4, R11, R12) ---
d.text((40, 660), "D. FIBRE DIRECTION IS FUNCTION — pinnate muscle, cutting phase (R4, R11, R12)",
       fill=INK, font=font_b)
# pinnate muscle: central tendon, short fibres in tiers
d.line([(120, 700), (120, 850)], fill=INK, width=4)
for i in range(6):
    y = 710 + i * 22
    d.line([(120, y), (70, y + 16)], fill=RED, width=3)
    d.line([(120, y), (170, y + 16)], fill=RED, width=3)
d.text((190, 760), "pinnate (feather): many short fibres\nin tiers on one tendon (R4)", fill=INK, font=font_s)
# cutting phase: bone landmark sunk in a groove
d.line([(560, 700), (760, 700)], fill=INK, width=2)
d.arc([600, 690, 720, 760], start=0, end=180, fill=RED, width=3)
d.ellipse([650, 712, 670, 728], fill=RED)
d.text((560, 770), "cutting phase (R11): skin glued to muscle;\nbone landmark sinks to the bottom of a groove", fill=INK, font=font_s)
# fibre-direction arrows: deltoid, latissimus, quadriceps
d.text((900, 700), "draw fibres as arrows —\ntheir direction IS the\nmuscle's function (R12)", fill=INK, font=font_s)
for i, (x0, y0, x1, y1) in enumerate([(900, 800, 960, 760), (980, 800, 1040, 840),
                                      (1060, 800, 1120, 760)]):
    d.line([(x0, y0), (x1, y1)], fill=GREEN, width=3)
    d.polygon([(x1, y1), (x1 - 10, y1 + 2), (x1 - 2, y1 + 10)], fill=GREEN)

# --- Panel E: leg — quadriceps + hamstrings (read pp. 78-82) ---
d.text((40, 880), "E. LEG — quadriceps (3 drawn of 4) + hamstring columns (read pp. 78-82)",
       fill=INK, font=font_b)
d.text((40, 910), "quadriceps: 4 fasciae, 1 shared tendon wrapping the patella; draw 3 — the 4th juts out past the tendon on the outer side.",
       fill=GREY, font=font_s)
d.text((40, 935), "hamstrings: two columns from the ischia, separating at the knee; tendons lowered in flexion surround the hollow behind the thigh.",
       fill=GREY, font=font_s)
d.text((40, 960), "gluteus maximus (34): tendons depress the shape behind the joint into a kidney-bean shape; gluteus medius (35) = 'deltoid of the hip'.",
       fill=GREY, font=font_s)

out = "morpho_muscled_bodies.png"
img.save(out)
print("saved:", out, img.size)
print("R5 V-ratio h=0 -> h=1:", torso_v_shape(0.0)["v_ratio"], "->",
      torso_v_shape(1.0)["v_ratio"])
