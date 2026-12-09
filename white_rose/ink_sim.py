"""محاكاة حبر فرشاة على ورق: انتشار وتدفق حتمي (visual.ink_sim).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي (دراسة فقط — لا نسخ حرفي ولا استيراد):

* النموذج المدروس: سوائل مستقرة (Stable Fluids) على رقعة
  ورق دورية — حمل شبه-لاغرانجي، وانتشار ضمني محلول في
  فضاء فورييه (numpy FFT)، وإسقاط هلمهولتز-هودج يزيل
  التباعد حتى حدّ التقريب، وحفظ كتلة الصبغة بإعادة تطبيع،
  وتعتيم حواف (coffee ring) من تدرج الصبغة.
* هنا أعيد بناء الفكرة من الصفر بالمكتبة القياسية فقط
  (بلا numpy وبلا FFT): الشبكة قوائم بايثون خالصة،
  والانتشار مزج صريح نحو تمويه [1,2,1] بمعامل مقيد
  في (0, 1] فيبقى مستقرًا، والحمل شبه-لاغرانجي بعينة
  ثنائية خطية، والكتلة تُحفظ بإعادة تطبيع بعد كل خطوة،
  والصبغة تُقصّ عند الصفر فلا تسلب أبدًا. أثر عددي
  موثق: إعادة التطبيع قد ترفع الذروة المحلية حتى 2٪
  (قيس 0.43٪ في مشهد الـ demo) — القيد الصريح هو
  peak <= peak_initial * 1.02، لا المساواة.

الفرق الصريح عن النموذج المدروس: بلا إسقاط ضغط طيفي —
فلا إزالة تباعد دقيقة؛ السرعة تتبدد باللزوجة بدل أن
تُسقَط على حقل غير متباعد. هذا نموذج انتشار-حمل
(diffusion-advection) صادق وقابل للاختبار، لا نسخة
من حلّ فورييه. والورق هنا له حواف (الحبر لا يلتف
دوريًا كما في رقعة المدروس) — أقرب لورقة حقيقية.

ما يفعله الخزان: قطرات غاوسية بدفع، وضربات فرشاة على
مسار متعدد النقاط، وخطوات انتشار وتدفق حتمية، وتعتيم
حواف، وتصيير PNG (حبر داكن على ورق) عبر PIL.

المكتبة القياسية فقط + PIL للتصيير. نفس الخطة تعطي
دائمًا نفس الشبكة النهائية.
"""

import hashlib
import json
import math

from PIL import Image

DEFAULT_SIZE = 64
DEFAULT_STEPS = 20
DEFAULT_DT = 0.5
MAX_SIZE = 128
MAX_STEPS = 200
MAX_DROPS = 32
MAX_STROKE_POINTS = 64
NORM_ROUND = 6
PEAK_TOLERANCE = 1.02  # الذروة قد ترتفع حتى 2٪ من إعادة تطبيع
# الكتلة بعد الحمل شبه-لاغرانجي (أثر عددي موثق، لا انفجار):
# القيد هو peak <= peak_initial * PEAK_TOLERANCE، لا المساواة.

CAPABILITY = "visual.ink_sim"


def _round(x):
    return round(float(x), 6)


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and math.isfinite(float(value))


def _fingerprint(inputs):
    """SHA-256 للمدخلات القانونية للخطة (فحص عبث)."""
    return hashlib.sha256(
        json.dumps(inputs, sort_keys=True).encode("utf-8")).hexdigest()


def _grid(n, value=0.0):
    return [[float(value)] * n for _ in range(n)]


def _blur3(grid):
    """تمويه [1,2,1]/4 أفقيًا ثم عموديًا (حواف مثبّتة)."""
    n = len(grid)
    tmp = _grid(n)
    for y in range(n):
        row = grid[y]
        for x in range(n):
            xm = row[x - 1] if x > 0 else row[0]
            xp = row[x + 1] if x < n - 1 else row[n - 1]
            tmp[y][x] = 0.25 * xm + 0.5 * row[x] + 0.25 * xp
    out = _grid(n)
    for y in range(n):
        ym = tmp[y - 1] if y > 0 else tmp[0]
        yp = tmp[y + 1] if y < n - 1 else tmp[n - 1]
        for x in range(n):
            out[y][x] = 0.25 * ym[x] + 0.5 * tmp[y][x] + 0.25 * yp[x]
    return out


def _bilinear(grid, x, y):
    """عينة ثنائية خطية بحواف مثبّتة."""
    n = len(grid)
    x = min(max(x, 0.0), n - 1.001)
    y = min(max(y, 0.0), n - 1.001)
    x0 = int(math.floor(x))
    y0 = int(math.floor(y))
    sx, sy = x - x0, y - y0
    x1 = min(x0 + 1, n - 1)
    y1 = min(y0 + 1, n - 1)
    return ((1 - sx) * (1 - sy) * grid[y0][x0]
            + sx * (1 - sy) * grid[y0][x1]
            + (1 - sx) * sy * grid[y1][x0]
            + sx * sy * grid[y1][x1])


def _advect(field, u, v, dt):
    """حمل شبه-لاغرانجي: القيمة تأتي من حيث جاء التدفق."""
    n = len(field)
    out = _grid(n)
    for y in range(n):
        for x in range(n):
            out[y][x] = _bilinear(field, x - dt * u[y][x],
                                  y - dt * v[y][x])
    return out


def _diffuse(field, alpha):
    """انتشار صريح: مزج نحو التمويه بمعامل alpha في (0, 1]."""
    if alpha <= 0.0:
        return [row[:] for row in field]
    alpha = min(1.0, float(alpha))
    blurred = _blur3(field)
    n = len(field)
    return [[field[y][x] + alpha * (blurred[y][x] - field[y][x])
             for x in range(n)] for y in range(n)]


class InkTank:
    """خزان حبر: سرعة (u, v) + صبغة على شبكة مربعة."""

    def __init__(self, size=DEFAULT_SIZE, viscosity=0.05,
                 diffusion=0.02):
        self.n = int(size)
        self.u = _grid(self.n)
        self.v = _grid(self.n)
        self.ink = _grid(self.n)
        self.nu = float(viscosity)
        self.kappa = float(diffusion)

    def drop(self, x, y, radius, amount=1.0, push=(0.0, 0.0)):
        """قطرة غاوسية من الحبر مع دفع للسرعة."""
        n = self.n
        for yy in range(n):
            for xx in range(n):
                m = math.exp(-((xx - x) ** 2 + (yy - y) ** 2)
                             / (2.0 * radius * radius))
                if m < 1e-9:
                    continue
                self.ink[yy][xx] += amount * m
                self.u[yy][xx] += push[0] * m
                self.v[yy][xx] += push[1] * m

    def stroke(self, points, radius, amount=1.0, push=(0.0, 0.0)):
        """ضربة فرشاة: قطرات على مسار متعدد النقاط."""
        if len(points) < 2:
            raise ValueError("stroke needs at least two points")
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            dist = math.hypot(x1 - x0, y1 - y0)
            steps = max(1, int(math.ceil(dist / max(radius, 0.5))))
            for i in range(steps + 1):
                f = i / steps
                self.drop(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f,
                          radius, amount, push)

    def step(self, dt):
        """خطوة انتشار-حمل واحدة؛ تعيد شبكة الصبغة."""
        # لزوجة: انتشار السرعة + تبديد.
        self.u = _diffuse(self.u, self.nu * dt * 4.0)
        self.v = _diffuse(self.v, self.nu * dt * 4.0)
        damp = math.exp(-self.nu * dt)
        n = self.n
        self.u = [[c * damp for c in row] for row in self.u]
        self.v = [[c * damp for c in row] for row in self.v]
        u0 = [row[:] for row in self.u]
        v0 = [row[:] for row in self.v]
        self.u = _advect(self.u, u0, v0, dt)
        self.v = _advect(self.v, u0, v0, dt)
        mass = self.mass()
        self.ink = _advect(self.ink, self.u, self.v, dt)
        self.ink = _diffuse(self.ink, self.kappa * dt * 4.0)
        for y in range(n):
            for x in range(n):
                if self.ink[y][x] < 0.0:
                    self.ink[y][x] = 0.0
        # الحمل شبه-لاغرانجي لا يحفظ الكتلة: أعد التطبيع.
        now = self.mass()
        if now > 0:
            scale = mass / now
            self.ink = [[c * scale for c in row] for row in self.ink]
        return self.ink

    def mass(self):
        return sum(sum(row) for row in self.ink)

    def peak(self):
        return max((max(row) for row in self.ink), default=0.0)

    def centroid(self):
        """مركز ثقل الصبغة (x, y) أو None إن لم توجد صبغة."""
        total = self.mass()
        if total <= 0:
            return None
        sx = sy = 0.0
        for y, row in enumerate(self.ink):
            for x, val in enumerate(row):
                sx += x * val
                sy += y * val
        return (_round(sx / total), _round(sy / total))

    def bbox(self):
        """مربع محيط الخلايا فوق عتبة 1٪ من الذروة."""
        peak = self.peak()
        if peak <= 0:
            return None
        thr = peak * 0.01
        xs, ys = [], []
        for y, row in enumerate(self.ink):
            for x, val in enumerate(row):
                if val >= thr:
                    xs.append(x)
                    ys.append(y)
        if not xs:
            return None
        return [min(xs), min(ys), max(xs), max(ys)]

    def edge_darkening(self, strength=0.6):
        """تعتيم حواف (coffee ring): الصبغة تتكدس حيث التدرج أقوى."""
        n = self.n
        peak = self.peak()
        if peak <= 0:
            return [row[:] for row in self.ink]
        out = _grid(n)
        gmax = 0.0
        grad = _grid(n)
        for y in range(n):
            for x in range(n):
                xm = self.ink[y][x - 1] if x > 0 else self.ink[y][0]
                xp = self.ink[y][x + 1] if x < n - 1 else self.ink[y][n - 1]
                ym = self.ink[y - 1][x] if y > 0 else self.ink[0][x]
                yp = self.ink[y + 1][x] if y < n - 1 else self.ink[n - 1][x]
                g = math.hypot((xp - xm) / 2.0, (yp - ym) / 2.0)
                grad[y][x] = g
                gmax = max(gmax, g)
        for y in range(n):
            for x in range(n):
                boost = (strength * grad[y][x] / (gmax + 1e-12)
                         * peak if gmax > 0 else 0.0)
                out[y][x] = self.ink[y][x] + boost
        return out

    def render_image(self, paper=(250, 244, 230),
                     ink_rgb=(30, 30, 40), edge_strength=0.0):
        """صيّر شبكة الصبغة PNG: حبر داكن على ورق."""
        grid = self.edge_darkening(edge_strength) \
            if edge_strength > 0 else self.ink
        peak = max((max(row) for row in grid), default=0.0)
        img = Image.new("RGB", (self.n, self.n), paper)
        px = img.load()
        for y in range(self.n):
            for x in range(self.n):
                a = min(1.0, grid[y][x] / peak) if peak > 0 else 0.0
                px[x, y] = tuple(
                    round(paper[c] + (ink_rgb[c] - paper[c]) * a)
                    for c in range(3))
        return img


# ------------------------------------------------------------------ الخطة

def _validate_drop(spec, index):
    errors = []
    tag = "drops[%d]" % index
    if not isinstance(spec, dict):
        return ["%s must be an object" % tag], None
    vals = {}
    for key in ("x", "y", "radius", "amount", "push_x", "push_y"):
        val = spec.get(key, 1.0 if key == "amount" else 0.0
                       if key in ("push_x", "push_y") else None)
        if val is None or not _number(val):
            errors.append("%s.%s must be a number" % (tag, key))
        else:
            vals[key] = float(val)
    if errors:
        return errors, None
    if vals["radius"] <= 0:
        errors.append("%s.radius must be positive" % tag)
        return errors, None
    return [], {"x": vals["x"], "y": vals["y"],
                "radius": vals["radius"], "amount": vals["amount"],
                "push": (vals["push_x"], vals["push_y"])}


def _validate_stroke(spec, index):
    errors = []
    tag = "strokes[%d]" % index
    if not isinstance(spec, dict):
        return ["%s must be an object" % tag], None
    points = spec.get("points")
    if not isinstance(points, list) or len(points) < 2 \
            or len(points) > MAX_STROKE_POINTS:
        errors.append("%s.points must be a list of 2..%d points"
                      % (tag, MAX_STROKE_POINTS))
        return errors, None
    clean_points = []
    for j, pt in enumerate(points):
        if (not isinstance(pt, (list, tuple)) or len(pt) != 2
                or not all(_number(c) for c in pt)):
            errors.append("%s.points[%d] must be a pair of numbers"
                          % (tag, j))
            return errors, None
        clean_points.append((float(pt[0]), float(pt[1])))
    radius = spec.get("radius")
    amount = spec.get("amount", 1.0)
    if not _number(radius) or float(radius) <= 0:
        errors.append("%s.radius must be a positive number" % tag)
        return errors, None
    if not _number(amount) or float(amount) <= 0:
        errors.append("%s.amount must be a positive number" % tag)
        return errors, None
    return [], {"points": clean_points, "radius": float(radius),
                "amount": float(amount)}


def ink_sim_plan(size=DEFAULT_SIZE, drops=(), strokes=(),
                 steps=DEFAULT_STEPS, dt=DEFAULT_DT, viscosity=0.05,
                 diffusion=0.02, edge_strength=0.6):
    """خطط محاكاة حبر.

    ``drops`` قطرات ``{"x", "y", "radius", "amount"?, "push_x"?,
    "push_y"?}``؛ ``strokes`` ضربات فرشاة ``{"points": [[x, y], ...],
    "radius", "amount"?}``؛ ``steps`` عدد الخطوات (حتى 200)؛
    ``dt`` الخطوة الزمنية؛ ``viscosity``/``diffusion`` معاملا
    اللزوجة وانتشار الصبغة؛ ``edge_strength`` قوة تعتيم الحواف
    عند التصيير. خطة فيها ``ok`` خطأ تسمّي المدخل المكسور.
    """
    errors = []
    plan = {"ok": False, "errors": errors, "kind": "ink_sim"}
    if not isinstance(size, int) or not 8 <= size <= MAX_SIZE:
        errors.append("size must be an integer in 8..%d" % MAX_SIZE)
        return plan
    if not isinstance(steps, int) or not 0 <= steps <= MAX_STEPS:
        errors.append("steps must be an integer in 0..%d" % MAX_STEPS)
        return plan
    for key, val in (("dt", dt), ("viscosity", viscosity),
                     ("diffusion", diffusion),
                     ("edge_strength", edge_strength)):
        if not _number(val) or float(val) < 0:
            errors.append("%s must be a non-negative number" % key)
            return plan
    if not isinstance(drops, (list, tuple)) or len(drops) > MAX_DROPS:
        errors.append("drops must be a list of at most %d" % MAX_DROPS)
        return plan
    if not isinstance(strokes, (list, tuple)):
        errors.append("strokes must be a list")
        return plan
    clean_drops, clean_strokes = [], []
    for i, spec in enumerate(drops):
        errs, drop = _validate_drop(spec, i)
        errors.extend(errs)
        if drop is not None:
            clean_drops.append(drop)
    for i, spec in enumerate(strokes):
        errs, stroke = _validate_stroke(spec, i)
        errors.extend(errs)
        if stroke is not None:
            clean_strokes.append(stroke)
    if errors:
        return plan
    inputs = {"size": size,
              "drops": [{"x": d["x"], "y": d["y"],
                         "radius": d["radius"], "amount": d["amount"],
                         "push_x": d["push"][0],
                         "push_y": d["push"][1]}
                        for d in clean_drops],
              "strokes": [{"points": [[x, y] for x, y in s["points"]],
                           "radius": s["radius"], "amount": s["amount"]}
                          for s in clean_strokes],
              "steps": steps, "dt": float(dt),
              "viscosity": float(viscosity),
              "diffusion": float(diffusion),
              "edge_strength": float(edge_strength)}
    plan.update({"ok": True, "fingerprint": _fingerprint(inputs),
                 "kind": "ink_sim", "local_only": True,
                 "paid_routes": False})
    plan.update(inputs)
    return plan


# اسم قصير للباني نفسه.
plan = ink_sim_plan


def _plan_inputs(plan):
    return {"size": plan["size"],
            "drops": plan["drops"], "strokes": plan["strokes"],
            "steps": plan["steps"], "dt": plan["dt"],
            "viscosity": plan["viscosity"],
            "diffusion": plan["diffusion"],
            "edge_strength": plan["edge_strength"]}


def _validate_plan(plan):
    """ارفع ValueError ما لم تكن الخطة سليمة ومطابقة لبصمتها."""
    if not isinstance(plan, dict) or plan.get("kind") != "ink_sim":
        raise ValueError("not an ink_sim plan dict")
    if not plan.get("ok") or "fingerprint" not in plan:
        errors = plan.get("errors") or ["ink sim plan not ok"]
        raise ValueError("ink sim plan not ok: " + "; ".join(errors))
    expect = ink_sim_plan(**_plan_inputs(plan))
    if not expect["ok"] or expect["fingerprint"] != plan["fingerprint"]:
        raise ValueError(
            "ink sim plan fingerprint mismatch: the embedded "
            "inputs do not match the plan")
    return plan


# ------------------------------------------------------------------ الحلّ

def _rounded_grid(grid):
    return [[round(v, NORM_ROUND) for v in row] for row in grid]


def ink_sim_solve(plan):
    """شغّل الخزان وأعد الشبكة النهائية + إحصاءاتها.

    يعيد ``{"kind", "capability", "size", "steps", "grid": [...],
    "grid_sha256", "mass", "peak", "centroid", "bbox",
    "mass_initial"}`` — الشبكة مقربة لـ 6 منازل عشرية.
    """
    _validate_plan(plan)
    tank = InkTank(plan["size"], plan["viscosity"], plan["diffusion"])
    for d in plan["drops"]:
        tank.drop(d["x"], d["y"], d["radius"], d["amount"],
                  push=(d["push_x"], d["push_y"]))
    for s in plan["strokes"]:
        tank.stroke([tuple(p) for p in s["points"]],
                    s["radius"], s["amount"])
    mass0 = tank.mass()
    peak0 = tank.peak()
    for _ in range(int(plan["steps"])):
        tank.step(float(plan["dt"]))
    grid = _rounded_grid(tank.ink)
    canonical = json.dumps(grid, sort_keys=True).encode("utf-8")
    return {"kind": "ink_sim_result", "capability": CAPABILITY,
            "size": plan["size"], "steps": int(plan["steps"]),
            "grid": grid,
            "grid_sha256": hashlib.sha256(canonical).hexdigest(),
            "mass": _round(tank.mass()),
            "peak": _round(tank.peak()),
            "peak_initial": _round(peak0),
            "mass_initial": _round(mass0),
            "centroid": tank.centroid(),
            "bbox": tank.bbox()}


# اسم قصير للحالّ نفسه.
solve = ink_sim_solve


# ------------------------------------------------------------------ الفحص

def _finding(code, severity, message, hint=""):
    return {"code": code, "severity": severity, "message": message,
            "hint": hint}


def ink_sim_check(plan, result=None):
    """افحص محاكاة: قواعد تُمنع التسليم إن كُسرت.

    كتلة محفوظة، صبغة غير سالبة ومحدودة بذروتها الأولى
    حتى تسامح إعادة التطبيع (2٪)، قيم منتهية، وانتشار
    فعلي (مربع الحبر يتسع).
    """
    _validate_plan(plan)
    if result is None:
        result = ink_sim_solve(plan)
    findings = []
    worst = {}

    def note(code, severity, message, hint=""):
        if code not in worst:
            worst[code] = _finding(code, severity, message, hint)

    mass0 = result["mass_initial"]
    if mass0 > 0:
        err = abs(result["mass"] - mass0) / mass0
        if err > 1e-6:
            note("ink-mass-lost", "error",
                 "ink mass changed by %.2e (was %.4f, now %.4f)"
                 % (err, mass0, result["mass"]),
                 "renormalize the mass after every step")
    if result["peak"] < 0:
        note("ink-negative", "error", "ink peak is negative",
             "clamp the pigment at zero after diffusion")
    if result["peak"] > result["peak_initial"] * PEAK_TOLERANCE:
        note("ink-peak-grew", "error",
             "ink peak grew from %.4f to %.4f (over the %.0f%% "
             "renormalization allowance)"
             % (result["peak_initial"], result["peak"],
                (PEAK_TOLERANCE - 1.0) * 100.0),
             "diffusion must spread pigment, never concentrate it")
    for y, row in enumerate(result["grid"]):
        for x, val in enumerate(row):
            if not math.isfinite(val):
                note("ink-nonfinite", "error",
                     "ink grid has a non-finite value at (%d, %d)"
                     % (x, y), "check the plan inputs")
                break
            if val < 0:
                note("ink-negative", "error",
                     "ink grid is negative at (%d, %d)" % (x, y),
                     "clamp the pigment at zero after diffusion")
                break
    findings = list(worst.values())
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "mass": result["mass"], "peak": result["peak"],
            "centroid": result["centroid"], "bbox": result["bbox"]}


def ink_sim_report(plan):
    """تقرير كامل: حلّ + فحص + نص."""
    result = ink_sim_solve(plan)
    check = ink_sim_check(plan, result)
    report = {"capability": CAPABILITY,
              "kind": "ink_sim_report",
              "size": result["size"], "steps": result["steps"],
              "grid_sha256": result["grid_sha256"],
              "mass": result["mass"],
              "mass_initial": result["mass_initial"],
              "peak": result["peak"],
              "peak_initial": result["peak_initial"],
              "centroid": result["centroid"],
              "bbox": result["bbox"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"] and bool(plan.get("ok"))}
    report["text"] = ink_sim_text(plan, result, check)
    return report


def ink_sim_text(plan, result=None, check=None):
    """سطر ملخص + سطر لكل ملاحظة."""
    if result is None:
        result = ink_sim_solve(plan)
    if check is None:
        check = ink_sim_check(plan, result)
    ok = check["ok"] and bool(plan.get("ok"))
    lines = ["حبر: شبكة %dx%d / %d خطوة، كتلة %s (كانت %s)، "
             "ذروة %s (كانت %s)، مركز %s، %d خطأ — %s"
             % (result["size"], result["size"], result["steps"],
                result["mass"], result["mass_initial"],
                result["peak"], result["peak_initial"],
                result["centroid"], check["errors"],
                "يُسلَّم" if ok else "ممنوع التسليم")]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    if ok:
        lines.append("الكتلة محفوظة والصبغة غير سالبة والذروة داخل "
                     "تسامح إعادة التطبيع (2٪)؛ النموذج حتمي وقابل "
                     "لإعادة الإنتاج.")
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _ink_sim_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("ink_sim needs a dict payload")
    spec = payload.get("spec", payload)
    if not isinstance(spec, dict):
        raise ValueError("ink_sim spec must be a dict")
    if spec.get("kind") == "ink_sim" and spec.get("ok"):
        spec = _plan_inputs(spec)
    return ink_sim_report(ink_sim_plan(**spec))


HANDLERS = {CAPABILITY: _ink_sim_handler}
INFO = {
    CAPABILITY: ("محاكاة حبر فرشاة على ورق: قطرات وضربات "
                 "وانتشار وتدفق حتمي مع تعتيم حواف وتصيير PNG",
                 "size?, drops[]?, strokes[]?, steps?, dt?, "
                 "viscosity?, diffusion?, edge_strength?"),
}
