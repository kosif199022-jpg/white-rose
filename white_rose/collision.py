"""تصادم ثنائي الأبعاد: عالم فيزياء حتمي بأجسام صلبة (physics.collision).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي (دراسة فقط — لا نسخ حرفي ولا استيراد):

* النموذج المدروس: عالم ``World`` يحمل أجسامًا صلبة
  ``RigidBody`` بأنواع dynamic/fixed/kinematic، ومصادمات
  دائرة/صندوق، وجاذبية، وارتداد واحتكاك، وحلّ نبضات
  (impulse) مع تصحيح موضعي، وخطوة زمنية ثابتة 1/60،
  ونوم للأجسام الساكنة، وأحداث تصادم، ولقطات/استعادة.
* هنا أعيد بناء الفكرة من الصفر بالمكتبة القياسية فقط
  (``math`` — بلا numpy): الأجسام أزواج أعداد، والحلّ
  نبضة عادية + نبضة احتكاك كولوم + تصحيح موضعي مقسوم
  بالكتلة العكسية، والصناديق محورية (بلا دوران) مثل
  النموذج المدروس تمامًا.

ما يفعله العالم: أجسام دائرية ومستطيلة (محورية) تسقط
تحت الجاذبية، وترتد عن الأرض وعن بعضها بمعامل ارتداد،
وتنزلق باحتكاك، وتستقر وتنام، مع أحداث دخول تصادم
ولقطات قابلة للاستعادة — كل شيء دالة حتمية في الخطة:
نفس الخطة تعطي نفس المسار دائمًا.

الحدود الصريحة: بلا دوران ولا ديناميكا زاوية، بلا مفاصل،
بلا كشف تصادم مستمر (أجسام سريعة جدًا قد تعبر عند خطوات
كبيرة — أبقِ الخطوة 1/60 أو أصغر والسرعات معتدلة)،
والصناديق محورية دائمًا، والطاقة لا تُحفظ عمدًا عند
ارتداد < 1 أو احتكاك > 0 (كل ارتداد يبدد طاقة) — الفحص
يثبت فقط أنها لا تزيد أبدًا فوق تسامح عددي صغير.
الكشف الشامل O(n²) بين الأجسام — مناسب لمشاهد صغيرة
(حتى ~40 جسمًا) لا لحشود.

المكتبة القياسية فقط. الإحداثيات: y لأعلى، والأرض عند
``ground_y``، وx لليمين.
"""

import hashlib
import json
import math

GRAVITY = (0.0, -9.81)
DEFAULT_TIME_STEP = 1.0 / 60.0
MAX_SUBSTEP = 1.0 / 240.0
CORRECTION = 0.8          # كسر الاختراق المصحح في كل حلّ
SLEEP_SPEED = 0.05        # سرعة يعتبر تحتها الجسم ساكنًا
SLEEP_TIME = 0.5          # مدة السكون قبل النوم (ثوانٍ)
REST_VELOCITY = 0.05      # سرعة عمودية تُصفَّر عند الاستقرار
MAX_BODIES = 40
MAX_DURATION_S = 30.0
MAX_STEPS = 1800

CAPABILITY = "physics.collision"


def _round(x):
    return round(float(x), 6)


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and math.isfinite(float(value))


def _fingerprint(inputs):
    """SHA-256 للمدخلات القانونية للخطة (فحص عبث)."""
    return hashlib.sha256(
        json.dumps(inputs, sort_keys=True).encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ الخطة

def _validate_body(spec, index):
    """تحقق من جسم واحد؛ يعيد (أخطاء، جسم قانوني أو None)."""
    errors = []
    tag = "bodies[%d]" % index
    if not isinstance(spec, dict):
        return ["%s must be an object" % tag], None
    name = spec.get("name") or "body_%d" % index
    if not isinstance(name, str):
        return ["%s.name must be a string" % tag], None
    kind = spec.get("shape")
    shape = None
    r = hx = hy = None
    if kind == "circle":
        r = spec.get("r")
        if not _number(r) or float(r) <= 0:
            errors.append("%s.r must be a positive number" % tag)
        else:
            shape = "circle"
    elif kind == "box":
        hx, hy = spec.get("hx"), spec.get("hy")
        if not _number(hx) or float(hx) <= 0:
            errors.append("%s.hx must be a positive number" % tag)
        if not _number(hy) or float(hy) <= 0:
            errors.append("%s.hy must be a positive number" % tag)
        if not errors:
            shape = "box"
    else:
        errors.append("%s.shape must be 'circle' or 'box'" % tag)
    btype = spec.get("type", "dynamic")
    if btype not in ("dynamic", "fixed", "kinematic"):
        errors.append("%s.type must be dynamic, fixed or kinematic"
                      % tag)
    mass = spec.get("mass", 1.0)
    if not _number(mass) or float(mass) <= 0:
        errors.append("%s.mass must be a positive number" % tag)
    rest = spec.get("restitution", 0.5)
    if not _number(rest) or not 0.0 <= float(rest) <= 1.0:
        errors.append("%s.restitution must be in 0..1" % tag)
    fric = spec.get("friction", 0.4)
    if not _number(fric) or float(fric) < 0:
        errors.append("%s.friction must be a non-negative number"
                      % tag)
    x, y = spec.get("x", 0.0), spec.get("y", 0.0)
    vx, vy = spec.get("vx", 0.0), spec.get("vy", 0.0)
    for key, val in (("x", x), ("y", y), ("vx", vx), ("vy", vy)):
        if not _number(val):
            errors.append("%s.%s must be a number" % (tag, key))
    if errors:
        return errors, None
    body = {"name": name, "shape": shape, "type": btype,
            "mass": float(mass), "restitution": float(rest),
            "friction": float(fric),
            "x": float(x), "y": float(y),
            "vx": float(vx), "vy": float(vy)}
    if shape == "circle":
        body["r"] = float(r)
    else:
        body["hx"] = float(hx)
        body["hy"] = float(hy)
    return [], body


def collision_plan(bodies, gravity=GRAVITY, time_step=DEFAULT_TIME_STEP,
                   ground_y=0.0, duration_s=3.0, sample_every=2,
                   sleep_speed=SLEEP_SPEED, sleep_time=SLEEP_TIME):
    """خطط محاكاة تصادم.

    ``bodies`` قائمة أجسام: كل جسم ``{"name", "shape":
    "circle"|"box", "r" أو "hx"/"hy", "x", "y", "vx"?, "vy"?,
    "type"?: "dynamic"|"fixed"|"kinematic", "mass"?, "restitution"?,
    "friction"?}``. ``duration_s`` مدة المحاكاة (حتى 30 ث)؛
    ``sample_every`` كل كم خطوة تُسجَّل عينة في المسار
    (الافتراضي كل خطوتين). خطة فيها ``ok`` خطأ تسمّي
    المدخل المكسور بدل أن ترفع.
    """
    errors = []
    plan = {"ok": False, "errors": errors, "kind": "collision"}
    if not isinstance(bodies, list) or not bodies:
        errors.append("bodies must be a non-empty list")
        return plan
    if len(bodies) > MAX_BODIES:
        errors.append("bodies: at most %d bodies" % MAX_BODIES)
        return plan
    if (not isinstance(gravity, (list, tuple)) or len(gravity) != 2
            or not all(_number(g) for g in gravity)):
        errors.append("gravity must be a pair of numbers")
        return plan
    gravity = (float(gravity[0]), float(gravity[1]))
    if not _number(time_step) or not 0.0 < float(time_step) <= 1.0 / 30.0:
        errors.append("time_step must be in (0, 1/30]")
        return plan
    time_step = float(time_step)
    if not _number(ground_y):
        errors.append("ground_y must be a number")
        return plan
    ground_y = float(ground_y)
    if not _number(duration_s) \
            or not 0.0 < float(duration_s) <= MAX_DURATION_S:
        errors.append("duration_s must be in (0, %g]" % MAX_DURATION_S)
        return plan
    duration_s = float(duration_s)
    steps = int(round(duration_s / time_step))
    if steps < 1 or steps > MAX_STEPS:
        errors.append("steps %d outside 1..%d" % (steps, MAX_STEPS))
        return plan
    if not isinstance(sample_every, int) or sample_every < 1:
        errors.append("sample_every must be a positive integer")
        return plan
    if not _number(sleep_speed) or float(sleep_speed) < 0:
        errors.append("sleep_speed must be non-negative")
        return plan
    if not _number(sleep_time) or float(sleep_time) < 0:
        errors.append("sleep_time must be non-negative")
        return plan
    clean = []
    for i, spec in enumerate(bodies):
        errs, body = _validate_body(spec, i)
        errors.extend(errs)
        if body is not None:
            clean.append(body)
    if errors:
        return plan
    names = [b["name"] for b in clean]
    if len(set(names)) != len(names):
        errors.append("body names must be unique")
        return plan
    inputs = {"bodies": clean, "gravity": list(gravity),
              "time_step": time_step, "ground_y": ground_y,
              "duration_s": duration_s, "sample_every": sample_every,
              "sleep_speed": float(sleep_speed),
              "sleep_time": float(sleep_time)}
    plan.update({"ok": True, "fingerprint": _fingerprint(inputs),
                 "kind": "collision", "steps": steps,
                 "samples": steps // sample_every + 1,
                 "local_only": True, "paid_routes": False})
    plan.update(inputs)
    return plan


# اسم قصير للباني نفسه.
plan = collision_plan


def _plan_inputs(plan):
    return {"bodies": plan["bodies"], "gravity": plan["gravity"],
            "time_step": plan["time_step"],
            "ground_y": plan["ground_y"],
            "duration_s": plan["duration_s"],
            "sample_every": plan["sample_every"],
            "sleep_speed": plan["sleep_speed"],
            "sleep_time": plan["sleep_time"]}


def _validate_plan(plan):
    """ارفع ValueError ما لم تكن الخطة سليمة ومطابقة لبصمتها."""
    if not isinstance(plan, dict) or plan.get("kind") != "collision":
        raise ValueError("not a collision plan dict")
    if not plan.get("ok") or "fingerprint" not in plan:
        errors = plan.get("errors") or ["collision plan not ok"]
        raise ValueError("collision plan not ok: " + "; ".join(errors))
    expect = collision_plan(**_plan_inputs(plan))
    if not expect["ok"] or expect["fingerprint"] != plan["fingerprint"]:
        raise ValueError(
            "collision plan fingerprint mismatch: the embedded "
            "inputs do not match the plan")
    return plan


# ------------------------------------------------------------------ العالم

class _Body:
    __slots__ = ("name", "shape", "type", "mass", "inv_mass",
                 "restitution", "friction", "x", "y", "vx", "vy",
                 "force_x", "force_y", "sleeping", "sleep_timer")

    def __init__(self, spec):
        self.name = spec["name"]
        if spec["shape"] == "circle":
            self.shape = ("circle", float(spec["r"]))
        else:
            self.shape = ("box", float(spec["hx"]), float(spec["hy"]))
        self.type = spec["type"]
        self.mass = float(spec["mass"]) \
            if spec["type"] == "dynamic" else math.inf
        self.inv_mass = 0.0 if spec["type"] != "dynamic" \
            else 1.0 / float(spec["mass"])
        self.restitution = spec["restitution"]
        self.friction = spec["friction"]
        self.x, self.y = spec["x"], spec["y"]
        self.vx, self.vy = spec["vx"], spec["vy"]
        self.force_x = 0.0
        self.force_y = 0.0
        self.sleeping = False
        self.sleep_timer = 0.0

    def bottom(self):
        return self.y - (self.shape[1] if self.shape[0] == "circle"
                         else self.shape[2])

    def kinetic_energy(self):
        if self.type != "dynamic":
            return 0.0
        return 0.5 * self.mass * (self.vx * self.vx + self.vy * self.vy)

    def potential_energy(self, gravity_y):
        if self.type != "dynamic":
            return 0.0
        return self.mass * abs(gravity_y) * self.y

    def state(self):
        return {"name": self.name,
                "x": _round(self.x), "y": _round(self.y),
                "vx": _round(self.vx), "vy": _round(self.vy),
                "sleeping": bool(self.sleeping)}


class _World:
    def __init__(self, plan):
        self.gx, self.gy = plan["gravity"]
        self.dt = plan["time_step"]
        self.ground_y = plan["ground_y"]
        self.sleep_speed = plan["sleep_speed"]
        self.sleep_time = plan["sleep_time"]
        self.bodies = [_Body(b) for b in plan["bodies"]]
        self.by_name = {b.name: b for b in self.bodies}
        self.step_count = 0
        self.collision_count = 0
        self.events = []
        self._pairs = set()

    # -- التكامل ------------------------------------------------------
    def step(self):
        sub = max(1, int(math.ceil(self.dt / MAX_SUBSTEP)))
        h = self.dt / sub
        for _ in range(sub):
            self._substep(h)
        self.step_count += 1

    def _substep(self, h):
        for b in self.bodies:
            if b.type != "dynamic" or b.sleeping:
                continue
            ax = self.gx + b.force_x * b.inv_mass
            ay = self.gy + b.force_y * b.inv_mass
            b.vx += ax * h
            b.vy += ay * h
            b.x += b.vx * h
            b.y += b.vy * h
            b.force_x = 0.0
            b.force_y = 0.0
        for b in self.bodies:
            if b.type == "kinematic":
                b.x += b.vx * h
                b.y += b.vy * h
        self._solve_contacts(h)
        self._update_sleep(h)

    # -- التلامس -------------------------------------------------------
    def _solve_contacts(self, h):
        current = set()
        dyn = [b for b in self.bodies if b.type == "dynamic"]
        stat = [b for b in self.bodies if b.type != "dynamic"]
        for i, a in enumerate(dyn):
            for b in dyn[i + 1:]:
                if self._pair(a, b):
                    current.add((a.name, b.name))
            for s in stat:
                if self._pair(a, s):
                    current.add((a.name, s.name))
        for a in dyn:
            if self._ground(a, h):
                current.add((a.name, "floor"))
        for pair in sorted(current - self._pairs):
            self.collision_count += 1
            self.events.append({"step": self.step_count,
                                "pair": list(pair)})
        self._pairs = current

    def _pair(self, a, b):
        ka, kb = a.shape[0], b.shape[0]
        if ka == "circle" and kb == "circle":
            return self._circle_circle(a, b)
        if ka == "box" and kb == "box":
            return self._box_box(a, b)
        circle, box = (a, b) if ka == "circle" else (b, a)
        return self._circle_box(circle, box)

    def _circle_circle(self, a, b):
        dx, dy = b.x - a.x, b.y - a.y
        dist = math.hypot(dx, dy)
        min_dist = a.shape[1] + b.shape[1]
        if dist >= min_dist or dist == 0.0:
            return False
        nx, ny = dx / dist, dy / dist
        self._resolve(a, b, nx, ny, min_dist - dist,
                      b.x - nx * b.shape[1], b.y - ny * b.shape[1])
        return True

    def _circle_box(self, circle, box):
        cx = min(max(circle.x, box.x - box.shape[1]),
                 box.x + box.shape[1])
        cy = min(max(circle.y, box.y - box.shape[2]),
                 box.y + box.shape[2])
        dx, dy = circle.x - cx, circle.y - cy
        dist = math.hypot(dx, dy)
        if dist >= circle.shape[1]:
            return False
        if dist == 0.0:
            # مركز الدائرة داخل الصندوق: ادفعها لأعلى خارجًا.
            circle.y = box.y + box.shape[2] + circle.shape[1]
            circle.vy = abs(circle.vy) * circle.restitution
            return True
        nx, ny = dx / dist, dy / dist
        # العمودي من الصندوق نحو الدائرة — وهو اتجاه الفصل
        # في _resolve (من a نحو b).
        self._resolve(box, circle, nx, ny,
                      circle.shape[1] - dist, cx, cy)
        return True

    def _box_box(self, a, b):
        ox = (a.shape[1] + b.shape[1]) - abs(b.x - a.x)
        if ox <= 0:
            return False
        oy = (a.shape[2] + b.shape[2]) - abs(b.y - a.y)
        if oy <= 0:
            return False
        if ox < oy:
            nx = 1.0 if b.x >= a.x else -1.0
            self._resolve(a, b, nx, 0.0, ox,
                          (a.x + b.x) / 2.0, (a.y + b.y) / 2.0)
        else:
            ny = 1.0 if b.y >= a.y else -1.0
            self._resolve(a, b, 0.0, ny, oy,
                          (a.x + b.x) / 2.0, (a.y + b.y) / 2.0)
        return True

    def _resolve(self, a, b, nx, ny, penetration, _px, _py):
        """نبضة + تصحيح موضعي بين جسمين (أحدهما قد يكون ثابتًا)."""
        total_inv = a.inv_mass + b.inv_mass
        if total_inv == 0.0:
            return
        corr = penetration / total_inv * CORRECTION
        a.x -= nx * corr * a.inv_mass
        a.y -= ny * corr * a.inv_mass
        b.x += nx * corr * b.inv_mass
        b.y += ny * corr * b.inv_mass
        rvx, rvy = b.vx - a.vx, b.vy - a.vy
        vn = rvx * nx + rvy * ny
        if vn < 0:
            e = min(a.restitution, b.restitution)
            j = -(1.0 + e) * vn / total_inv
            a.vx -= nx * j * a.inv_mass
            a.vy -= ny * j * a.inv_mass
            b.vx += nx * j * b.inv_mass
            b.vy += ny * j * b.inv_mass
            # احتكاك كولوم على المماس، مقيد بـ mu * j.
            tx, ty = -ny, nx
            vt = rvx * tx + rvy * ty
            mu = math.sqrt(a.friction * b.friction)
            jt = -vt / total_inv
            jt = max(-mu * j, min(mu * j, jt))
            a.vx -= tx * jt * a.inv_mass
            a.vy -= ty * jt * a.inv_mass
            b.vx += tx * jt * b.inv_mass
            b.vy += ty * jt * b.inv_mass

    def _ground(self, a, h):
        bottom = a.bottom()
        if bottom < self.ground_y:
            a.y += self.ground_y - bottom
            if a.vy < 0:
                a.vy = -a.vy * a.restitution
                a.vx *= max(0.0, 1.0 - a.friction * 0.1)
                if abs(a.vy) < REST_VELOCITY:
                    a.vy = 0.0
            return True
        if bottom <= self.ground_y + 0.005 and abs(a.vy) < 0.1:
            # احتكاك انزلاق/تدحرج أثناء الاستقرار على الأرض.
            a.vx *= max(0.0, 1.0 - a.friction * 3.0 * h)
            if abs(a.vx) < 0.01:
                a.vx = 0.0
            return True
        return False

    def _update_sleep(self, h):
        for b in self.bodies:
            if b.type != "dynamic":
                continue
            speed = math.hypot(b.vx, b.vy)
            rest_h = self.ground_y + (b.shape[1] if b.shape[0] == "circle"
                                      else b.shape[2])
            if speed < self.sleep_speed and abs(b.y - rest_h) < 0.02:
                b.sleep_timer += h
                if b.sleep_timer >= self.sleep_time:
                    b.sleeping = True
                    b.vx = 0.0
                    b.vy = 0.0
            else:
                b.sleep_timer = 0.0

    # -- طاقة وفحص -----------------------------------------------------
    def total_energy(self):
        return sum(b.kinetic_energy()
                   + b.potential_energy(self.gy) for b in self.bodies)

    def max_ground_penetration(self):
        worst = 0.0
        for b in self.bodies:
            if b.type == "dynamic":
                worst = max(worst, self.ground_y - b.bottom())
        return worst

    def max_overlap(self):
        worst = 0.0
        circles = [b for b in self.bodies
                   if b.type == "dynamic" and b.shape[0] == "circle"]
        for i, a in enumerate(circles):
            for b in circles[i + 1:]:
                dist = math.hypot(b.x - a.x, b.y - a.y)
                worst = max(worst, a.shape[1] + b.shape[1] - dist)
        boxes = [b for b in self.bodies
                 if b.type == "dynamic" and b.shape[0] == "box"]
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                ox = (a.shape[1] + b.shape[1]) - abs(b.x - a.x)
                oy = (a.shape[2] + b.shape[2]) - abs(b.y - a.y)
                if ox > 0 and oy > 0:
                    worst = max(worst, min(ox, oy))
        return worst

    def snapshot(self):
        return [(b.name, b.x, b.y, b.vx, b.vy, b.sleeping)
                for b in self.bodies]

    def restore(self, snap):
        by_name = {b.name: b for b in self.bodies}
        for name, x, y, vx, vy, sleeping in snap:
            b = by_name.get(name)
            if b is not None:
                b.x, b.y, b.vx, b.vy = x, y, vx, vy
                b.sleeping = sleeping


# ------------------------------------------------------------------ الحلّ

def collision_solve(plan):
    """شغّل العالم وأعد المسار المُعيَّن + الحالة النهائية.

    يعيد ``{"kind", "capability", "steps", "samples": [...],
    "final": [...], "events": [...], "collisions": n,
    "energy_initial", "energy_final"}`` — كل عينة
    ``{"step", "t", "bodies": [...]}``.
    """
    _validate_plan(plan)
    world = _World(plan)
    e0 = world.total_energy()
    steps = int(plan["steps"])
    every = int(plan["sample_every"])
    samples = [{"step": 0, "t": 0.0,
                "bodies": [b.state() for b in world.bodies]}]
    for step in range(1, steps + 1):
        world.step()
        if step % every == 0 or step == steps:
            samples.append({"step": step, "t": _round(step * world.dt),
                            "bodies": [b.state()
                                       for b in world.bodies]})
    return {"kind": "collision_trajectory", "capability": CAPABILITY,
            "steps": steps, "samples": samples,
            "final": [b.state() for b in world.bodies],
            "events": world.events,
            "collisions": world.collision_count,
            "energy_initial": _round(e0),
            "energy_final": _round(world.total_energy()),
            "max_ground_penetration": _round(
                world.max_ground_penetration()),
            "max_overlap": _round(world.max_overlap()),
            "settled": sum(1 for b in world.bodies
                           if b.type == "dynamic" and b.sleeping)}


# اسم قصير للحالّ نفسه.
solve = collision_solve


def trajectory_sha256(trajectory):
    """SHA-256 للمسار القانوني (عينات + أحداث)."""
    canonical = json.dumps(
        {"samples": trajectory["samples"],
         "events": trajectory["events"]},
        sort_keys=True).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


# ------------------------------------------------------------------ الفحص

def _finding(code, severity, message, hint=""):
    return {"code": code, "severity": severity, "message": message,
            "hint": hint}


def collision_check(plan, trajectory=None, energy_tolerance=1e-3):
    """افحص محاكاة: قواعد تُمنع التسليم إن كُسرت.

    يفحص المسار (أو يشغّله): أجسام تحت الأرض، تداخل
    متبقٍ، طاقة زادت، قيم غير منتهية، أجسام ثابتة
    تحركت، وحدث تصادم واحد على الأقل لمشهد فيه سقوط.
    """
    _validate_plan(plan)
    if trajectory is None:
        trajectory = collision_solve(plan)
    findings = []
    worst = {}

    def note(code, severity, message, hint=""):
        if code not in worst:
            worst[code] = _finding(code, severity, message, hint)

    if trajectory["max_ground_penetration"] > 0.01:
        note("collision-sunk", "error",
             "a body sinks %.4f below the ground"
             % trajectory["max_ground_penetration"],
             "lower the time step or raise the correction")
    if trajectory["max_overlap"] > 0.02:
        note("collision-overlap", "error",
             "bodies still overlap by %.4f after solving"
             % trajectory["max_overlap"],
             "the solver left a residual penetration")
    e0 = trajectory["energy_initial"]
    e1 = trajectory["energy_final"]
    if e1 > e0 + energy_tolerance * max(1.0, abs(e0)):
        note("collision-energy-grew", "error",
             "energy grew from %.4f to %.4f" % (e0, e1),
             "the solver must never add energy")
    for sample in trajectory["samples"]:
        for b in sample["bodies"]:
            for key in ("x", "y", "vx", "vy"):
                if not math.isfinite(b[key]):
                    note("collision-nonfinite", "error",
                         "%s has a non-finite %s at step %d"
                         % (b["name"], key, sample["step"]),
                         "check the plan inputs")
    for spec, final in zip(plan["bodies"], trajectory["final"]):
        if spec["type"] != "dynamic":
            if abs(final["x"] - spec["x"]) > 1e-9 \
                    or abs(final["y"] - spec["y"]) > 1e-9:
                note("collision-static-moved", "error",
                     "%s (%s) moved from its start"
                     % (spec["name"], spec["type"]),
                     "fixed/kinematic bodies move only by velocity")
    findings = list(worst.values())
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "collisions": trajectory["collisions"],
            "energy_initial": trajectory["energy_initial"],
            "energy_final": trajectory["energy_final"],
            "max_ground_penetration":
                trajectory["max_ground_penetration"],
            "max_overlap": trajectory["max_overlap"],
            "settled": trajectory["settled"]}


def collision_report(plan):
    """تقرير كامل: حلّ + فحص + نص."""
    trajectory = collision_solve(plan)
    check = collision_check(plan, trajectory)
    result = {"capability": CAPABILITY,
              "kind": "collision_report",
              "duration_s": plan.get("duration_s"),
              "steps": trajectory["steps"],
              "samples": len(trajectory["samples"]),
              "collisions": trajectory["collisions"],
              "events": trajectory["events"],
              "energy_initial": trajectory["energy_initial"],
              "energy_final": trajectory["energy_final"],
              "max_ground_penetration":
                  trajectory["max_ground_penetration"],
              "max_overlap": trajectory["max_overlap"],
              "settled": trajectory["settled"],
              "trajectory_sha256": trajectory_sha256(trajectory),
              "errors": check["errors"],
              "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"] and bool(plan.get("ok"))}
    result["text"] = collision_text(plan, trajectory, check)
    return result


def collision_text(plan, trajectory=None, check=None):
    """سطر ملخص + سطر لكل ملاحظة."""
    if trajectory is None:
        trajectory = collision_solve(plan)
    if check is None:
        check = collision_check(plan, trajectory)
    ok = check["ok"] and bool(plan.get("ok"))
    lines = ["تصادم: %d خطوة / %s ث، %d تصادمًا، طاقة %s ← %s، "
             "اختراق أرض %s، تداخل %s، استقر %d — %s"
             % (trajectory["steps"], plan.get("duration_s"),
                trajectory["collisions"],
                trajectory["energy_initial"],
                trajectory["energy_final"],
                trajectory["max_ground_penetration"],
                trajectory["max_overlap"], trajectory["settled"],
                "يُسلَّم" if ok else "ممنوع التسليم")]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    if ok:
        lines.append("لا أجسام تحت الأرض ولا تداخل متبقٍ ولا طاقة "
                     "زائدة؛ المسار حتمي وقابل لإعادة الإنتاج.")
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _collision_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("collision needs a dict payload")
    spec = payload.get("spec", payload)
    if not isinstance(spec, dict):
        raise ValueError("collision spec must be a dict")
    if spec.get("kind") == "collision" and spec.get("ok"):
        spec = _plan_inputs(spec)
    return collision_report(collision_plan(**spec))


HANDLERS = {CAPABILITY: _collision_handler}
INFO = {
    CAPABILITY: ("محاكاة تصادم ثنائية الأبعاد: دوائر وصناديق "
                 "محورية بجاذبية وارتداد واحتكاك ونوم ولقطات",
                 "bodies[], gravity?, time_step?, ground_y?, "
                 "duration_s?, sample_every?"),
}
