"""متتبّع مسارات مصغّر أصلي (render.pathtrace) — stdlib فقط.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة كتاب
«Ray Tracing in One Weekend» (قواعد بأسلوبنا، لا نص ولا كود منقول):
أشعة أولية من كاميرا عدسة رفيعة، تقاطع كرات ومستويات، خامات
لامبرتية ومعدنية وعازلة (زجاج)، ارتدادات متعددة بحدّ عمق،
عيّنات لكل بكسل ضد التعرّج، تصحيح غاما، وإخراج PNG/PPM.

لا يكرّر وحدات الرندر القائمة: film_render/reel_render يرسمان
خطط أفلام 2D، وrender_tools أدوات PNG/تجزئة؛ هنا تتبّع مسارات
ثلاثي الأبعاد فعلي بمحاكاة ارتداد الضوء.
"""
from __future__ import annotations

import binascii
import math
import random
import struct
import time
import zlib
from pathlib import Path

Vec = tuple  # (x, y, z) floats — also used for RGB colours

EPS = 1e-4          # ignore hits this close: avoids self-intersection acne
MAX_DIM = 640
MAX_SAMPLES = 1024
MAX_DEPTH = 64
MAX_OBJECTS = 512


# ---------------------------------------------------------------- vec math
def vadd(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def vsub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vscale(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def vmul(a, b): return (a[0] * b[0], a[1] * b[1], a[2] * b[2])
def vdot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])
def vlen2(a): return vdot(a, a)
def vlen(a): return math.sqrt(vlen2(a))

def vunit(a):
    n = vlen(a)
    if n == 0.0:
        raise ValueError("cannot normalise a zero vector")
    return vscale(a, 1.0 / n)

def reflect(direction, normal):
    """Mirror a direction about a unit normal."""
    return vsub(direction, vscale(normal, 2.0 * vdot(direction, normal)))

def refract(unit_dir, normal, eta_ratio):
    """Bend a unit direction crossing a surface (Snell, vector form)."""
    cos_theta = min(vdot(vscale(unit_dir, -1.0), normal), 1.0)
    perp = vscale(vadd(unit_dir, vscale(normal, cos_theta)), eta_ratio)
    parallel = vscale(normal, -math.sqrt(abs(1.0 - vlen2(perp))))
    return vadd(perp, parallel)

def schlick_reflectance(cosine, eta_ratio):
    """Cheap Fresnel approximation: glancing angles reflect more."""
    r0 = ((1.0 - eta_ratio) / (1.0 + eta_ratio)) ** 2
    return r0 + (1.0 - r0) * (1.0 - cosine) ** 5


def _random_unit_vector(rng):
    # Rejection sampling inside the unit sphere, then normalise;
    # reject the tiny core where squaring underflows toward zero.
    while True:
        p = (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))
        ls = vlen2(p)
        if 1e-12 < ls <= 1.0:
            return vscale(p, 1.0 / math.sqrt(ls))

def _random_in_unit_disk(rng):
    while True:
        x, y = rng.uniform(-1, 1), rng.uniform(-1, 1)
        if x * x + y * y < 1.0:
            return (x, y)


# ------------------------------------------------------------- intersections
def hit_sphere(center, radius, origin, direction, t_min=EPS, t_max=math.inf):
    """Nearest acceptable ray parameter for a sphere, or None."""
    oc = vsub(origin, center)
    a = vlen2(direction)
    if a == 0.0:
        return None
    half_b = vdot(oc, direction)
    c = vlen2(oc) - radius * radius
    disc = half_b * half_b - a * c
    if disc < 0.0:
        return None
    root_disc = math.sqrt(disc)
    for root in ((-half_b - root_disc) / a, (-half_b + root_disc) / a):
        if t_min <= root <= t_max:
            return root
    return None

def hit_plane(point, normal, origin, direction, t_min=EPS, t_max=math.inf):
    denom = vdot(direction, normal)
    if abs(denom) < 1e-12:
        return None
    t = vdot(vsub(point, origin), normal) / denom
    return t if t_min <= t <= t_max else None


# ------------------------------------------------------------------ scene IO
def _vec3(value, name):
    if (not isinstance(value, (list, tuple)) or len(value) != 3
            or any(not isinstance(v, (int, float)) or isinstance(v, bool)
                   or not math.isfinite(v) for v in value)):
        raise ValueError(f"{name} must be three finite numbers")
    return (float(value[0]), float(value[1]), float(value[2]))

def _colour(value, name):
    c = _vec3(value, name)
    if any(v < 0.0 or v > 1.0 for v in c):
        raise ValueError(f"{name} components must lie in [0, 1]")
    return c

def _material(spec):
    if not isinstance(spec, dict):
        raise ValueError("material must be a dict")
    kind = spec.get("kind")
    if kind == "lambertian":
        return (kind, _colour(spec.get("albedo", (0.5, 0.5, 0.5)), "albedo"), 0.0)
    if kind == "metal":
        fuzz = spec.get("fuzz", 0.0)
        if not isinstance(fuzz, (int, float)) or not 0.0 <= fuzz <= 1.0:
            raise ValueError("metal fuzz must lie in [0, 1]")
        return (kind, _colour(spec.get("albedo", (0.8, 0.8, 0.8)), "albedo"),
                float(fuzz))
    if kind == "dielectric":
        ior = spec.get("ior", 1.5)
        if not isinstance(ior, (int, float)) or not 0.1 <= ior <= 4.0:
            raise ValueError("dielectric ior must lie in [0.1, 4]")
        return (kind, _colour(spec.get("tint", (1.0, 1.0, 1.0)), "tint"),
                float(ior))
    raise ValueError(f"unknown material kind: {kind!r}")

def _prepare(scene):
    if not isinstance(scene, dict):
        raise ValueError("scene must be a dict")
    raw = scene.get("objects")
    if not isinstance(raw, list) or not raw or len(raw) > MAX_OBJECTS:
        raise ValueError(f"scene.objects must hold 1..{MAX_OBJECTS} objects")
    objects = []
    for i, obj in enumerate(raw):
        if not isinstance(obj, dict):
            raise ValueError(f"objects[{i}] must be a dict")
        mat = _material(obj.get("material", {}))
        if obj.get("type") == "sphere":
            radius = obj.get("radius")
            if not isinstance(radius, (int, float)) or not 0.0 < radius <= 1e6:
                raise ValueError(f"objects[{i}].radius must be positive")
            objects.append(("sphere", _vec3(obj.get("center"), "center"),
                            float(radius), mat))
        elif obj.get("type") == "plane":
            normal = vunit(_vec3(obj.get("normal", (0, 1, 0)), "normal"))
            objects.append(("plane", _vec3(obj.get("point", (0, 0, 0)), "point"),
                            normal, mat))
        else:
            raise ValueError(f"objects[{i}].type must be 'sphere' or 'plane'")
    cam = scene.get("camera", {})
    if not isinstance(cam, dict):
        raise ValueError("scene.camera must be a dict")
    lookfrom = _vec3(cam.get("lookfrom", (0, 0, 0)), "lookfrom")
    lookat = _vec3(cam.get("lookat", (0, 0, -1)), "lookat")
    if lookfrom == lookat:
        raise ValueError("camera lookfrom and lookat must differ")
    vup = _vec3(cam.get("vup", (0, 1, 0)), "vup")
    vfov = cam.get("vfov", 40.0)
    if not isinstance(vfov, (int, float)) or not 1.0 <= vfov <= 179.0:
        raise ValueError("camera vfov must lie in [1, 179] degrees")
    defocus = cam.get("defocus_angle", 0.0)
    if not isinstance(defocus, (int, float)) or not 0.0 <= defocus <= 45.0:
        raise ValueError("camera defocus_angle must lie in [0, 45] degrees")
    focus = cam.get("focus_dist")
    if focus is None:
        focus = vlen(vsub(lookfrom, lookat))
    if not isinstance(focus, (int, float)) or not focus > 0.0:
        raise ValueError("camera focus_dist must be positive")
    bg = scene.get("background", {})
    background = (_colour(bg.get("bottom", (1.0, 1.0, 1.0)), "background.bottom"),
                  _colour(bg.get("top", (0.5, 0.7, 1.0)), "background.top"))
    camera = (lookfrom, lookat, vup, float(vfov), float(defocus), float(focus))
    return objects, camera, background


def demo_scene():
    """Small original showcase: matte, metal and glass over a ground plane."""
    return {
        "objects": [
            {"type": "plane", "point": [0, -0.5, 0], "normal": [0, 1, 0],
             "material": {"kind": "lambertian", "albedo": [0.55, 0.5, 0.42]}},
            {"type": "sphere", "center": [0, 0, -1.2], "radius": 0.5,
             "material": {"kind": "lambertian", "albedo": [0.65, 0.2, 0.18]}},
            {"type": "sphere", "center": [-1.05, 0, -1.0], "radius": 0.5,
             "material": {"kind": "dielectric", "ior": 1.5}},
            {"type": "sphere", "center": [1.05, 0, -1.0], "radius": 0.5,
             "material": {"kind": "metal", "albedo": [0.85, 0.7, 0.35],
                          "fuzz": 0.08}},
            {"type": "sphere", "center": [0.45, -0.32, -0.45], "radius": 0.18,
             "material": {"kind": "metal", "albedo": [0.75, 0.78, 0.85],
                          "fuzz": 0.35}},
        ],
        "camera": {"lookfrom": [0.0, 0.35, 1.6], "lookat": [0, -0.05, -1.0],
                   "vup": [0, 1, 0], "vfov": 42.0,
                   "defocus_angle": 1.2, "focus_dist": 2.7},
        "background": {"bottom": [0.95, 0.96, 0.98], "top": [0.35, 0.55, 0.9]},
    }


# ------------------------------------------------------------------- tracing
def _nearest_hit(objects, origin, direction):
    best_t, best = math.inf, None
    for obj in objects:
        if obj[0] == "sphere":
            t = hit_sphere(obj[1], obj[2], origin, direction, EPS, best_t)
            if t is None:
                continue
            point = vadd(origin, vscale(direction, t))
            outward = vscale(vsub(point, obj[1]), 1.0 / obj[2])
        else:
            t = hit_plane(obj[1], obj[2], origin, direction, EPS, best_t)
            if t is None:
                continue
            point = vadd(origin, vscale(direction, t))
            outward = obj[2]
        best_t, best = t, (point, outward, obj[3])
    if best is None:
        return None
    point, outward, material = best
    front_face = vdot(direction, outward) < 0.0
    normal = outward if front_face else vscale(outward, -1.0)
    return point, normal, front_face, material

def _scatter(material, direction, point, normal, front_face, rng):
    """Return (new_direction, attenuation) or None when absorbed."""
    kind, albedo, param = material
    if kind == "lambertian":
        # normal + random unit vector gives a cosine-weighted spread;
        # guard the degenerate case where the two nearly cancel.
        scattered = vadd(normal, _random_unit_vector(rng))
        if vlen2(scattered) < 1e-12:
            scattered = normal
        return scattered, albedo
    if kind == "metal":
        reflected = vadd(vunit(reflect(direction, normal)),
                         vscale(_random_unit_vector(rng), param))
        if vdot(reflected, normal) <= 0.0:   # fuzz pushed it under surface
            return None
        return reflected, albedo
    # dielectric: choose reflection vs refraction per interaction
    eta = (1.0 / param) if front_face else param
    unit_dir = vunit(direction)
    cos_theta = min(vdot(vscale(unit_dir, -1.0), normal), 1.0)
    sin_theta = math.sqrt(max(0.0, 1.0 - cos_theta * cos_theta))
    if eta * sin_theta > 1.0 or schlick_reflectance(cos_theta, eta) > rng.random():
        return reflect(unit_dir, normal), albedo
    return refract(unit_dir, normal, eta), albedo

def _trace(objects, background, origin, direction, max_depth, rng, stats):
    """Iterative path walk: throughput accumulates each bounce's tint.

    Written with scalar locals (no per-bounce tuple churn) so a small
    pure-Python render finishes in seconds; _nearest_hit/_scatter stay
    as the readable reference form of the same geometry.
    """
    ox, oy, oz = origin
    dx, dy, dz = direction
    tr = tg = tb = 1.0
    uniform, rand = rng.uniform, rng.random
    sqrt = math.sqrt
    for _ in range(max_depth):
        best_t, best = math.inf, None
        for obj in objects:
            if obj[0] == "sphere":
                cx, cy, cz = obj[1]
                ocx, ocy, ocz = ox - cx, oy - cy, oz - cz
                a = dx * dx + dy * dy + dz * dz
                half_b = ocx * dx + ocy * dy + ocz * dz
                c = ocx * ocx + ocy * ocy + ocz * ocz - obj[2] * obj[2]
                disc = half_b * half_b - a * c
                if disc < 0.0:
                    continue
                sq = sqrt(disc)
                t = (-half_b - sq) / a
                if t < EPS or t > best_t:
                    t = (-half_b + sq) / a
                    if t < EPS or t > best_t:
                        continue
                px, py, pz = ox + dx * t, oy + dy * t, oz + dz * t
                inv = 1.0 / obj[2]
                best_t = t
                best = (px, py, pz, (px - cx) * inv, (py - cy) * inv,
                        (pz - cz) * inv, obj[3])
            else:
                nx, ny, nz = obj[2]
                denom = dx * nx + dy * ny + dz * nz
                if -1e-12 < denom < 1e-12:
                    continue
                qx, qy, qz = obj[1]
                t = ((qx - ox) * nx + (qy - oy) * ny + (qz - oz) * nz) / denom
                if t < EPS or t > best_t:
                    continue
                best_t = t
                best = (ox + dx * t, oy + dy * t, oz + dz * t, nx, ny, nz, obj[3])
        if best is None:
            t = 0.5 * (dy / sqrt(dx * dx + dy * dy + dz * dz) + 1.0)
            bot, top = background
            return (tr * (bot[0] * (1 - t) + top[0] * t),
                    tg * (bot[1] * (1 - t) + top[1] * t),
                    tb * (bot[2] * (1 - t) + top[2] * t))
        stats["bounces"] += 1
        ox, oy, oz, nx, ny, nz, material = best
        front = dx * nx + dy * ny + dz * nz < 0.0
        if not front:
            nx, ny, nz = -nx, -ny, -nz
        kind, albedo, param = material
        if kind == "lambertian":
            while True:
                rx, ry, rz = uniform(-1, 1), uniform(-1, 1), uniform(-1, 1)
                ls = rx * rx + ry * ry + rz * rz
                if 1e-12 < ls <= 1.0:
                    break
            inv = 1.0 / sqrt(ls)
            dx, dy, dz = nx + rx * inv, ny + ry * inv, nz + rz * inv
            if dx * dx + dy * dy + dz * dz < 1e-12:
                dx, dy, dz = nx, ny, nz
        elif kind == "metal":
            d = 2.0 * (dx * nx + dy * ny + dz * nz)
            rx, ry, rz = dx - d * nx, dy - d * ny, dz - d * nz
            inv = 1.0 / sqrt(rx * rx + ry * ry + rz * rz)
            while True:
                ux, uy, uz = uniform(-1, 1), uniform(-1, 1), uniform(-1, 1)
                ls = ux * ux + uy * uy + uz * uz
                if 1e-12 < ls <= 1.0:
                    break
            f = param / sqrt(ls)
            dx, dy, dz = rx * inv + ux * f, ry * inv + uy * f, rz * inv + uz * f
            if dx * nx + dy * ny + dz * nz <= 0.0:
                return (0.0, 0.0, 0.0)
        else:  # dielectric
            eta = (1.0 / param) if front else param
            inv = 1.0 / sqrt(dx * dx + dy * dy + dz * dz)
            ux, uy, uz = dx * inv, dy * inv, dz * inv
            cos_t = min(-(ux * nx + uy * ny + uz * nz), 1.0)
            sin_t = sqrt(max(0.0, 1.0 - cos_t * cos_t))
            if eta * sin_t > 1.0 or schlick_reflectance(cos_t, eta) > rand():
                d = 2.0 * (ux * nx + uy * ny + uz * nz)
                dx, dy, dz = ux - d * nx, uy - d * ny, uz - d * nz
            else:
                px = eta * (ux + cos_t * nx)
                py = eta * (uy + cos_t * ny)
                pz = eta * (uz + cos_t * nz)
                par = -sqrt(abs(1.0 - (px * px + py * py + pz * pz)))
                dx, dy, dz = px + par * nx, py + par * ny, pz + par * nz
        tr *= albedo[0]; tg *= albedo[1]; tb *= albedo[2]
    return (0.0, 0.0, 0.0)  # depth exhausted: no more light gathered


# -------------------------------------------------------------------- output
def _to_byte(linear):
    gamma = math.sqrt(linear) if linear > 0.0 else 0.0   # gamma-2 encode
    return int(256 * min(max(gamma, 0.0), 0.999))

def png_bytes(pixels, width, height):
    """Encode RGB rows (top first) as a PNG with stdlib zlib/struct."""
    raw = bytearray()
    for row in pixels:
        raw.append(0)  # filter: none
        for px in row:
            raw.extend((_to_byte(px[0]), _to_byte(px[1]), _to_byte(px[2])))
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))

def ppm_text(pixels, width, height):
    lines = ["P3", f"{width} {height}", "255"]
    for row in pixels:
        lines.append(" ".join(f"{_to_byte(c)}" for px in row for c in px))
    return "\n".join(lines) + "\n"


def render_scene(scene, width=96, height=54, samples=16, seed=20261212,
                 out_path=None, max_depth=12):
    """Render *scene* deterministically; return path/stats dict.

    ``out_path`` ending in .ppm writes PPM, otherwise PNG. Without
    ``out_path`` nothing is written and the PNG bytes ride along.
    """
    for name, value, hi in (("width", width, MAX_DIM), ("height", height, MAX_DIM),
                            ("samples", samples, MAX_SAMPLES),
                            ("max_depth", max_depth, MAX_DEPTH)):
        if type(value) is not int or not 1 <= value <= hi:
            raise ValueError(f"{name} must be an integer in [1, {hi}]")
    objects, camera, background = _prepare(scene)
    lookfrom, lookat, vup, vfov, defocus_angle, focus_dist = camera

    # Orthonormal camera basis: w points backward, u right, v up.
    w = vunit(vsub(lookfrom, lookat))
    u = vunit(vcross(vup, w))
    v = vcross(w, u)
    viewport_h = 2.0 * math.tan(math.radians(vfov) / 2.0) * focus_dist
    viewport_w = viewport_h * width / height
    delta_u = vscale(u, viewport_w / width)
    delta_v = vscale(v, -viewport_h / height)
    upper_left = vsub(vsub(vsub(lookfrom, vscale(w, focus_dist)),
                           vscale(u, viewport_w / 2.0)),
                      vscale(v, -viewport_h / 2.0))
    pixel00 = vadd(upper_left, vscale(vadd(delta_u, delta_v), 0.5))
    defocus_radius = focus_dist * math.tan(math.radians(defocus_angle) / 2.0)
    disk_u, disk_v = vscale(u, defocus_radius), vscale(v, defocus_radius)

    rng = random.Random(seed)
    stats = {"bounces": 0}
    started = time.perf_counter()
    pixels = []
    for j in range(height):
        row = []
        for i in range(width):
            acc = (0.0, 0.0, 0.0)
            for _ in range(samples):
                # jitter inside the pixel square: antialiasing by averaging
                target = vadd(pixel00,
                              vadd(vscale(delta_u, i + rng.random() - 0.5),
                                   vscale(delta_v, j + rng.random() - 0.5)))
                if defocus_angle > 0.0:
                    dx, dy = _random_in_unit_disk(rng)
                    origin = vadd(lookfrom,
                                  vadd(vscale(disk_u, dx), vscale(disk_v, dy)))
                else:
                    origin = lookfrom
                acc = vadd(acc, _trace(objects, background, origin,
                                       vsub(target, origin), max_depth, rng, stats))
            row.append(vscale(acc, 1.0 / samples))
        pixels.append(row)
    elapsed = time.perf_counter() - started

    png = png_bytes(pixels, width, height)
    path = None
    if out_path is not None:
        path = Path(out_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() == ".ppm":
            path.write_text(ppm_text(pixels, width, height), encoding="ascii")
        else:
            path.write_bytes(png)
    luminance = [0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]
                 for row in pixels for p in row]
    return {
        "path": str(path) if path else None,
        "png_bytes": png,
        "pixels": pixels,
        "stats": {
            "width": width, "height": height, "samples_per_pixel": samples,
            "seed": seed, "max_depth": max_depth, "objects": len(objects),
            "primary_rays": width * height * samples,
            "bounces": stats["bounces"],
            "mean_luminance": round(sum(luminance) / len(luminance), 6),
            "elapsed_s": round(elapsed, 4),
        },
    }


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("pathtrace needs a dict payload")
    scene = payload.get("scene") or demo_scene()
    result = render_scene(scene, width=payload.get("width", 64),
                          height=payload.get("height", 36),
                          samples=payload.get("samples", 8),
                          seed=payload.get("seed", 20261212),
                          out_path=payload.get("out_path"),
                          max_depth=payload.get("max_depth", 12))
    result.pop("pixels", None)
    if not payload.get("include_png_bytes"):
        result.pop("png_bytes", None)
    result["capability"] = "render.pathtrace"
    return result


HANDLERS = {"render.pathtrace": _handler}
INFO = {"render.pathtrace": (
    "متتبع مسارات ثلاثي الأبعاد أصلي: كرات ومستويات بخامات لامبرتية ومعدنية وزجاجية، كاميرا عدسة رفيعة بعمق ميدان، عينات ضد التعرج وغاما، إخراج PNG/PPM حتمي البذرة (path tracing ray tracing lambertian metal dielectric defocus gamma)",
    "scene{objects[{type:sphere|plane,material{kind,albedo?,fuzz?,ior?}}],camera{lookfrom,lookat,vup?,vfov?,defocus_angle?,focus_dist?},background?}, width?, height?, samples?, seed?, out_path?, max_depth?")}
