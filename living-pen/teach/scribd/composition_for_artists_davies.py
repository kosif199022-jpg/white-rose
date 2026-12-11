"""Composition demos rebuilt from Phil Davies, *Composition for Artists*.

Executable demonstrations of the book's core ideas:
  1. rule of thirds grid + focal-point placement (vs. dead centre)
  2. golden-ratio rectangle and spiral (phi = 1.618)
  3. visual-weight balance: the seesaw (symmetrical vs asymmetrical balance)
  4. breathing space: subject facing right needs space on the right
  5. value contrast: same shape, high vs low contrast against background
  6. leading lines: one-point perspective lines converging on the focal point

Run:  python3 composition_for_artists_davies.py
Outputs PNG figures next to this script.  Requires Pillow only.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 900, 600
BG = (245, 242, 235)
INK = (30, 30, 30)
RED = (200, 40, 40)
GOLD = (180, 140, 40)
BLUE = (40, 90, 160)
GREY = (150, 150, 150)


def font(size=28):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def save(img, name):
    path = os.path.join(HERE, name)
    img.save(path)
    print("wrote", path, img.size)
    return path


def thirds_grid(draw, w, h, colour=(120, 120, 120)):
    for x in (w / 3, 2 * w / 3):
        draw.line([(x, 0), (x, h)], fill=colour, width=2)
    for y in (h / 3, 2 * h / 3):
        draw.line([(0, y), (w, y)], fill=colour, width=2)
    for x in (w / 3, 2 * w / 3):
        for y in (h / 3, 2 * h / 3):
            r = 12
            draw.ellipse([x - r, y - r, x + r, y + r], outline=RED, width=4)


def fig_thirds():
    """Thirds placement vs dead-centre placement, side by side."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Rule of Thirds: focal point ON a third vs DEAD CENTRE",
           fill=INK, font=font(26))
    # left panel: thirds
    x0, y0, w, h = 40, 70, 380, 420
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=3)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(210, 225, 235))
    for x in (x0 + w / 3, x0 + 2 * w / 3):
        d.line([(x, y0), (x, y0 + h)], fill=(120, 120, 120), width=2)
    for y in (y0 + h / 3, y0 + 2 * h / 3):
        d.line([(x0, y), (x0 + w, y)], fill=(120, 120, 120), width=2)
    cx, cy = x0 + 2 * w / 3, y0 + h / 3  # upper-right power point
    d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], fill=RED)
    d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], outline=INK, width=2)
    d.text((x0 + 10, y0 + h + 12), "focal point on a thirds intersection",
           fill=INK, font=font(20))
    d.text((x0 + 10, y0 + h + 40), "-> dynamic, off-centre",
           fill=(80, 80, 80), font=font(18))
    # right panel: centre
    x0 = 480
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=3)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(235, 225, 210))
    for x in (x0 + w / 3, x0 + 2 * w / 3):
        d.line([(x, y0), (x, y0 + h)], fill=(120, 120, 120), width=2)
    for y in (y0 + h / 3, y0 + 2 * h / 3):
        d.line([(x0, y), (x0 + w, y)], fill=(120, 120, 120), width=2)
    cx, cy = x0 + w / 2, y0 + h / 2
    d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], fill=RED)
    d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], outline=INK, width=2)
    d.text((x0 + 10, y0 + h + 12), "focal point dead centre",
           fill=INK, font=font(20))
    d.text((x0 + 10, y0 + h + 40), "-> static; fine only for symmetry",
           fill=(80, 80, 80), font=font(18))
    return save(img, "composition_thirds.png")


def fig_golden():
    """Golden rectangle subdivided into squares + true golden spiral (phi=1.618).

    The spiral is built the classic way: each nested square contributes one
    quarter-circle arc from the entry corner to the opposite corner, centred
    on the corner that precedes the entry corner in clockwise order.
    """
    phi = (1 + math.sqrt(5)) / 2
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Golden ratio phi = %.4f  —  golden rectangle + spiral" % phi,
           fill=INK, font=font(26))
    x0, y0, w = 100, 85, 700
    h = w / phi
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=4)

    # --- subdivide the golden rectangle into nested squares -----------------
    # state: current rectangle (x, y, rw, rh) and entry corner (ex, ey)
    # entry corner is always one corner of the current rectangle.
    rx, ry, rw, rh = x0, y0, w, h
    ex, ey = x0, y0  # start at the top-left corner
    cols = [(200, 60, 60), (60, 120, 200), (60, 160, 90), (220, 160, 40),
            (140, 80, 180), (60, 180, 180), (220, 120, 60)]
    ci = 0
    for _ in range(8):
        if rw < 20 or rh < 20:
            break
        s = min(rw, rh)
        # square anchored at the entry corner, extending into the rectangle
        sx = ex if ex == rx else rx + rw - s
        sy = ey if ey == ry else ry + rh - s
        d.rectangle([sx, sy, sx + s, sy + s], outline=cols[ci % len(cols)], width=3)
        ci += 1
        # corners of this square, clockwise: TL, TR, BR, BL
        corners = [(sx, sy), (sx + s, sy), (sx + s, sy + s), (sx, sy + s)]
        ei = corners.index((ex, ey))
        centre = corners[(ei - 1) % 4]          # corner preceding entry, clockwise
        exit_pt = corners[(ei + 2) % 4]         # opposite corner
        # quarter-circle arc, centre -> entry -> exit (PIL angles: clockwise from east)
        a0 = math.degrees(math.atan2(ey - centre[1], ex - centre[0]))
        a1 = math.degrees(math.atan2(exit_pt[1] - centre[1],
                                     exit_pt[0] - centre[0]))
        while a1 <= a0:
            a1 += 360
        d.arc([centre[0] - s, centre[1] - s, centre[0] + s, centre[1] + s],
              start=a0, end=a1, fill=RED, width=4)
        # remaining rectangle = current rectangle minus the square strip
        if rw >= rh:  # square took the left or right strip
            if sx == rx:
                rx, rw = rx + s, rw - s
            else:
                rw = rw - s
        else:         # square took the top or bottom strip
            if sy == ry:
                ry, rh = ry + s, rh - s
            else:
                rh = rh - s
        ex, ey = exit_pt
    d.text((100, y0 + h + 18), "length / height = 1.618 — every leftover strip is a golden rectangle",
           fill=INK, font=font(18))
    d.text((100, y0 + h + 46), "Davies: the effect is small — thirds gives nearly the same placement.",
           fill=(80, 80, 80), font=font(18))
    return save(img, "composition_golden_ratio.png")


def fig_seesaw():
    """Visual-weight balance: symmetrical vs asymmetrical (seesaw) balance."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Balance = visual weight on a seesaw",
           fill=INK, font=font(26))
    # left: symmetrical balance
    cx, cy = 230, 330
    d.line([(60, cy), (400, cy)], fill=INK, width=6)
    d.polygon([(cx - 30, cy), (cx + 30, cy), (cx, cy + 70)], fill=INK)
    d.rectangle([cx - 120, cy - 90, cx - 50, cy - 20], fill=BLUE)
    d.rectangle([cx + 50, cy - 90, cx + 120, cy - 20], fill=BLUE)
    d.text((70, 430), "SYMMETRICAL: equal weight,", fill=INK, font=font(20))
    d.text((70, 460), "equal distance from centre", fill=INK, font=font(20))
    # right: asymmetrical balance — big pale shape near centre vs small heavy shape far out
    cx = 680
    d.line([(510, cy), (850, cy)], fill=INK, width=6)
    d.polygon([(cx - 30, cy), (cx + 30, cy), (cx, cy + 70)], fill=INK)
    # big, light (low-weight) block close to fulcrum on the left
    d.rectangle([cx - 110, cy - 130, cx - 10, cy - 20], fill=(200, 200, 200),
                outline=INK, width=2)
    # small, dark, high-contrast (high-weight) block far to the right
    d.rectangle([cx + 110, cy - 70, cx + 170, cy - 20], fill=RED)
    d.text((500, 430), "ASYMMETRICAL: big + pale, near centre", fill=INK, font=font(18))
    d.text((500, 460), "balances small + dark, far out", fill=INK, font=font(18))
    d.text((20, 520), "Weight comes from size AND contrast, colour, detail — not size alone.",
           fill=(80, 80, 80), font=font(20))
    return save(img, "composition_balance_seesaw.png")


def fig_breathing():
    """Breathing space: bird facing right — space on the right vs looking out."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Breathing space goes where the subject looks / moves",
           fill=INK, font=font(26))

    def bird(x0, y0, w, h, facing_right, label, good):
        d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=3, fill=(225, 232, 240))
        bx = x0 + (w * 0.30 if facing_right else w * 0.70)
        by = y0 + h * 0.55
        # body
        d.ellipse([bx - 55, by - 30, bx + 55, by + 30], fill=BLUE)
        # head + beak pointing the facing direction
        hx = bx + (48 if facing_right else -48)
        d.ellipse([hx - 26, by - 48, hx + 26, by - 4], fill=BLUE)
        if facing_right:
            d.polygon([(hx + 20, by - 30), (hx + 52, by - 22), (hx + 20, by - 14)],
                      fill=(240, 160, 40))
            d.ellipse([hx + 2, by - 42, hx + 14, by - 30], fill=(255, 255, 255))
        else:
            d.polygon([(hx - 20, by - 30), (hx - 52, by - 22), (hx - 20, by - 14)],
                      fill=(240, 160, 40))
            d.ellipse([hx - 14, by - 42, hx - 2, by - 30], fill=(255, 255, 255))
        # gaze arrow in the facing direction
        ax = bx + (70 if facing_right else -70)
        ex = x0 + w - 30 if facing_right else x0 + 30
        d.line([(ax, by - 25), (ex, by - 25)], fill=GOLD, width=4)
        d.polygon([(ex, by - 25), (ex - (14 if facing_right else -14), by - 33),
                   (ex - (14 if facing_right else -14), by - 17)], fill=GOLD)
        d.text((x0 + 10, y0 + h + 12), label, fill=(0, 120, 0) if good else RED,
               font=font(20))

    bird(40, 70, 380, 380, True, "GOOD: bird left, looking right,", True)
    d.text((50, 500), "plenty of quiet space ahead of it", fill=(0, 120, 0), font=font(18))
    bird(480, 70, 380, 380, False, "BAD: bird right, looking OUT", False)
    d.text((490, 500), "of the frame — cramped, eye escapes", fill=RED, font=font(18))
    return save(img, "composition_breathing_space.png")


def fig_contrast():
    """Value contrast: same dark disc, high vs low contrast background."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Value contrast: the focal point needs the HIGHEST contrast",
           fill=INK, font=font(26))
    # left: high contrast
    d.rectangle([40, 70, 420, 490], fill=(250, 250, 250), outline=INK, width=3)
    d.ellipse([170, 200, 290, 320], fill=(20, 20, 20))
    d.text((60, 510), "HIGH contrast — disc jumps out", fill=INK, font=font(20))
    # right: low contrast
    d.rectangle([480, 70, 860, 490], fill=(70, 70, 70), outline=INK, width=3)
    d.ellipse([610, 200, 730, 320], fill=(20, 20, 20))
    d.text((500, 510), "LOW contrast — same disc, nearly lost", fill=INK, font=font(18))
    d.text((20, 545), "Squint test: the focal point must still read when the picture blurs.",
           fill=(80, 80, 80), font=font(20))
    return save(img, "composition_value_contrast.png")


def fig_leading_lines():
    """One-point perspective: road lines converge on the focal point."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Leading lines: every strong line points AT the focal point",
           fill=INK, font=font(26))
    x0, y0, w, h = 60, 70, 780, 430
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=3, fill=(225, 232, 238))
    vx, vy = x0 + w / 2, y0 + h * 0.42  # vanishing point = focal point
    for bx in (x0, x0 + w * 0.25, x0 + w * 0.75, x0 + w):
        d.line([(bx, y0 + h), (vx, vy)], fill=(90, 90, 90), width=4)
    d.line([(x0, y0 + h * 0.62), (x0 + w, y0 + h * 0.62)], fill=(90, 90, 90), width=3)
    # focal point: red figure at the vanishing point
    d.ellipse([vx - 26, vy - 26, vx + 26, vy + 26], fill=RED, outline=INK, width=2)
    d.ellipse([vx - 8, vy - 8, vx + 8, vy + 8], fill=(255, 255, 255))
    d.text((60, 520), "Road, river, fence, tree line — or a value/colour edge.",
           fill=(80, 80, 80), font=font(20))
    d.text((60, 550), "Lines that point AWAY from the focal point must be softened or removed.",
           fill=(80, 80, 80), font=font(20))
    return save(img, "composition_leading_lines.png")


def main():
    outs = [fig_thirds(), fig_golden(), fig_seesaw(),
            fig_breathing(), fig_contrast(), fig_leading_lines()]
    for p in outs:
        assert os.path.getsize(p) > 1000, p
    print("ALL 6 FIGURES OK")


if __name__ == "__main__":
    main()
