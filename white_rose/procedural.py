"""عدّة تحريك إجرائي (motion.procedural): تخفيف وتويين ونابض وتوجيه وسرب ونظام-L.

إعادة تنفيذ أصلية بالمكتبة القياسية فقط، من دراسة أفكار
كتاب *The Nature of Code* لدانيل شيفمان (natureofcode.com،
قراءة جزئية موثّقة في ملف القواعد؛ رخصة الكتاب
CC BY-NC-SA — قواعد وأفكار فقط بكلماتنا، لا نص ولا كود
منسوخ، والاستعمال التجاري للنص الأصلي غير مسموح) ومن
معادلات التخفيف الكلاسيكية لروبرت بنر (BSD، ©2001 Robert
Penner — الصيغ رياضيات قياسية أعيدت كتابتها هنا بصيغة
مُطبَّعة t∈[0,1])، وسلوكيات التوجيه والسرب لكريغ رينولدز
كما تُدرَّس عادة (أفكار خوارزمية عامة).

الفرق عن القدرات القريبة (تحقّق 2026-12-12، مجموعة motion
فيها 12 قدرة): ``film.particles`` بوابة محاكاة جسيمات
باعثة، و``film.manimscene`` توليد كود مشهد رياضي،
و``motion.craft`` قوس/parallax/ضغط-تمدد، و``motion.track``
عينات مسار بمفاتيح. لا واحدة تقدّم مكتبة تخفيف بنر كاملة
+ خط تويين بمسارات وحلقات + فيزياء نابض + توجيه
(seek/flee/arrive/wander) + سرب boids + مولّد نظام-L
بسلحفاة، في محاكاة حتمية ببذرة تخرج حالات إطارات JSON.
هذه الوحدة هي تلك العدّة، وتُبنى فوقها المشاهد لا تُكرَّر.

كل شيء حتمي: نفس البذرة والمدخلات = نفس الإطارات بايتًا.
لا ساعة حائط ولا عشوائية غير مبذورة ولا مكتبات خارجية.
"""

import hashlib
import json
import math
import random

CAPABILITY = "motion.procedural"

MAX_BOIDS = 500
MAX_FRAMES = 3600
MAX_LSYSTEM_LEN = 200000
LOOP_MODES = ("once", "loop", "pingpong")


def _num(v, name):
    if isinstance(v, bool) or not isinstance(v, (int, float)) \
            or not math.isfinite(v):
        raise ValueError("procedural: %s must be a finite number" % name)
    return float(v)


def _vec(v, name):
    if not isinstance(v, (list, tuple)) or len(v) != 2:
        raise ValueError("procedural: %s must be [x, y]" % name)
    return (_num(v[0], name + ".x"), _num(v[1], name + ".y"))


def _clamp01(t):
    return min(1.0, max(0.0, float(t)))


def _r6(x):
    return round(float(x), 6)


# ---------------------------------------------------------------------------
# 1) مكتبة التخفيف (مجموعة بنر، t مُطبَّعة في [0,1])
# ---------------------------------------------------------------------------

def _bounce_out(t):
    n1, d1 = 7.5625, 2.75
    if t < 1.0 / d1:
        return n1 * t * t
    if t < 2.0 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    if t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    t -= 2.625 / d1
    return n1 * t * t + 0.984375


def _make_easings():
    e = {"linear": lambda t: t}
    families = {
        "quad": lambda t: t * t,
        "cubic": lambda t: t ** 3,
        "quart": lambda t: t ** 4,
        "quint": lambda t: t ** 5,
        "sine": lambda t: 1.0 - math.cos(t * math.pi / 2.0),
        "expo": lambda t: 0.0 if t == 0.0 else 2.0 ** (10.0 * t - 10.0),
        "circ": lambda t: 1.0 - math.sqrt(max(0.0, 1.0 - t * t)),
        "back": lambda t: 2.70158 * t ** 3 - 1.70158 * t * t,
        "elastic": lambda t: (
            0.0 if t == 0.0 else
            -(2.0 ** (10.0 * t - 10.0))
            * math.sin((10.0 * t - 10.75) * (2.0 * math.pi / 3.0))),
        "bounce": lambda t: 1.0 - _bounce_out(1.0 - t),
    }
    for name, f_in in families.items():
        e[name + "_in"] = f_in
        e[name + "_out"] = (lambda f: lambda t: 1.0 - f(1.0 - t))(f_in)
        e[name + "_in_out"] = (lambda f: lambda t: (
            f(2.0 * t) / 2.0 if t < 0.5
            else 1.0 - f(2.0 - 2.0 * t) / 2.0))(f_in)
    # bounce_out بصيغته المباشرة أدقّ عند الأطراف من قلب bounce_in
    e["bounce_out"] = _bounce_out
    e["bounce_in_out"] = lambda t: (
        (1.0 - _bounce_out(1.0 - 2.0 * t)) / 2.0 if t < 0.5
        else (1.0 + _bounce_out(2.0 * t - 1.0)) / 2.0)
    return e


EASINGS = _make_easings()
EASING_NAMES = tuple(sorted(EASINGS))


def ease(name, t):
    """قيمة التخفيف عند t (تُقيَّد إلى [0,1]؛ الطرفان exact 0/1)."""
    if name not in EASINGS:
        raise ValueError("procedural: unknown easing %r" % (name,))
    t = _clamp01(_num(t, "t"))
    if t == 0.0:
        return 0.0
    if t == 1.0:
        return 1.0
    return EASINGS[name](t)


def tween_value(start, end, t, easing="linear"):
    """استيفاء بين قيمتين بتخفيف مسمّى."""
    a, b = _num(start, "start"), _num(end, "end")
    return a + (b - a) * ease(easing, t)


# ---------------------------------------------------------------------------
# 2) خط زمني للتويين: مسارات ومفاتيح وأنماط حلقة
# ---------------------------------------------------------------------------

def _loop_time(t, duration, loop):
    if loop not in LOOP_MODES:
        raise ValueError("procedural: loop must be one of %s" % (LOOP_MODES,))
    if duration <= 0:
        raise ValueError("procedural: duration must be > 0")
    t = max(0.0, float(t))
    if loop == "once":
        return min(t, duration)
    if loop == "loop":
        return t % duration
    phase = t % (2.0 * duration)
    return phase if phase <= duration else 2.0 * duration - phase


def _track_keys(track):
    if not isinstance(track, dict) or "name" not in track \
            or "keys" not in track:
        raise ValueError("procedural: track needs {name, keys}")
    keys = []
    for k in track["keys"]:
        if not isinstance(k, (list, tuple)) or len(k) not in (2, 3):
            raise ValueError("procedural: key must be [t, value, easing?]")
        easing = k[2] if len(k) == 3 else "linear"
        if easing not in EASINGS:
            raise ValueError("procedural: unknown easing %r" % (easing,))
        keys.append((_num(k[0], "key.t"), _num(k[1], "key.value"), easing))
    if not keys:
        raise ValueError("procedural: track %r has no keys" % track["name"])
    keys.sort(key=lambda k: k[0])
    for a, b in zip(keys, keys[1:]):
        if b[0] <= a[0]:
            raise ValueError("procedural: key times must strictly increase")
    return str(track["name"]), keys


def timeline_sample(tracks, t, duration, loop="once"):
    """قيم كل المسارات عند زمن t: {name: value}.

    تخفيف المفتاح يحكم المقطع الذي يبدأ عنده. قبل أول مفتاح
    وبعد آخر مفتاح تُثبَّت القيمة (hold) — لا استقراء صامت.
    """
    duration = _num(duration, "duration")
    tt = _loop_time(_num(t, "t"), duration, loop)
    out = {}
    for track in tracks:
        name, keys = _track_keys(track)
        if tt <= keys[0][0]:
            out[name] = keys[0][1]
        elif tt >= keys[-1][0]:
            out[name] = keys[-1][1]
        else:
            for (t0, v0, ez), (t1, v1, _) in zip(keys, keys[1:]):
                if t0 <= tt <= t1:
                    out[name] = tween_value(v0, v1, (tt - t0) / (t1 - t0), ez)
                    break
    return out


def timeline_frames(tracks, duration, fps=30, loop="once", cycles=1):
    """عيّنات الخط الزمني إطارًا إطارًا: [{t, values}, ...]."""
    duration = _num(duration, "duration")
    if duration <= 0 or int(fps) <= 0 or int(cycles) <= 0:
        raise ValueError("procedural: duration/fps/cycles must be > 0")
    total = duration * int(cycles)
    n = int(round(total * int(fps))) + 1
    if n > MAX_FRAMES:
        raise ValueError("procedural: too many frames (%d > %d)"
                         % (n, MAX_FRAMES))
    return [{"t": _r6(i / int(fps)),
             "values": {k: _r6(v) for k, v in
                        timeline_sample(tracks, i / int(fps),
                                        duration, loop).items()}}
            for i in range(n)]


# ---------------------------------------------------------------------------
# 3) فيزياء النابض (هوك + تخميد، تكامل شبه ضمني بخطوة ثابتة)
# ---------------------------------------------------------------------------

def spring_damping_ratio(stiffness, damping, mass=1.0):
    """نسبة التخميد ζ: <1 يتجاوز ويتذبذب، =1 حرج، >1 بطيء بلا تجاوز."""
    k, c, m = (_num(stiffness, "stiffness"), _num(damping, "damping"),
               _num(mass, "mass"))
    if k <= 0 or m <= 0 or c < 0:
        raise ValueError("procedural: stiffness/mass > 0, damping >= 0")
    return c / (2.0 * math.sqrt(k * m))


def spring_step(value, velocity, target, stiffness, damping,
                mass=1.0, dt=1.0 / 60.0):
    """خطوة نابض واحدة: (value, velocity) جديدتان. F=-k(x-target)-c·v."""
    x, v, tgt = _num(value, "value"), _num(velocity, "velocity"), \
        _num(target, "target")
    k, c, m, dt = (_num(stiffness, "stiffness"), _num(damping, "damping"),
                   _num(mass, "mass"), _num(dt, "dt"))
    if k <= 0 or m <= 0 or c < 0 or dt <= 0:
        raise ValueError("procedural: stiffness/mass/dt > 0, damping >= 0")
    accel = (-k * (x - tgt) - c * v) / m
    v = v + accel * dt
    x = x + v * dt
    return x, v


def spring_simulate(start, target, stiffness=120.0, damping=14.0,
                    mass=1.0, fps=60, duration=2.0, velocity=0.0):
    """مسار نابض كامل مع قياس: تجاوز أقصى وزمن استقرار."""
    fps, duration = int(fps), _num(duration, "duration")
    if fps <= 0 or duration <= 0:
        raise ValueError("procedural: fps/duration must be > 0")
    n = int(round(duration * fps)) + 1
    if n > MAX_FRAMES:
        raise ValueError("procedural: too many frames")
    x, v = _num(start, "start"), _num(velocity, "velocity")
    tgt = _num(target, "target")
    frames, overshoot, settle_t = [], 0.0, None
    span = abs(tgt - x) or 1.0
    for i in range(n):
        t = i / fps
        frames.append({"t": _r6(t), "value": _r6(x), "velocity": _r6(v)})
        if (tgt - x) * (1 if tgt >= _num(start, "start") else -1) < 0:
            overshoot = max(overshoot, abs(x - tgt) / span)
        if settle_t is None and i > 0 and abs(x - tgt) <= 0.001 * span \
                and abs(v) <= 0.001 * span * fps:
            settle_t = _r6(t)
        x, v = spring_step(x, v, tgt, stiffness, damping, mass, 1.0 / fps)
    return {"frames": frames,
            "damping_ratio": _r6(spring_damping_ratio(stiffness, damping,
                                                      mass)),
            "overshoot_fraction": _r6(overshoot),
            "settle_t": settle_t,
            "final": frames[-1]["value"]}


# ---------------------------------------------------------------------------
# 4) سلوكيات التوجيه (رينولدز): steer = desired - velocity، مقيّدة
# ---------------------------------------------------------------------------

def _limit(vec, max_mag):
    mag = math.hypot(*vec)
    if mag > max_mag and mag > 0:
        s = max_mag / mag
        return (vec[0] * s, vec[1] * s)
    return vec


def _steer_toward(desired, velocity, max_force):
    return _limit((desired[0] - velocity[0], desired[1] - velocity[1]),
                  max_force)


def seek(pos, vel, target, max_speed, max_force):
    """توجيه نحو هدف بسرعة قصوى ثابتة (يتجاوز الهدف عادة)."""
    p, v, tgt = _vec(pos, "pos"), _vec(vel, "vel"), _vec(target, "target")
    ms, mf = _num(max_speed, "max_speed"), _num(max_force, "max_force")
    d = (tgt[0] - p[0], tgt[1] - p[1])
    mag = math.hypot(*d)
    if mag == 0:
        return (0.0, 0.0)
    desired = (d[0] / mag * ms, d[1] / mag * ms)
    return _steer_toward(desired, v, mf)


def flee(pos, vel, threat, max_speed, max_force, panic_radius=None):
    """توجيه بعيدًا عن تهديد؛ داخل نصف قطر الذعر فقط إن حُدّد."""
    p, v, th = _vec(pos, "pos"), _vec(vel, "vel"), _vec(threat, "threat")
    ms, mf = _num(max_speed, "max_speed"), _num(max_force, "max_force")
    d = (p[0] - th[0], p[1] - th[1])
    mag = math.hypot(*d)
    if mag == 0 or (panic_radius is not None
                    and mag > _num(panic_radius, "panic_radius")):
        return (0.0, 0.0)
    desired = (d[0] / mag * ms, d[1] / mag * ms)
    return _steer_toward(desired, v, mf)


def arrive(pos, vel, target, max_speed, max_force, slow_radius):
    """seek يتباطأ خطيًا داخل نصف قطر الإبطاء حتى يقف عند الهدف."""
    p, v, tgt = _vec(pos, "pos"), _vec(vel, "vel"), _vec(target, "target")
    ms, mf = _num(max_speed, "max_speed"), _num(max_force, "max_force")
    sr = _num(slow_radius, "slow_radius")
    if sr <= 0:
        raise ValueError("procedural: slow_radius must be > 0")
    d = (tgt[0] - p[0], tgt[1] - p[1])
    dist = math.hypot(*d)
    if dist == 0:
        return _steer_toward((0.0, 0.0), v, mf)
    speed = ms * min(1.0, dist / sr)
    desired = (d[0] / dist * speed, d[1] / dist * speed)
    return _steer_toward(desired, v, mf)


def wander(pos, vel, wander_angle, max_speed, max_force,
           circle_distance=40.0, circle_radius=20.0):
    """تجوّل: هدف على دائرة أمام الوكيل بزاوية تتغير عشوائيًا مبذورًا.

    الزاوية حالة يحملها المستدعي ويحدّثها ببذرته؛ هنا لا عشوائية
    خفية — نفس الزاوية تعطي نفس التوجيه دائمًا.
    """
    p, v = _vec(pos, "pos"), _vec(vel, "vel")
    ms, mf = _num(max_speed, "max_speed"), _num(max_force, "max_force")
    ang = _num(wander_angle, "wander_angle")
    heading = math.atan2(v[1], v[0]) if math.hypot(*v) > 0 else 0.0
    centre = (p[0] + math.cos(heading) * circle_distance,
              p[1] + math.sin(heading) * circle_distance)
    target = (centre[0] + math.cos(heading + ang) * circle_radius,
              centre[1] + math.sin(heading + ang) * circle_radius)
    return seek(p, v, target, ms, mf)


def agent_step(pos, vel, steer, max_speed, dt=1.0):
    """تكامل وكيل خطوة: سرعة += توجيه·dt (مقيّدة)، موضع += سرعة·dt."""
    p, v, s = _vec(pos, "pos"), _vec(vel, "vel"), _vec(steer, "steer")
    dt = _num(dt, "dt")
    v = _limit((v[0] + s[0] * dt, v[1] + s[1] * dt),
               _num(max_speed, "max_speed"))
    return (p[0] + v[0] * dt, p[1] + v[1] * dt), v


# ---------------------------------------------------------------------------
# 5) السرب (boids): انفصال + محاذاة + تماسك، إدراك محلي فقط
# ---------------------------------------------------------------------------

def flock_forces(boids, perception=50.0, separation_radius=25.0,
                 weights=(1.5, 1.0, 1.0), max_speed=3.0, max_force=0.2):
    """قوة توجيه لكل boid من جيرانه داخل نصف قطر الإدراك فقط.

    boids: [{pos:[x,y], vel:[x,y]}]. الأوزان (انفصال، محاذاة، تماسك).
    O(n²) صراحة — للسرب الكبير يلزم تقسيم مكاني (حدّ معلن).
    """
    perc = _num(perception, "perception")
    sep_r = _num(separation_radius, "separation_radius")
    if perc <= 0 or sep_r <= 0:
        raise ValueError("procedural: radii must be > 0")
    if len(boids) > MAX_BOIDS:
        raise ValueError("procedural: too many boids (%d > %d)"
                         % (len(boids), MAX_BOIDS))
    w_sep, w_ali, w_coh = (_num(weights[0], "w_sep"),
                           _num(weights[1], "w_ali"),
                           _num(weights[2], "w_coh"))
    pts = [(_vec(b["pos"], "pos"), _vec(b["vel"], "vel")) for b in boids]
    forces = []
    for i, (p, v) in enumerate(pts):
        sep = ali = coh = (0.0, 0.0)
        n_ali = n_coh = 0
        for j, (q, u) in enumerate(pts):
            if i == j:
                continue
            d = (p[0] - q[0], p[1] - q[1])
            dist = math.hypot(*d)
            if dist == 0 or dist > perc:
                continue
            if dist < sep_r:
                sep = (sep[0] + d[0] / (dist * dist),
                       sep[1] + d[1] / (dist * dist))
            ali = (ali[0] + u[0], ali[1] + u[1])
            n_ali += 1
            coh = (coh[0] + q[0], coh[1] + q[1])
            n_coh += 1
        total = (0.0, 0.0)
        if math.hypot(*sep) > 0:
            m = math.hypot(*sep)
            desired = (sep[0] / m * max_speed, sep[1] / m * max_speed)
            s = _steer_toward(desired, v, max_force)
            total = (total[0] + s[0] * w_sep, total[1] + s[1] * w_sep)
        if n_ali:
            avg = (ali[0] / n_ali, ali[1] / n_ali)
            m = math.hypot(*avg)
            if m > 0:
                desired = (avg[0] / m * max_speed, avg[1] / m * max_speed)
                s = _steer_toward(desired, v, max_force)
                total = (total[0] + s[0] * w_ali, total[1] + s[1] * w_ali)
        if n_coh:
            centre = (coh[0] / n_coh, coh[1] / n_coh)
            s = seek(p, v, centre, max_speed, max_force)
            total = (total[0] + s[0] * w_coh, total[1] + s[1] * w_coh)
        forces.append(total)
    return forces


def flock_simulate(seed=1, count=24, steps=90, width=640.0, height=360.0,
                   perception=55.0, separation_radius=26.0,
                   weights=(1.5, 1.0, 1.0), max_speed=3.2,
                   max_force=0.25):
    """سرب مبذور حتمي داخل لوحة بحدود التفافية (wrap)."""
    if not (1 <= int(count) <= MAX_BOIDS) or not (1 <= int(steps)
                                                    <= MAX_FRAMES):
        raise ValueError("procedural: count/steps out of range")
    rng = random.Random(int(seed))
    boids = []
    for _ in range(int(count)):
        ang = rng.uniform(0, 2 * math.pi)
        speed = rng.uniform(0.5, 1.0) * max_speed
        boids.append({"pos": [rng.uniform(0, width), rng.uniform(0, height)],
                      "vel": [math.cos(ang) * speed,
                              math.sin(ang) * speed]})
    frames = []
    for step in range(int(steps) + 1):
        frames.append({"step": step,
                       "boids": [{"pos": [_r6(b["pos"][0]),
                                          _r6(b["pos"][1])],
                                  "vel": [_r6(b["vel"][0]),
                                          _r6(b["vel"][1])]}
                                 for b in boids]})
        forces = flock_forces(boids, perception, separation_radius,
                              weights, max_speed, max_force)
        for b, f in zip(boids, forces):
            pos, vel = agent_step(b["pos"], b["vel"], f, max_speed)
            b["pos"] = [pos[0] % width, pos[1] % height]
            b["vel"] = list(vel)
    return {"seed": int(seed), "count": int(count),
            "width": width, "height": height, "frames": frames}


# ---------------------------------------------------------------------------
# 6) نظام-L: إعادة كتابة متوازية + سلحفاة
# ---------------------------------------------------------------------------

def lsystem_expand(axiom, rules, generations, max_len=MAX_LSYSTEM_LEN):
    """توسيع نظام-L: كل رمز يُستبدل في آن واحد كل جيل.

    rules: {رمز: سلسلة}. رمز بلا قاعدة يبقى كما هو. حارس طول
    يمنع الانفجار الأسي الصامت.
    """
    if not isinstance(axiom, str) or not axiom:
        raise ValueError("procedural: axiom must be a non-empty string")
    if not isinstance(rules, dict) or not rules:
        raise ValueError("procedural: rules must be a non-empty dict")
    for k, v in rules.items():
        if not isinstance(k, str) or len(k) != 1 or not isinstance(v, str):
            raise ValueError("procedural: rules map single chars to strings")
    if not (0 <= int(generations) <= 30):
        raise ValueError("procedural: generations 0..30")
    current = axiom
    for _ in range(int(generations)):
        current = "".join(rules.get(ch, ch) for ch in current)
        if len(current) > max_len:
            raise ValueError("procedural: L-system sentence exceeds %d chars"
                             % max_len)
    return current


def lsystem_turtle(sentence, step=10.0, angle_deg=25.0,
                   start=(0.0, 0.0), heading_deg=-90.0):
    """تفسير سلحفاة: F ارسم، G تحرّك، +/− لفّ، [ ] ادفع/اسحب الحالة.

    يعيد مقاطع [[x1,y1,x2,y2], ...]. قوس إغلاق بلا فتح خطأ صريح.
    """
    step, ang = _num(step, "step"), math.radians(_num(angle_deg, "angle"))
    x, y = _vec(start, "start")
    heading = math.radians(_num(heading_deg, "heading"))
    stack, segments = [], []
    for ch in sentence:
        if ch in "FG":
            nx, ny = x + math.cos(heading) * step, \
                y + math.sin(heading) * step
            if ch == "F":
                segments.append([_r6(x), _r6(y), _r6(nx), _r6(ny)])
            x, y = nx, ny
        elif ch == "+":
            heading += ang
        elif ch == "-":
            heading -= ang
        elif ch == "[":
            stack.append((x, y, heading))
        elif ch == "]":
            if not stack:
                raise ValueError("procedural: unbalanced ']' in L-system")
            x, y, heading = stack.pop()
    if stack:
        raise ValueError("procedural: unbalanced '[' in L-system")
    return segments


# ---------------------------------------------------------------------------
# 7) محاكاة موحّدة حتمية -> حالات إطارات JSON + بصمة
# ---------------------------------------------------------------------------

def procedural_plan(spec=None):
    """تحقق من مواصفة محاكاة ووصفها قبل التشغيل (ok/errors/summary)."""
    spec = dict(spec or {})
    errors = []
    seed = spec.get("seed", 1)
    frames = spec.get("frames", 90)
    boids = spec.get("boids", 24)
    if not isinstance(seed, int) or isinstance(seed, bool):
        errors.append("seed must be an int")
    if not isinstance(frames, int) or not (1 <= frames <= MAX_FRAMES):
        errors.append("frames must be 1..%d" % MAX_FRAMES)
    if not isinstance(boids, int) or not (1 <= boids <= MAX_BOIDS):
        errors.append("boids must be 1..%d" % MAX_BOIDS)
    for track in spec.get("tracks", []):
        try:
            _track_keys(track)
        except ValueError as exc:
            errors.append(str(exc))
    ls = spec.get("lsystem")
    if ls is not None:
        try:
            lsystem_expand(ls.get("axiom", ""), ls.get("rules", {}),
                           ls.get("generations", 0))
        except (ValueError, AttributeError) as exc:
            errors.append(str(exc))
    return {"ok": not errors, "errors": errors,
            "capability": CAPABILITY,
            "summary": {"seed": seed, "frames": frames, "boids": boids,
                        "tracks": len(spec.get("tracks", [])),
                        "has_lsystem": ls is not None,
                        "easings": len(EASINGS)}}


def procedural_simulate(spec=None):
    """مشهد إجرائي واحد: سرب + نابض + مسارات تويين + شجرة نظام-L.

    يعيد dict قابلًا لـJSON فيه إطارات وحالات وبصمة sha256؛
    نفس المواصفة تعطي نفس البصمة دائمًا.
    """
    spec = dict(spec or {})
    plan = procedural_plan(spec)
    if not plan["ok"]:
        raise ValueError("procedural: invalid spec: %s"
                         % "; ".join(plan["errors"]))
    frames_n = spec.get("frames", 90)
    fps = int(spec.get("fps", 30))
    width = _num(spec.get("width", 640.0), "width")
    height = _num(spec.get("height", 360.0), "height")
    flock = flock_simulate(seed=spec.get("seed", 1),
                           count=spec.get("boids", 24), steps=frames_n,
                           width=width, height=height)
    spring = spring_simulate(
        start=spec.get("spring_start", 0.0),
        target=spec.get("spring_target", 1.0),
        stiffness=spec.get("spring_stiffness", 120.0),
        damping=spec.get("spring_damping", 14.0),
        fps=fps, duration=frames_n / fps)
    tracks = spec.get("tracks") or [
        {"name": "reveal", "keys": [[0, 0.0, "cubic_out"],
                                    [frames_n / fps, 1.0]]}]
    ls = spec.get("lsystem") or {
        "axiom": "F", "rules": {"F": "FF+[+F-F-F]-[-F+F+F]"},
        "generations": 3}
    sentence = lsystem_expand(ls["axiom"], ls["rules"], ls["generations"])
    segments = lsystem_turtle(sentence, step=ls.get("step", 6.0),
                              angle_deg=ls.get("angle_deg", 25.0),
                              start=ls.get("start", [width - 90.0, height]),
                              heading_deg=ls.get("heading_deg", -90.0))
    frames = []
    for i in range(frames_n + 1):
        t = i / fps
        frames.append({
            "t": _r6(t),
            "boids": flock["frames"][i]["boids"],
            "spring": spring["frames"][min(i, len(spring["frames"]) - 1)]
                      ["value"],
            "tracks": {k: _r6(v) for k, v in
                       timeline_sample(tracks, t, frames_n / fps,
                                       spec.get("loop", "once")).items()},
        })
    result = {"capability": CAPABILITY, "seed": spec.get("seed", 1),
              "fps": fps, "width": width, "height": height,
              "frames": frames,
              "spring": {k: spring[k] for k in
                         ("damping_ratio", "overshoot_fraction",
                          "settle_t", "final")},
              "lsystem": {"sentence_len": len(sentence),
                          "segments": segments}}
    blob = json.dumps(result, sort_keys=True, separators=(",", ":"))
    result["fingerprint"] = hashlib.sha256(blob.encode()).hexdigest()
    return result


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("procedural needs a dict payload")
    spec = payload.get("spec", payload)
    return {"capability": "motion.procedural",
            "plan": procedural_plan(spec),
            "simulation": procedural_simulate(spec)}


HANDLERS = {"motion.procedural": _handler}
INFO = {"motion.procedural": (
    "عدّة تحريك إجرائي حتمية ببذرة: مكتبة تخفيف بنر كاملة (31 دالة) وخط تويين بمسارات ومفاتيح وحلقات once/loop/pingpong وفيزياء نابض بنسبة تخميد وتجاوز واستقرار مقيسين وسلوكيات توجيه seek/flee/arrive/wander وسرب boids بانفصال ومحاذاة وتماسك ومولّد نظام-L بسلحفاة، تخرج حالات إطارات JSON ببصمة (procedural easing penner tween spring steering boids flocking l-system)",
    "spec{seed?, frames?, fps?, boids?, width?, height?, tracks?, lsystem?, spring_*?, loop?}")}
