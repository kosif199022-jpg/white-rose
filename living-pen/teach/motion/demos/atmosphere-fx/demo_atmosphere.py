"""Atmosphere FX demo for the Living Pen (numpy / PIL / cv2 only).

Proves rules from teach/motion/atmosphere-fx.md:
  R3  colour script over time (cold -> warm keyframes, smoothstep blend)
  R4  multiplane parallax: layer speed falls with distance
  R5  exponential fog per layer  fog = 1 - exp(-d*b), sun(lamp)-aware fog colour pow(.,8)
  R7  rain on glass: blurred bokeh background + drops that refract it by their normal
  R12 mashrabiya shadow: 8-fold star lattice (two squares) as SDF, penumbra grows with distance
  R13 dust in the light beam: noise-driven particles, visible only inside the beam
  R16 film grain + vignette
  R18 Arabic lyric: whole words, right-to-left wipe mask, never split letters
Run:  /root/.dua-venv/bin/python demo_atmosphere.py  [outdir]
"""
import os, sys, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
W, H, FPS, N = 540, 960, 30, 90
RNG = np.random.default_rng(7)
FONT = "/root/.red-rose/libraries/fonts-library-v1/_extracted/Beiruti/static/Beiruti-Bold.ttf"

def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def ease_out_cubic(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def ease_in_out(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)

def value_noise(h, w, cell, rng, octaves=4):
    """fBm value noise in [0,1] by resizing random grids (Perlin-like smoothness)."""
    acc = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = max(2, int(cell / 2 ** o))
        g = rng.random((h // c + 3, w // c + 3)).astype(np.float32)
        acc += amp * cv2.resize(g, (w + 3 * c, h + 3 * c), interpolation=cv2.INTER_CUBIC)[:h, :w]
        tot += amp; amp *= 0.5
    acc /= tot; return (acc - acc.min()) / (np.ptp(acc) + 1e-6)

# ---------- R3 colour script: emotional keyframes (frame -> palette) ----------
SCRIPT = [  # (frame, sky_top, sky_bottom, fog_cold, lamp)
    (0,  (12, 18, 38), (38, 52, 82), (70, 88, 120), (255, 190, 120)),   # longing, cold
    (45, (14, 18, 40), (60, 58, 90), (90, 90, 120), (255, 185, 115)),
    (90, (40, 22, 48), (150, 86, 70), (150, 110, 105), (255, 200, 130)), # hope, warm
]
def palette(f):
    for (f0, *a), (f1, *b) in zip(SCRIPT, SCRIPT[1:]):
        if f0 <= f <= f1:
            k = float(smooth(f0, f1, f))
            return [np.array(x, np.float32) * (1 - k) + np.array(y, np.float32) * k for x, y in zip(a, b)]
    return [np.array(x, np.float32) for x in SCRIPT[-1][1:]]

# ---------- static assets ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def skyline(seed, base, hmin, hmax, wmin, wmax, width):
    r = np.random.default_rng(seed); x = 0; rects = []
    while x < width:
        w = int(r.integers(wmin, wmax)); h = int(r.integers(hmin, hmax)); rects.append((x, base - h, w, h)); x += w + int(r.integers(0, 6))
    m = np.zeros((H, width), np.float32)
    for (x0, y0, w, h) in rects: m[y0:base, x0:x0 + w] = 1
    m[base:, :] = 1
    win = np.zeros_like(m)  # lit windows
    for (x0, y0, w, h) in rects:
        for wy in range(y0 + 8, base - 8, 14):
            for wx in range(x0 + 4, x0 + w - 6, 10):
                if r.random() < 0.18: win[wy:wy + 5, wx:wx + 4] = 1
    return m, win
LAYERS = [  # depth d, parallax speed (1/d style), skyline
    dict(d=9.0, speed=0.15, m=skyline(1, 640, 120, 330, 30, 70, W + 200)),
    dict(d=5.0, speed=0.35, m=skyline(2, 760, 90, 260, 40, 90, W + 200)),
    dict(d=2.2, speed=0.70, m=skyline(3, 900, 60, 200, 60, 120, W + 200)),
]
LAMPS = [(RNG.uniform(0, W + 160), RNG.uniform(420, 900), RNG.uniform(14, 46), RNG.uniform(0.25, 0.7)) for _ in range(26)]
GLOW = (W * 0.62, H * 0.42)  # main warm lamp (the "sun" of the fog)

def background(f, pal):
    sky_t, sky_b, fog_c, lamp = pal
    k = (yy / H)[..., None]
    img = sky_t * (1 - k) + sky_b * k
    cam = 60 * ease_in_out(f / (N - 1))                   # R4 camera pan in px
    # R5 sun-aware fog colour: blue far from lamp, lamp-yellow near it, exponent 8
    dist = np.hypot(xx - GLOW[0], yy - GLOW[1]) / (0.9 * H)
    sun = np.clip(1 - dist, 0, 1) ** 8
    fogcol = fog_c * (1 - sun[..., None]) + lamp * 0.9 * sun[..., None]
    for L in LAYERS:
        m, win = L["m"]; off = int(cam * L["speed"])
        m = m[:, off:off + W]; win = win[:, off:off + W]
        fog = 1 - math.exp(-L["d"] * 0.22)               # b = 0.22 per depth unit
        body = np.array([8, 10, 16], np.float32) * (1 - fog) + fogcol * fog
        winc = lamp * (1 - fog * 0.7)
        layer = body * (1 - win[..., None]) + winc * win[..., None]
        img = img * (1 - m[..., None]) + layer * m[..., None]
    img += lamp * 0.55 * sun[..., None] * 0.6               # glow halo
    # bokeh discs (out of focus lamps): soft SDF edge, additive, parallax speed 1.0
    bok = np.zeros((H, W), np.float32)
    for (lx, ly, r, a) in LAMPS:
        cx = lx - cam * 1.0 - 80
        d = np.hypot(xx - cx, yy - ly) - r                  # sdCircle
        disc = 1 - smooth(-2.0, 2.0, d)
        rim = np.exp(-((d + 1.5) ** 2) / 4.0) * 0.5          # slightly brighter rim
        bok += a * (disc * 0.6 + rim)
    img += bok[..., None] * lamp * 0.8
    return np.clip(img, 0, 255)

# rain on glass: static droplets + sliding drops with trails
STATIC = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(2, 6)) for _ in range(260)]
SLIDERS = [dict(x=RNG.uniform(20, W - 20), r=RNG.uniform(7, 13), sp=RNG.uniform(0.25, 0.6), ph=RNG.random()) for _ in range(9)]
def drop_height(f):
    h = np.zeros((H, W), np.float32)
    def dome(cx, cy, r, sy=1.0):
        x0, x1 = int(max(cx - r - 2, 0)), int(min(cx + r + 2, W)); y0, y1 = int(max(cy - r * sy - 2, 0)), int(min(cy + r * sy + 2, H))
        if x1 <= x0 or y1 <= y0: return
        px, py = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
        q = ((px - cx) / r) ** 2 + ((py - cy) / (r * sy)) ** 2
        h[y0:y1, x0:x1] = np.maximum(h[y0:y1, x0:x1], np.sqrt(np.clip(1 - q, 0, 1)))
    for (x, y, r) in STATIC: dome(x, y, r)
    t = f / FPS
    for s in SLIDERS:
        ph = (t * s["sp"] + s["ph"]) % 1.0                  # fract(): sawtooth slide
        cy = -40 + ph * (H + 80)
        cx = s["x"] + 6 * math.sin(cy * 0.02 + s["ph"] * 6)   # wobble
        dome(cx, cy, s["r"], sy=1.25)
        for k in range(1, 9):                                # trail of tiny beads behind
            ty = cy - k * s["r"] * 1.6
            dome(s["x"] + 6 * math.sin(ty * 0.02 + s["ph"] * 6), ty, s["r"] * 0.28 * (1 - k / 10))
    return h

def rain_on_glass(bg_sharp, bg_blur, f):
    h = cv2.GaussianBlur(drop_height(f), (0, 0), 0.8)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    k = 14.0                                                 # refraction strength px
    mapx = (xx - gx * k).astype(np.float32); mapy = (yy - gy * k).astype(np.float32)
    # a drop is a tiny inverted lens: sample the sharper background, flipped around the drop centre
    refr = cv2.remap(bg_sharp, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    m = smooth(0.02, 0.15, h)[..., None]
    out = bg_blur * (1 - m) + (refr * 1.05) * m
    spec = np.clip(-gx - gy, 0, None); spec = (spec / (spec.max() + 1e-6)) ** 3
    out += spec[..., None] * 160
    rim = np.clip(np.hypot(gx, gy), 0, 1) * (h < 0.5) * (h > 0.0)   # dark rim gives the drop its edge
    out *= 1 - 0.35 * rim[..., None]
    return out

# R18 Arabic words, right-to-left, revealed whole with a soft wipe
WORDS = ["ولسه", "المطر", "بيكتب", "اسمك"]
FONT_PX = 64
def word_layers():
    font = ImageFont.truetype(FONT, FONT_PX)
    imgs = []
    for w in WORDS:
        l, t, r, b = font.getbbox(w, direction="rtl", language="ar")
        im = Image.new("L", (r - l + 20, b - t + 30), 0)
        ImageDraw.Draw(im).text((10 - l, 15 - t), w, font=font, fill=255, direction="rtl", language="ar")
        imgs.append(np.asarray(im, np.float32) / 255)
    space = int(FONT_PX * 0.28)
    lines = [[0, 1], [2, 3]]                                  # 2 lines; a line never exceeds 86% of W
    placed = []
    for li, idx in enumerate(lines):
        total = sum(imgs[i].shape[1] for i in idx) + space * (len(idx) - 1)
        assert total < 0.86 * W, "line too wide: reduce FONT_PX or rebreak"
        x = (W + total) // 2
        for i in idx:                                         # logical order -> placed from the right
            x -= imgs[i].shape[1]; placed.append((x, li, imgs[i])); x -= space
    return placed
PLACED = word_layers()
TEXT_Y = int(H * 0.70)
START = [12, 26, 40, 56]                                      # word onsets (frames) = sync points
REVEAL = 12                                                   # frames for one word wipe
def text_over(img, f, ink):
    alpha = np.zeros((H, W), np.float32)
    for (x0, li, im), s in zip(PLACED, START):
        p = ease_out_cubic((f - s) / REVEAL)
        if p <= 0: continue
        hh, ww = im.shape
        lx = np.arange(ww, dtype=np.float32)
        edge = ww * (1 - p) * 1.25 - 0.25 * ww               # wipe edge travels right -> left
        mask = smooth(edge - 18, edge + 18, lx)[None, :]       # soft 36 px feather
        y0 = TEXT_Y + li * int(FONT_PX * 1.35) - hh // 2
        alpha[y0:y0 + hh, x0:x0 + ww] = np.maximum(alpha[y0:y0 + hh, x0:x0 + ww], im * mask)
    if alpha.max() == 0: return img
    shadow = cv2.GaussianBlur(alpha, (0, 0), 7) * 0.75        # contrast pad under the letters
    img = img * (1 - shadow[..., None]) + np.array([5, 6, 12], np.float32) * shadow[..., None]
    glow = cv2.GaussianBlur(alpha, (0, 0), 3) * 0.35
    img = img + ink * glow[..., None]
    return img * (1 - alpha[..., None]) + ink * alpha[..., None]

GRAIN_RNG = np.random.default_rng(3)
VIG = (1 - 0.55 * smooth(0.35, 1.0, np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / 1.2))[..., None]
def finish(img):
    g = GRAIN_RNG.normal(0, 5.0, (H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)          # 2px grain clumps
    img = img * VIG + g[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)

def render_rain_reel():
    vid = os.path.join(OUT, "rain_lyric_3s.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for f in range(N):
        pal = palette(f)
        bg = background(f, pal)
        sharp = cv2.GaussianBlur(bg, (0, 0), 2.0)
        blur = cv2.GaussianBlur(bg, (0, 0), 9.0)               # the glass is in focus, the street is not
        img = rain_on_glass(sharp, blur, f)
        img = text_over(img, f, np.array([255, 236, 205], np.float32))
        fr = finish(img)
        p.stdin.write(fr.tobytes())
        if f in (5, 45, 80):
            Image.fromarray(fr).save(os.path.join(OUT, f"rain_f{f:02d}.png"))
    p.stdin.close(); p.wait(); return vid

# ---------- R12/R13 mashrabiya shadow + dust in the beam (still) ----------
def sd_box(px, py, b):
    dx, dy = np.abs(px) - b, np.abs(py) - b
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0)
def mashrabiya_mask(w, h, cell=120, bar=7):
    """1 = open (light passes). Eight-fold star = union of a square and the same square turned 45 deg."""
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    px = (X % cell) - cell / 2; py = (Y % cell) - cell / 2
    c, s = math.cos(math.pi / 4), math.sin(math.pi / 4)
    star = np.minimum(sd_box(px, py, cell * 0.25), sd_box(px * c - py * s, px * s + py * c, cell * 0.25))
    # second family: stars on cell corners, giving the interlace between stars
    qx = ((X + cell / 2) % cell) - cell / 2; qy = ((Y + cell / 2) % cell) - cell / 2
    star2 = np.minimum(sd_box(qx, qy, cell * 0.17), sd_box(qx * c - qy * s, qx * s + qy * c, cell * 0.17))
    lines = np.minimum(np.abs(star) - bar / 2, np.abs(star2) - bar / 2)  # opOnion: |sdf| - r
    return 1 - smooth(-1.0, 1.0, -lines)   # 0 on wood bars, 1 on holes

def render_mashrabiya():
    sh = mashrabiya_mask(900, 900, cell=150, bar=16)
    # project onto floor/wall: perspective warp (the window is high-left, light falls down-right)
    src = np.float32([[0, 0], [900, 0], [900, 900], [0, 900]])
    dst = np.float32([[60, 300], [470, 220], [560, 900], [-140, 960]])
    M = cv2.getPerspectiveTransform(src, dst)
    proj = cv2.warpPerspective(sh, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    beam = cv2.warpPerspective(np.ones((900, 900), np.float32), M, (W, H), borderValue=0)
    # penumbra grows with distance from the occluder (IQ soft shadow: larger light -> softer; farther -> softer)
    far = smooth(250, 950, yy)
    soft = cv2.GaussianBlur(proj, (0, 0), 1.2) * (1 - far) + cv2.GaussianBlur(proj, (0, 0), 6.0) * far
    wall = np.array([58, 40, 34], np.float32); sun = np.array([255, 196, 120], np.float32)
    paper = value_noise(H, W, 64, np.random.default_rng(11))[..., None]
    img = wall * (0.8 + 0.4 * paper) + sun * 0.85 * soft[..., None] * (0.7 + 0.3 * paper)
    # volumetric beam from the window: wide soft wedge, plus dust motes
    # beam volume = convex hull of the window quad (off-screen, top-left) and the lit patch on the floor
    win_q = np.float32([[-260, -320], [220, -320], [220, -120], [-260, -120]])
    hull = cv2.convexHull(np.vstack([win_q, dst]).astype(np.int32))
    wedge = np.zeros((H, W), np.float32); cv2.fillConvexPoly(wedge, hull, 1.0)
    wedge = cv2.GaussianBlur(wedge, (0, 0), 25) * (1 - 0.6 * beam)   # soft edges; thinner where it lands
    wedge *= np.exp(-np.hypot(xx + 20, yy + 220) / 1400)
    img += sun * 0.22 * wedge[..., None]
    nz = value_noise(H, W, 80, np.random.default_rng(5))
    dust = np.zeros((H, W), np.float32); r2 = np.random.default_rng(9)
    for _ in range(900):
        x, y = r2.uniform(0, W), r2.uniform(0, H)
        a = nz[int(y), int(x)] * 4 * math.pi               # flow-field angle from noise (0..4pi)
        x += 25 * math.cos(a); y += 25 * math.sin(a)
        if 0 <= x < W and 0 <= y < H:
            cv2.circle(dust, (int(x), int(y)), int(r2.integers(1, 3)), float(r2.uniform(0.3, 1.0)), -1, cv2.LINE_AA)
    dust = cv2.GaussianBlur(dust, (0, 0), 0.9) * wedge * 3.5    # only lit inside the beam
    img += sun[None, None, :] * np.clip(dust, 0, 1)[..., None]
    out = finish(img)
    pth = os.path.join(OUT, "mashrabiya_dust.png"); Image.fromarray(out).save(pth); return pth

if __name__ == "__main__":
    print(render_rain_reel()); print(render_mashrabiya())
