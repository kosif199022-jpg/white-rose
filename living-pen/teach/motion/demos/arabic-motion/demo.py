"""arabic-motion demo: 3 s, 30 fps, 540x960 lyric line written by the Living Pen.

Proves rules R3 (geodesic write-on along the stroke, right to left, whole word),
R4 (dots and tashkeel land after the body), R6 (kashida stretch on a held note),
R10 (phone legibility: halo + measured contrast). numpy / PIL / cv2 / scipy only.
Run: /root/.dua-venv/bin/python demo.py [font.ttf]
"""
import os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../../engine/living_pen")))
from calligraphy import kashida  # engine helper: tatweel at a legal join

FONT = sys.argv[1] if len(sys.argv) > 1 else next(p for p in [
    os.environ.get("LIVING_PEN_FONT", ""),
    "/home/user/golden-dragon-alloy-private/runtime/engine/skills/chroma-motion/assets/fonts/Amiri-Bold.ttf",
    "/usr/share/fonts/truetype/fonts-hosny-amiri/Amiri-Bold.ttf"] if p and os.path.isfile(p))
W, H, FPS, N = 540, 960, 30, 90
SIZE = 92                      # px at 540 wide = 184 px at 1080 (R9)
INK = (250, 240, 222)          # warm paper white
HALO = (20, 12, 30)

def ease_out(t):               # Material "deceleration" cubic-bezier(0,0,.2,1) approximated by cubic
    t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def ease_out_back(t, s=1.70158):
    t = min(1, max(0, t)) - 1; return 1 + t * t * ((s + 1) * t + s)

def render_mask(word, size=SIZE):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    x0, y0, x1, y1 = f.getbbox(word, direction="rtl")
    pad = size // 3
    im = Image.new("L", (x1 - x0 + 2 * pad, int(size * 1.9)), 0)
    ImageDraw.Draw(im).text((pad - x0, int(size * .35)), word, font=f, fill=255, direction="rtl")
    return np.array(im)

def split_body_marks(m):
    """R4: connected components; small ones (dots, harakat, shadda, hamza) are marks."""
    lab, n = ndimage.label(m > 96)
    areas = ndimage.sum(np.ones_like(m), lab, range(1, n + 1))
    big = areas.max()
    body = np.zeros(m.shape, bool); marks = []
    for i, a in enumerate(areas, 1):
        comp = lab == i
        if a < 0.12 * big:
            marks.append(comp)
        else:
            body |= comp
    # soft edges back from the antialiased raster
    soft = m.astype(float) / 255
    grow = lambda b: ndimage.binary_dilation(b, iterations=2)
    body_soft = soft * grow(body)
    marks_soft = [soft * grow(c) * (~grow(body) | c) for c in marks]
    marks_soft.sort(key=lambda s: -np.nonzero(s)[1].mean())          # right to left
    return body_soft, marks_soft

def arrival_map(body_soft):
    """R3: ink arrival time in [0,1]. Each body piece is a pen-lift unit, ordered by its right
    edge (right to left); inside a piece the pen walks the geodesic distance from its rightmost
    ink pixel, so the reveal follows the letter's path, not a straight wipe."""
    b = body_soft > 0.05
    lab, n = ndimage.label(b)
    T = np.full(b.shape, np.inf); pieces = []
    for i in range(1, n + 1):
        comp = lab == i
        ys, xs = np.nonzero(comp)
        k = np.argmax(xs - 0.15 * ys)                                  # rightmost, upper start
        d = np.full(b.shape, np.inf); d[ys[k], xs[k]] = 0
        front = np.zeros(b.shape, bool); front[ys[k], xs[k]] = True
        seen = front.copy(); step = 0
        while front.any():
            step += 1
            nxt = ndimage.binary_dilation(front, np.ones((3, 3))) & comp & ~seen
            d[nxt] = step; seen |= nxt; front = nxt
        pieces.append((xs.max(), comp, d, step))
    pieces.sort(key=lambda p: -p[0])
    total = sum(p[3] for p in pieces) + 4 * (len(pieces) - 1)          # pen lift = 4 steps
    acc = 0
    for _, comp, d, L in pieces:
        T[comp] = (acc + d[comp]) / total
        acc += L + 4
    return T, total

class Word:
    def __init__(self, text, f0, stretch=0):
        self.text, self.f0, self.stretch = text, f0, stretch
        m = render_mask(text)
        self.body, self.marks = split_body_marks(m)
        self.T, length = arrival_map(self.body)
        # R2: constant pen speed -> duration from path length, clamped 8..20 frames
        self.dur = int(np.clip(length / 14, 8, 20))
        self.full = m.astype(float) / 255

    def layer(self, f):
        """alpha (float HxW) of the word at frame f, plus pen-head position or None."""
        p = (f - self.f0) / self.dur
        if p <= 0: return None, None
        prog = ease_out(p)
        feather = 0.04
        a = self.body * np.clip((prog - self.T) / feather + 1, 0, 1)
        a[~np.isfinite(self.T)] = 0
        pen = None
        if prog < 0.98:
            near = np.abs(self.T - prog) < 0.015
            if near.any():
                ys, xs = np.nonzero(near); pen = (xs.mean(), ys.mean())
        # R4: marks land after the body: 3 frames after body end, 2 frames apart, overshoot scale
        fb = self.f0 + self.dur
        for i, mk in enumerate(self.marks):
            q = (f - fb - 3 - 2 * i) / 6
            if q <= 0: continue
            s = ease_out_back(q)
            ys, xs = np.nonzero(mk > .05)
            cy, cx = ys.mean(), xs.mean() - (1 - min(1, q)) * 10        # slides in from the right
            M = np.float32([[s, 0, cx - s * cx + (1 - min(1, q)) * 10], [0, s, cy - s * cy - (1 - min(1, q)) * 14]])
            a = np.maximum(a, cv2.warpAffine(mk.astype(np.float32), M, mk.shape[::-1]) * min(1, q * 2))
        return a, pen

def n_marks(m):
    """signature of the marks: sorted areas of dot/haraka components (count AND sizes must match)."""
    return sorted(float(mk.sum()) for mk in split_body_marks(m)[1])

def same_marks(a, b):
    return len(a) == len(b) and all(abs(x - y) <= 0.12 * max(x, y) for x, y in zip(a, b))

_SLOT = {}
def safe_slot(text):
    """R7: some fonts change a letter after a tatweel (Amiri Bold drops the two dots of final yaa
    after «ـ»: حبيبـي renders as حبيبـى). Pick the latest slot that keeps the mark count."""
    if text not in _SLOT:
        ref = n_marks(render_mask(text))
        _SLOT[text] = next((w for w in ("last", "middle", "first")
                            if same_marks(n_marks(render_mask(kashida(text, 3, w))), ref)), None)
    return _SLOT[text]

def stretched_alpha(text, n):
    """R6: whole-word re-shape with n tatweels; never pulls letters apart."""
    where = safe_slot(text)
    t = kashida(text, n, where) if where else text
    return render_mask(t).astype(float) / 255

def background():
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([38, 22, 58]), np.array([10, 8, 22])
    bg = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - W * .5) / 260) ** 2 + ((yy - H * .46) / 200) ** 2))[..., None]
    return np.clip(bg + glow * np.array([70, 40, 30]), 0, 255)

def lum(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]

def composite(bg, alpha, x, y):
    """R10: halo = blurred dilated alpha in dark violet under warm ink, plus a faint warm glow."""
    h, w = alpha.shape
    A = np.zeros((H, W)); A[y:y + h, x:x + w] = np.maximum(A[y:y + h, x:x + w], alpha)
    halo = cv2.GaussianBlur(cv2.dilate(A, np.ones((5, 5))), (0, 0), 3.0) * 0.85
    glow = cv2.GaussianBlur(A, (0, 0), 9) * 0.35
    out = bg * (1 - halo[..., None]) + np.array(HALO) * halo[..., None]
    out = out + glow[..., None] * np.array([255, 170, 90]) * 0.5
    out = out * (1 - A[..., None]) + np.array(INK) * A[..., None]
    return np.clip(out, 0, 255), A, halo

def nib(img, pen, ang=70):
    """Qalam head: a rhombus whose long axis sits ~70 deg from the baseline (Sakkal Naskh note 6)."""
    if pen is None: return
    cx, cy = pen; r = 9; t = np.radians(ang)
    u = np.array([np.cos(t), -np.sin(t)]) * r; v = np.array([1, 0]) * r * .35
    pts = np.array([[cx, cy] + u, [cx, cy] + v, [cx, cy] - u, [cx, cy] - v], np.int32)
    cv2.fillConvexPoly(img, pts, (255, 220, 150), cv2.LINE_AA)

# lyric: «وبحبك أكتر من الأول» line 1 + held word «يا حبيبي» line 2 with kashida on the held note.
LINE1 = [("وبحبك", 4), ("أكتر", 20)]                               # onsets in frames (word timing)
LINE1B = [("من", 34), ("الأول", 42)]
LINE2 = [("يا", 56), ("حبيبي", 62)]
HOLD = (78, 89, 7)                                                  # kashida grows f78..89 to 7 tatweels

def place(words, ybase):
    ws = [Word(t, f0) for t, f0 in words]
    gap = int(SIZE * .28)
    total = sum(w.full.shape[1] for w in ws) + gap * (len(ws) - 1)
    x = (W + total) // 2; pos = []
    for w in ws:
        x -= w.full.shape[1]; pos.append((x, ybase)); x -= gap
    return ws, pos

def main():
    out = os.path.join(HERE, "frames"); os.makedirs(out, exist_ok=True)
    bg = background()
    w1, p1 = place(LINE1, 250)
    w1b, p1b = place(LINE1B, 400)
    w2, p2 = place(LINE2, 550)
    contrast_log = []
    vw = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16",
                           "-pix_fmt", "yuv420p", os.path.join(HERE, "arabic_motion_demo.mp4")], stdin=subprocess.PIPE)
    for f in range(N):
        canvas = np.zeros((H, W)); pens = []
        for words, pos in ((w1, p1), (w1b, p1b), (w2, p2)):
            for w, (x, y) in zip(words, pos):
                a, pen = w.layer(f)
                if a is None: continue
                if w.text == "حبيبي" and f >= HOLD[0]:
                    n = int(round(HOLD[2] * ease_out((f - HOLD[0]) / (HOLD[1] - HOLD[0]))))
                    a = stretched_alpha(w.text, n)
                    x = x - (a.shape[1] - w.full.shape[1]) // 2           # grow from the centre
                h_, w_ = a.shape
                x0 = max(0, x); a = a[:, x0 - x:][:, :W - x0]
                canvas[y:y + h_, x0:x0 + a.shape[1]] = np.maximum(canvas[y:y + h_, x0:x0 + a.shape[1]], a)
                if pen: pens.append((pen[0] + x, pen[1] + y))
        img, A, halo = composite(bg, canvas, 0, 0)
        img = img.astype(np.uint8).copy()
        for p in pens: nib(img, p)
        if f in (14, 40, 70, 89):
            Image.fromarray(img).save(os.path.join(out, f"f{f:03d}.png"))
            ring = (halo > .3) & (A < .05)
            if ring.any():
                Lt = lum(np.array(INK)); Lb = lum(img[ring].reshape(-1, 1, 3)).mean()
                contrast_log.append((f, (Lt + .05) / (Lb + .05)))
        vw.stdin.write(img.tobytes())
    vw.stdin.close(); vw.wait()
    for f, c in contrast_log:
        print(f"frame {f}: ink vs halo-ring contrast {c:.1f}:1 (need >= 4.5)")

if __name__ == "__main__":
    main()
