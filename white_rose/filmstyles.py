"""مكتبة أساليب الأفلام بالكود (film.style_library / film.style_custom / film.style_demo).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
lemomo-ai/lemo-opuscar عند الالتزام 439b98a (متحقق 2026-12-12):
فكرة «الأسلوب = وصف أسلوب + فيلم تجريبي مصنوع بالكود كله، بلا نموذج
فيديو». الترخيص هناك مختلط: الكود MIT، والأدلة وبرومبتات الأساليب
CC BY-NC 4.0، والأفلام التجريبية CC BY 4.0 مع مواد طرف ثالث. لذلك لم
يُنقل هنا أي سطر كود أو برومبت أو دليل أو صورة أو صوت أو فيلم منه.
الأساليب الاثنا عشر هنا مكتوبة من الصفر للوردة، والراسم دالة زمن
بايثون/Pillow خاصة بها.

- ``film.style_library``: قائمة الأساليب الأصلية مع البحث.
- ``film.style_custom``: يتحقق من أسلوب يكتبه صاحب العمل ويقيس تباين
  لوحته، ويرفض حقول نص الأسلوب المنسوخ (prompt/guide/style_text).
- ``film.style_demo``: يرسم فيلمًا تجريبيًا قصيرًا بالكود فقط: إطارات
  PNG حتمية ببصمة لكل إطار، ثم MP4 عبر FFmpeg إن وُجد. لا يدّعي MP4
  عند غياب FFmpeg.

حد صريح: الفيلم التجريبي يُظهر اللوحة والحركة والكاميرا والحبيبات؛ لا
شخصيات ولا صوت ولا نص على الشاشة. الحكم الفني للمخرج.
"""

import hashlib
import json
import math
import random
import shutil
import subprocess
from pathlib import Path

CAPABILITY_LIBRARY = "film.style_library"
CAPABILITY_CUSTOM = "film.style_custom"
CAPABILITY_DEMO = "film.style_demo"

SOURCE_NOTE = {
    "studied": "https://github.com/lemomo-ai/lemo-opuscar/tree/439b98af08b04400f8fd8a8dd19cd773c0c96532",
    "licence_checked": "2026-12-12: code MIT; guides and style prompts CC BY-NC 4.0; demo films CC BY 4.0 with third-party material",
    "copied": "nothing: styles, renderer and texts here are White Rose's own",
}

PATTERNS = ("drift", "rain", "orbit", "scan", "waves", "petals", "bloom", "stripes")
CAMERAS = ("static", "push_in", "pull_out", "pan_left", "pan_right", "sway")
_FORBIDDEN_KEYS = ("prompt", "guide", "style_text", "source_text", "copied_text")
_TEXT_KEYS = ("name", "name_ar", "mood", "motion", "typography")
_ALLOWED = {"id", "name", "name_ar", "mood", "palette", "background", "pattern",
            "density", "speed", "grain", "camera", "motion", "typography",
            "do", "dont", "vignette"}


def _style(sid, name, name_ar, mood, background, palette, pattern, density,
           speed, grain, camera, motion, typography, do, dont, vignette=0.35):
    return {"id": sid, "name": name, "name_ar": name_ar, "mood": mood,
            "background": background, "palette": list(palette),
            "pattern": pattern, "density": density, "speed": speed,
            "grain": grain, "camera": camera, "motion": motion,
            "typography": typography, "do": list(do), "dont": list(dont),
            "vignette": vignette}


STYLES = (
    _style("rose-ink-night", "Rose Ink Night", "حبر الوردة الليلي",
           "quiet, intimate, late hour", "#0f1020",
           ("#f4e9ee", "#e07a95", "#8c6bb1"), "petals", 60, 0.6, 0.05,
           "push_in", "petals fall slowly and turn; nothing moves fast",
           "thin serif titles, generous margins",
           ("keep one warm accent", "let the dark breathe"),
           ("no saturated green", "no hard cuts inside a beat")),
    _style("desert-noon", "Desert Noon", "ظهيرة الصحراء",
           "hot, wide, patient", "#e9c27a",
           ("#7a3e1d", "#b5652b", "#fff3d6"), "waves", 14, 0.4, 0.07,
           "pan_right", "heat shimmer lines roll across the frame",
           "wide letter-spaced sans", ("use long holds", "warm highlights"),
           ("no blue shadows", "no busy foreground")),
    _style("lantern-river", "Lantern River", "نهر الفوانيس",
           "festive, floating, hopeful", "#0b1a2a",
           ("#ffc861", "#ff8a4c", "#ffe9b0"), "drift", 70, 0.5, 0.04,
           "sway", "warm lights drift upward and sway",
           "rounded sans, small caps", ("glow only on lights", "slow rise"),
           ("no white background", "no sharp zigzags")),
    _style("engineer-grid", "Engineer Grid", "شبكة المهندس",
           "precise, technical, calm", "#0e2a47",
           ("#cfe8ff", "#6fb3ff", "#ffffff"), "scan", 18, 0.8, 0.02,
           "static", "a scan bar sweeps a measured grid",
           "monospace labels", ("align to the grid", "thin even lines"),
           ("no organic blobs", "no drop shadows")),
    _style("first-rain-dust", "First Rain on Dust", "أول مطر على الغبار",
           "relief after drought", "#3b3226",
           ("#c9d6df", "#8fa7b8", "#e8dcc5"), "rain", 140, 1.3, 0.06,
           "push_in", "diagonal rain thickens over the shot",
           "plain humanist sans", ("let rain build", "cool against warm"),
           ("no lightning flashes", "no bright sky")),
    _style("orbit-observatory", "Orbit Observatory", "مرصد المدارات",
           "wonder, scale, order", "#05060d",
           ("#ffffff", "#7fd1ff", "#ffcf6b"), "orbit", 48, 0.7, 0.03,
           "pull_out", "bodies circle a center at different speeds",
           "light geometric sans", ("keep the center empty", "tiny bright points"),
           ("no fast spins", "no gradients on bodies")),
    _style("pulse-studio", "Pulse Studio", "استوديو النبض",
           "rhythmic, modern, confident", "#14121c",
           ("#ff4f7b", "#ffd166", "#06d6a0"), "bloom", 10, 1.0, 0.02,
           "static", "rings expand from the center on the beat",
           "bold condensed sans", ("one pulse per beat", "hard colour edges"),
           ("no texture overload", "no slow fades")),
    _style("poster-print", "Poster Print", "ملصق الطباعة",
           "loud, graphic, street", "#f2ede3",
           ("#1d1d1b", "#e63946", "#457b9d"), "stripes", 9, 0.9, 0.08,
           "pan_left", "thick bands slide like a moving print",
           "heavy grotesque, all caps", ("flat colour", "visible print grain"),
           ("no soft glows", "no more than three inks")),
    _style("sea-morning", "Sea Morning", "صباح البحر",
           "fresh, open, gentle", "#dff3f7",
           ("#1b6f8a", "#4aa3b8", "#ffffff"), "waves", 9, 0.6, 0.03,
           "sway", "layered swells roll and lift",
           "airy sans, lowercase", ("soft blues", "slow rhythm"),
           ("no black", "no hard verticals")),
    _style("ember-forge", "Ember Forge", "جمر المصهر",
           "heat, work, strength", "#120a06",
           ("#ff7a1a", "#ffb347", "#ffe0a3"), "drift", 110, 1.4, 0.07,
           "push_in", "sparks rise fast and fade",
           "slab serif", ("tight dark frame", "bright small sparks"),
           ("no cool tones", "no large flat areas")),
    _style("garden-paper", "Garden Paper", "ورق الحديقة",
           "playful, handmade, kind", "#fbf6ea",
           ("#6a994e", "#f4a259", "#bc4b51", "#5b8e7d"), "petals", 36, 0.5, 0.09,
           "pan_right", "cut-paper leaves tumble across",
           "hand-lettered style", ("paper grain on", "uneven shapes"),
           ("no neon", "no perfect symmetry")),
    _style("signal-room", "Signal Room", "غرفة الإشارة",
           "urgent, analytic, focused", "#071410",
           ("#39ff88", "#b6ffd2", "#1f8f55"), "scan", 26, 1.6, 0.04,
           "static", "fast scan over a fine grid like a monitor",
           "monospace, tabular figures", ("one signal colour", "steady cadence"),
           ("no warm colours", "no decorative type")),
)
_BY_ID = {s["id"]: s for s in STYLES}


def _hex(value, field):
    if not isinstance(value, str) or len(value) != 7 or value[0] != "#":
        raise ValueError(f"{field} must be #rrggbb")
    try:
        return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))
    except ValueError as error:
        raise ValueError(f"{field} must be #rrggbb") from error


def _lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def _num(v, lo, hi, field):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi \
            or not math.isfinite(v):
        raise ValueError(f"{field} must be a number in {lo}..{hi}")
    return v


def _int(v, lo, hi, field):
    if type(v) is not int or not lo <= v <= hi:
        raise ValueError(f"{field} must be an integer in {lo}..{hi}")
    return v


def _text_list(v, field):
    if not isinstance(v, list) or len(v) > 8 or any(
            not isinstance(x, str) or not 1 <= len(x.strip()) <= 120 for x in v):
        raise ValueError(f"{field} must be up to 8 short texts")
    return [x.strip() for x in v]


def validate_style(style):
    """تحقق من أسلوب وأعد نسخة نظيفة مع قياس التباين وبصمة."""
    if not isinstance(style, dict):
        raise ValueError("style must be an object")
    bad = [k for k in style if k in _FORBIDDEN_KEYS]
    if bad:
        raise ValueError("copied style text fields are refused: " + ", ".join(sorted(bad)))
    extra = set(style) - _ALLOWED
    if extra:
        raise ValueError("unknown style fields: " + ", ".join(sorted(extra)))
    for key in ("name", "palette", "background", "pattern"):
        if key not in style:
            raise ValueError(f"style needs {key}")
    out = {}
    for key in _TEXT_KEYS + ("id",):
        if key in style:
            v = style[key]
            if not isinstance(v, str) or not 1 <= len(v.strip()) <= 200:
                raise ValueError(f"{key} must be a short text")
            out[key] = v.strip()
    bg = _hex(style["background"], "background")
    pal = style["palette"]
    if not isinstance(pal, list) or not 2 <= len(pal) <= 6:
        raise ValueError("palette needs 2-6 colours")
    rgb = [_hex(c, "palette colour") for c in pal]
    if style["pattern"] not in PATTERNS:
        raise ValueError("pattern must be one of " + ", ".join(PATTERNS))
    camera = style.get("camera", "static")
    if camera not in CAMERAS:
        raise ValueError("camera must be one of " + ", ".join(CAMERAS))
    out.update(background=style["background"].lower(),
               palette=[c.lower() for c in pal], pattern=style["pattern"],
               camera=camera,
               density=_int(style.get("density", 40), 2, 400, "density"),
               speed=_num(style.get("speed", 1.0), 0.1, 3.0, "speed"),
               grain=_num(style.get("grain", 0.04), 0.0, 0.12, "grain"),
               vignette=_num(style.get("vignette", 0.35), 0.0, 0.8, "vignette"),
               do=_text_list(style.get("do", []), "do"),
               dont=_text_list(style.get("dont", []), "dont"))
    ratios = [contrast(c, bg) for c in rgb]
    readable = sum(r >= 3.0 for r in ratios)
    if readable == 0:
        raise ValueError("no palette colour reaches 3:1 contrast against the background")
    canonical = json.dumps(out, sort_keys=True, ensure_ascii=False,
                           separators=(",", ":")).encode()
    return {"style": out,
            "contrast": {"ratios": ratios, "readable_accents": readable,
                         "min": min(ratios), "max": max(ratios)},
            "warnings": ([] if readable >= 2 else
                         ["only one palette colour reaches 3:1; keep text on it"]),
            "sha256": hashlib.sha256(canonical).hexdigest()}


def library(payload):
    if not isinstance(payload, dict) or set(payload) - {"query", "pattern"}:
        raise ValueError("payload accepts query? and pattern?")
    query = payload.get("query")
    pattern = payload.get("pattern")
    if query is not None and (not isinstance(query, str) or len(query) > 200):
        raise ValueError("query must be a short text")
    if pattern is not None and pattern not in PATTERNS:
        raise ValueError("pattern must be one of " + ", ".join(PATTERNS))
    rows = []
    words = [w.lower() for w in (query or "").split() if w]
    for s in STYLES:
        hay = " ".join([s["id"], s["name"], s["name_ar"], s["mood"],
                        s["motion"], s["pattern"]]).lower()
        if pattern and s["pattern"] != pattern:
            continue
        if words and not any(w in hay for w in words):
            continue
        rows.append(dict(s))
    return {"count": len(rows), "total": len(STYLES), "styles": rows,
            "patterns": list(PATTERNS), "cameras": list(CAMERAS),
            "source": SOURCE_NOTE,
            "next": "run film.style_demo with {style: <id>, out_dir: <new folder>}"}


def custom(payload):
    if not isinstance(payload, dict) or set(payload) != {"style"}:
        raise ValueError("payload must be {style: {...}}")
    result = validate_style(payload["style"])
    result["next"] = "run film.style_demo with {style: <this object>, out_dir: <new folder>}"
    return result


# ---------- rendering: the picture is a pure function of time ----------

def _resolve(style):
    if isinstance(style, str):
        if style not in _BY_ID:
            raise ValueError("unknown style id; list them with film.style_library")
        return validate_style(_BY_ID[style])["style"]
    return validate_style(style)["style"]


def _camera(camera, p, w, h):
    """Return (zoom, dx, dy) for progress p in [0, 1]."""
    if camera == "push_in":
        return 1 + 0.12 * p, 0.0, 0.0
    if camera == "pull_out":
        return 1.12 - 0.12 * p, 0.0, 0.0
    if camera == "pan_left":
        return 1.0, 0.08 * w * p, 0.0
    if camera == "pan_right":
        return 1.0, -0.08 * w * p, 0.0
    if camera == "sway":
        return 1.03, 0.02 * w * math.sin(2 * math.pi * p), 0.012 * h * math.sin(4 * math.pi * p)
    return 1.0, 0.0, 0.0


def _items(style, seed):
    rnd = random.Random(seed)
    n = style["density"]
    return [(rnd.random(), rnd.random(), rnd.random(), rnd.randrange(len(style["palette"])))
            for _ in range(n)]


def _frame(style, items, t, p, w, h, grain_tile, vignette_mask):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w, h), style["background"])
    d = ImageDraw.Draw(img)
    pal = style["palette"]
    sp = style["speed"]
    zoom, dx, dy = _camera(style["camera"], p, w, h)
    cx, cy = w / 2, h / 2
    unit = min(w, h)

    def at(x, y):
        return cx + (x - cx) * zoom + dx, cy + (y - cy) * zoom + dy

    pattern = style["pattern"]
    if pattern == "drift":
        for a, b, c, k in items:
            y = (b - t * sp * (0.08 + 0.12 * c)) % 1.0
            x = a + 0.03 * math.sin(2 * math.pi * (t * 0.3 + c))
            r = unit * (0.004 + 0.012 * c) * zoom
            px, py = at(x * w, y * h)
            d.ellipse((px - r, py - r, px + r, py + r), fill=pal[k])
    elif pattern == "rain":
        ln = unit * 0.05
        for a, b, c, k in items:
            if c > 0.3 + 0.7 * p:  # rain thickens over the shot
                continue
            y = (b + t * sp * (0.6 + 0.6 * c)) % 1.0
            x = (a + 0.25 * y) % 1.0
            x0, y0 = at(x * w, y * h)
            x1, y1 = at(x * w + ln * 0.3, y * h + ln)
            d.line((x0, y0, x1, y1), fill=pal[k], width=max(1, int(unit / 300)))
    elif pattern == "orbit":
        for i, (a, b, c, k) in enumerate(items):
            ring = 0.08 + 0.4 * b
            ang = 2 * math.pi * (a + t * sp * (0.05 + 0.15 * (1 - b)))
            px, py = at(cx + math.cos(ang) * ring * unit, cy + math.sin(ang) * ring * unit * 0.6)
            r = unit * (0.003 + 0.008 * c) * zoom
            d.ellipse((px - r, py - r, px + r, py + r), fill=pal[k])
    elif pattern == "scan":
        step = max(4, int(unit / max(4, style["density"])))
        line = pal[-1] if len(pal) > 2 else pal[0]
        for x in range(0, w + step, step):
            x0, y0 = at(x, 0); x1, y1 = at(x, h)
            d.line((x0, y0, x1, y1), fill=_mix(style["background"], line, 0.25), width=1)
        for y in range(0, h + step, step):
            x0, y0 = at(0, y); x1, y1 = at(w, y)
            d.line((x0, y0, x1, y1), fill=_mix(style["background"], line, 0.25), width=1)
        bar = (t * sp * 0.35 % 1.0) * h
        for i in range(6):
            col = _mix(style["background"], pal[1 % len(pal)], 0.9 - i * 0.14)
            x0, y0 = at(0, bar - i * 3); x1, y1 = at(w, bar - i * 3)
            d.line((x0, y0, x1, y1), fill=col, width=2)
    elif pattern == "waves":
        rows = max(2, style["density"])
        for i in range(rows):
            base = h * (i + 1) / (rows + 1)
            amp = h * 0.02 * (1 + i % 3)
            pts = [at(x, base + amp * math.sin(2 * math.pi * (x / w * (1.5 + i * 0.2) - t * sp * 0.4)))
                   for x in range(0, w + 8, 8)]
            d.line(pts, fill=pal[i % len(pal)], width=max(1, int(unit / 160)))
    elif pattern == "petals":
        for a, b, c, k in items:
            y = (b + t * sp * (0.05 + 0.08 * c)) % 1.0
            x = (a + 0.05 * math.sin(2 * math.pi * (t * 0.25 + c))) % 1.0
            px, py = at(x * w, y * h)
            rx = unit * (0.008 + 0.016 * c) * zoom
            ry = rx * (0.35 + 0.65 * abs(math.cos(2 * math.pi * (t * 0.3 + a))))
            d.ellipse((px - rx, py - ry, px + rx, py + ry), fill=pal[k])
    elif pattern == "bloom":
        rings = max(2, style["density"])
        for i in range(rings):
            f = ((t * sp * 0.5) + i / rings) % 1.0
            r = f * unit * 0.7 * zoom
            col = _mix(style["background"], pal[i % len(pal)], 1 - f)
            d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r),
                      outline=col, width=max(2, int(unit / 90)))
    elif pattern == "stripes":
        bands = max(2, style["density"])
        width = (w + h) / bands
        shift = (t * sp * 0.15 % 1.0) * width * len(pal)
        for i in range(-len(pal), bands + 2 * len(pal)):
            x = i * width - shift
            poly = [at(x, 0), at(x + width * 0.55, 0), at(x + width * 0.55 - h * 0.5, h), at(x - h * 0.5, h)]
            d.polygon(poly, fill=pal[i % len(pal)])

    if vignette_mask is not None:
        img = Image.composite(img, Image.new("RGB", (w, h), "#000000"), vignette_mask)
    if grain_tile is not None:
        off = int(t * 997) % w
        img = Image.blend(img, grain_tile.crop((off, 0, off + w, h)), style["grain"])
    return img


def _mix(a, b, f):
    ra, rb = _hex(a, "colour"), _hex(b, "colour")
    f = max(0.0, min(1.0, f))
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * f) for x, y in zip(ra, rb))


def _masks(style, w, h, seed):
    from PIL import Image
    grain = vignette = None
    if style["grain"] > 0:
        rnd = random.Random(seed ^ 0x5EED)
        tw, th = max(32, w // 2), max(32, h // 2)
        data = bytes(rnd.randrange(256) for _ in range(tw * th))
        grain = Image.frombytes("L", (tw, th), data).resize((w * 2, h), Image.NEAREST).convert("RGB")
    if style["vignette"] > 0:
        g = Image.radial_gradient("L").resize((w, h))  # 0 centre .. 255 edge
        lo = round(255 * (1 - style["vignette"]))
        vignette = g.point(lambda v: 255 - round((255 - lo) * min(1.0, max(0, v - 90) / 165)))
    return grain, vignette


def _out_dir(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("out_dir must be a folder path")
    out = Path(value).expanduser().resolve()
    if out.exists():
        if not out.is_dir() or any(out.iterdir()):
            raise ValueError("out_dir must be a new or empty folder; nothing is overwritten")
    else:
        out.mkdir(parents=True)
    return out


def _encode(frames_dir, fps, mp4):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return {"mp4": None, "reason": "ffmpeg not on PATH; frames only"}
    last = ""
    for codec in (["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"],
                  ["-c:v", "mpeg4", "-q:v", "3", "-pix_fmt", "yuv420p"]):
        cmd = [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-n",
               "-framerate", str(fps), "-i", str(frames_dir / "frame_%04d.png"),
               *codec, "-movflags", "+faststart", str(mp4)]
        run = subprocess.run(cmd, capture_output=True, timeout=300)
        if run.returncode == 0 and mp4.is_file():
            return {"mp4": str(mp4), "codec": codec[1], "bytes": mp4.stat().st_size}
        last = run.stderr.decode("utf-8", "replace")[-300:]
        if mp4.exists():
            mp4.unlink()
    return {"mp4": None, "reason": "ffmpeg failed: " + last}


def demo(payload):
    allowed = {"style", "out_dir", "seconds", "fps", "width", "height", "seed", "mp4"}
    if not isinstance(payload, dict) or set(payload) - allowed or not {"style", "out_dir"} <= set(payload):
        raise ValueError("payload needs style and out_dir; optional seconds, fps, width, height, seed, mp4")
    try:
        import PIL  # noqa: F401
    except ImportError as error:
        raise ValueError("Pillow is required: pip install -r requirements.txt") from error
    style = _resolve(payload["style"])
    seconds = _num(payload.get("seconds", 4), 1, 12, "seconds")
    fps = _int(payload.get("fps", 24), 6, 30, "fps")
    w = _int(payload.get("width", 640), 64, 1280, "width")
    h = _int(payload.get("height", 360), 64, 1280, "height")
    if w % 2 or h % 2:
        raise ValueError("width and height must be even")
    seed = _int(payload.get("seed", 7), 0, 2**31 - 1, "seed")
    want_mp4 = payload.get("mp4", True)
    if not isinstance(want_mp4, bool):
        raise ValueError("mp4 must be true or false")
    frames = round(seconds * fps)
    if frames > 360:
        raise ValueError("demo is limited to 360 frames")
    out = _out_dir(payload["out_dir"])
    frames_dir = out / "frames"
    frames_dir.mkdir()
    items = _items(style, seed)
    grain, vignette = _masks(style, w, h, seed)
    hashes = []
    for i in range(frames):
        t = i / fps
        p = i / max(1, frames - 1)
        img = _frame(style, items, t, p, w, h, grain, vignette)
        img.save(frames_dir / f"frame_{i:04d}.png")
        hashes.append(hashlib.sha256(img.tobytes()).hexdigest())
    film_hash = hashlib.sha256("".join(hashes).encode()).hexdigest()
    encoded = _encode(frames_dir, fps, out / "demo.mp4") if want_mp4 else {"mp4": None, "reason": "not requested"}
    report = {"style": style, "seconds": seconds, "fps": fps, "frames": frames,
              "size": [w, h], "seed": seed, "frames_dir": str(frames_dir),
              "first_frame_sha256": hashes[0], "last_frame_sha256": hashes[-1],
              "film_pixels_sha256": film_hash, **encoded,
              "made_with": "Python + Pillow drawing code only; no video model",
              "source": SOURCE_NOTE}
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    report["report"] = str(out / "report.json")
    return report


HANDLERS = {CAPABILITY_LIBRARY: library, CAPABILITY_CUSTOM: custom, CAPABILITY_DEMO: demo}
INFO = {
    CAPABILITY_LIBRARY: ("مكتبة أساليب أفلام بالكود: 12 أسلوبًا أصليًا للوردة (لوحة، حركة، كاميرا، خط، افعل/لا تفعل) مع بحث بالكلمة أو النمط",
                         "query?, pattern?"),
    CAPABILITY_CUSTOM: ("أسلوبك الخاص: تحقق من أسلوب يكتبه صاحب العمل وقياس تباين لوحته وبصمته، ورفض نص أسلوب منسوخ",
                        "style{name, palette[], background, pattern, camera?, density?, speed?, grain?, vignette?, mood?, motion?, typography?, do[]?, dont[]?}"),
    CAPABILITY_DEMO: ("فيلم تجريبي للأسلوب مصنوع بالكود كله: إطارات PNG حتمية ببصمات ثم MP4 عبر FFmpeg إن وُجد، بلا نموذج فيديو",
                      "style (id or object), out_dir, seconds?, fps?, width?, height?, seed?, mp4?"),
}
