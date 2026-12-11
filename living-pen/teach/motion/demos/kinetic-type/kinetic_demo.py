#!/usr/bin/env python3
"""Kinetic-type lyric demo for the Living Pen (teach/motion/kinetic-type.md).

Proves rules KT-03 (lead-in ghost + right-to-left whole-word wipe at the vocal onset),
KT-08 (anticipation -> easeOutBack overshoot -> settle, with a follow-through flourish)
and KT-11 (kashida/tatweel stretch = Arabic-safe squash & stretch), plus the timing
checks KT-01/KT-05 (reading time, exit before the next phrase).

numpy + PIL (raqm) + ffmpeg only.  Output: kinetic_demo.mp4 (4 s, 30 fps, 1080x1920)
with a click on every vocal onset so the sync can be heard, and 4 PNG stills.
Run:  /root/.dua-venv/bin/python kinetic_demo.py
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, N = 1080, 1920, 30, 120
# Amiri Bold (Naskh) is used because it has a real tatweel/kashida glyph.
# Aref Ruqaa was the first choice but its kashida has ZERO width (Ruqaa does not
# stretch) - measured: getlength('بيـــغني') == getlength('بيغني').  See KT-11.
FONT_CANDIDATES = [
    "/home/user/golden-dragon-alloy-private/runtime/engine/tools/chroma_motion/assets/fonts/Amiri-Bold.ttf",
    "/home/user/golden-dragon-alloy-private/runtime/engine/skills/chroma-motion/assets/fonts/Amiri-Bold.ttf",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
if FONT_PATH is None or not features.check("raqm"):
    sys.exit("needs Amiri Bold font and PIL with raqm (Arabic shaping) - refusing to fall back")
SIZE = 150
FONT = ImageFont.truetype(FONT_PATH, SIZE, layout_engine=ImageFont.Layout.RAQM)

GOLD = (242, 193, 78)
CREAM = (248, 236, 214)
KASHIDA = "ـ"  # Arabic tatweel

def supports_kashida(font):
    """KT-11 probe: does inserting tatweel actually widen the word in this font?"""
    a = font.getlength("بيغني", direction="rtl", language="ar")
    b = font.getlength("بي" + KASHIDA * 3 + "غني", direction="rtl", language="ar")
    return b - a > font.size * 0.3
KASHIDA_OK = supports_kashida(FONT)

# ---- the lyric timeline (frames @30fps). onset = vocal onset of the word ----
PHRASES = [
    dict(words=["يا", "ليل", "خليك"], onsets=[8, 18, 30], lead_in=0, exit_at=60, y=1020),
    dict(words=["قلبي", "بيغني"], onsets=[80, 92], lead_in=72, exit_at=None, y=1020,
         emphasis=1, kashida_after=2),  # word 1 stretched after its 3rd glyph (بيغـــني)
]
LEAD, WIPE, EXIT = 6, 6, 8          # frames: lead-in fade, word wipe, phrase exit
ANT = 4                             # anticipation frames before the emphasis onset
POP = 9                             # easeOutBack settle frames
KASHIDA_MAX, KASHIDA_FR = 4, 14     # tatweel count and frames to grow it
FOLLOW_LAG = 3                      # flourish starts 3 frames after the word lands

def clamp01(x): return max(0.0, min(1.0, x))
def ease_out_cubic(x): return 1 - (1 - x) ** 3
def ease_out_back(x, c1=1.70158):       # easings.net constants (Penner family)
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_in_out_sine(x): return -(math.cos(math.pi * x) - 1) / 2

# ---------------------------------------------------------------- checks ----
def timing_checks():
    ok = True
    for i, p in enumerate(PHRASES):
        end = p["exit_at"] + EXIT if p["exit_at"] is not None else N
        vis = end - p["lead_in"]
        need = 20 * len(p["words"])         # KT-01: 16 frames/word @24 -> 20 @30
        lead = p["onsets"][0] - p["lead_in"]
        print(f"phrase {i}: visible {vis}f need>={need}f  lead-in {lead}f (need 6..15)")
        ok &= vis >= need and 6 <= lead <= 15
        if i + 1 < len(PHRASES):
            gap = PHRASES[i + 1]["lead_in"] - end  # KT-05: gone before next lead-in
            print(f"  gap to next phrase {gap}f (need >=2)")
            ok &= gap >= 2
    return ok

# ------------------------------------------------------------- background ---
rng = np.random.default_rng(7)
STARS = rng.random((140, 4))  # x, y, phase, size
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BG = np.zeros((H, W, 3), np.float32)
t = yy / H
for c, (top, bot) in enumerate([(10, 46), (12, 30), (34, 58)]):
    BG[..., c] = top + (bot - top) * t
moon = np.exp(-(((xx - 790) ** 2 + (yy - 420) ** 2) / (2 * 170.0 ** 2)))
BG += moon[..., None] * np.array([60, 52, 30], np.float32)
vign = 1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
BG *= np.clip(vign, 0.35, 1)[..., None]

def background(f):
    img = Image.fromarray(np.clip(BG, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m)        # crescent = disc - disc
    md.ellipse([730, 360, 850, 480], fill=255); md.ellipse([758, 345, 878, 465], fill=0)
    img.paste((250, 238, 205), (0, 0), m.filter(ImageFilter.GaussianBlur(1)))
    drift = f * 0.6
    for sx, sy, ph, sz in STARS:
        a = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(ph * 6.28 + f * 0.15))
        x = (sx * W - drift * (0.3 + sz)) % W
        y = sy * H * 0.72
        r = 1 + sz * 2.2
        v = int(255 * a)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, int(v * 0.92)))
    return img.convert("RGBA")

# ------------------------------------------------------------- word layer ---
_cache = {}
def word_img(text, color, glow=False):
    key = (text, color, glow)
    if key in _cache:
        return _cache[key]
    bbox = FONT.getbbox(text, direction="rtl", language="ar")
    pad = 40
    w, h = bbox[2] - bbox[0] + 2 * pad, bbox[3] - bbox[1] + 2 * pad
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    org = (pad - bbox[0], pad - bbox[1])
    # KT-12 legibility: dark soft shadow under every word (contrast insurance)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((org[0] + 4, org[1] + 6), text, font=FONT, fill=(0, 0, 0, 170),
                            direction="rtl", language="ar")
    lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(7)))
    if glow:
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(g).text(org, text, font=FONT, fill=color + (150,), direction="rtl", language="ar")
        lay = Image.alpha_composite(lay, g.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(lay).text(org, text, font=FONT, fill=color + (255,), direction="rtl", language="ar")
    _cache[key] = (lay, pad)
    return _cache[key]

def rtl_wipe(layer, p, feather=28):
    """Reveal the WHOLE shaped word from right to left; p in [0,1]. Letters never split."""
    if p >= 1: return layer
    w = layer.width
    edge = w - p * (w + feather)                 # moving reveal edge
    x = np.arange(w, dtype=np.float32)
    m = np.clip((x - edge) / feather, 0, 1)      # 1 right of the edge
    a = np.array(layer.split()[3], np.float32) * m[None, :]
    out = layer.copy(); out.putalpha(Image.fromarray(a.astype(np.uint8)))
    return out

def scaled(layer, s):
    if abs(s - 1) < 1e-3: return layer
    return layer.resize((max(1, int(layer.width * s)), max(1, int(layer.height * s))), Image.LANCZOS)

def with_alpha(layer, a):
    if a >= 1: return layer
    out = layer.copy(); out.putalpha(out.split()[3].point(lambda v: int(v * a))); return out

def emphasis_text(word, k, n):
    return word[:k] + KASHIDA * n + word[k:]

def render(f):
    img = background(f)
    for p in PHRASES:
        end = p["exit_at"] + EXIT if p["exit_at"] is not None else N + 1
        if f < p["lead_in"] or f >= end:
            continue
        phase_a = ease_out_cubic(clamp01((f - p["lead_in"]) / LEAD))
        ex = clamp01((f - p["exit_at"]) / EXIT) if p["exit_at"] is not None else 0
        ex_e = ease_in_out_sine(ex)
        rise = -40 * ex_e                     # exit: rise + fade (KT-05)
        alpha_phrase = phase_a * (1 - ex_e)
        # current texts (kashida grows on the emphasis word -> line re-flows naturally)
        texts = list(p["words"])
        if "emphasis" in p:
            i = p["emphasis"]; t0 = p["onsets"][i]
            n = int(round(KASHIDA_MAX * ease_out_cubic(clamp01((f - t0) / KASHIDA_FR))))
            if KASHIDA_OK:
                texts[i] = emphasis_text(texts[i], p["kashida_after"], n)
        space = FONT.getlength(" ", direction="rtl", language="ar") * 1.15
        widths = [FONT.getlength(t, direction="rtl", language="ar") for t in texts]
        total = sum(widths) + space * (len(texts) - 1)
        x_right = W / 2 + total / 2               # RTL: first word sits at the right
        for i, (txt, wd) in enumerate(zip(texts, widths)):
            on = p["onsets"][i]
            emph = p.get("emphasis") == i
            # KT-03: ghost (preview) layer at 30% from lead-in, gold wipe from onset-2
            ghost, pad = word_img(txt, CREAM)
            sung_p = clamp01((f - (on - 2)) / WIPE)
            active = on - 2 <= f < (p["onsets"][i + 1] - 2 if i + 1 < len(texts) else on + 24)
            gold, _ = word_img(txt, GOLD, glow=active)
            # KT-08 anticipation -> overshoot -> settle on the emphasis word
            s = 1.0
            if emph:
                if on - ANT <= f < on:
                    s = 1 - 0.08 * ease_in_out_sine((f - (on - ANT)) / ANT)      # crouch to 0.92
                elif f >= on:
                    q = clamp01((f - on) / POP)
                    s = 0.92 + 0.08 * ease_out_back(q, c1=2.4)                    # ~1.10 peak
            gx = x_right - wd
            cy = p["y"] + rise
            for layer, a in ((ghost, 0.30 * alpha_phrase), (rtl_wipe(gold, ease_out_cubic(sung_p)), alpha_phrase)):
                if a <= 0.01 or (layer is not ghost and sung_p <= 0):
                    continue
                L = with_alpha(scaled(layer, s), a)
                cx = gx + wd / 2
                img.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))
            # KT-09 follow-through: flourish under the emphasis word, lags 3 frames
            if emph and f >= on + FOLLOW_LAG:
                q = ease_out_cubic(clamp01((f - on - FOLLOW_LAG) / 14))
                d = ImageDraw.Draw(img)
                y0 = cy + 105
                x1, x0 = gx + wd, gx + wd - q * wd            # draws right -> left
                pts = [(x1 - (x1 - x0) * k / 40, y0 + 10 * math.sin(k / 40 * math.pi * 2) * (1 - k / 60))
                       for k in range(41)]
                d.line(pts, fill=GOLD + (int(230 * alpha_phrase),), width=7, joint="curve")
            x_right = gx - space
    return img.convert("RGB")

def write_clicks(path):
    sr = 48000
    a = np.zeros(int(sr * N / FPS), np.float32)
    tt = np.arange(int(sr * 0.06)) / sr
    click = 0.5 * np.sin(2 * np.pi * 880 * tt) * np.exp(-tt * 60)
    for p in PHRASES:
        for on in p["onsets"]:
            s = int(on / FPS * sr); a[s:s + len(click)] += click[: len(a) - s]
    with wave.open(path, "wb") as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr)
        wv.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())

def main():
    ok = timing_checks()
    print("timing checks:", "PASS" if ok else "FAIL", "| kashida supported:", KASHIDA_OK)
    frames_dir = os.path.join(HERE, "_frames"); os.makedirs(frames_dir, exist_ok=True)
    stills = {6: "01_leadin_ghost", 29: "02_wipe_rtl_midword", 90: "03_anticipation_crouch",
              101: "04_overshoot_kashida_followthrough"}
    for f in range(N):
        im = render(f)
        im.save(os.path.join(frames_dir, f"f{f:04d}.png"))
        if f in stills:
            im.save(os.path.join(HERE, f"{stills[f]}_f{f:03d}.png"))
    wav = os.path.join(frames_dir, "clicks.wav"); write_clicks(wav)
    out = os.path.join(HERE, "kinetic_demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                    os.path.join(frames_dir, "f%04d.png"), "-i", wav, "-c:v", "libx264",
                    "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], check=True)
    for fn in os.listdir(frames_dir):
        os.remove(os.path.join(frames_dir, fn))
    os.rmdir(frames_dir)
    print("wrote", out)

if __name__ == "__main__":
    main()
