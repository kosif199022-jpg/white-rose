"""دورة مشي إجرائية + موازنة جذع: مشي تلقائي فوق film_pipeline.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي (دراسة فقط — لا نسخ حرفي ولا استيراد):

* حلّال المشية في القلم (film_character.py): مشي يُحلّ من
  مدى الرجل لا من وضع جيبي — كسر وقوف 0.6، مفاتيح ميل
  قدم (كعب +25°، مسطحة 0°، أصابع -35°)، رفع قدم 8٪ من
  الرجل، ارتفاع ورك من مدى الرجل الواقفة مع ليونة ركبة
  2٪، وانتقال وزن يخفض الورك نحو الضربة التالية.
* دورة المشي الجيبية في القلم: رجلان وذراعان تتأرجحان
  على طور واحد، والجسم يتمايل على الطور نفسه.
* تصحيح مقصود عن النموذج المدروس: مدى القدم الواقفة
  فيه ±stride/2 بينما الورك يتقدم 0.6·stride أثناء
  الوقوف، فينزلق القدم الواقف 0.4·stride في العالم.
  الوردة تستخدم مدى الوقوف STANCE_FRACTION·stride/2
  (±0.3·stride)، فيبقى القدم الواقف ثابتًا تمامًا في
  العالم بينما الورك يعبر فوقه — وهذا ما يفرضه فحص
  ``walk-foot-slide`` أدناه.

ما هو منقول فعلًا في الوردة ولا يُكرَّر هنا: ``rig.solve_sequence``
تركيب أطراف بأهداف يكتبها المستخدم ونوافذ تلامس يكتبها
المستخدم («ليست توليد مشية تلقائيًا»)، و``rig.contact_qa``
يقيس انزلاق نقاط يحددها المستخدم، و``motion.craft`` قوس
وparallax وحلقات وإيماءة وضغط/تمدد بلا مشي. الفجوة هنا
هي التوليد التلقائي نفسه: من طول رجل وطول خطوة وإيقاع
إلى دورة كاملة — أطوار تلامس/تأرجح، قدم لا تنزلق في
العالم، ورك بارتفاع محلول، جذع متوازن (تمايل جانبي
ولفّ وانحناء أمامي وذراعان معاكستان)، وإخراج keyframes
صالحة لخط الأنابيب ولـ ``rig.solve_sequence``.

الموازنة هنا حركية (kinematic) لا محاكاة فيزياء: الورك
يجلس على أعلى ما تسمح به الرجل الواقفة، والجذع يميل
فوق قدم الوقوف، فلا حاجة لمحرك تصادم أو ديناميكا —
وهذا هو حدّ الوحدة الصريح: لا توازن ديناميكيًا ولا
تضاريس ولا عقبات.

المكتبة القياسية فقط. كل شيء دالة حتمية في الطور أو
في المدخلات: نفس المدخلات تعطي نفس الدورة دائمًا.
الإحداثيات: y لأعلى، والأرض عند ``ground_y``، وx للأمام.
"""

import hashlib
import json
import math

# --- أرقام النموذج المدروس (قياسات، لا كود) ---
STANCE_FRACTION = 0.6      # كسر الدورة الذي تقضيه كل قدم واقفة
HEEL_STRIKE_PITCH_DEG = 25.0   # ميل القدم عند ضربة الكعب (+ أصابع لأعلى)
TOE_OFF_PITCH_DEG = -35.0      # ميل القدم عند دفع الأصابع (- كعب لأعلى)
FOOT_CLEARANCE_FRACTION = 0.08  # رفع القدم المتأرجحة كنسبة من الرجل
KNEE_SOFTNESS = 0.98       # الورك يجلس على 98٪ من المدى — ركبة لا تُقفل
HIP_MIN_FRACTION = 0.75    # الورك لا ينزل تحت 75٪ من طول الرجل
PITCH_LIMIT_DEG = 45.0     # حد ميل القدم
MAX_KNEE_FLEX_DEG = 150.0  # حد انثناء الركبة
MAX_STEPS_PER_SECOND = 6.0
# مفاتيح ميل القدم (طور محلي، درجة): كعب، مسطحة، دفع، عودة، كعب تالٍ.
FOOT_PITCH_KEYS = ((0.0, 25.0), (0.3, 0.0), (0.6, -35.0),
                   (0.8, 5.0), (1.0, 25.0))

# --- حدود موازنة الجذع (اختيارات الوردة، موثقة هنا) ---
SWAY_MAX_FRACTION = 0.12   # أقصى تمايل جانبي كنسبة من طول الرجل
LEAN_MAX_DEG = 12.0        # أقصى انحناء أمامي للجذع
ROLL_MAX_DEG = 8.0         # أقصى لفّ للجذع نحو قدم الوقوف
ARM_SWING_MAX_DEG = 45.0   # أقصى تأرجح ذراع
MAX_FPS = 60
MAX_CYCLES = 60
RIG_MAX_FRAMES = 120       # حد rig.solve_sequence للإطارات

CAPABILITY = "motion.walk_cycle"


def _round(x):
    return round(float(x), 6)


def _clamp(x, lo, hi):
    return min(hi, max(lo, float(x)))


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and math.isfinite(float(value))


def _fingerprint(inputs):
    """SHA-256 للمدخلات القانونية للخطة (فحص عبث)."""
    return hashlib.sha256(
        json.dumps(inputs, sort_keys=True).encode("utf-8")).hexdigest()


def _plan_inputs(plan):
    return {"leg_length": float(plan["leg_length"]),
            "thigh": float(plan["thigh"]),
            "shin": float(plan["shin"]),
            "stride_length": float(plan["stride_length"]),
            "steps_per_second": float(plan["steps_per_second"]),
            "ground_y": float(plan["ground_y"]),
            "foot_lift": float(plan["foot_lift"]),
            "fps": int(plan["fps"]),
            "cycles": int(plan["cycles"]),
            "start_x": float(plan["start_x"]),
            "direction": int(plan["direction"]),
            "lean_deg": float(plan["lean_deg"]),
            "sway_fraction": float(plan["sway_fraction"]),
            "roll_deg": float(plan["roll_deg"]),
            "arm_swing_deg": float(plan["arm_swing_deg"])}


def _validate_plan(plan):
    """ارفع ValueError ما لم تكن الخطة سليمة ومطابقة لبصمتها."""
    if not isinstance(plan, dict) or plan.get("kind") != "walk_cycle":
        raise ValueError("not a walk_cycle plan dict")
    if not plan.get("ok") or "fingerprint" not in plan:
        errors = plan.get("errors") or ["walk cycle plan not ok"]
        raise ValueError("walk cycle plan not ok: " + "; ".join(errors))
    expect = walk_cycle_plan(**_plan_inputs(plan))
    if not expect["ok"] or expect["fingerprint"] != plan["fingerprint"]:
        raise ValueError(
            "walk cycle plan fingerprint mismatch: the embedded "
            "inputs do not match the plan")
    return plan


def walk_cycle_plan(leg_length=100.0, thigh=None, shin=None,
                    stride_length=60.0, steps_per_second=2.0,
                    ground_y=0.0, foot_lift=None, fps=30, cycles=None,
                    duration_s=None, start_x=0.0, direction=1,
                    lean_deg=None, sway_fraction=0.05, roll_deg=4.0,
                    arm_swing_deg=20.0):
    """خطط دورة مشي إجرائية.

    ``leg_length`` فخذ + ساق (الافتراضي مناصفة)؛
    ``stride_length`` مسافة ضربة كعب إلى ضربة كعب للرجل
    نفسها، ويجب أن تكون أقصر من ضعفي الرجل وإلا لم تبلغها
    الرجلان؛ ``steps_per_second`` الإيقاع (خطوتان في
    الدورة). ``foot_lift`` ذروة رفع القدم المتأرجحة
    (افتراضي 8٪ من الرجل). المدة إما ``cycles`` عدد دورات
    صحيح أو ``duration_s`` (تُقرَّب لأقرب عدد دورات كامل
    — فالدورة تُغلق فقط على دورات كاملة). ``direction``
    ‏1‏ للأمام و‏-1‏ للخلف. ``lean_deg`` انحناء الجذع
    الأمامي (افتراضي تلقائي من السرعة، 3°–12°)؛
    ``sway_fraction`` التمايل الجانبي كنسبة من الرجل؛
    ``roll_deg`` لفّ الجذع؛ ``arm_swing_deg`` تأرجح الذراع.

    خطة فيها ``ok`` خطأ تسمّي المدخل المكسور بدل أن ترفع،
    مثل مخططات الوردة الأخرى؛ والحلّ والفحص يرفعان عليها.
    """
    errors = []
    plan = {"ok": False, "errors": errors, "kind": "walk_cycle"}
    if not _number(leg_length) or float(leg_length) <= 0:
        errors.append("leg_length must be a positive number")
        return plan
    leg_length = float(leg_length)
    if thigh is None:
        thigh = leg_length / 2.0
    if shin is None:
        shin = leg_length - thigh
    if not _number(thigh) or float(thigh) <= 0:
        errors.append("thigh must be a positive number")
        return plan
    if not _number(shin) or float(shin) <= 0:
        errors.append("shin must be a positive number")
        return plan
    thigh, shin = float(thigh), float(shin)
    if abs(thigh + shin - leg_length) > 1e-6:
        errors.append("thigh + shin (%.3f) must equal leg_length "
                      "(%.3f)" % (thigh + shin, leg_length))
        return plan
    if not _number(stride_length) or float(stride_length) <= 0:
        errors.append("stride_length must be a positive number")
        return plan
    stride_length = float(stride_length)
    if stride_length >= 2.0 * leg_length:
        errors.append("stride_length %.3f is unreachable: the legs "
                      "can reach at most %.3f"
                      % (stride_length, 2.0 * leg_length))
        return plan
    if not _number(steps_per_second) \
            or not 0.0 < float(steps_per_second) <= MAX_STEPS_PER_SECOND:
        errors.append("steps_per_second must be in (0, %g]"
                      % MAX_STEPS_PER_SECOND)
        return plan
    steps_per_second = float(steps_per_second)
    if not _number(ground_y):
        errors.append("ground_y must be a number")
        return plan
    ground_y = float(ground_y)
    if foot_lift is None:
        foot_lift = FOOT_CLEARANCE_FRACTION * leg_length
    if not _number(foot_lift) or float(foot_lift) < 0:
        errors.append("foot_lift must be a non-negative number")
        return plan
    foot_lift = float(foot_lift)
    if not _number(fps) or not 1 <= int(fps) <= MAX_FPS:
        errors.append("fps must be in 1..%d" % MAX_FPS)
        return plan
    fps = int(fps)
    cycle_s = 2.0 / steps_per_second
    if cycles is not None and duration_s is not None:
        if not _number(cycles) or int(cycles) < 1:
            errors.append("cycles must be a positive integer")
            return plan
        if abs(float(duration_s) - int(cycles) * cycle_s) > 1e-6:
            errors.append("duration_s %.3f does not match %d cycles "
                          "of %.3f s" % (float(duration_s), int(cycles),
                                         cycle_s))
            return plan
        cycles = int(cycles)
    elif cycles is not None:
        if not _number(cycles) or int(cycles) < 1 \
                or int(cycles) > MAX_CYCLES:
            errors.append("cycles must be an integer in 1..%d"
                          % MAX_CYCLES)
            return plan
        cycles = int(cycles)
    elif duration_s is not None:
        if not _number(duration_s) or float(duration_s) <= 0:
            errors.append("duration_s must be a positive number")
            return plan
        cycles = int(round(float(duration_s) / cycle_s))
        if cycles < 1 or cycles > MAX_CYCLES:
            errors.append("duration_s covers %d cycles; need 1..%d"
                          % (cycles, MAX_CYCLES))
            return plan
    else:
        cycles = 1
    duration_s = cycles * cycle_s
    if not _number(start_x):
        errors.append("start_x must be a number")
        return plan
    start_x = float(start_x)
    if direction not in (1, -1):
        errors.append("direction must be 1 or -1")
        return plan
    speed_px_s = stride_length * steps_per_second / 2.0
    if lean_deg is None:
        # انحناء تلقائي من السرعة: مشي هادئ ~3°، سريع حتى 12°.
        lean_deg = 3.0 + 9.0 * _clamp(
            speed_px_s / (2.0 * leg_length), 0.0, 1.0)
    if not _number(lean_deg) or not 0.0 <= float(lean_deg) <= LEAN_MAX_DEG:
        errors.append("lean_deg must be in 0..%.1f" % LEAN_MAX_DEG)
        return plan
    lean_deg = float(lean_deg)
    if not _number(sway_fraction) \
            or not 0.0 <= float(sway_fraction) <= SWAY_MAX_FRACTION:
        errors.append("sway_fraction must be in 0..%.2f"
                      % SWAY_MAX_FRACTION)
        return plan
    sway_fraction = float(sway_fraction)
    if not _number(roll_deg) or not 0.0 <= float(roll_deg) <= ROLL_MAX_DEG:
        errors.append("roll_deg must be in 0..%.1f" % ROLL_MAX_DEG)
        return plan
    roll_deg = float(roll_deg)
    if not _number(arm_swing_deg) \
            or not 0.0 <= float(arm_swing_deg) <= ARM_SWING_MAX_DEG:
        errors.append("arm_swing_deg must be in 0..%.1f"
                      % ARM_SWING_MAX_DEG)
        return plan
    arm_swing_deg = float(arm_swing_deg)
    inputs = {"leg_length": leg_length, "thigh": thigh, "shin": shin,
              "stride_length": stride_length,
              "steps_per_second": steps_per_second,
              "ground_y": ground_y, "foot_lift": foot_lift, "fps": fps,
              "cycles": cycles, "start_x": start_x,
              "direction": direction, "lean_deg": lean_deg,
              "sway_fraction": sway_fraction, "roll_deg": roll_deg,
              "arm_swing_deg": arm_swing_deg}
    plan.update({"ok": True, "fingerprint": _fingerprint(inputs),
                 "kind": "walk_cycle", "cycle_s": _round(cycle_s),
                 "duration_s": _round(duration_s),
                 "frames": int(round(duration_s * fps)),
                 "speed_px_s": _round(speed_px_s),
                 "distance_px": _round(stride_length * cycles),
                 "stance_fraction": STANCE_FRACTION,
                 "local_only": True, "paid_routes": False})
    plan.update(inputs)
    return plan


# اسم قصير للباني نفسه.
plan = walk_cycle_plan


def _smoothstep(v):
    v = _clamp(v, 0.0, 1.0)
    return v * v * (3.0 - 2.0 * v)


def _foot_pitch(u):
    """ميل القدم بالدرجات عند الطور المحلي u في [0, 1].

    خطي مقطعيًا عبر FOOT_PITCH_KEYS: كعب (+25)، مسطحة
    في منتصف الوقوف (0)، دفع أصابع (-35)، ثم عودة
    التأرجح نحو الضربة التالية.
    """
    keys = FOOT_PITCH_KEYS
    if u <= keys[0][0]:
        return float(keys[0][1])
    for (u0, p0), (u1, p1) in zip(keys, keys[1:]):
        if u <= u1:
            f = (u - u0) / (u1 - u0) if u1 > u0 else 0.0
            return p0 + (p1 - p0) * f
    return float(keys[-1][1])


def _solve_leg(plan, u):
    """حلّ رجل واحدة عند الطور المحلي u في [0, 1].

    يعيد علامة الوقوف وموضع القدم (x بالنسبة للورك،
    y مطلق) وميلها — لا ارتفاع الورك، فهو مشترك بين
    الرجلين ويُحلّ من الرجل الواقفة في :func:`walk_solve`.
    القدم الواقفة تنتقل من +0.3·stride أمامًا عند ضربة
    الكعب إلى -0.3·stride خلفًا عند الدفع — وهذا المدى
    (كسر الوقوف × الخطوة / 2) هو بالضبط ما يتقدمه
    الورك أثناء الوقوف، فيبقى القدم ثابتًا في العالم؛
    والمتأرجحة تتحرك بـ smoothstep وترتفع بجيب يبلغ
    ذروته منتصف التأرجح.
    """
    leg = float(plan["leg_length"])
    stride = float(plan["stride_length"])
    ground_y = float(plan["ground_y"])
    stance = u < STANCE_FRACTION
    # نصف مدى الوقوف: الورك يتقدم STANCE_FRACTION·stride
    # أثناء الوقوف، فالقدم الواقفة تتحرك نسبيًا بالقدر نفسه.
    half = STANCE_FRACTION * stride / 2.0
    if stance:
        fx = half - 2.0 * half * (u / STANCE_FRACTION)
        fy = ground_y
    else:
        v = (u - STANCE_FRACTION) / (1.0 - STANCE_FRACTION)
        fx = -half + 2.0 * half * _smoothstep(v)
        fy = ground_y + float(plan["foot_lift"]) * math.sin(math.pi * v)
    return {"u": _round(u), "stance": bool(stance),
            "foot": (_round(fx), _round(fy)),
            "pitch_deg": _round(_foot_pitch(u)),
            "knee": None, "knee_flex_deg": None, "reach": None}


def walk_solve(plan, phase):
    """حلّ المشية عند طور الدورة phase في [0, 1).

    الورك يجلس على أعلى ما تسمح به أبعد قدم واقفة:
    ``h = 0.98 * sqrt(L^2 - d^2)`` حيث d أبعد قدم
    واقفة عن تحت الورك، مع ليونة ركبة 2٪ فلا تُقفل
    الركبة أبدًا. والورك ينزل مبكرًا بما يكفي لتبلغ
    القدم المتأرجحة ضربتها التالية — فهو الأدنى بين
    ارتفاع الوقوف والارتفاع الذي تسمح به القدم
    المتأرجحة — وهذا انتقال الوزن إلى الضربة، فلا
    تقفز القدم عند الضربة وكل وضع محلول هندسيًا ممكن.
    كل ركبة من IK بعظمتين، والركبة أمام خط الورك–قدم.
    الجذع: تمايل جانبي جيبي فوق قدم الوقوف، ولفّ معه،
    وانحناء أمامي ثابت من الخطة مع تموّج ±1° بضعف
    تردد الخطوة، وذراعان تتأرجحان عكس رجل الجهة نفسها.
    دالة خالصة: نفس الطور يعطي دائمًا نفس الوضع.
    """
    _validate_plan(plan)
    phase = float(phase) % 1.0
    leg = float(plan["leg_length"])
    thigh = float(plan["thigh"])
    shin = float(plan["shin"])
    ground_y = float(plan["ground_y"])
    legs = {}
    for name, offset in (("left", 0.0), ("right", 0.5)):
        legs[name] = _solve_leg(plan, (phase + offset) % 1.0)
    reaches = [abs(leg_d["foot"][0]) for leg_d in legs.values()
               if leg_d["stance"]]
    d_max = max(reaches) if reaches else 0.0
    hip_height = KNEE_SOFTNESS * math.sqrt(
        max(leg * leg - d_max * d_max, 0.0))
    # انتقال الوزن: القدم المتأرجحة يجب أن تبلغ ضربتها
    # التالية بهذا الارتفاع، فينزل الورك نحو الضربة.
    reach_limit = KNEE_SOFTNESS * leg
    for leg_d in legs.values():
        if leg_d["stance"]:
            continue
        fx, fy = leg_d["foot"]
        allowed = (fy - ground_y) + math.sqrt(max(
            reach_limit * reach_limit - fx * fx, 0.0))
        hip_height = min(hip_height, allowed)
    hip_y = ground_y + hip_height
    for leg_d in legs.values():
        fx, fy = leg_d["foot"]
        dist = math.hypot(fx, hip_height - (fy - ground_y))
        dist = min(dist, leg)
        theta = math.atan2((fy - ground_y) - hip_height, fx)
        cos_a = (thigh * thigh + dist * dist - shin * shin) \
            / (2.0 * thigh * dist) if dist > 0 else 1.0
        alpha = math.acos(_clamp(cos_a, -1.0, 1.0))
        kx = thigh * math.cos(theta + alpha)
        ky = hip_height + thigh * math.sin(theta + alpha)
        cos_i = (thigh * thigh + shin * shin - dist * dist) \
            / (2.0 * thigh * shin)
        interior = math.acos(_clamp(cos_i, -1.0, 1.0))
        leg_d["knee"] = (_round(kx), _round(ground_y + ky))
        leg_d["knee_flex_deg"] = _round(180.0 - math.degrees(interior))
        leg_d["reach"] = _round(dist)
    # --- الجذع: موازنة فوق قدم الوقوف ---
    # الجيب sin(2π·phase): أقصى تمايل عند دعم الرجل اليسرى،
    # وأقصى عكسه عند دعم اليمنى؛ واللفّ معه بالطور نفسه.
    wave = math.sin(2.0 * math.pi * phase)
    sway_x = float(plan["sway_fraction"]) * leg * wave
    roll = float(plan["roll_deg"]) * wave
    # تموّج الانحناء بضعف تردد الخطوة: أعمق عند الدعم المزدوج.
    lean = float(plan["lean_deg"]) \
        + 1.0 * math.cos(4.0 * math.pi * phase)
    # الذراعان عكس رجل الجهة نفسها: اليسرى مع اليمنى.
    arm_left = float(plan["arm_swing_deg"]) * math.sin(
        2.0 * math.pi * ((phase + 0.5) % 1.0))
    arm_right = float(plan["arm_swing_deg"]) * math.sin(
        2.0 * math.pi * phase)
    return {"phase": _round(phase),
            "distance_px": _round(phase * float(plan["stride_length"])),
            "hip_height": _round(hip_height),
            "hip_y": _round(hip_y),
            "legs": legs,
            "torso": {"lean_deg": _round(lean),
                      "sway_x": _round(sway_x),
                      "roll_deg": _round(roll),
                      "bob_px": _round(hip_height),
                      "arm_left_deg": _round(arm_left),
                      "arm_right_deg": _round(arm_right)}}


# اسم قصير للحالّ نفسه.
solve = walk_solve


def walk_keyframes(plan):
    """Keyframes لكل إطار في الخطة — إخراج خط الأنابيب.

    كل إطار: ``{"frame", "t", "phase", "hip": [x, y],
    "legs": {...}, "torso": {...}}`` بإحداثيات العالم
    (x من ``start_x`` في اتجاه ``direction``، وy لأعلى
    من ``ground_y``). الإطار الأخير طور 0 من الدورة
    التالية — فالدورة تُغلق على نفس الوضع منزاحًا
    بمقدار stride كامل.
    """
    _validate_plan(plan)
    frames = int(plan["frames"])
    fps = int(plan["fps"])
    direction = int(plan["direction"])
    start_x = float(plan["start_x"])
    stride = float(plan["stride_length"])
    out = []
    for i in range(frames + 1):
        t = i / fps
        phase = (t / float(plan["cycle_s"])) % 1.0
        pose = walk_solve(plan, phase)
        cycle_index = int(t // float(plan["cycle_s"]))
        hip_x = start_x + direction * (
            cycle_index * stride + pose["distance_px"])
        legs = {}
        for name, leg_d in pose["legs"].items():
            fx, fy = leg_d["foot"]
            kx, ky = leg_d["knee"]
            legs[name] = {
                "stance": leg_d["stance"],
                "foot": [_round(hip_x + direction * fx), _round(fy)],
                "foot_rel": [_round(fx), _round(fy)],
                "knee": [_round(hip_x + direction * kx), _round(ky)],
                "pitch_deg": leg_d["pitch_deg"],
                "knee_flex_deg": leg_d["knee_flex_deg"],
                "reach": leg_d["reach"]}
        out.append({"frame": i, "t": _round(t), "phase": pose["phase"],
                    "hip": [_round(hip_x), pose["hip_y"]],
                    "hip_height": pose["hip_height"],
                    "legs": legs, "torso": pose["torso"]})
    return {"kind": "walk_cycle_keyframes", "capability": CAPABILITY,
            "fps": fps, "frames": frames,
            "duration_s": float(plan["duration_s"]),
            "cycles": int(plan["cycles"]),
            "stride_length": stride, "frames_out": out}


def walk_to_rig_inputs(plan):
    """حوّل الدورة إلى مدخلات ``rig.solve_sequence``.

    الجذر = الورك في العالم؛ والأطراف = الرجلان بهدف
    القدم في العالم؛ ونوافذ القفل = أطوار الوقوف، حيث
    القدم ثابتة في العالم. المفاتيح متناثرة (لا مفتاح
    لكل إطار — فـ ``rig`` يقبل 50 مفتاحًا لكل مسار):
    الجذر كل 5 إطارات، والرجل عند حدود الوقوف/التأرجح
    وكل 3 إطارات داخل التأرجح؛ والوقوف خطي تمامًا
    فلا يفقد شيئًا، والتأرجح يُستوفى بخطأ دون بكسل
    واحد. يعيد ``{"frames", "root", "limbs"}`` بصيغة
    ``rig_motion.rig``. حد 120 إطارًا من ``rig`` —
    الخطة الأطول ترفع ValueError.
    """
    _validate_plan(plan)
    frames = int(plan["frames"])
    if frames > RIG_MAX_FRAMES:
        raise ValueError(
            "walk_cycle rig export: %d frames exceeds the rig limit "
            "of %d; use fewer cycles or a lower fps" % (frames,
                                                        RIG_MAX_FRAMES))
    keys = walk_keyframes(plan)["frames_out"][:frames]
    root = [{"frame": i, "xy": keys[i]["hip"]}
            for i in range(0, frames, 5)]
    if root[-1]["frame"] != frames - 1:
        root.append({"frame": frames - 1,
                     "xy": keys[frames - 1]["hip"]})
    limbs = []
    for name in ("left", "right"):
        key_frames = {0, frames - 1}
        for i in range(0, frames, 3):
            key_frames.add(i)
        for i in range(1, frames):
            if keys[i]["legs"][name]["stance"] \
                    != keys[i - 1]["legs"][name]["stance"]:
                key_frames.add(i - 1)
                key_frames.add(i)
        targets = [{"frame": i,
                    "xy": keys[i]["legs"][name]["foot"]}
                   for i in sorted(key_frames)]
        locks = []
        run_start = None
        prev_xy = None
        for f in keys:
            stance = f["legs"][name]["stance"]
            xy = f["legs"][name]["foot"]
            if stance and run_start is None:
                run_start, prev_xy = f["frame"], xy
            elif stance and abs(xy[0] - prev_xy[0]) > 1e-4:
                # قدم واقفة لا تنزلق أبدًا؛ أي تغيّر هنا خطأ داخلي.
                raise ValueError(
                    "walk_cycle rig export: stance foot moved at "
                    "frame %d" % f["frame"])
            elif not stance and run_start is not None:
                locks.append({"start": run_start, "stop": f["frame"],
                              "xy": prev_xy})
                run_start = None
        if run_start is not None:
            locks.append({"start": run_start, "stop": frames,
                          "xy": prev_xy})
        limbs.append({"id": "%s_leg" % name, "anchor": [0.0, 0.0],
                      "targets": targets, "a": float(plan["thigh"]),
                      "b": float(plan["shin"]), "bend": 1,
                      "target_space": "world", "locks": locks})
    return {"frames": frames, "root": root, "limbs": limbs}


# ---------------------------------------------------------------------------
# الفحص
# ---------------------------------------------------------------------------

def _finding(code, severity, message, hint=""):
    return {"code": code, "severity": severity, "message": message,
            "hint": hint}


def walk_cycle_check(plan, frames=None, samples=120):
    """افحص دورة مشي: قواعد تُمنع التسليم إن كُسرت.

    يفحص عينات على الدورة كلها (أو keyframes معطاة):
    قدم تحت الأرض، ميل قدم فوق الحد، ركبة مقفلة أو
    مثنية فوق الحد، ورك تحت الحد الأدنى، جذع خارج حدود
    الموازنة، انزلاق قدم واقفة في العالم، ودورة لا تُغلق
    (وضع الطور 1 ≠ الطور 0 منزاحًا بخطوة). يعيد ``{"ok",
    "errors", "warnings", "findings", "bob_px", "max_slide_px",
    "hip_height_min", "hip_height_max"}``.
    """
    _validate_plan(plan)
    findings = []
    leg = float(plan["leg_length"])
    ground_y = float(plan["ground_y"])
    if frames is None:
        poses = []
        for i in range(samples + 1):
            phase = i / samples
            pose = walk_solve(plan, phase)
            # إحداثيات عالم الدورة الواحدة: x من 0، والقدم
            # العالمية = تقدم الورك + موضع القدم النسبي.
            cycle_x = phase * float(plan["stride_length"])
            world = {name: cycle_x + leg_d["foot"][0]
                     for name, leg_d in pose["legs"].items()}
            poses.append((i, phase, pose, world))
    else:
        poses = []
        for f in frames:
            pose = walk_solve(plan, f["phase"])
            world = {name: f["legs"][name]["foot"][0]
                     for name in pose["legs"]}
            poses.append((f["frame"], f["phase"], pose, world))
    worst = {}

    def note(code, severity, message, hint=""):
        if code not in worst:
            worst[code] = _finding(code, severity, message, hint)

    hip_heights = []
    stance_world = {"left": [], "right": []}
    for idx, phase, pose, world in poses:
        hip_heights.append(pose["hip_height"])
        torso = pose["torso"]
        if abs(torso["lean_deg"]) > LEAN_MAX_DEG + 1.0 + 1e-9:
            note("walk-torso-lean", "error",
                 "torso lean %.1f deg at phase %.2f exceeds %.1f"
                 % (torso["lean_deg"], phase, LEAN_MAX_DEG),
                 "lower lean_deg")
        if abs(torso["roll_deg"]) > ROLL_MAX_DEG + 1e-9:
            note("walk-torso-roll", "error",
                 "torso roll %.1f deg at phase %.2f exceeds %.1f"
                 % (torso["roll_deg"], phase, ROLL_MAX_DEG),
                 "lower roll_deg")
        if abs(torso["sway_x"]) > SWAY_MAX_FRACTION * leg + 1e-9:
            note("walk-torso-sway", "error",
                 "torso sway %.2f px at phase %.2f exceeds %.0f%% "
                 "of leg length"
                 % (torso["sway_x"], phase, SWAY_MAX_FRACTION * 100),
                 "lower sway_fraction")
        if abs(torso["arm_left_deg"]) > ARM_SWING_MAX_DEG + 1e-9 \
                or abs(torso["arm_right_deg"]) > ARM_SWING_MAX_DEG + 1e-9:
            note("walk-arm-swing", "error",
                 "arm swing exceeds %.1f deg at phase %.2f"
                 % (ARM_SWING_MAX_DEG, phase),
                 "lower arm_swing_deg")
        for name, leg_d in pose["legs"].items():
            fx, fy = leg_d["foot"]
            if fy < ground_y - 1e-6:
                note("walk-foot-below-ground", "error",
                     "%s foot at y %.2f is below the ground (%.2f) "
                     "at phase %.2f" % (name, fy, ground_y, phase),
                     "raise foot_lift or shorten the stride")
            if abs(leg_d["pitch_deg"]) > PITCH_LIMIT_DEG + 1e-9:
                note("walk-foot-pitch", "error",
                     "%s foot pitched %.1f deg at phase %.2f, past "
                     "the %.0f deg limit"
                     % (name, leg_d["pitch_deg"], phase,
                        PITCH_LIMIT_DEG),
                     "keep the heel-peel pitch inside -45..+45 deg")
            flex = leg_d["knee_flex_deg"]
            if flex is not None and not 0.0 < flex <= MAX_KNEE_FLEX_DEG:
                note("walk-knee-flex", "error",
                     "%s knee flex %.1f deg at phase %.2f is outside "
                     "(0, %.0f]" % (name, flex, phase,
                                    MAX_KNEE_FLEX_DEG),
                     "a locked (0 deg) or over-bent knee means the "
                     "stride is unreachable")
            if leg_d["stance"]:
                stance_world[name].append(
                    (idx, world[name], fy, phase))
    hip_min = min(hip_heights)
    hip_max = max(hip_heights)
    if hip_min < HIP_MIN_FRACTION * leg - 1e-9:
        note("walk-hip-low", "error",
             "hip height %.2f px is below %.0f%% of leg length "
             "(%.2f px)" % (hip_min, HIP_MIN_FRACTION * 100,
                            HIP_MIN_FRACTION * leg),
             "shorten the stride so the stance leg can reach")
    if hip_max > KNEE_SOFTNESS * leg + 1e-9:
        note("walk-hip-high", "error",
             "hip height %.2f px exceeds the %.0f%% knee-softness "
             "ceiling (%.2f px)"
             % (hip_max, KNEE_SOFTNESS * 100, KNEE_SOFTNESS * leg),
             "the hip must sit below the straight-leg reach")
    max_slide = 0.0
    for name, points in stance_world.items():
        for (i0, x0, _y0, _p0), (i1, x1, _y1, _p1) in zip(
                points, points[1:]):
            # قدم واقفة: نفس الموضع في العالم بين عينتين
            # متتاليتين زمنيًا؛ ونافذتا وقوف منفصلتان لا تُقارنان.
            if i1 != i0 + 1:
                continue
            max_slide = max(max_slide, abs(x1 - x0))
    if max_slide > 1e-4:
        note("walk-foot-slide", "error",
             "stance foot slides %.4f px in world space"
             % max_slide,
             "the planted foot must stay fixed while the hip "
             "travels over it")
    # إغلاق الدورة: الطور 1 هو الطور 0 منزاحًا بخطوة كاملة.
    first = walk_solve(plan, 0.0)
    last = walk_solve(plan, 1.0)
    if first["legs"]["left"]["foot"] != last["legs"]["left"]["foot"] \
            or first["legs"]["right"]["foot"] \
            != last["legs"]["right"]["foot"] \
            or abs(first["hip_height"] - last["hip_height"]) > 1e-9:
        note("walk-loop-open", "error",
             "phase 1.0 does not match phase 0.0 shifted by one "
             "stride; the cycle jumps at the seam",
             "the solver must be periodic in phase")
    findings = list(worst.values())
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "bob_px": _round(hip_max - hip_min),
            "hip_height_min": _round(hip_min),
            "hip_height_max": _round(hip_max),
            "max_slide_px": _round(max_slide),
            "samples": len(poses)}


def walk_cycle_report(plan):
    """تقرير كامل: فحص + نص."""
    check = walk_cycle_check(plan)
    result = {"capability": CAPABILITY,
              "duration_s": plan.get("duration_s"),
              "frames": plan.get("frames"),
              "cycles": plan.get("cycles"),
              "speed_px_s": plan.get("speed_px_s"),
              "distance_px": plan.get("distance_px"),
              "bob_px": check["bob_px"],
              "hip_height_min": check["hip_height_min"],
              "hip_height_max": check["hip_height_max"],
              "max_slide_px": check["max_slide_px"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"] and bool(plan.get("ok"))}
    result["text"] = walk_cycle_text(plan)
    return result


def walk_cycle_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    check = walk_cycle_check(plan)
    ok = check["ok"] and bool(plan.get("ok"))
    lines = ["دورة مشي: %d دورة / %s ث / %s إطار، سرعة %s بكسل/ث، "
             "تمايل ورك %s بكسل، انزلاق قدم %s بكسل، %d خطأ — %s"
             % (plan.get("cycles"), plan.get("duration_s"),
                plan.get("frames"), plan.get("speed_px_s"),
                check["bob_px"], check["max_slide_px"],
                check["errors"], "تُسلَّم" if ok else "ممنوعة التسليم")]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    if ok:
        lines.append("الدورة تُغلق بلا قفزة، والقدم الواقفة لا تنزلق، "
                     "والجذع داخل حدود الموازنة.")
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _walk_cycle_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("walk_cycle needs a dict payload")
    spec = payload.get("spec", payload)
    if not isinstance(spec, dict):
        raise ValueError("walk_cycle spec must be a dict")
    return walk_cycle_report(walk_cycle_plan(**spec))


HANDLERS = {CAPABILITY: _walk_cycle_handler}
INFO = {
    CAPABILITY: ("دورة مشي إجرائية + موازنة جذع: أطوار تلامس/"
                 "تأرجح وkeyframes لخط الأنابيب",
                 "leg_length?, stride_length?, steps_per_second?, "
                 "fps?, cycles?/duration_s?, start_x?, direction?, "
                 "lean_deg?, sway_fraction?, roll_deg?, "
                 "arm_swing_deg?"),
}
