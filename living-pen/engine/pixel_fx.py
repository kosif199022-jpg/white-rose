"""Living Pen — pixel_fx: مؤثرات Pixel Art خالصة (إعادة تنفيذ من الصفر).

الأفكار مأخوذة من دراسة مستودع patch-gg/pixelfx (MIT) — مؤثرات بكسل
برمجية بلا صور: كل مؤثر دالة صغيرة، لوحتا ألوان (لون + ضوء)، بذرة حتمية،
إحداثيات محلية، وطبقتان (خلف/أمام). هنا نعيد تنفيذ الأفكار نفسها بلغة
القلم الحي: Python + numpy + Pillow، بلا أي كود منسوخ من المستودع.

ما يقدّمه هذا الملف:
* تكميم لوحة ألوان (quantize) مع dithering مرتّب (Bayer) أو Floyd–Steinberg.
* تكبير بكسلات (pixelate) بلا تنعيم.
* جسيمات شرارة/انفجار حتمية البذرة مع جاذبية وارتداد.
* اهتزاز شاشة (screen shake) وإطار صدمة (hit flash + حدّ أبيض).
* توليد إطارات مؤثر كامل (شحنة → وميض → انتشار → تلاشٍ) كصور Pillow.

حتمي: كل عشوائية تأتي من ``numpy.random.default_rng(seed)``.
لا يعتمد على cv2 ولا على librosa ولا على أي حزمة خارج numpy/Pillow.
"""

from __future__ import annotations

import math
import os
import random

import numpy as np
from PIL import Image

__all__ = [
    "PALETTES",
    "quantize_palette",
    "pixelate",
    "bayer_dither",
    "floyd_steinberg",
    "spark_burst_frames",
    "screen_shake",
    "impact_frame",
    "render_hit_effect",
    "palette_ramp",
    "visual_hull_slices",
    "stack_render_plan",
]

# ---------------------------------------------------------------- لوحات
# كل لوحة تدرّج من الداكن إلى الساطع (كما في pixelfx: palette رامب).
PALETTES = {
    "fire": [(32, 8, 4), (120, 24, 4), (220, 80, 8), (255, 160, 32),
             (255, 220, 120), (255, 246, 220)],
    "ice": [(8, 24, 48), (24, 80, 140), (64, 160, 220), (140, 210, 255),
            (200, 240, 255), (255, 255, 255)],
    "holy": [(40, 32, 8), (140, 120, 40), (220, 190, 90), (255, 230, 150),
             (255, 250, 210), (255, 255, 255)],
    "shadow": [(8, 4, 16), (40, 16, 64), (90, 40, 130), (150, 80, 190),
               (200, 140, 240), (240, 210, 255)],
    "nature": [(8, 32, 8), (24, 96, 24), (64, 150, 48), (140, 200, 80),
               (200, 240, 140), (240, 255, 220)],
    "ember": [(24, 8, 8), (96, 20, 16), (180, 48, 16), (240, 110, 30),
              (255, 180, 80), (255, 240, 200)],
}


def palette_ramp(palette, n):
    """أعد أخذ عيّنات من لوحة بأي طول إلى ``n`` لونًا (استيفاء خطي)."""
    pal = np.asarray(palette, dtype=np.float64)
    if len(pal) == 1:
        return [tuple(int(v) for v in pal[0])] * n
    src = np.linspace(0, len(pal) - 1, n)
    out = []
    for s in src:
        i = int(math.floor(s))
        f = s - i
        if i >= len(pal) - 1:
            out.append(tuple(int(v) for v in pal[-1]))
        else:
            mix = pal[i] * (1 - f) + pal[i + 1] * f
            out.append(tuple(int(round(v)) for v in mix))
    return out


# ---------------------------------------------------------------- تكميم
_BAYER4 = np.array([
    [0, 8, 2, 10],
    [12, 4, 14, 6],
    [3, 11, 1, 9],
    [15, 7, 13, 5],
], dtype=np.float64) / 16.0 - 0.5


def _nearest_palette(arr, palette):
    """لكل بكسل، أقرب لون في اللوحة (مسافة إقليدية في RGB)."""
    pal = np.asarray(palette, dtype=np.float64)
    h, w, _ = arr.shape
    flat = arr.reshape(-1, 3)
    # دفعات لتوفير الذاكرة
    out = np.empty(flat.shape, dtype=np.uint8)
    step = 65536
    for i in range(0, len(flat), step):
        chunk = flat[i:i + step]
        d = ((chunk[:, None, :] - pal[None, :, :]) ** 2).sum(axis=2)
        out[i:i + step] = pal[d.argmin(axis=1)]
    return out.reshape(h, w, 3)


def bayer_dither(img, palette, order=4):
    """تكميم مع dithering مرتّب بمصفوفة Bayer 4×4 (حتمي، بلا ضجيج عشوائي)."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float64)
    h, w, _ = arr.shape
    tile = np.tile(_BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    # مدى التمويج = نصف المسافة بين لوني لوحة متجاورين تقريبًا
    spread = 255.0 / max(1, len(palette) - 1) * 0.5
    arr = np.clip(arr + tile[:, :, None] * spread, 0, 255)
    return Image.fromarray(_nearest_palette(arr, palette), "RGB")


def floyd_steinberg(img, palette):
    """تكميم مع نشر خطأ Floyd–Steinberg (أدق تدرّجًا، أبطأ من Bayer)."""
    arr = np.asarray(img.convert("RGB"), dtype=np.float64)
    pal = np.asarray(palette, dtype=np.float64)
    h, w, _ = arr.shape
    out = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        for x in range(w):
            old = arr[y, x]
            d = ((pal - old) ** 2).sum(axis=1)
            new = pal[d.argmin()]
            out[y, x] = new
            err = old - new
            if x + 1 < w:
                arr[y, x + 1] += err * 7 / 16
            if y + 1 < h:
                if x > 0:
                    arr[y + 1, x - 1] += err * 3 / 16
                arr[y + 1, x] += err * 5 / 16
                if x + 1 < w:
                    arr[y + 1, x + 1] += err * 1 / 16
    return Image.fromarray(out, "RGB")


def quantize_palette(img, palette, dither="bayer"):
    """كمّم صورة إلى لوحة ألوان.

    ``dither``: "bayer" (افتراضي) أو "floyd" أو "none".
    """
    if dither == "bayer":
        return bayer_dither(img, palette)
    if dither == "floyd":
        return floyd_steinberg(img, palette)
    if dither == "none":
        arr = np.asarray(img.convert("RGB"), dtype=np.float64)
        return Image.fromarray(_nearest_palette(arr, palette), "RGB")
    raise ValueError(f"unknown dither mode: {dither!r}")


def pixelate(img, scale=4):
    """صغّر الصورة ثم كبّرها بـ NEAREST: بكسلات كبيرة صريحة بلا تنعيم."""
    if scale <= 1:
        return img.copy()
    small = img.resize((max(1, img.width // scale), max(1, img.height // scale)),
                       Image.BOX)
    return small.resize((img.width, img.height), Image.NEAREST)


# ---------------------------------------------------------------- جسيمات
def _spark_particles(rng, n, origin, speed=(60, 260), life=(0.15, 0.35)):
    """جسيمات شرارة: سرعة شعاعية + جاذبية + ارتداد على الأرضية."""
    px, py = origin
    parts = []
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        sp = rng.uniform(*speed)
        parts.append({
            "x": float(px), "y": float(py),
            "vx": math.cos(a) * sp, "vy": math.sin(a) * sp - 60,
            "life": float(rng.uniform(*life)),
            "age": 0.0, "size": int(rng.integers(1, 3)),
        })
    return parts


def spark_burst_frames(size=(96, 72), palette="fire", n_frames=12, fps=30,
                       seed=1, n_particles=48, origin=None, gravity=950.0):
    """إطارات انفجار شرارة: جسيمات تطير وتسقط وترتد وتتلاشى.

    يعيد قائمة صور RGB بحجم ``size``؛ الإطار الأخير فارغ (المؤثر ينتهي
    بلا شيء، كما يشترط عقد pixelfx: one-shot ينتهي فارغًا).
    """
    pal = palette_ramp(PALETTES[palette], 6) if isinstance(palette, str) else palette
    rng = np.random.default_rng(seed)
    w, h = size
    ox, oy = origin if origin is not None else (w // 2, h - 12)
    parts = _spark_particles(rng, n_particles, (ox, oy))
    floor_y = h - 2
    dt = 1.0 / fps
    frames = []
    for fi in range(n_frames):
        img = Image.new("RGB", (w, h), (12, 10, 18))
        px = img.load()
        t = fi * dt
        for p in parts:
            if t >= p["life"]:
                continue
            # تقدّم الفيزياء إلى زمن الإطار الحالي
            age = t
            x = p["x"] + p["vx"] * age
            y = p["y"] + p["vy"] * age + 0.5 * gravity * age * age
            if y > floor_y:  # ارتداد واحد مخفَّف على الأرضية
                y = floor_y - (y - floor_y) * 0.4
            if not (0 <= x < w and 0 <= y < h):
                continue
            frac = 1.0 - age / p["life"]
            # اللون يبرد مع العمر: ساطع → داكن
            idx = min(len(pal) - 1, int((1 - frac) * (len(pal) - 1)))
            col = pal[len(pal) - 1 - idx]
            s = p["size"]
            for dy in range(s):
                for dx in range(s):
                    xx, yy = int(x) + dx, int(y) + dy
                    if 0 <= xx < w and 0 <= yy < h:
                        px[xx, yy] = col
            # وهج صغير حول الجسيمات الشابة
            if frac > 0.7 and 0 < int(x) < w - 1 and 0 < int(y) < h - 1:
                px[int(x) + 1, int(y)] = pal[-1]
        frames.append(img)
    return frames


# ---------------------------------------------------------------- اهتزاز وصدمة
def screen_shake(frames, amplitude=2, seed=1, decay=True):
    """أزح كل إطار بإزاحة عشوائية حتمية (تتلاشى مع الزمن إن طلبت).

    يعيد إطارات بالحجم نفسه؛ المناطق المكشوفة تُملأ بلون الخلفية الداكن.
    """
    rng = random.Random(seed)
    out = []
    n = len(frames)
    for i, fr in enumerate(frames):
        amp = amplitude * (1 - i / n) if decay else amplitude
        dx = rng.randint(-int(amp), int(amp)) if amp >= 1 else 0
        dy = rng.randint(-int(amp), int(amp)) if amp >= 1 else 0
        bg = Image.new("RGB", fr.size, (12, 10, 18))
        bg.paste(fr, (dx, dy))
        out.append(bg)
    return out


def impact_frame(img, flash=0.6, border=2, border_color=(255, 255, 255)):
    """إطار صدمة: وميض أبيض يغطي الصورة جزئيًا + حدّ ساطع حولها.

    ``flash`` بين 0 و1: نسبة المزج نحو الأبيض.
    """
    arr = np.asarray(img.convert("RGB"), dtype=np.float64)
    arr = arr * (1 - flash) + 255.0 * flash
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    if border > 0:
        px = out.load()
        w, h = out.size
        for y in range(h):
            for x in range(w):
                if x < border or x >= w - border or y < border or y >= h - border:
                    px[x, y] = border_color
    return out


def render_hit_effect(size=(96, 72), palette="fire", n_frames=12, seed=1,
                      shake_amp=2, flash_at=1, flash=0.5):
    """مؤثر ضربة كامل: شحنة (إطار ساطع) → وميض الصدمة → انتشار → تلاشٍ.

    يطبّق فكرة الـ act في pixelfx: إطار الصدمة هو لحظة التلامس، يليه
    اهتزاز يتلاشى. يعيد قائمة إطارات RGB.
    """
    frames = spark_burst_frames(size=size, palette=palette,
                                n_frames=n_frames, seed=seed)
    frames = screen_shake(frames, amplitude=shake_amp, seed=seed)
    if 0 <= flash_at < len(frames):
        frames[flash_at] = impact_frame(frames[flash_at], flash=flash)
    return frames



# ------------------------------------------------------- sprite stacking
# Model studied 2026-12-06 from danielwh2/sprite-stacking (MIT): carve a
# visual hull from orthographic views, slice ground-first, draw each slice
# rotated + pitch-squashed + lifted. Re-implemented from scratch here.

def visual_hull_slices(top, front, side, n_slices=None):
    """Carve boolean masks into ground-first horizontal slices.

    top: (depth, width); front/side: (height, width)/(height, depth),
    rows top-down. A voxel survives only where all three views cover it.
    With n_slices, height bands are merged (any) / split (nearest)."""
    top = np.asarray(top, dtype=bool)
    front = np.asarray(front, dtype=bool)[::-1]  # ground row first
    side = np.asarray(side, dtype=bool)[::-1]
    if top.ndim != 2 or front.ndim != 2 or side.ndim != 2:
        raise ValueError("masks must be 2-D")
    depth, width = top.shape
    height = front.shape[0]
    if front.shape[1] != width or side.shape != (height, depth):
        raise ValueError("view shapes disagree: top %s front %s side %s"
                         % (top.shape, front.shape, side.shape))
    vol = (top[None, :, :] & front[:, None, :] & side[:, :, None])
    if n_slices is None:
        return [vol[z].copy() for z in range(height)]
    if n_slices < 1:
        raise ValueError("n_slices must be >= 1")
    out = []
    for i in range(n_slices):
        lo = i * height // n_slices
        hi = max(lo + 1, (i + 1) * height // n_slices)
        out.append(vol[lo:min(hi, height)].any(axis=0))
    return out


def stack_render_plan(n_slices, angle_deg=0.0, pitch_squash=0.5,
                      lift_px=1.0):
    """Per-slice draw transforms, ground first: same rotation, vertical
    squash for camera pitch, lift grows one step per slice."""
    if n_slices < 1:
        raise ValueError("n_slices must be >= 1")
    if not 0 < pitch_squash <= 1:
        raise ValueError("pitch_squash must be in (0, 1]")
    return [{"slice": i, "angle_deg": float(angle_deg) % 360.0,
             "scale_y": float(pitch_squash),
             "lift_px": i * float(lift_px)} for i in range(n_slices)]

def idle_loop_plan(n_frames=16, breath_px=1.0, hair_lag_frames=1,
                   blink_frame=None):
    """Whole-body idle plan: breathing moves the body as one piece (no
    part seams), hair/hem follow the same curve delayed by whole frames,
    and an optional single blink frame. Offsets are in pixels, feet stay
    planted (offset applies above the feet row by the caller)."""
    if n_frames < 4:
        raise ValueError("n_frames must be >= 4")
    if hair_lag_frames < 0:
        raise ValueError("hair_lag_frames must be >= 0")
    import math as _m
    body=[float(breath_px)*_m.sin(2*_m.pi*i/n_frames) for i in range(n_frames)]
    hair=[body[(i-hair_lag_frames)%n_frames] for i in range(n_frames)]
    return [{"frame":i,"body_dy":body[i],"hair_dy":hair[i],
             "hem_flare":abs(hair[i])*0.5,
             "blink":(blink_frame is not None and i==blink_frame % n_frames)}
            for i in range(n_frames)]


def walk_slip_check(stride_px, frames_per_cycle, fps, ground_speed_px_s,
                    tol=0.02):
    """Slip factor for a walk cycle: ground speed must come from the
    stride (one full cycle advances stride_px), so slip = actual /
    stride-derived speed; 1.0 means feet do not slide."""
    if stride_px<=0 or frames_per_cycle<1 or fps<=0:
        raise ValueError("stride/frames/fps must be positive")
    derived=float(stride_px)*float(fps)/float(frames_per_cycle)
    slip=float(ground_speed_px_s)/derived if derived else 0.0
    return {"derived_speed_px_s":derived,"slip_factor":slip,
            "ok":abs(slip-1.0)<=tol}


def loop_pick(signatures, min_len=4, max_len=None):
    """Pick a loop [start, end) by measurement: minimise the seam distance
    between the frame after the loop and the first frame (playback wraps
    to start, so that successor should match it), i.e.
    |sig[end]-sig[start]| for scalar
    signatures, or mean abs diff for vector signatures. Ties prefer the
    longer loop. Returns start/end/length/seam."""
    sigs=[np.asarray(s,dtype=float) for s in signatures]
    n=len(sigs)
    if n<2 or min_len<2:
        raise ValueError("need >=2 signatures and min_len>=2")
    max_len=n if max_len is None else min(int(max_len),n)
    if max_len<min_len:
        raise ValueError("max_len < min_len")
    best=None
    for start in range(n):
        for length in range(min_len,max_len+1):
            end=start+length
            if end>=n: break  # need the successor frame to measure the seam
            seam=float(np.mean(np.abs(sigs[end]-sigs[start])))
            key=(seam,-length,start)
            if best is None or key<best[0]:
                best=(key,{"start":start,"end":end,"length":length,"seam":seam})
    return best[1]


def sprite_drift_check(master, frames, warn_fraction=0.25):
    """Fraction of cells unlike the master sprite, per frame. A clip that
    redraws the character drifts far; a locked body stays low. Frames must
    match the master shape. Returns per-frame fractions, max, mean, ok."""
    m=np.asarray(master)
    if m.size==0 or not 0<warn_fraction<=1:
        raise ValueError("empty master or bad warn_fraction")
    fracs=[]
    for f in frames:
        a=np.asarray(f)
        if a.shape!=m.shape:
            raise ValueError("frame shape != master shape")
        # compare per cell: collapse trailing channel axis if present
        diff=(a!=m)
        if diff.ndim>2:
            diff=diff.any(axis=-1)
        fracs.append(float(diff.mean()))
    mx=max(fracs) if fracs else 0.0
    return {"fractions":fracs,"max":mx,
            "mean":(sum(fracs)/len(fracs) if fracs else 0.0),
            "ok":mx<=warn_fraction}


def atlas_layout(states, cell_w, cell_h, padding=0):
    """Sprite atlas manifest: one row per animation state, frames left to
    right in fixed cells. states is [(name, n_frames), ...] (or a dict).
    Returns sheet size and a machine-readable frame_layout mapping
    state -> [{frame,x,y,w,h}, ...] so a runtime never guesses positions."""
    items=list(states.items()) if isinstance(states,dict) else list(states)
    if not items or cell_w<1 or cell_h<1 or padding<0:
        raise ValueError("need states, positive cell, padding>=0")
    names=[n for n,_ in items]
    if len(set(names))!=len(names) or any(c<1 for _,c in items):
        raise ValueError("state names unique, frame counts >=1")
    cols=max(c for _,c in items)
    layout={}
    for row,(name,count) in enumerate(items):
        layout[name]=[{"frame":i,"x":padding+i*(cell_w+padding),
                       "y":padding+row*(cell_h+padding),
                       "w":int(cell_w),"h":int(cell_h)} for i in range(count)]
    return {"sheet_w":padding+cols*(cell_w+padding),
            "sheet_h":padding+len(items)*(cell_h+padding),
            "cell_w":int(cell_w),"cell_h":int(cell_h),
            "padding":int(padding),"frame_layout":layout}


def atlas_manifest_check(manifest):
    """Verify a frame_layout against its sheet: every frame inside the
    sheet, positive size, no two frames overlapping, frame indices per
    state are 0..n-1 in order. Returns errors list and ok flag."""
    errors=[]; rects=[]
    W,H=manifest.get("sheet_w",0),manifest.get("sheet_h",0)
    for state,frames in manifest.get("frame_layout",{}).items():
        if [f.get("frame") for f in frames]!=list(range(len(frames))):
            errors.append(f"{state}: frame indices not 0..n-1")
        for f in frames:
            if f["w"]<1 or f["h"]<1 or f["x"]<0 or f["y"]<0 or f["x"]+f["w"]>W or f["y"]+f["h"]>H:
                errors.append(f"{state}[{f.get('frame')}]: outside sheet")
            rects.append((state,f))
    for i in range(len(rects)):
        for j in range(i+1,len(rects)):
            (sa,a),(sb,b)=rects[i],rects[j]
            if a["x"]<b["x"]+b["w"] and b["x"]<a["x"]+a["w"] and a["y"]<b["y"]+b["h"] and b["y"]<a["y"]+a["h"]:
                errors.append(f"overlap {sa}[{a['frame']}] {sb}[{b['frame']}]")
    return {"errors":errors,"ok":not errors,"frames":len(rects)}


def pixel_grid_lint(grid, allowed_sizes=(16, 24), max_colours=16):
    """Lint a hand-drawn pixel grid (rows of cells; None/0/'.' = empty).

    Named-mistake checks, measured not eyeballed: wrong/native size,
    isolated orphan pixels (no filled 4-neighbour), silhouette touching
    the border (no breathing room), palette sprawl. Returns errors,
    warnings, stats and ok (errors or orphans fail)."""
    rows=[list(r) for r in grid]
    errors=[]; warnings=[]
    if not rows or not rows[0]:
        return {"errors":["empty grid"],"warnings":[],"ok":False,
                "width":0,"height":0,"filled":0,"colours":0,"orphans":[]}
    h=len(rows); w=len(rows[0])
    if any(len(r)!=w for r in rows): errors.append("non-rectangular grid")
    if w!=h or w not in allowed_sizes:
        errors.append(f"size {w}x{h} not a native square {allowed_sizes}")
    def filled(x,y):
        return 0<=x<w and 0<=y<h and rows[y][x] not in (None,0,"."," ")
    cells=[(x,y) for y in range(h) for x in range(min(w,len(rows[y]))) if filled(x,y)]
    if not cells: errors.append("nothing drawn")
    orphans=[(x,y) for x,y in cells
             if not any(filled(x+dx,y+dy) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))]
    if orphans: warnings.append(f"{len(orphans)} isolated orphan pixel(s)")
    if any(x in (0,w-1) or y in (0,h-1) for x,y in cells):
        warnings.append("silhouette touches border (no breathing room)")
    colours=len({rows[y][x] for x,y in cells})
    if colours>max_colours:
        warnings.append(f"palette sprawl: {colours} colours > {max_colours}")
    return {"errors":errors,"warnings":warnings,
            "ok":not errors and not orphans,"width":w,"height":h,
            "filled":len(cells),"coverage":round(len(cells)/(w*h),4) if w*h else 0,
            "colours":colours,"orphans":orphans}


def essence_plan(keep, exaggerate=(), drop=()):
    """Decide the essence before placing pixels: what to keep, exaggerate
    and drop. Lists must be disjoint and keep must be non-empty; returns
    the plan in order so a review can check the drawing against it."""
    keep=list(keep); exaggerate=list(exaggerate); drop=list(drop)
    if not keep: raise ValueError("essence needs at least one thing to keep")
    seen={}
    for name,items in (("keep",keep),("exaggerate",exaggerate),("drop",drop)):
        for it in items:
            if it in seen: raise ValueError(f"{it!r} in both {seen[it]} and {name}")
            seen[it]=name
    return {"keep":keep,"exaggerate":exaggerate,"drop":drop,
            "decided_before_pixels":True}


def compile_text_sprite(rows, palette, transparent=". "):
    """Compile a text-grid sprite (one char per pixel, palette keyed by
    single chars) into a measured pixel list. Unknown chars and ragged
    rows are errors, never silently dropped; unused palette keys are
    reported so dead colours get cleaned up."""
    rows=[str(r) for r in rows]
    if not rows or not rows[0]: raise ValueError("empty sprite grid")
    if any(len(k)!=1 for k in palette):
        raise ValueError("palette keys must be single characters")
    w=len(rows[0])
    if any(len(r)!=w for r in rows): raise ValueError("non-rectangular sprite grid")
    unknown=sorted({c for r in rows for c in r
                    if c not in transparent and c not in palette})
    if unknown: raise ValueError(f"unknown palette keys: {unknown}")
    pixels=[{"x":x,"y":y,"key":c,"colour":palette[c]}
            for y,r in enumerate(rows) for x,c in enumerate(r)
            if c not in transparent]
    used=sorted({px["key"] for px in pixels})
    return {"width":w,"height":len(rows),"pixels":pixels,"used_keys":used,
            "unused_keys":sorted(set(palette)-set(used))}


def sprite_variant(rows, palette, mirror=False, swap=None, outline_key=None,
                   transparent="."):
    """Derive a variant without redrawing: palette-swap keys, mirror
    horizontally, and/or auto-outline (empty cells 4-adjacent to a filled
    cell become outline_key). Order: swap, outline, mirror. The source
    grid is validated by compile_text_sprite first."""
    compile_text_sprite(rows, palette, transparent=transparent+" ")
    swap=dict(swap or {})
    bad=[k for k in list(swap)+list(swap.values()) if k not in palette]
    if bad: raise ValueError(f"swap keys not in palette: {sorted(set(bad))}")
    if outline_key is not None and outline_key not in palette:
        raise ValueError("outline_key not in palette")
    grid=[[swap.get(c,c) for c in str(r)] for r in rows]
    if outline_key is not None:
        h=len(grid); w=len(grid[0])
        filled=lambda x,y: 0<=x<w and 0<=y<h and grid[y][x] not in (transparent," ")
        grid=[[outline_key if (not filled(x,y) and any(
                    filled(x+dx,y+dy) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))))
                else grid[y][x] for x in range(w)] for y in range(h)]
    if mirror: grid=[list(reversed(r)) for r in grid]
    return ["".join(r) for r in grid]


def _mask_grid(mask):
    rows=[list(r) for r in mask]
    if not rows or not rows[0]: raise ValueError("empty mask")
    if any(len(r)!=len(rows[0]) for r in rows):
        raise ValueError("non-rectangular mask")
    return [[bool(v) for v in r] for r in rows]


def silhouette_edge_check(mask):
    """Report silhouette defects before animating a sprite: isolated
    pixels (no 4-neighbour), nubs (exactly one), and enclosed holes
    (empty cells unreachable from the border). Positions are (x, y)."""
    g=_mask_grid(mask); h=len(g); w=len(g[0])
    nb=lambda x,y: sum(1 for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))
                       if 0<=x+dx<w and 0<=y+dy<h and g[y+dy][x+dx])
    isolated=[(x,y) for y in range(h) for x in range(w)
              if g[y][x] and nb(x,y)==0]
    nubs=[(x,y) for y in range(h) for x in range(w)
          if g[y][x] and nb(x,y)==1]
    seen=set(); stack=[(x,y) for x in range(w) for y in (0,h-1)
                       if not g[y][x]]+[(x,y) for y in range(h)
                                        for x in (0,w-1) if not g[y][x]]
    while stack:
        x,y=stack.pop()
        if (x,y) in seen or g[y][x]: continue
        seen.add((x,y))
        stack+=[(x+dx,y+dy) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))
                if 0<=x+dx<w and 0<=y+dy<h]
    holes=[(x,y) for y in range(h) for x in range(w)
           if not g[y][x] and (x,y) not in seen]
    return {"isolated":isolated,"nubs":nubs,"holes":holes,
            "ok":not (isolated or nubs or holes)}


def smooth_mask(mask, passes=1, keep_isolated=False):
    """Clean a silhouette mask: drop isolated pixels (unless kept, e.g.
    a free spark) and one-pixel nubs, fill empty cells with >=3 filled
    neighbours (1px holes/dents). Simultaneous per pass, so the result
    does not depend on scan order. Returns list of lists of bool."""
    if not isinstance(passes,int) or passes<1:
        raise ValueError("passes must be a positive int")
    g=_mask_grid(mask)
    for _ in range(passes):
        h=len(g); w=len(g[0])
        def nb(grid,x,y):
            return sum(1 for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))
                       if 0<=x+dx<w and 0<=y+dy<h and grid[y+dy][x+dx])
        # Remove first, then fill from the cleaned grid: filling first
        # would let a stray pixel prop up a new nub beside it.
        g=[[g[y][x] and (nb(g,x,y)>=2
                         or (keep_isolated and nb(g,x,y)==0))
            for x in range(w)] for y in range(h)]
        g=[[g[y][x] or nb(g,x,y)>=3 for x in range(w)] for y in range(h)]
    return g

def onion_skin_plan(n_frames, current, before=2, after=1, wrap=False,
                    base_opacity=0.45):
    """Plan onion-skin ghosts around `current`: previous frames tinted
    "prev", next frames "next", opacity halving with distance. With
    wrap=True indices wrap (looping animation); otherwise out-of-range
    ghosts are dropped. Current frame itself is never a ghost."""
    if not isinstance(n_frames,int) or n_frames<1:
        raise ValueError("n_frames must be a positive int")
    if not 0<=current<n_frames: raise ValueError("current out of range")
    if before<0 or after<0: raise ValueError("before/after must be >= 0")
    if not 0<base_opacity<=1: raise ValueError("base_opacity in (0,1]")
    out=[]
    for side,count,step in (("prev",before,-1),("next",after,1)):
        for d in range(1,count+1):
            i=current+step*d
            if wrap: i%=n_frames
            elif not 0<=i<n_frames: continue
            if i==current: continue
            out.append({"frame":i,"side":side,"distance":d,
                        "opacity":round(base_opacity/(2**(d-1)),6)})
    return sorted(out,key=lambda g:(g["distance"],0 if g["side"]=="prev" else 1))


def frame_tag_check(n_frames, tags, durations=None):
    """Validate named frame ranges (tags) over an animation and expand
    each to its play order. Tag: {name, from, to, direction} with
    direction forward|reverse|pingpong (endpoints not repeated).
    Reports errors (bad range/direction/duplicate name), overlaps
    between tags, untagged frames, and per-tag total duration when
    per-frame `durations` (ms) are given."""
    if not isinstance(n_frames,int) or n_frames<1:
        raise ValueError("n_frames must be a positive int")
    if durations is not None and len(durations)!=n_frames:
        raise ValueError("durations must match n_frames")
    errors=[]; expanded={}; seen_names=set(); cover={}
    for t in tags:
        name=t.get("name"); a=t.get("from"); b=t.get("to")
        direction=t.get("direction","forward")
        if not name or name in seen_names:
            errors.append(f"duplicate/empty tag name: {name!r}"); continue
        seen_names.add(name)
        if not (isinstance(a,int) and isinstance(b,int)
                and 0<=a<=b<n_frames):
            errors.append(f"{name}: bad range {a}..{b}"); continue
        if direction not in ("forward","reverse","pingpong"):
            errors.append(f"{name}: bad direction {direction!r}"); continue
        seq=list(range(a,b+1))
        if direction=="reverse": seq=seq[::-1]
        elif direction=="pingpong" and len(seq)>2:
            seq=seq+seq[-2:0:-1]
        expanded[name]={"frames":seq,
            "duration_ms":(sum(durations[i] for i in seq)
                           if durations is not None else None)}
        for i in range(a,b+1): cover.setdefault(i,[]).append(name)
    overlaps={i:v for i,v in cover.items() if len(v)>1}
    return {"ok":not errors,"errors":errors,"tags":expanded,
            "overlaps":overlaps,
            "untagged":[i for i in range(n_frames) if i not in cover]}



DIRECTIONS_4=("down","left","right","up")
DIRECTIONS_8=("down","down-left","left","up-left","up","up-right","right","down-right")

def direction_from_vector(dx,dy,mode=8):
    """Quantise a screen-space vector (y grows downward) to a 4- or
    8-direction compass name; a zero vector keeps facing "down"."""
    if mode not in (4,8): raise ValueError("mode must be 4 or 8")
    if dx==0 and dy==0: return "down"
    names=DIRECTIONS_8 if mode==8 else ("down","left","up","right")
    # angle measured from straight down, turning toward left first
    ang=math.degrees(math.atan2(-dx,dy))%360.0
    step=360.0/mode
    return names[int((ang+step/2)//step)%mode]

def directional_clip_plan(clips,mode=4,fps=12,cell=(32,32),padding=2):
    """Plan a directional sprite sheet: one row per compass direction in
    canonical order, anti-bleed padding around every cell, per-clip frame
    counts/durations, and missing/extra direction errors. `clips` maps a
    direction name to a frame count or a sequence of frames."""
    if mode not in (4,8): raise ValueError("mode must be 4 or 8")
    if fps<=0: raise ValueError("fps must be positive")
    w,h=cell
    if w<1 or h<1 or padding<0: raise ValueError("bad cell/padding")
    names=DIRECTIONS_8 if mode==8 else DIRECTIONS_4
    errors=[f"missing direction: {n}" for n in names if n not in clips]
    errors+=[f"unknown direction: {n}" for n in clips if n not in names]
    rows=[]; max_frames=0
    for i,n in enumerate(names):
        if n not in clips: continue
        v=clips[n]; count=v if isinstance(v,int) else len(v)
        if not isinstance(count,int) or count<1:
            errors.append(f"{n}: bad frame count {count!r}"); continue
        max_frames=max(max_frames,count)
        rows.append({"direction":n,"row":i,"frames":count,
            "duration_s":count/fps,
            "y":i*(h+2*padding)+padding,
            "x":[j*(w+2*padding)+padding for j in range(count)]})
    return {"ok":not errors,"errors":errors,"mode":mode,"fps":fps,
        "rows":rows,"cell":(w,h),"padding":padding,
        "atlas_size":(max_frames*(w+2*padding),len(names)*(h+2*padding))}



def strip_split_plan(width,height,frames=None,cell_w=None):
    """Plan splitting one horizontal animation strip into equal cells:
    give either the frame count or the cell width; a leftover remainder
    is an error (never silently cropped), cells are left-to-right."""
    if width<1 or height<1: raise ValueError("bad strip size")
    if (frames is None)==(cell_w is None):
        raise ValueError("give exactly one of frames/cell_w")
    errors=[]
    if frames is not None:
        if not isinstance(frames,int) or frames<1:
            raise ValueError("frames must be a positive int")
        cell_w,remainder=divmod(width,frames)
    else:
        if not isinstance(cell_w,int) or cell_w<1:
            raise ValueError("cell_w must be a positive int")
        frames,remainder=divmod(width,cell_w)
    if remainder: errors.append(f"strip width {width} leaves {remainder}px remainder")
    if frames<1 or cell_w<1: errors.append("strip smaller than one cell")
    cells=[{"index":i,"x":i*cell_w,"y":0,"w":cell_w,"h":height}
           for i in range(max(frames,0))] if not errors else []
    return {"ok":not errors,"errors":errors,"frames":frames,
            "cell":(cell_w,height),"cells":cells}

def anchor_align_plan(anchor,frames,canvas=None):
    """Size contract: align every frame's content box to the approved
    anchor/master box. `anchor` and each frame are (x,y,w,h) content
    boxes; returns per-frame integer offset so content centres on the
    anchor centre-x and sits on the anchor baseline (bottom), the
    scale that would match anchor height, and whether the aligned
    content fits `canvas` (default: anchor box size)."""
    ax,ay,aw,ah=anchor
    if aw<1 or ah<1: raise ValueError("bad anchor box")
    cw,ch=canvas if canvas is not None else (aw,ah)
    if cw<1 or ch<1: raise ValueError("bad canvas")
    out=[]; errors=[]
    for i,f in enumerate(frames):
        x,y,w,h=f
        if w<1 or h<1:
            errors.append(f"frame {i}: empty content box"); continue
        dx=round((ax+aw/2)-(x+w/2)); dy=(ay+ah)-(y+h)
        nx,ny=x+dx,y+dy
        fits=0<=nx and 0<=ny and nx+w<=cw and ny+h<=ch
        if not fits: errors.append(f"frame {i}: aligned content escapes canvas")
        out.append({"index":i,"offset":(dx,dy),"aligned":(nx,ny,w,h),
            "scale_to_anchor":ah/h,"fits":fits,
            "pivot":((ax+aw/2)/cw,(ay+ah)/ch)})
    return {"ok":not errors,"errors":errors,"anchor":tuple(anchor),
            "canvas":(cw,ch),"frames":out}


def glyph_flipbook_plan(frames, start_codepoint=0xE000, advance=560, em=1000, fps=24):
    """Plan a flipbook baked as font glyphs: one private-use codepoint per
    frame, contiguous from `start_codepoint`, every glyph sharing one
    advance width so swapping frames never shifts surrounding layout.
    `advance` may be a scalar or a per-frame list (must be uniform)."""
    if not isinstance(frames,int) or frames<1: raise ValueError("frames must be a positive int")
    if em<1 or fps<=0: raise ValueError("bad em/fps")
    errors=[]
    advances=[advance]*frames if not isinstance(advance,(list,tuple)) else list(advance)
    if len(advances)!=frames: errors.append("advance list length != frames")
    if any(a<1 or a>em for a in advances): errors.append("advance outside 1..em")
    if len(set(advances))>1: errors.append("advance not uniform: layout would shift")
    end=start_codepoint+frames-1
    if not (0xE000<=start_codepoint and end<=0xF8FF):
        errors.append("codepoints escape the private-use area U+E000..U+F8FF")
    glyphs=[] if errors else [{"index":i,"codepoint":start_codepoint+i,
        "char":chr(start_codepoint+i),"advance":advances[i],
        "t":i/fps} for i in range(frames)]
    return {"ok":not errors,"errors":errors,"frames":frames,"fps":fps,
            "duration_s":frames/fps,"em":em,"glyphs":glyphs}

def foot_travel_check(travels, fps=24, expected_total=None, tol=1.0):
    """Anti-skate audit: each frame ships how far the planted foot travelled
    (font/design units). Cumulative travel must match the ground distance
    the figure is moved by (`expected_total`, within `tol`), travels are
    non-negative, and per-frame speed is reported for drift spotting."""
    travels=[float(t) for t in travels]
    if not travels: raise ValueError("no frames")
    if fps<=0 or tol<0: raise ValueError("bad fps/tol")
    errors=[f"frame {i}: negative foot travel" for i,t in enumerate(travels) if t<0]
    total=sum(travels); cum=[]; acc=0.0
    for t in travels: acc+=t; cum.append(acc)
    drift=None
    if expected_total is not None:
        drift=total-float(expected_total)
        if abs(drift)>tol: errors.append(f"foot travel {total} vs ground {expected_total}: skate drift {drift}")
    mean=total/len(travels)
    return {"ok":not errors,"errors":errors,"total":total,"cumulative":cum,
            "mean_per_frame":mean,"speed_units_s":mean*fps,"drift":drift,
            "max_deviation":max(abs(t-mean) for t in travels)}



# ---------------------------------------------------------------- ديمو
if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "pixel_fx_out")
    os.makedirs(out_dir, exist_ok=True)

    # 1) تكميم + dithering على تدرّج اختباري
    grad = np.zeros((64, 128, 3), dtype=np.uint8)
    for x in range(128):
        grad[:, x] = (x * 2, 40 + x, 200 - x)
    base = Image.fromarray(grad, "RGB")
    q = quantize_palette(base, PALETTES["fire"], dither="bayer")
    q.save(os.path.join(out_dir, "quantized_fire.png"))
    print("quantized_fire.png colors:",
          len(q.getcolors(maxcolors=1000000) or []), "(palette size 6)")

    # 2) مؤثر ضربة كامل + GIF
    frames = render_hit_effect(size=(96, 72), palette="fire", n_frames=12,
                               seed=7, shake_amp=2, flash_at=1)
    big = [f.resize((384, 288), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(out_dir, "hit_effect.gif"), save_all=True,
                append_images=big[1:], duration=33, loop=0)
    for i, f in enumerate(frames):
        f.save(os.path.join(out_dir, f"hit_frame_{i:02d}.png"))
    print("hit_effect.gif frames:", len(frames),
          "| last frame empty:", not any(
              p != (12, 10, 18) for p in frames[-1].getdata()))
    # Audit 2026-12-08 (run 6/6): pixelate was public API with no
    # caller — big honest pixels, no smoothing. Proof: the same
    # gradient above, pixelated at scale 4.
    pix = pixelate(base, scale=4)
    pix.save(os.path.join(out_dir, "pixelated.png"))
    print("pixelated.png blocks 4x4:",
          len({pix.getpixel((x, y)) for x in range(0, 128, 4)
               for y in range(0, 64, 4)}), "distinct block colours")
    print("OK pixel_fx demo ->", out_dir)
