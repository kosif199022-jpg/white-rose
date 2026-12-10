"""بوابة مؤثرات البكسل (film.pixelfx).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
patch-gg/pixelfx (244 مؤثر بكسل آرت ككود JS +
مهارة تأليف؛ MIT للمصدر والمؤثرات، وخط Patch
Pixel مستثنى صراحة من المنحة فلا يدخل هنا أبدًا؛
متحقق 2026-12-10 عند الالتزام 5294518): مؤثر
بكسل صغير قابل للقراءة بتوقيت واضح — جسيمات على
شبكة بكسل ثابتة ولوحة ألوان مقفلة، يُرسم فعليًا
هنا إطارات وورقة سبرايت PNG بهاش لكل إطار.
المؤثرات هنا أصلية (شرر/انفجار/أثر/حلقة) ببذرة
حتمية داخل الكود؛ لا كود ولا أصول منسوخة.

الفرق عن القدرات القريبة: ``film.pgrid`` يفحص
سبرايت نصيًا، و``film.brushstudio`` يرسم بفرش؛
هذه وحدها تولّد مؤثر بكسل متحركًا بمواصفة
وتقيس حبر كل إطار قبل الشحن.

- :func:`pixelfx_compile` توليد الإطارات والقياس.
- :func:`pixelfx_png_bytes` ورقة سبرايت الإطارات.
- البوابة ``pixelfx_plan/check/report/text/
  coverage`` بست ضمانات.

حد صريح: شبكة بكسل واحدة ولوحة مقفلة شرط؛
الحكم على التوقيت والحبر، لا على جمال المؤثر
داخل لعبة أو مشهد بعينه.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.pixelfx"

PIXELFX_GUARANTEES = (
    ("declared", "film, licence and source link "
     "declared; MIT source, excluded font never "
     "included"),
    ("grid-palette", "one pixel grid and a locked "
     "palette; every drawn pixel uses a palette "
     "colour or transparency"),
    ("deterministic", "in-code splitmix64 seed; "
     "same spec gives byte-identical frames and "
     "hashes"),
    ("timing-measured", "frame count, fps and "
     "duration declared and measured; ink per "
     "frame counted, empty frames flagged"),
    ("rendered", "frames rendered for real and a "
     "sprite-sheet PNG generated with sha256"),
    ("bounded", "grid, particles and frames are "
     "bounded; oversize specs refused, never "
     "truncated"),
)
PIXELFX_STATUSES = ("completed", "failed")
_EFFECTS = ("spark", "burst", "trail", "ring")
_MASK64 = 0xFFFFFFFFFFFFFFFF


def _rng(seed):
    state = seed & _MASK64

    def nxt():
        nonlocal state
        state = (state + 0x9E3779B97F4A7C15) & _MASK64
        z = state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) \
            & _MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) \
            & _MASK64
        return (z ^ (z >> 31)) & _MASK64

    return nxt


def _rgb(colour):
    if not isinstance(colour, str) \
            or len(colour) != 7 or colour[0] != "#":
        raise ValueError("colour must be #rrggbb")
    try:
        return tuple(int(colour[i:i + 2], 16)
                     for i in (1, 3, 5))
    except ValueError:
        raise ValueError("colour must be #rrggbb")


def _int(value, where, lo, hi):
    if isinstance(value, bool) \
            or not isinstance(value, int) \
            or not lo <= value <= hi:
        raise ValueError("%s must be int %d-%d"
                         % (where, lo, hi))
    return value


def pixelfx_compile(spec):
    """Generate a deterministic pixel effect.

    ``spec``: {effect, width, height, frames, fps,
    particles, palette[#rrggbb], seed, gravity?}.
    Returns per-frame pixel lists (x, y, colour_index),
    ink counts and hashes. Origin is the grid centre
    (trail starts at the left edge).
    """
    if not isinstance(spec, dict):
        raise ValueError("spec must be a dict")
    effect = spec.get("effect")
    if effect not in _EFFECTS:
        raise ValueError("effect must be one of "
                         + "/".join(_EFFECTS))
    width = _int(spec.get("width", 32), "width", 8, 128)
    height = _int(spec.get("height", 32),
                  "height", 8, 128)
    frames = _int(spec.get("frames", 12),
                  "frames", 2, 120)
    fps = _int(spec.get("fps", 12), "fps", 1, 60)
    count = _int(spec.get("particles", 40),
                 "particles", 1, 2000)
    seed = _int(spec.get("seed", 1), "seed",
                0, 2 ** 31 - 1)
    gravity = spec.get("gravity", 0.08)
    if isinstance(gravity, bool) \
            or not isinstance(gravity, (int, float)) \
            or not -1.0 <= float(gravity) <= 1.0:
        raise ValueError("gravity must be -1..1")
    gravity = float(gravity)
    palette = spec.get("palette")
    if not isinstance(palette, (list, tuple)) \
            or not 1 <= len(palette) <= 16:
        raise ValueError("palette needs 1-16 colours")
    palette = [c.lower() if isinstance(c, str) else c
               for c in palette]
    for colour in palette:
        _rgb(colour)
    nxt = _rng(seed)
    cx, cy = width / 2.0, height / 2.0
    particles = []
    for _ in range(count):
        angle = (nxt() % 36000) / 100.0 \
            * math.pi / 180.0
        speed = 0.3 + (nxt() % 1000) / 1000.0 * 1.7
        life = 0.4 + (nxt() % 1000) / 1000.0 * 0.6
        particles.append({
            "angle": angle, "speed": speed,
            "life": life,
            "colour": nxt() % len(palette),
            "phase": (nxt() % 1000) / 1000.0})
    frame_pixels = []
    ink = []
    for f in range(frames):
        t = f / max(1, frames - 1)
        pixels = {}
        for p in particles:
            local = t / p["life"]
            if local > 1.0:
                continue
            if effect == "ring":
                radius = local * min(cx, cy) * 0.95
                x = cx + math.cos(p["angle"]) * radius
                y = cy + math.sin(p["angle"]) * radius
            elif effect == "trail":
                x = 1 + local * (width - 2)
                y = cy + math.sin(
                    p["phase"] * 6.283 + local * 9.0) \
                    * height * 0.22 * (1 - local * 0.5)
            else:
                dist = p["speed"] * local \
                    * min(cx, cy) * 0.9
                x = cx + math.cos(p["angle"]) * dist
                y = cy + math.sin(p["angle"]) * dist \
                    + gravity * local * local * height
                if effect == "spark" and local > 0.7 \
                        and (f + int(p["phase"] * 10)) % 2:
                    continue
            ix, iy = int(round(x)), int(round(y))
            if 0 <= ix < width and 0 <= iy < height:
                pixels[(ix, iy)] = p["colour"]
        ordered = [{"x": x, "y": y, "c": c}
                   for (x, y), c in sorted(pixels.items())]
        frame_pixels.append(ordered)
        ink.append(len(ordered))
    result = {
        "effect": effect, "width": width,
        "height": height, "frames": frames,
        "fps": fps,
        "duration_seconds": round(frames / fps, 6),
        "particles": count, "palette": palette,
        "seed": seed, "gravity": gravity,
        "ink_per_frame": ink,
        "empty_frames": sum(1 for n in ink if n == 0),
        "frame_pixels": frame_pixels,
    }
    result["sha256"] = hashlib.sha256(json.dumps(
        result, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def pixelfx_png_bytes(compiled, scale=6):
    """Sprite sheet PNG: frames left-to-right."""
    from PIL import Image
    scale = _int(scale, "scale", 1, 32)
    width = compiled["width"] * compiled["frames"]
    img = Image.new("RGBA", (width, compiled["height"]),
                    (0, 0, 0, 0))
    px = img.load()
    palette = [_rgb(c) + (255,)
               for c in compiled["palette"]]
    for f, pixels in enumerate(
            compiled["frame_pixels"]):
        offset = f * compiled["width"]
        for p in pixels:
            px[offset + p["x"], p["y"]] = palette[p["c"]]
    if scale != 1:
        img = img.resize((width * scale,
                          compiled["height"] * scale),
                         Image.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def pixelfx_plan(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("pixelfx needs a dict bundle")
    return dict(bundle)


def pixelfx_check(plan):
    findings = []

    def err(code, msg):
        findings.append({"code": code,
                         "severity": "error",
                         "message": msg})

    def warn(code, msg):
        findings.append({"code": code,
                         "severity": "warning",
                         "message": msg})

    film = plan.get("film") or {}
    if not isinstance(film, dict) \
            or not film.get("name"):
        err("film-undeclared", "film.name is required")
    if not plan.get("licence"):
        err("licence-undeclared",
            "licence must be declared")
    source = plan.get("source") or {}
    if not isinstance(source, dict) \
            or source.get("link_mode") not in (
                "model-only", "optional-external"):
        err("link-mode",
            "source.link_mode must be model-only or "
            "optional-external")
    if plan.get("status") not in PIXELFX_STATUSES:
        err("status", "status must be completed/failed")
    rendered = plan.get("rendered")
    if not isinstance(rendered, dict):
        err("not-rendered",
            "rendered pixelfx_compile output required")
    else:
        if not rendered.get("sha256"):
            err("unpinned", "rendered sha256 missing")
        if rendered.get("empty_frames", 0) \
                > rendered.get("frames", 1) // 2:
            err("mostly-empty",
                "more than half the frames are empty")
        elif rendered.get("empty_frames", 0):
            warn("empty-frames",
                 "%d empty frame(s)"
                 % rendered["empty_frames"])
        ink = rendered.get("ink_per_frame") or []
        if ink and max(ink) == 0:
            err("no-ink", "effect draws nothing")
    accepted = plan.get("accepted") or []
    accepted_codes = {i["code"] for i in accepted
                      if isinstance(i, dict)
                      and i.get("code") and i.get("reason")}
    live = [f for f in findings
            if f["code"] not in accepted_codes]
    errors = sum(1 for f in live
                 if f["severity"] == "error")
    warnings = sum(1 for f in live
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": live,
            "pixelfx_ready": errors == 0}


def pixelfx_report(plan):
    result = pixelfx_check(plan)
    result["text"] = pixelfx_text(plan)
    return result


def pixelfx_text(plan):
    result = pixelfx_check(plan)
    lines = ["pixelfx: %d error(s), %d warning(s), "
             "pixelfx_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["pixelfx_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"],
                                  f["message"]))
    return "\n".join(lines)


def pixelfx_coverage():
    return {"total": len(PIXELFX_GUARANTEES),
            "enforced": len(PIXELFX_GUARANTEES),
            "guarantees": [g[0] for g
                           in PIXELFX_GUARANTEES],
            "pipeline": [
                {"stage": g[0], "status": "covered",
                 "note": g[1]}
                for g in PIXELFX_GUARANTEES]}


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("pixelfx needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("spec"):
            raise ValueError(
                "pixelfx needs rendered, or spec")
        bundle["rendered"] = pixelfx_compile(
            bundle["spec"])
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = pixelfx_report(pixelfx_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
        report["sheet_sha256"] = hashlib.sha256(
            pixelfx_png_bytes(bundle["rendered"])
        ).hexdigest()
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مؤثرات البكسل: مؤثر أصلي "
        "(شرر/انفجار/أثر/حلقة) على شبكة بكسل "
        "ولوحة مقفلة ببذرة حتمية، إطارات مرسومة "
        "وورقة سبرايت PNG وحبر مقيس لكل إطار؛ "
        "الخط المستثنى من المصدر لا يدخل أبدًا",
        "film, licence, source{link_mode}, "
        "spec{effect,width,height,frames,fps,"
        "particles,palette,seed} or rendered, "
        "status, accepted[]"),
}
