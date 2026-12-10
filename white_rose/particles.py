"""بوابة محاكاة الجسيمات الحتمية (film.particles).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``particles`` في القلم الحي: مؤثر جسيمات يُؤلَّف
ويُتحقق منه ويُحاكى حتميًا ثم تُرسم إطاراته للنظر —
باعث ببذرة splitmix64 داخل الكود (معدل/دفعة،
سرعة/زاوية/انتشار، عمر، حجم، منحدرا لون وعتامة)
يُخطى بخطوة ثابتة تحت جاذبية وريح ومقاومة، بحدود
kill/bounce/wrap/none. كل لقطة إطار تُهشَّم، وذروة
الأحياء والإطارات الفارغة والخارجة عن الحدود
تُقاس، والبذرة نفسها تعيد إطارات مطابقة بايتًا
للأبد. فكرة نموذج مدروسة منها (MIT حسب الإدراج كما
دوّنها القلم؛ المضيف نفسه غير مضمّن) — عقد فقط،
لا مضيف ولا بيانات إعدادات جاهزة منسوخة.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.pixelfx`` تأثيرات بكسل على شبكة صغيرة،
و``film.scatter`` مواضع ثابتة ببذرة؛ هذه وحدها
تحاكي جسيمات حية عبر الزمن بفيزياء خطوة ثابتة
وميزانية ذروة أحياء قبل الشحن.

- :func:`particles_compile` المحاكاة وإحصاءاتها.
- :func:`particles_svg_text` آخر إطار دوائر SVG.
- :func:`particles_png_bytes` ورقة اتصال بالإحصاءات.
- البوابة ``particles_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, canvas, emitter,
  duration, fps, seed, max_alive, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف الإعدادات الجاهزة يبقى خارجًا؛
البوابة تحكم على المحاكاة المحسوبة ورسمها، لا
تقدّم واجهة تأليف مؤثرات.
"""

import hashlib
import io
import json
import math
from xml.sax.saxutils import escape as _xml_escape
from .gate_report import gate_report as _gate_report
from .scatter import (_SplitMix64, _bounded_number,
                      _canvas_size, _range_pair)

CAPABILITY = "film.particles"

PARTICLES_GUARANTEES = (
    ("declared", "film and licence declared; preset "
     "host stays outside the Pen"),
    ("deterministic", "in-code splitmix64 PRNG; same "
     "seed + emitter reproduces identical frames"),
    ("simulated", "fixed-step physics: gravity, wind, "
     "drag, life, colour/opacity/size ramps"),
    ("bounded", "kill/bounce/wrap/none bounds counted; "
     "peak alive measured against the budget"),
    ("measured", "spawned/peak/alive-end/died, empty "
     "frames, distinct frame hashes, speed and "
     "coverage measured from the simulation"),
    ("rendered", "frames rendered as a real PNG sheet "
     "and SVG of the last frame"),
)
PARTICLES_STATUSES = ("completed", "failed")
PARTICLES_MAX_SPAWNED = 20000
PARTICLES_MAX_FRAMES = 601
_BOUNDS = ("kill", "bounce", "wrap", "none")


def _colour(raw, where):
    text = str(raw or "").strip().lower()
    if len(text) != 7 or text[0] != "#":
        raise ValueError("%s must be #rrggbb" % where)
    try:
        return tuple(int(text[i:i + 2], 16)
                     for i in (1, 3, 5))
    except ValueError:
        raise ValueError("%s must be #rrggbb" % where)


def _mix(a, b, t):
    return "#%02x%02x%02x" % tuple(
        round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def particles_compile(canvas, emitter=None, duration=2.0,
                      fps=24, seed=1, max_alive=2000):
    """Simulate a deterministic particle effect.

    ``emitter``: {x, y (0..1), rate (per second), burst,
    speed [lo,hi] px/s, angle_deg, spread_deg,
    life [lo,hi] s, size [lo,hi] px, gravity px/s^2,
    wind [x,y] px/s^2, drag 1/s, colour_start,
    colour_end, opacity [start,end], bounds
    kill|bounce|wrap|none, restitution}.
    Returns per-frame snapshots + measured stats + sha256.
    Structural problems raise ValueError."""
    width, height = _canvas_size(canvas)
    emitter = emitter or {}
    if not isinstance(emitter, dict):
        raise ValueError("emitter must be a dict")
    duration = _bounded_number(duration, "duration",
                               0.05, 10.0)
    if isinstance(fps, bool) or not isinstance(fps, int) \
            or not 1 <= fps <= 60:
        raise ValueError("fps must be an int 1..60")
    frames_n = int(round(duration * fps)) + 1
    if frames_n > PARTICLES_MAX_FRAMES:
        raise ValueError("frames %d over budget %d"
                         % (frames_n, PARTICLES_MAX_FRAMES))
    if seed is None:
        seed_used, seed_declared = 1, False
    elif isinstance(seed, bool) \
            or not isinstance(seed, int):
        raise ValueError("seed must be an int or None")
    else:
        seed_used, seed_declared = seed, True
    if isinstance(max_alive, bool) \
            or not isinstance(max_alive, int) \
            or not 1 <= max_alive <= PARTICLES_MAX_SPAWNED:
        raise ValueError("max_alive 1..%d"
                         % PARTICLES_MAX_SPAWNED)
    num = _bounded_number
    origin_x = num(emitter.get("x", 0.5), "emitter x",
                   0.0, 1.0) * width
    origin_y = num(emitter.get("y", 0.5), "emitter y",
                   0.0, 1.0) * height
    rate = num(emitter.get("rate", 60.0),
               "emitter rate", 0.0, 5000.0)
    burst = emitter.get("burst", 0)
    if isinstance(burst, bool) \
            or not isinstance(burst, int) \
            or not 0 <= burst <= PARTICLES_MAX_SPAWNED:
        raise ValueError("burst 0..%d"
                         % PARTICLES_MAX_SPAWNED)
    speed = _range_pair(emitter.get("speed", [40, 120]),
                        "speed", 0.0, 4000.0)
    angle = num(emitter.get("angle_deg", -90.0),
                "angle_deg", -360.0, 360.0)
    spread = num(emitter.get("spread_deg", 30.0),
                 "spread_deg", 0.0, 360.0)
    life = _range_pair(emitter.get("life", [0.8, 1.6]),
                       "life", 0.01, 10.0)
    size = _range_pair(emitter.get("size", [2.0, 5.0]),
                       "size", 0.1, 200.0)
    gravity = num(emitter.get("gravity", 0.0),
                  "gravity", -4000.0, 4000.0)
    wind = emitter.get("wind", [0.0, 0.0])
    if not isinstance(wind, (list, tuple)) or len(wind) != 2:
        raise ValueError("wind must be [x, y]")
    wind_x = num(wind[0], "wind x", -4000.0, 4000.0)
    wind_y = num(wind[1], "wind y", -4000.0, 4000.0)
    drag = num(emitter.get("drag", 0.0), "drag", 0.0, 10.0)
    colour_a = _colour(emitter.get("colour_start",
                                   "#ffd27f"),
                       "colour_start")
    colour_b = _colour(emitter.get("colour_end",
                                   "#e5484d"),
                       "colour_end")
    raw_opacity = emitter.get("opacity", [1.0, 0.0])
    if not isinstance(raw_opacity, (list, tuple)) \
            or len(raw_opacity) != 2:
        raise ValueError("opacity must be [start, end]")
    opacity = (num(raw_opacity[0], "opacity start",
                   0.0, 1.0),
               num(raw_opacity[1], "opacity end",
                   0.0, 1.0))
    bounds = emitter.get("bounds", "kill")
    if bounds not in _BOUNDS:
        raise ValueError("bounds %r" % (bounds,))
    restitution = num(emitter.get("restitution", 0.5),
                      "restitution", 0.0, 1.0)
    planned = burst + int(rate * duration) + 1
    if planned > PARTICLES_MAX_SPAWNED:
        raise ValueError("planned spawns %d over budget %d"
                         % (planned, PARTICLES_MAX_SPAWNED))

    stream = _SplitMix64(seed_used)
    dt = 1.0 / fps
    alive = []
    counts = {"spawned": 0, "died": 0, "killed": 0,
              "bounced": 0, "wrapped": 0}
    peak = 0
    carry = 0.0
    frames = []

    def spawn():
        heading = math.radians(
            angle + (stream.next() - 0.5) * spread)
        pace = speed[0] + stream.next() \
            * (speed[1] - speed[0])
        alive.append({
            "x": origin_x, "y": origin_y,
            "vx": math.cos(heading) * pace,
            "vy": math.sin(heading) * pace,
            "age": 0.0,
            "life": life[0] + stream.next()
            * (life[1] - life[0]),
            "size": size[0] + stream.next()
            * (size[1] - size[0])})
        counts["spawned"] += 1

    def step(particle):
        """Advance one particle; False when it leaves."""
        particle["age"] += dt
        if particle["age"] >= particle["life"]:
            counts["died"] += 1
            return False
        particle["vx"] += wind_x * dt
        particle["vy"] += (gravity + wind_y) * dt
        damp = max(0.0, 1.0 - drag * dt)
        particle["vx"] *= damp
        particle["vy"] *= damp
        particle["x"] += particle["vx"] * dt
        particle["y"] += particle["vy"] * dt
        if bounds == "kill" and not (
                0 <= particle["x"] <= width
                and 0 <= particle["y"] <= height):
            counts["killed"] += 1
            return False
        if bounds == "bounce":
            if particle["x"] < 0 \
                    or particle["x"] > width:
                particle["x"] = min(
                    max(particle["x"], 0.0), float(width))
                particle["vx"] = -particle["vx"] \
                    * restitution
                counts["bounced"] += 1
            if particle["y"] < 0 \
                    or particle["y"] > height:
                particle["y"] = min(
                    max(particle["y"], 0.0), float(height))
                particle["vy"] = -particle["vy"] \
                    * restitution
                counts["bounced"] += 1
        elif bounds == "wrap":
            nx = particle["x"] % width
            ny = particle["y"] % height
            if nx != particle["x"] \
                    or ny != particle["y"]:
                counts["wrapped"] += 1
            particle["x"], particle["y"] = nx, ny
        return True

    for frame in range(frames_n):
        if frame == 0:
            for _ in range(burst):
                spawn()
        else:
            carry += rate * dt
            while carry >= 1.0:
                carry -= 1.0
                spawn()
            alive = [p for p in alive if step(p)]
        peak = max(peak, len(alive))
        snapshot = []
        for particle in alive:
            frac = min(1.0,
                       particle["age"] / particle["life"])
            snapshot.append({
                "x": round(particle["x"], 2),
                "y": round(particle["y"], 2),
                "size": round(particle["size"], 2),
                "opacity": round(
                    opacity[0]
                    + (opacity[1] - opacity[0]) * frac, 4),
                "colour": _mix(colour_a, colour_b, frac),
                "age_frac": round(frac, 4)})
        frames.append({"frame": frame,
                       "t": round(frame * dt, 4),
                       "alive": len(snapshot),
                       "particles": snapshot})

    speeds = [(p["vx"] ** 2 + p["vy"] ** 2) ** 0.5
              for p in alive]
    xs = [q["x"] for f in frames for q in f["particles"]]
    ys = [q["y"] for f in frames for q in f["particles"]]
    frame_hashes = [
        hashlib.sha256(json.dumps(
            f["particles"], sort_keys=True).encode(
                "utf-8")).hexdigest()[:16]
        for f in frames]
    stats = {
        "spawned": counts["spawned"], "peak_alive": peak,
        "alive_end": len(alive), "died": counts["died"],
        "killed_out_of_bounds": counts["killed"],
        "bounced": counts["bounced"],
        "wrapped": counts["wrapped"],
        "frames": frames_n,
        "empty_frames": sum(1 for f in frames
                            if f["alive"] == 0),
        "distinct_frames": len(set(frame_hashes)),
        "mean_speed_end": round(
            sum(speeds) / len(speeds), 2) if speeds else 0.0,
        "coverage": {
            "x_min": round(min(xs), 2) if xs else None,
            "x_max": round(max(xs), 2) if xs else None,
            "y_min": round(min(ys), 2) if ys else None,
            "y_max": round(max(ys), 2) if ys else None},
        "seed_declared": seed_declared,
        "max_alive": max_alive}
    result = {"width": width, "height": height,
              "duration": duration, "fps": fps,
              "seed": seed_used,
              "emitter": {
                  "x": round(origin_x / width, 6),
                  "y": round(origin_y / height, 6),
                  "rate": rate, "burst": burst,
                  "speed": list(speed),
                  "angle_deg": angle,
                  "spread_deg": spread,
                  "life": list(life),
                  "size": list(size),
                  "gravity": gravity,
                  "wind": [wind_x, wind_y], "drag": drag,
                  "colour_start": _mix(colour_a, colour_a,
                                       0.0),
                  "colour_end": _mix(colour_b, colour_b,
                                     0.0),
                  "opacity": list(opacity),
                  "bounds": bounds,
                  "restitution": restitution},
              "frames": frames, "stats": stats}
    result["sha256"] = hashlib.sha256(json.dumps(
        result, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def particles_svg_text(canvas, emitter=None, duration=2.0,
                       fps=24, seed=1, max_alive=2000):
    """Last simulated frame as SVG circles."""
    req = particles_compile(canvas, emitter, duration,
                            fps, seed, max_alive)
    width, height = req["width"], req["height"]
    last = req["frames"][-1]
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d" viewBox="0 0 %d %d">'
             % (width, height, width, height),
             '<rect width="100%%" height="100%%" '
             'fill="#101018"/>',
             '<title>%s</title>' % _xml_escape(
                 "particles frame %d alive %d"
                 % (last["frame"], last["alive"]))]
    for q in last["particles"]:
        lines.append(
            '<circle cx="%.2f" cy="%.2f" r="%.2f" '
            'fill="%s" opacity="%.3f"/>'
            % (q["x"], q["y"], q["size"] / 2.0,
               q["colour"], q["opacity"]))
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def particles_png_bytes(canvas, emitter=None, duration=2.0,
                        fps=24, seed=1, max_alive=2000):
    """Contact sheet: 4 frame panels + measured stats."""
    from PIL import Image, ImageDraw
    req = particles_compile(canvas, emitter, duration,
                            fps, seed, max_alive)
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    picks = [0, len(req["frames"]) // 3,
             2 * len(req["frames"]) // 3,
             len(req["frames"]) - 1]
    for i, idx in enumerate(picks):
        frame = req["frames"][idx]
        ox, oy = 30 + i * 170, 40
        pw, ph = 150, 380
        sx, sy = pw / req["width"], ph / req["height"]
        draw.rectangle([ox, oy, ox + pw, oy + ph],
                       outline=(90, 90, 110))
        draw.ellipse([ox + 55, oy + 270, ox + 95, oy + 310],
                     fill=(242, 193, 78))
        draw.rectangle([ox, oy + 330, ox + pw, oy + ph],
                       fill=(38, 52, 44))
        for q in frame["particles"]:
            rgb = tuple(int(q["colour"][j:j + 2], 16)
                        for j in (1, 3, 5))
            x, y = ox + q["x"] * sx, oy + q["y"] * sy
            r = max(1.0, q["size"] * sx / 2.0)
            draw.ellipse([x - r, y - r, x + r, y + r],
                         fill=rgb)
        draw.text((ox, oy + ph + 8),
                  "f%d t=%.2f alive %d"
                  % (frame["frame"], frame["t"],
                     frame["alive"]),
                  fill=(200, 200, 215))
    st = req["stats"]
    rows = [
        "spawned %d  peak %d" % (st["spawned"],
                                  st["peak_alive"]),
        "alive end %d  died %d" % (st["alive_end"],
                                    st["died"]),
        "killed %d bounced %d" % (
            st["killed_out_of_bounds"], st["bounced"]),
        "frames %d distinct %d" % (st["frames"],
                                    st["distinct_frames"]),
        "empty frames %d" % st["empty_frames"],
        "mean speed end %.1f" % st["mean_speed_end"],
        "seed %d declared %s" % (req["seed"],
                                 st["seed_declared"]),
    ]
    for i, row in enumerate(rows):
        draw.text((730, 50 + i * 26), row,
                  fill=(200, 200, 215))
    draw.text((30, 505),
              "particles: peak %d sha %s"
              % (st["peak_alive"], req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(bundle):
    return {"emitter": bundle.get("emitter"),
            "duration": bundle.get("duration", 2.0),
            "fps": bundle.get("fps", 24),
            "seed": bundle.get("seed", 1),
            "max_alive": bundle.get("max_alive", 2000)}


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") \
        if isinstance(bundle, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("particles-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(bundle.get("licence") or "") \
        .strip().lower()
    if licence != "mit":
        add("particles-licence", "error",
            "licence %r is not the declared MIT"
            % (bundle.get("licence"),),
            "declare the model licence; the preset "
            "host stays outside")
    rendered = bundle.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = particles_compile(bundle.get("canvas"),
                                  **_compile_kwargs(bundle))
    except (ValueError, TypeError) as exc:
        add("particles-invalid-input", "error", str(exc),
            "declare emitter/duration inside budget",
            "simulated")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"spawned": st["spawned"],
                 "peak_alive": st["peak_alive"],
                 "alive_end": st["alive_end"],
                 "frames": st["frames"],
                 "distinct_frames": st["distinct_frames"],
                 "sha256": proof["sha256"]}
        if st["spawned"] == 0:
            add("particles-none-spawned", "error",
                "emitter spawned no particles",
                "raise rate or burst", "simulated")
        if st["peak_alive"] > st["max_alive"]:
            add("particles-peak-over-budget", "error",
                "peak alive %d over budget %d"
                % (st["peak_alive"], st["max_alive"]),
                "lower rate/life or raise max_alive",
                "bounded")
        if not st["seed_declared"]:
            add("particles-seed-undeclared", "warning",
                "no seed declared; default seed used",
                "declare a seed so frames reproduce",
                "deterministic")
        if st["empty_frames"] > st["frames"] // 2:
            add("particles-mostly-empty", "warning",
                "%d of %d frames are empty"
                % (st["empty_frames"], st["frames"]),
                "lengthen life or raise rate", "measured")
        if st["spawned"] and st["alive_end"] == 0:
            add("particles-none-alive-end", "warning",
                "no particles alive on the last frame",
                "check life/bounds against duration",
                "measured")
        if st["distinct_frames"] <= 1 and st["spawned"]:
            add("particles-static", "warning",
                "every frame is identical",
                "give particles speed or spread",
                "simulated")
        if complete:
            if rendered != proof:
                add("particles-rendered-mismatch", "error",
                    "rendered particles differ from "
                    "particles_compile output",
                    "ship particles_compile(...) verbatim",
                    "deterministic")
            else:
                verified = True
    status = bundle.get("status", "completed")
    if status not in PARTICLES_STATUSES:
        add("particles-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("particles-output-failed", "error",
            "particles marked failed",
            "re-run the simulation; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "particles-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "particles-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("particles bundle must be a dict")
    out = {"film": bundle.get("film"),
           "licence": bundle.get("licence"),
           "canvas": bundle.get("canvas")}
    out.update(_compile_kwargs(bundle))
    out.update({"rendered": bundle.get("rendered"),
                "status": bundle.get("status", "completed"),
                "accepted": bundle.get("accepted") or []})
    return out


def _counts(findings):
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return errors, warnings


def particles_plan(bundle):
    """Plan the particle-sim gate. ``bundle`` is {"film":
    {"name"}, "licence", "canvas", "emitter",
    "duration", "fps", "seed", "max_alive",
    "rendered": <particles_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors, warnings = _counts(findings)
    normalised.update({
        "kind": "particles", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "particles_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "particles_verified": verified,
        "facts": facts})
    return normalised


def particles_check(plan):
    """Validate a :func:`particles_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "particles":
        raise ValueError("not a particles_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "particles_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "particles_verified": verified,
            "facts": facts,
            "coverage": particles_coverage()}


def particles_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(particles_check, particles_text,
                        plan)


def particles_text(plan):
    """One-line summary + one line per finding."""
    result = particles_check(plan)
    lines = ["particles: %d error(s), %d warning(s), "
             "particles_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["particles_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def particles_coverage():
    """The six particle guarantees, all enforced, plus
    honest pipeline coverage: the simulation and its
    measures run here and render PNG+SVG; presets/host
    stay outside."""
    return {"total": len(PARTICLES_GUARANTEES),
            "enforced": len(PARTICLES_GUARANTEES),
            "guarantees": [g[0]
                           for g in PARTICLES_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence"},
                {"stage": "deterministic",
                 "status": "covered",
                 "note": "splitmix64 seed, frame hashes"},
                {"stage": "simulated", "status": "covered",
                 "note": "gravity/wind/drag/life/ramps"},
                {"stage": "bounded", "status": "covered",
                 "note": "kill/bounce/wrap counted, "
                         "peak budget"},
                {"stage": "measured", "status": "covered",
                 "note": "spawned/peak/empty/distinct"},
                {"stage": "rendered", "status": "covered",
                 "note": "PNG sheet + SVG last frame"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, canvas, ...}
    فيُحاكى هنا (mode: "measure")؛ بلا مخرج وبلا
    لوحة تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("particles needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("canvas"):
            raise ValueError(
                "particles needs rendered, or canvas")
        bundle["rendered"] = particles_compile(
            bundle["canvas"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = particles_report(particles_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة محاكاة الجسيمات الحتمية: باعث ببذرة "
        "splitmix64 داخل الكود (معدل ودفعة وسرعة "
        "وزاوية وانتشار وعمر وحجم ومنحدرا لون "
        "وعتامة) يُحاكى بخطوة ثابتة تحت جاذبية "
        "وريح ومقاومة وحدود kill/bounce/wrap/none "
        "تُعدّ، وذروة الأحياء تُقاس مقابل ميزانية "
        "والإطارات الفارغة والمتميزة تُهشَّم، ورسم "
        "PNG وSVG لآخر إطار — تحكم على المؤثر قبل "
        "الشحن",
        "film{name}, licence, canvas{width,height}, "
        "emitter?, duration?, fps?, seed?, "
        "max_alive?, rendered? | canvas, accepted?"),
}
