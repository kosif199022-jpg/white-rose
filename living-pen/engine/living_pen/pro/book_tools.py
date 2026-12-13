"""Drawing aids built from the lessons the pen learned from books (`teach/drawing/`).

Each function turns one written rule into a tool, and its docstring names the lesson file and
rule number it comes from. The rules are our own summaries of the books' ideas (see each
lesson's sources table); no book text or figure is reproduced here.

    hatch / value_scale ....... rendering-in-pen-and-ink-guptill.md, rules 13, 14, 16, 19
    value_study ............... successful-drawing-loomis.md, rule 36
    light_shadow_gap .......... color-and-light-gurney.md, rule 7
    yurmby / gamut_mask ....... color-and-light-gurney.md, rules 11, 23
    light_falloff ............. color-and-light-gurney.md, rule 5
    perspective_grid .......... successful-drawing-loomis.md, rules 12, 19, 20
    depth_spacing ............. successful-drawing-loomis.md, rule 17
    figure_at ................. successful-drawing-loomis.md, rules 25, 26
    screen_divisions .......... framed-ink-2-mateu-mestre.md, rule 40
    copperplate_guides ........ mastering-copperplate-calligraphy-winters.md, rules 9, 11, 12

Functions return geometry (lists of polylines) or arrays; draw them with any brush.
"""
from __future__ import annotations

import colorsys
import math

import numpy as np

SOURCES = {
    "hatch": ("rendering-in-pen-and-ink-guptill.md", [13, 14, 16, 19]),
    "value_scale": ("rendering-in-pen-and-ink-guptill.md", [19]),
    "value_study": ("successful-drawing-loomis.md", [36]),
    "light_shadow_gap": ("color-and-light-gurney.md", [7]),
    "gamut_mask": ("color-and-light-gurney.md", [11, 23]),
    "light_falloff": ("color-and-light-gurney.md", [5]),
    "perspective_grid": ("successful-drawing-loomis.md", [12, 19, 20]),
    "depth_spacing": ("successful-drawing-loomis.md", [17]),
    "figure_at": ("successful-drawing-loomis.md", [25, 26]),
    "screen_divisions": ("framed-ink-2-mateu-mestre.md", [40]),
    "copperplate_guides": ("mastering-copperplate-calligraphy-winters.md", [9, 11, 12]),
}


# ---------------------------------------------------------------- pen and ink tone (Guptill)

def _clip_segment(a, b, poly):
    """Parts of segment a-b inside a simple polygon (even-odd), as a list of (p, q)."""
    d = b - a
    ts = [0.0, 1.0]
    for i in range(len(poly) - 1):
        p, e = poly[i], poly[i + 1] - poly[i]
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-12:
            continue
        t = ((p[0] - a[0]) * e[1] - (p[1] - a[1]) * e[0]) / den
        u = ((p[0] - a[0]) * d[1] - (p[1] - a[1]) * d[0]) / den
        if 0 <= t <= 1 and 0 <= u <= 1:
            ts.append(t)
    ts = sorted(set(ts))
    out = []
    for t0, t1 in zip(ts, ts[1:]):
        if t1 - t0 < 1e-9:
            continue
        m = a + d * (t0 + t1) / 2
        inside = False
        for i in range(len(poly) - 1):
            (x0, y0), (x1, y1) = poly[i], poly[i + 1]
            if (y0 > m[1]) != (y1 > m[1]) and m[0] < x0 + (m[1] - y0) * (x1 - x0) / (y1 - y0):
                inside = not inside
        if inside:
            out.append((a + d * t0, a + d * t1))
    return out


def hatch(polygon, value=0.5, angle=45.0, pen_width=1.6, cross=False, wobble=0.6, seed=0):
    """Hatch lines that give a closed polygon the tone `value` (0 = white paper, 1 = black).

    Guptill, rule 14: a tone has only two keys, the spacing of the lines and their width. Here
    the spacing is chosen so that line width / spacing = value; rule 19: at the middle value the
    black lines are about as wide as the white gaps. Above 0.6 the lines are also widened a
    little, as the rule says to do when nearing the dark. Rule 16: cross-hatching is rare, so
    `cross` is off by default. Rule 13: avoid mechanical perfection - `wobble` (pixels) bends
    each line slightly.
    Returns dict(lines=[[[x,y],...],...], width, spacing, coverage).
    """
    poly = np.asarray(polygon, np.float64)
    if poly.ndim != 2 or poly.shape[1] != 2 or len(poly) < 3:
        raise ValueError("polygon needs at least three XY points")
    if not np.allclose(poly[0], poly[-1]):
        poly = np.r_[poly, poly[:1]]
    if not 0 <= value <= 1 or not 0.2 <= pen_width <= 64:
        raise ValueError("value must be in [0,1] and pen_width in [0.2,64]")
    if value <= 0.01:
        return dict(lines=[], width=pen_width, spacing=None, coverage=0.0)
    rng = np.random.default_rng(seed)
    width = pen_width * (1.0 + 0.6 * max(0.0, value - 0.6) / 0.4)
    passes = [angle, angle + 90.0] if cross else [angle]
    # two crossed sets of coverage c each cover 1-(1-c)^2 of the paper
    cover = 1 - math.sqrt(1 - min(value, 0.999)) if cross else min(value, 0.999)
    spacing = max(width / cover, width * 1.02)
    c = poly.mean(0)
    R = float(np.max(np.linalg.norm(poly - c, axis=1))) + spacing
    lines = []
    for ang in passes:
        a = math.radians(ang)
        d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        k = int(math.ceil(R / spacing))
        if k > 20000:
            raise ValueError("hatch too dense for this polygon")
        for i in range(-k, k + 1):
            o = c + n * (i * spacing + rng.normal(0, 0.06 * spacing))
            for p, q in _clip_segment(o - d * R, o + d * R, poly):
                m = (p + q) / 2 + n * rng.normal(0, wobble)
                lines.append([p.round(2).tolist(), m.round(2).tolist(), q.round(2).tolist()])
    return dict(lines=lines, width=round(width, 3), spacing=round(spacing, 3), coverage=round(width / spacing, 3))


def value_scale(steps=9):
    """Guptill, rule 19: a scale of five or nine tones from white to black. Returns the list of
    target values (0..1); feed each to `hatch`. The middle step is 0.5 (lines as wide as gaps)."""
    if steps not in (5, 9):
        raise ValueError("the rule uses five or nine steps")
    return [round(i / (steps - 1), 4) for i in range(steps)]


# ---------------------------------------------------------------- values (Loomis, Gurney)

def luminance(image):
    a = np.asarray(image)
    a = a.astype(np.float64) / (255.0 if a.dtype == np.uint8 else 1.0)
    return a[..., :3] @ np.array([0.2126, 0.7152, 0.0722])


def value_study(image, levels=4):
    """Loomis, rule 36: think in four tones - lightest grey, grey, dark grey, black - with white
    kept for the strongest lights. Reduces an image to `levels` flat values (2..9) so the big
    light / halftone / shadow shapes can be judged before any detail.
    Returns dict(image=HxW uint8, levels=[grey values], share=[fraction of the picture each])."""
    if type(levels) is not int or not 2 <= levels <= 9:
        raise ValueError("levels must be an integer in 2..9")
    lum = luminance(image)
    idx = np.minimum((lum * levels).astype(int), levels - 1)
    greys = np.round(np.linspace(0, 255, levels)).astype(np.uint8)
    share = [round(float((idx == i).mean()), 4) for i in range(levels)]
    return dict(image=greys[idx], levels=greys.tolist(), share=share)


def light_shadow_gap(image, light_mask, shadow_mask):
    """Gurney, rule 7: in direct sun keep the light side and the shadow side about five steps
    apart on a ten-step value scale (two stops); if they overlap, the form collapses.
    Returns dict(light, shadow, gap_steps, ok) with values on a 0..10 scale."""
    lum = luminance(image)
    L, S = np.asarray(light_mask, bool), np.asarray(shadow_mask, bool)
    if L.shape != lum.shape or S.shape != lum.shape or not L.any() or not S.any():
        raise ValueError("masks must match the image and be non-empty")
    light, shadow = float(np.median(lum[L])) * 10, float(np.median(lum[S])) * 10
    return dict(light=round(light, 2), shadow=round(shadow, 2), gap_steps=round(light - shadow, 2),
                ok=bool(light - shadow >= 4.0))


def light_falloff(distance, reference=1.0):
    """Gurney, rule 5: light intensity falls with the square of the distance from the source."""
    d = np.maximum(np.asarray(distance, np.float64), 1e-9)
    return (reference / d) ** 2


# ---------------------------------------------------------------- colour (Gurney)

YURMBY = {"yellow": 60.0, "red": 0.0, "magenta": 300.0, "blue": 240.0, "cyan": 180.0, "green": 120.0}


def wheel_xy(rgb):
    """Position of a colour on the hue/chroma wheel: angle = hue, radius = saturation*value."""
    r, g, b = (float(v) / 255.0 for v in rgb)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return np.array([math.cos(2 * math.pi * h), math.sin(2 * math.pi * h)]) * s * v, v


def gamut_mask(colors, subjective_primaries):
    """Gurney, rules 11 and 23: draw a polygon (usually a triangle) on the colour wheel and keep
    every colour of the picture inside it; its centre is the scheme's own neutral.

    `subjective_primaries`: 3+ RGB colours, the corners of the polygon. `colors`: RGB colours to
    test. Colours outside are pulled straight towards the polygon's centre until they touch it
    (same value, lower chroma / shifted hue).
    Returns dict(colors=[fitted RGB], inside=[bool], neutral=RGB of the centre)."""
    corners = np.array([wheel_xy(c)[0] for c in subjective_primaries])
    if len(corners) < 3:
        raise ValueError("a gamut needs at least three corners")
    centre = corners.mean(0)
    order = np.argsort(np.arctan2(*(corners - centre).T[::-1]))
    poly = corners[order]
    edges = list(zip(poly, np.roll(poly, -1, 0)))

    def inside(p):
        return all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9 for a, b in edges)

    def back(xy, v):
        rad = float(np.hypot(*xy))
        h = (math.atan2(xy[1], xy[0]) / (2 * math.pi)) % 1.0
        s = 0.0 if v <= 1e-9 else min(1.0, rad / v)
        return [int(round(c * 255)) for c in colorsys.hsv_to_rgb(h, s, v)]

    fitted, flags = [], []
    for c in colors:
        p, v = wheel_xy(c)
        ok = inside(p)
        flags.append(bool(ok))
        if ok:
            fitted.append([int(x) for x in c])
            continue
        d, t_hit = p - centre, 0.0
        for a, b in edges:
            e = b - a
            den = d[0] * e[1] - d[1] * e[0]
            if abs(den) < 1e-12:
                continue
            t = ((a[0] - centre[0]) * e[1] - (a[1] - centre[1]) * e[0]) / den
            u = ((a[0] - centre[0]) * d[1] - (a[1] - centre[1]) * d[0]) / den
            if 0 <= t <= 1 and -1e-9 <= u <= 1 + 1e-9:
                t_hit = max(t_hit, t)
        fitted.append(back(centre + d * t_hit, v))
    return dict(colors=fitted, inside=flags, neutral=back(centre, 0.6))


# ---------------------------------------------------------------- perspective (Loomis)

def perspective_grid(width, height, horizon_y, vanishing_points, rays=12, verticals=0):
    """Loomis, rules 12, 19, 20: every drawing has a horizon at the eye level; one vanishing
    point for a frontal view, two for an angled view. Returns guide polylines: the horizon, a
    fan of `rays` lines from each vanishing point across the picture, and optional verticals.
    The vanishing points are given as x positions on the horizon (they may lie off the page)."""
    if not vanishing_points or len(vanishing_points) > 3:
        raise ValueError("give one, two or three vanishing points")
    lines = [[[0.0, float(horizon_y)], [float(width), float(horizon_y)]]]
    diag = math.hypot(width, height) * 4
    for vx in vanishing_points:
        vp = np.array([float(vx), float(horizon_y)])
        for i in range(rays):
            a = math.pi * (i + 0.5) / rays
            for sgn in (1, -1):
                d = np.array([math.cos(a), sgn * math.sin(a)])
                seg = _clip_rect(vp, vp + d * diag, width, height)
                if seg:
                    lines.append(seg)
    for i in range(verticals):
        x = width * (i + 1) / (verticals + 1)
        lines.append([[x, 0.0], [x, float(height)]])
    return lines


def _clip_rect(a, b, w, h):
    """Liang-Barsky clip of a-b to [0,w]x[0,h]."""
    d = b - a
    t0, t1 = 0.0, 1.0
    for p, q in ((-d[0], a[0]), (d[0], w - a[0]), (-d[1], a[1]), (d[1], h - a[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return None
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    if t0 >= t1:
        return None
    return [(a + d * t0).round(2).tolist(), (a + d * t1).round(2).tolist()]


def depth_spacing(near, second, vanishing, count=8):
    """Loomis, rule 17: the diagonal measures depth. Given the first two equal units along a line
    that recedes to a vanishing point (fence posts, tiles, windows), return the positions of
    `count` units with the correct perspective shrinking.

    `near`, `second`: scalar positions of unit 0 and unit 1 along the receding line; `vanishing`:
    the position of the vanishing point on that line. Equal steps in space make the distances to
    the vanishing point a harmonic sequence: 1/(d_k) = 1/d_0 + k*(1/d_1 - 1/d_0)."""
    d0, d1 = float(near) - float(vanishing), float(second) - float(vanishing)
    if d0 == 0 or d1 == 0 or d0 * d1 < 0 or abs(d1) >= abs(d0):
        raise ValueError("the second unit must lie between the first and the vanishing point")
    step = 1 / d1 - 1 / d0
    return [round(float(vanishing) + 1 / (1 / d0 + k * step), 4) for k in range(count)]


def figure_at(key_feet, key_head, horizon_y, feet_y):
    """Loomis, rules 25 and 26: scale every standing figure from one key figure; the horizon cuts
    all figures of equal height standing on the same ground at the same point of their bodies.
    Given the key figure (y of feet and head) and where another figure's feet are, returns the
    y of its head and its height. y grows downwards."""
    kf, kh, hz, f = map(float, (key_feet, key_head, horizon_y, feet_y))
    if kf <= kh or kf == hz:
        raise ValueError("key figure needs feet below head, and feet off the horizon")
    scale = (f - hz) / (kf - hz)
    if scale <= 0:
        raise ValueError("feet on the far side of the horizon")
    return dict(head_y=round(f - (kf - kh) * scale, 3), height=round((kf - kh) * scale, 3), scale=round(scale, 5))


# ---------------------------------------------------------------- composition and lettering

def screen_divisions(width, height, parts=3):
    """Framed Ink 2 (Mateu-Mestre), rule 40: divide the screen - thirds for balance, halves for
    character, quarters for extremes. Returns the guide lines and their crossing points."""
    if parts not in (2, 3, 4):
        raise ValueError("parts must be 2, 3 or 4")
    xs = [width * i / parts for i in range(1, parts)]
    ys = [height * i / parts for i in range(1, parts)]
    lines = [[[x, 0.0], [x, float(height)]] for x in xs] + [[[0.0, y], [float(width), y]] for y in ys]
    return dict(lines=lines, points=[[x, y] for y in ys for x in xs],
                use={2: "character", 3: "balance", 4: "extremes"}[parts])


def copperplate_guides(width, height, x_height=24.0, slant=55.0, margin=20.0, slant_every=None):
    """Winters (Mastering Copperplate Calligraphy), rules 9, 11, 12: a guide sheet. Letter
    proportions 3:2:3 (ascender and descender are each 1.5 x-heights), letters slant 55 degrees
    from the horizontal, and accurate guide lines are the base of the writing.
    Returns dict(rows=[{ascender, waist, base, descender}], lines=[...], slant_lines=[...])."""
    if not 4 <= x_height <= 400 or not 30 <= slant <= 90:
        raise ValueError("x_height must be in [4,400] and slant in [30,90] degrees")
    asc = desc = 1.5 * x_height
    row_h = asc + x_height + desc
    rows, lines = [], []
    y = margin
    while y + row_h <= height - margin + 1e-9:
        r = dict(ascender=y, waist=y + asc, base=y + asc + x_height, descender=y + row_h)
        rows.append({k: round(v, 3) for k, v in r.items()})
        lines += [[[margin, v], [width - margin, v]] for v in r.values()]
        y += row_h + x_height * 0.5
    slant_lines = []
    if rows:
        top, bottom = rows[0]["ascender"], rows[-1]["descender"]
        run = (bottom - top) / math.tan(math.radians(slant))
        step = slant_every or 2 * x_height
        x = margin
        while x + run <= width - margin + step:
            seg = _clip_rect(np.array([x + run, top]), np.array([x, bottom]), width, height)
            if seg:
                slant_lines.append(seg)
            x += step
    return dict(rows=rows, lines=lines, slant_lines=slant_lines, proportions="3:2:3", slant=slant)
