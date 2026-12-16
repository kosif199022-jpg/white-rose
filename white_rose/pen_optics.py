"""Light studies re-implemented from the Living Pen optics module (engine/living_pen/science/optics.py,
transfer manifest sha256 recorded in docs/LIVING-PEN-OPTICS.md). Original code from public physics:
Fresnel equations and Snell's law, Schlick's approximation, inverse-square irradiance and
Beer-Lambert transmittance. Pillow only; no network, no old runtime.
"""
import base64
import hashlib
import io
import math
import random

from .drawing_dynamics import integer, number


def _png(image):
    out = io.BytesIO(); image.save(out, format="PNG"); data = out.getvalue()
    return {"sha256": hashlib.sha256(data).hexdigest(), "base64": base64.b64encode(data).decode("ascii"),
            "width": image.width, "height": image.height}


def fresnel_exact(cos_i, n1, n2):
    """Unpolarised dielectric reflectance (mean of s and p); 1.0 on total internal reflection."""
    cos_i = min(1.0, max(0.0, cos_i)); sin_t = n1 / n2 * math.sqrt(max(0.0, 1 - cos_i * cos_i))
    if sin_t >= 1:
        return 1.0
    cos_t = math.sqrt(1 - sin_t * sin_t)
    rs = ((n1 * cos_i - n2 * cos_t) / (n1 * cos_i + n2 * cos_t)) ** 2
    rp = ((n1 * cos_t - n2 * cos_i) / (n1 * cos_t + n2 * cos_i)) ** 2
    return (rs + rp) / 2


def fresnel_schlick(cos_i, n1, n2):
    r0 = ((n1 - n2) / (n1 + n2)) ** 2
    if n1 > n2:   # Schlick must use the transmitted angle when leaving the denser medium
        sin_t2 = (n1 / n2) ** 2 * (1 - cos_i * cos_i)
        if sin_t2 >= 1:
            return 1.0
        cos_i = math.sqrt(1 - sin_t2)
    return r0 + (1 - r0) * (1 - cos_i) ** 5


def refract(d, n, eta):
    """Snell refraction of unit direction d at unit normal n (facing d's origin); None on TIR."""
    c = -sum(a * b for a, b in zip(d, n)); k = 1 - eta * eta * (1 - c * c)
    if k < 0:
        return None
    return [eta * a + (eta * c - math.sqrt(k)) * b for a, b in zip(d, n)]


def optics(payload):
    """Fresnel table, Snell check and light falloff numbers for lighting decisions."""
    n1 = number(payload.get("n1", 1.0), "n1", 1.0, 3.0)
    n2 = number(payload.get("n2", 1.333), "n2", 1.0, 3.0)
    samples = integer(payload.get("samples", 7), "samples", 2, 91)
    table = []
    for i in range(samples):
        deg = 89.0 * i / (samples - 1); c = math.cos(math.radians(deg))
        table.append({"incidence_deg": round(deg, 4), "exact": fresnel_exact(c, n1, n2),
                      "schlick": fresnel_schlick(c, n1, n2)})
    worst = max(abs(r["exact"] - r["schlick"]) for r in table)
    critical = math.degrees(math.asin(n2 / n1)) if n1 > n2 else None
    d = [math.sin(math.radians(30)), -math.cos(math.radians(30)), 0.0]
    t = refract(d, [0.0, 1.0, 0.0], n1 / n2)
    snell = None if t is None else abs(n1 * math.sin(math.radians(30)) - n2 * abs(t[0]))
    power = number(payload.get("lamp_watts", 100), "lamp_watts", 0.001, 1e6)
    dist = number(payload.get("distance_m", 3), "distance_m", 0.01, 1e4)
    sigma = number(payload.get("fog_sigma", 0.15), "fog_sigma", 0, 50)
    return {"n1": n1, "n2": n2, "table": table, "max_schlick_error": worst,
            "normal_reflectance": table[0]["exact"], "grazing_reflectance": table[-1]["exact"],
            "critical_angle_deg": critical, "snell_residual_30deg": snell,
            "irradiance_w_m2": power / (4 * math.pi * dist * dist),
            "fog_transmittance": math.exp(-sigma * dist),
            "method": "exact unpolarised Fresnel vs Schlick; inverse-square; Beer-Lambert"}


def _decode(payload):
    from PIL import Image
    raw = payload.get("png_base64")
    if raw is None:
        return None
    if not isinstance(raw, str) or len(raw) > 2_800_000:
        raise ValueError("png_base64 must be a base64 PNG under 2 MB")
    img = Image.open(io.BytesIO(base64.b64decode(raw, validate=True)))
    if img.width * img.height > 2_400_000:
        raise ValueError("image too large")
    return img.convert("RGB")


def _night_street(w, h, horizon, seed):
    """A small synthetic test scene: dusk sky, lit windows, a lamp; used when no image is given."""
    from PIL import Image, ImageDraw
    rng = random.Random(seed); im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, horizon)
        d.line([(0, y), (w, y)], fill=(int(18 + 30 * t), int(24 + 36 * t), int(52 + 50 * t)) if y < horizon else (16, 18, 24))
    x = 0
    while x < w:
        bw = rng.randint(w // 10, w // 5); bh = rng.randint(horizon // 3, int(horizon * .85))
        d.rectangle([x, horizon - bh, x + bw, horizon], fill=(10, 12, 20))
        for wy in range(horizon - bh + 8, horizon - 8, 14):
            for wx in range(x + 6, x + bw - 6, 12):
                if rng.random() < .35:
                    d.rectangle([wx, wy, wx + 5, wy + 7], fill=(255, 206, 120))
        x += bw + rng.randint(2, 8)
    d.ellipse([w * .7 - 6, horizon * .45 - 6, w * .7 + 6, horizon * .45 + 6], fill=(255, 236, 190))
    return im


def wet_reflection(payload):
    """Mirror the scene above the horizon onto a wet road: Fresnel weight by view angle,
    roughness blur, deterministic ripple. Returns before/after PNGs."""
    from PIL import Image, ImageFilter
    seed = integer(payload.get("seed", 7), "seed", 0, 2**31 - 1)
    img = _decode(payload)
    if img is None:
        w = integer(payload.get("width", 320), "width", 64, 1080)
        h = integer(payload.get("height", 400), "height", 64, 1920)
        horizon = integer(payload.get("horizon_row", int(h * .55)), "horizon_row", 8, h - 8)
        img = _night_street(w, h, horizon, seed)
    else:
        w, h = img.size
        horizon = integer(payload.get("horizon_row", int(h * .55)), "horizon_row", 8, h - 8)
    wet = number(payload.get("wetness", .8), "wetness", 0, 1)
    rough = number(payload.get("roughness", .25), "roughness", 0, 1)
    n_water = 1.333; rng = random.Random(seed)
    src = img.load(); out = img.copy()
    blurred = img.filter(ImageFilter.GaussianBlur(1 + 6 * rough)).load()
    rows = h - horizon; weights = []
    phase = [rng.uniform(0, 6.283) for _ in range(3)]
    for y in range(horizon, h):
        depth = (y - horizon) / max(1, rows)                      # 0 at horizon, 1 at bottom
        cos_view = 0.02 + 0.98 * depth                            # grazing near the horizon
        k = wet * fresnel_schlick(cos_view, 1.0, n_water) * (1 - .55 * depth)
        weights.append(k)
        for x in range(w):
            dx = int(round((1.5 + 4 * rough) * sum(math.sin(.07 * (j + 1) * x + .9 * y * (j + 1) / 11 + p)
                                                    for j, p in enumerate(phase)) / 3))
            my = max(0, horizon - (y - horizon) - 1)
            sx = min(w - 1, max(0, x + dx))
            r = blurred[sx, my]; base = src[x, y]
            out.putpixel((x, y), tuple(int(b + (c - b) * k) for b, c in zip(base, r)))
    return {"horizon_row": horizon, "wetness": wet, "roughness": rough,
            "reflectance_near_horizon": weights[0], "reflectance_at_bottom": weights[-1],
            "monotonic_falloff": all(a >= b - 1e-12 for a, b in zip(weights, weights[1:])),
            "before_png": _png(img), "after_png": _png(out),
            "method": "Schlick Fresnel (n=1.333) by row view angle, roughness blur, sine ripple"}


def lamp_glow(payload):
    """Street-lamp halo: inverse-square core attenuated by Beer-Lambert fog, as a PNG."""
    from PIL import Image
    w = integer(payload.get("width", 256), "width", 32, 1080)
    h = integer(payload.get("height", 256), "height", 32, 1920)
    cx = number(payload.get("cx", w / 2), "cx", 0, w); cy = number(payload.get("cy", h / 2), "cy", 0, h)
    radius = number(payload.get("radius", 10), "radius", 1, 400)
    sigma = number(payload.get("fog_sigma", .02), "fog_sigma", 0, 1)
    rgb = payload.get("rgb", [255, 214, 150])
    if not isinstance(rgb, list) or len(rgb) != 3:
        raise ValueError("rgb needs three components")
    rgb = [integer(c, "rgb", 0, 255) for c in rgb]
    im = Image.new("RGB", (w, h), (8, 10, 18)); px = im.load(); prof = []
    for y in range(h):
        for x in range(w):
            r = max(radius, math.hypot(x - cx, y - cy))
            e = (radius / r) ** 2 * math.exp(-sigma * (r - radius))
            px[x, y] = tuple(min(255, int(8 + c * e)) for c in rgb)
            if y == int(cy):
                prof.append(e)
    centre = prof[min(len(prof) - 1, int(cx))]
    return {"png": _png(im), "centre_intensity": centre,
            "edge_intensity": prof[-1], "falls_off": centre > prof[-1],
            "method": "E = (r0/r)^2 * exp(-sigma (r - r0))"}


HANDLERS = {"look.optics_fresnel": optics, "visual.wet_reflection": wet_reflection, "visual.lamp_glow": lamp_glow}
INFO = {
    "look.optics_fresnel": ("جدول فرينل الدقيق مقابل شليك وزاوية الانعكاس الكلي وفحص سنيل وتناقص الضوء بالمربع وعتمة الضباب",
                            "n1?, n2?, samples?, lamp_watts?, distance_m?, fog_sigma?"),
    "visual.wet_reflection": ("انعكاس شارع مبلول: مرآة فوق الأفق بوزن فرينل حسب زاوية النظر وتمويج حتمي وإخراج PNG قبل وبعد",
                              "png_base64? | width?, height?, horizon_row?, wetness?, roughness?, seed?"),
    "visual.lamp_glow": ("هالة مصباح في الضباب: قلب بالمربع العكسي مخفف ببير-لامبرت وإخراج PNG",
                         "width?, height?, cx?, cy?, radius?, fog_sigma?, rgb?"),
}
