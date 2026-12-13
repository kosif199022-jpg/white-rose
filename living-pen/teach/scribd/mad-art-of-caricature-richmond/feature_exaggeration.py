"""Feature exaggeration: the nose as a quadrilateral + three nose angles.

Richmond's nose method: from straight on the nose is a quadrilateral
defined by THREE measurements — root width, end (bottom) width, and the
distance (length) between them. Nose angle falls in three types:
upturned (apex above the rear, nostrils visible), straight-on (apex even,
slits of nostril), downturned (apex below, no nostril visible).
Also shown: eye-spacing exaggeration — moving eyes apart pulls the nose
up toward the eyeline (the eyes/nose "pulley"); moving them together
pushes the nose down and longer.
"""
from PIL import Image, ImageDraw

W, H = 1500, 560
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

def nose_quad(cx, cy, root_w, end_w, length, label):
    d.polygon([(cx - root_w / 2, cy), (cx + root_w / 2, cy),
               (cx + end_w / 2, cy + length), (cx - end_w / 2, cy + length)],
              outline="black")
    # apex + nostril hints according to angle label
    d.text((cx - 110, cy + length + 18), label, fill="black")

nose_quad(200, 120, 40, 90, 130, "CLASSIC: narrow root, wide end")
nose_quad(500, 120, 85, 95, 130, "WIDE ROOT: thick nose")
nose_quad(800, 120, 30, 55, 190, "LONG + NARROW: thin nose")
nose_quad(1100, 120, 45, 110, 80, "SHORT + WIDE END: stub nose")

# second row: the three nose angles as apex markers
d.text((20, 330), "NOSE ANGLE (apex vs rear of nose):", fill="black")
def angle_demo(cx, cy, kind):
    # profile-ish wedge: apex point height vs rear line
    if kind == "UPTURNED":
        apex = (cx + 70, cy - 25)
    elif kind == "STRAIGHT-ON":
        apex = (cx + 70, cy)
    else:
        apex = (cx + 70, cy + 25)
    d.line([cx - 60, cy, apex[0], apex[1]], fill="black", width=4)
    d.line([cx - 60, cy + 40, cx + 40, cy + 40], fill="black", width=3)
    d.text((cx - 60, cy + 60), kind, fill="black")
    d.text((cx - 60, cy + 80), "nostrils: " + {"UPTURNED": "fully visible",
            "STRAIGHT-ON": "slits only", "DOWNTURNED": "hidden"}[kind], fill="black")

angle_demo(250, 400, "UPTURNED")
angle_demo(700, 400, "STRAIGHT-ON")
angle_demo(1150, 400, "DOWNTURNED")

img.save("feature_exaggeration.png")
print("saved feature_exaggeration.png", img.size)
