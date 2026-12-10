"""بوابة تحوّل الشكل: مورف مضلّع إلى مضلّع بقياس حقيقي.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة بوابة
``morph_*`` في القلم الحي (نموذج flubber: إعادة أخذ عيّنات
المحيط بطول القوس، محاذاة اتجاه اللف ونقطة البداية لأقل
سفر، استيفاء مُنعّم، ثم حكم مقاس على الإطارات). الفكرة
والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة قياسية فقط،
بلا استيراد من القلم وبلا نسخ حرفي.

الضمانات الست: إعلان الفيلم والمورف، مضلّعان حقيقيان
بسيطان، ثلاثة إطارات فأكثر بعدد نقاط واحد، هبوط أول/آخر
إطار على الشكلين، لا تقاطع ذاتي ولا انهيار مساحة، سفر
النقطة محدود واكتمال المهمة. التعبئة/الرسم للعارض لا هنا.
"""

import bisect
import math

GUARANTEES = (
    ("declared", "الفيلم والمورف مُعلنان بالاسم"),
    ("shapes", "المضلّعان الطرفيان حقيقيان وبسيطان"),
    ("frames", "ثلاثة إطارات فأكثر بعدد نقاط واحد"),
    ("endpoints", "أول وآخر إطار يهبطان على الشكلين"),
    ("topology", "لا إطار يتقاطع ذاتيًا أو تنهار مساحته"),
    ("output", "سفر النقطة محدود والمهمة مكتملة"),
)
STATUSES = ("completed", "failed")
MIN_POINTS = 8
MIN_FRAMES = 3
ENDPOINT_TOL = 0.02      # خطأ الهبوط/القطر: فوقه خطأ
ENDPOINT_WARN = 0.005    # فوقه تحذير
AREA_MIN = 0.35          # أقل نسبة مساحة إطار لأكبر الطرفين
AREA_WARN = 0.55
STEP_WARN = 0.12         # أكبر قفزة نقطة/القطر بين إطارين
STEP_MAX = 0.30


# ------------------------------------------------------------ هندسة أساسية

def _clean_polygon(value):
    """قائمة نقاط [x, y] رقمية → [(x, y)] أو None إن فسدت."""
    if not isinstance(value, (list, tuple)) or len(value) < 3:
        return None
    pts = []
    for item in value:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            return None
        coords = []
        for v in item:
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                return None
            if not math.isfinite(float(v)):
                return None
            coords.append(float(v))
        pts.append((coords[0], coords[1]))
    if len(pts) > 3 and pts[0] == pts[-1]:
        pts.pop()
    return pts if len(pts) >= 3 else None


def _signed_area(pts):
    return 0.5 * sum(
        pts[i][0] * pts[(i + 1) % len(pts)][1]
        - pts[(i + 1) % len(pts)][0] * pts[i][1]
        for i in range(len(pts)))


def _orient(a, b, c):
    return ((b[0] - a[0]) * (c[1] - a[1])
            - (b[1] - a[1]) * (c[0] - a[0]))


def count_crossings(pts):
    """عدد تقاطعات حواف مضلّع مغلق غير المتجاورة (تقاطع صارم)."""
    n = len(pts)
    total = 0
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            c, d = pts[j], pts[(j + 1) % n]
            s1, s2 = _orient(c, d, a), _orient(c, d, b)
            s3, s4 = _orient(a, b, c), _orient(a, b, d)
            if (s1 and s2 and s3 and s4
                    and (s1 > 0) != (s2 > 0)
                    and (s3 > 0) != (s4 > 0)):
                total += 1
    return total


def resample_outline(pts, points):
    """أعد أخذ عيّنات محيط مغلق إلى ``points`` نقطة متساوية القوس.

    يبدأ من أول رأس. بحث ثنائي في أطوال القوس التراكمية.
    مدخل فاسد يرفع ``ValueError``.
    """
    poly = _clean_polygon(pts)
    if poly is None:
        raise ValueError("gates_morph: polygon of >=3 numeric points required")
    if isinstance(points, bool) or not isinstance(points, int) or points < 3:
        raise ValueError("gates_morph: points int >= 3 required")
    cumulative = [0.0]
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        cumulative.append(cumulative[-1] + math.hypot(b[0] - a[0],
                                                      b[1] - a[1]))
    perimeter = cumulative[-1]
    if perimeter <= 0:
        raise ValueError("gates_morph: polygon has zero perimeter")
    out = []
    for k in range(points):
        target = perimeter * k / points
        seg = min(bisect.bisect_right(cumulative, target) - 1,
                  len(poly) - 1)
        seg_len = cumulative[seg + 1] - cumulative[seg]
        frac = 0.0 if seg_len == 0 else (target - cumulative[seg]) / seg_len
        a, b = poly[seg], poly[(seg + 1) % len(poly)]
        out.append([a[0] + (b[0] - a[0]) * frac,
                    a[1] + (b[1] - a[1]) * frac])
    return out


def _align_target(source, target):
    """وحّد اتجاه اللف ثم دوّر بداية الهدف لأقل مجموع سفر تربيعي."""
    src = [tuple(p) for p in source]
    tgt = [tuple(p) for p in target]
    if (_signed_area(src) > 0) != (_signed_area(tgt) > 0):
        tgt = [tgt[0]] + tgt[1:][::-1]
    n = len(src)
    best_shift, best_cost = 0, None
    for shift in range(n):
        cost = sum((src[i][0] - tgt[(i + shift) % n][0]) ** 2
                   + (src[i][1] - tgt[(i + shift) % n][1]) ** 2
                   for i in range(n))
        if best_cost is None or cost < best_cost:
            best_shift, best_cost = shift, cost
    return [list(tgt[(i + best_shift) % n]) for i in range(n)]


def _measure(frames, source, target):
    """حقائق مقاسة: هبوط الطرفين، أنحف مساحة، تقاطعات، أكبر قفزة.

    كل النسب مقسومة على قطر صندوق الإطارات كلها (أو على أكبر
    مساحة طرفية للمساحة) فالعتبات مستقلة عن مقياس الرسم.
    """
    flat = [p for frame in frames for p in frame]
    if flat:
        width = max(p[0] for p in flat) - min(p[0] for p in flat)
        height = max(p[1] for p in flat) - min(p[1] for p in flat)
        diag = max(math.hypot(width, height), 1e-9)
    else:
        diag = 1.0
    areas = [abs(_signed_area([tuple(p) for p in f])) for f in frames]
    base = max(abs(_signed_area([tuple(p) for p in source])),
               abs(_signed_area([tuple(p) for p in target])), 1e-9)
    step = 0.0
    for prev, nxt in zip(frames, frames[1:]):
        for p, q in zip(prev, nxt):
            step = max(step, math.hypot(q[0] - p[0], q[1] - p[1]))
    landing = 0.0
    if frames:
        for frame, ref in ((frames[0], source), (frames[-1], target)):
            for p, q in zip(frame, ref):
                landing = max(landing, math.hypot(p[0] - q[0], p[1] - q[1]))
    return {
        "frame_count": len(frames),
        "point_count": len(frames[0]) if frames else 0,
        "diag": round(diag, 6),
        "endpoint_error": round(landing / diag, 6),
        "area_ratio_min": round(min(areas) / base, 6) if areas else None,
        "self_intersections": sum(
            count_crossings([tuple(p) for p in f]) for f in frames),
        "step_max": round(step / diag, 6),
    }


def morph_outlines(from_pts, to_pts, points=64, frames=9):
    """حوّل مضلّعًا مغلقًا إلى آخر فعليًا.

    إعادة عيّنات الطرفين لعدد النقاط نفسه، محاذاة لف/بداية،
    استيفاء خطي بتخفيف smoothstep عبر ``frames`` إطارًا.
    يعيد الإطارات والطرفين المحاذيين والحقائق المقاسة.
    """
    if isinstance(frames, bool) or not isinstance(frames, int) \
            or frames < MIN_FRAMES:
        raise ValueError("gates_morph: frames int >= %d" % MIN_FRAMES)
    if isinstance(points, bool) or not isinstance(points, int) \
            or points < MIN_POINTS:
        raise ValueError("gates_morph: points int >= %d" % MIN_POINTS)
    source = resample_outline(from_pts, points)
    target = _align_target(source, resample_outline(to_pts, points))
    out = []
    for k in range(frames):
        t = k / (frames - 1)
        eased = t * t * (3.0 - 2.0 * t)
        out.append([[a[0] + (b[0] - a[0]) * eased,
                     a[1] + (b[1] - a[1]) * eased]
                    for a, b in zip(source, target)])
    return {"frames": out, "source": source, "target": target,
            "facts": _measure(out, source, target)}


# ------------------------------------------------------------ البوابة

def _evaluate(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    d = d if isinstance(d, dict) else {}
    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    morph = d.get("morph") if isinstance(d.get("morph"), dict) else {}
    measured = d.get("measured") if isinstance(d.get("measured"), dict) else {}

    film_ok = bool(str(film.get("name", "") or "").strip())
    if not film_ok:
        add("morph-no-film", "error", "لا اسم فيلم مُعلن لهذا المورف",
            "سمِّ الفيلم الذي ينتمي إليه المورف", "declared")
    name_ok = bool(str(morph.get("name", "") or "").strip())
    if not name_ok:
        add("morph-no-name", "error", "لا اسم مورف مُعلن",
            "سمِّ المورف لتستشهد به اللقطات", "declared")

    shapes = {}
    shapes_ok = True
    for label in ("from", "to"):
        poly = _clean_polygon(morph.get(label))
        shapes[label] = poly
        if poly is None or abs(_signed_area(poly)) <= 0 \
                or count_crossings(poly):
            shapes_ok = False
            add("morph-bad-%s-shape" % label, "error",
                "مضلّع %s مفقود أو منحلّ أو متقاطع ذاتيًا" % label,
                "أعلن مضلّعًا مغلقًا بسيطًا بمساحة حقيقية", "shapes")

    raw_frames = d.get("frames") if isinstance(d.get("frames"), list) else []
    frames, counts = [], set()
    frames_ok = len(raw_frames) >= MIN_FRAMES
    for raw in raw_frames:
        poly = _clean_polygon(raw)
        if poly is None:
            frames_ok = False
            continue
        frames.append([list(p) for p in poly])
        counts.add(len(poly))
    if len(counts) != 1 or (counts and min(counts) < MIN_POINTS):
        frames_ok = False
    if not frames_ok:
        add("morph-bad-frames", "error",
            "يلزم >= %d إطارات بعدد نقاط واحد >= %d، وصل %d إطارًا "
            "بأعداد %s" % (MIN_FRAMES, MIN_POINTS, len(raw_frames),
                           sorted(counts)),
            "سلّم إطارات morph_outlines بعدد واحد طوال الطريق", "frames")

    facts = {"frame_count": len(frames), "point_count": 0, "diag": None,
             "endpoint_error": None, "area_ratio_min": None,
             "self_intersections": None, "step_max": None}
    endpoints_ok = topology_ok = travel_ok = False
    if shapes_ok and frames_ok:
        count = len(frames[0])
        ref_from = resample_outline(shapes["from"], count)
        ref_to = _align_target(ref_from,
                               resample_outline(shapes["to"], count))
        facts = _measure(frames, ref_from, ref_to)

        endpoints_ok = True
        if facts["endpoint_error"] > ENDPOINT_TOL:
            endpoints_ok = False
            add("morph-endpoint-miss", "error",
                "أول/آخر إطار يبعد %.1f%% من القطر عن شكله الطرفي"
                % (facts["endpoint_error"] * 100),
                "يجب أن يبدأ المورف ويهبط على شكليه", "endpoints")
        elif facts["endpoint_error"] > ENDPOINT_WARN:
            endpoints_ok = False
            add("morph-endpoint-thin", "warning",
                "هبوط الطرفين منحرف %.2f%%"
                % (facts["endpoint_error"] * 100),
                "اهبط تمامًا على الشكلين الطرفيين", "endpoints")

        topology_ok = True
        if facts["self_intersections"]:
            topology_ok = False
            add("morph-self-intersecting", "error",
                "%d تقاطع حواف: الشكل ينطوي على نفسه"
                % facts["self_intersections"],
                "أعد محاذاة نقطة البداية أو زد الإطارات", "topology")
        if facts["area_ratio_min"] < AREA_MIN:
            topology_ok = False
            add("morph-area-collapse", "error",
                "إطار يحتفظ بـ%.0f%% فقط من مساحة الطرفين"
                % (facts["area_ratio_min"] * 100),
                "يجب ألا ينهار الشكل في منتصف المورف", "topology")
        elif facts["area_ratio_min"] < AREA_WARN:
            topology_ok = False
            add("morph-area-thin", "warning",
                "أنحف إطار يحتفظ بـ%.0f%% من مساحة الطرفين"
                % (facts["area_ratio_min"] * 100),
                "راقب الانضغاط عند أنحف إطار", "topology")

        travel_ok = True
        if facts["step_max"] > STEP_MAX:
            travel_ok = False
            add("morph-step-jump", "error",
                "نقطة تقفز %.0f%% من القطر في إطار واحد"
                % (facts["step_max"] * 100),
                "زد الإطارات لتتبع العين الحركة", "output")
        elif facts["step_max"] > STEP_WARN:
            travel_ok = False
            add("morph-step-thin", "warning",
                "أكبر قفزة بين إطارين %.0f%% من القطر"
                % (facts["step_max"] * 100),
                "إطارات أكثر تنعّم السفر", "output")

    status = measured.get("status")
    status_ok = status == "completed"
    if status not in STATUSES:
        add("morph-status-unknown", "error",
            "حالة المورف %r ليست واحدة من %s" % (status, STATUSES),
            "أبلغ completed أو failed بصدق", "output")
    elif not status_ok:
        add("morph-job-failed", "error", "مهمة المورف فشلت",
            "أصلح الفشل قبل تسليم المورف", "output")

    # قبول صريح: إعفاء بكود مطابق وسبب، وإلا خطأ إضافي.
    raw_codes = {f["code"] for f in findings}
    waived, extra = [], []
    accepted = d.get("accepted") if isinstance(d.get("accepted"), list) else []
    for entry in accepted:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({"code": "morph-accept-no-reason",
                          "severity": "error",
                          "message": "قُبلت ملاحظة %r بلا سبب" % (code,),
                          "hint": "اقبل بكودها الدقيق وسبب مكتوب",
                          "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({"code": "morph-accept-unknown-code",
                          "severity": "error",
                          "message": "الكود المقبول %r لا يطابق ملاحظة هنا"
                                     % (code,),
                          "hint": "اقبل فقط ملاحظة رفعتها البوابة فعلًا",
                          "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in findings if f["code"] not in waived] + extra
    complete = bool(film_ok and name_ok and shapes_ok and frames_ok
                    and status_ok)
    verified = bool(endpoints_ok and topology_ok and travel_ok)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("gates_morph: morph plan must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    morph = d.get("morph") if isinstance(d.get("morph"), dict) else {}
    measured = d.get("measured") if isinstance(d.get("measured"), dict) else {}
    accepted = []
    for a in d.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"), "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "morph": {"name": morph.get("name"),
                      "from": morph.get("from"), "to": morph.get("to")},
            "frames": d.get("frames") or [],
            "measured": {"status": measured.get("status")},
            "accepted": accepted}


def morph_plan(d):
    """خطة بوابة مورف واحدة وحكمها.

    ``d``: ``{"film": {"name"}, "morph": {"name", "from", "to"},
    "frames": [...], "measured": {"status"}, "accepted": [...]}``.
    ولّد الإطارات بـ:func:`morph_outlines`. ``morph_ready`` يلزم
    صفر أخطاء + اكتمال + تحقق مقاس (هبوط، لا تقاطع/انهيار،
    سفر محدود)؛ التحذير وحده يسحب التحقق.
    """
    plan = _normalise(d)
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    plan.update({"kind": "shape_morph", "findings": findings,
                 "errors": errors, "warnings": len(findings) - errors,
                 "ok": errors == 0, "waived": waived,
                 "morph_ready": errors == 0 and complete and verified,
                 "complete": complete, "morph_verified": verified,
                 "facts": facts})
    return plan


def morph_check(plan):
    """أعد اشتقاق الحكم من خطة؛ لا تثق بملاحظاتها المخزنة."""
    if not isinstance(plan, dict) or plan.get("kind") != "shape_morph":
        raise ValueError("gates_morph: not a morph_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "waived": waived,
            "morph_ready": errors == 0 and complete and verified,
            "complete": complete, "morph_verified": verified,
            "facts": facts, "coverage": morph_coverage()}


def morph_report(plan):
    """حكم البوابة + عدّ لكل كود + نص ملخص."""
    result = morph_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = morph_text(plan)
    return result


def morph_text(plan):
    result = morph_check(plan)
    lines = ["المورف: %d خطأ، %d تحذير، morph_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["morph_ready"],
                "يُسلَّم" if result["ok"] else "ممنوع التسليم")]
    lines += ["[%s] %s" % (f["code"], f["message"])
              for f in result["findings"]]
    return "\n".join(lines)


def morph_coverage():
    """الضمانات الست منفذة كلها + تغطية خط الإنتاج بصدق."""
    stages = [
        ("declared", "covered", "الفيلم والمورف مُعلنان"),
        ("shapes", "covered", "المضلّعان الطرفيان يُحكمان"),
        ("frames", "covered", "مجموعة الإطارات تُحكم"),
        ("endpoints", "covered", "الهبوط مقاس مقابل الشكلين المعاد عيّنتهما"),
        ("topology", "covered", "التقاطعات والمساحة تُحكم"),
        ("output", "covered", "السفر والحالة يُحكمان"),
        ("morph", "covered", "morph_outlines يحوّل فعليًا"),
        ("render", "new", "تعبئة المحيط مهمة العارض"),
    ]
    return {"total": len(GUARANTEES), "enforced": len(GUARANTEES),
            "guarantees": [g[0] for g in GUARANTEES],
            "pipeline": [{"stage": s, "status": st, "note": note}
                         for s, st, note in stages]}


# ---------------------------------------------------------- ربط السجل

def _round_frames(frames):
    return [[[round(x, 4), round(y, 4)] for x, y in frame]
            for frame in frames]


def _morph_handler(payload):
    """وضعان: توليد من ``from``/``to``، أو حكم على ``frames`` جاهزة.

    توليد: ``{"from", "to", "points"?, "frames"?(عدد), "name"?,
    "film"?}``. حكم: خطة كاملة ``{"film", "morph", "frames",
    "measured", "accepted"?}``. يعيد dict قابلًا لـJSON فيه
    ``ok`` و``findings`` دائمًا.
    """
    if not isinstance(payload, dict):
        raise ValueError("gates_morph needs a dict payload")
    if isinstance(payload.get("frames"), list) and "morph" in payload:
        plan = morph_plan(payload)
        report = morph_report(plan)
        report["capability"] = "motion.shape_morph"
        return report
    if "from" not in payload or "to" not in payload:
        raise ValueError("gates_morph needs {'from', 'to'} to generate "
                         "or a full plan with 'morph' + 'frames' list")
    generated = morph_outlines(payload["from"], payload["to"],
                               points=payload.get("points", 64),
                               frames=payload.get("frames", 9))
    film = payload.get("film")
    film_name = film.get("name") if isinstance(film, dict) else film
    plan = morph_plan({
        "film": {"name": film_name or "white-rose"},
        "morph": {"name": payload.get("name") or "shape-morph",
                  "from": payload["from"], "to": payload["to"]},
        "frames": generated["frames"],
        "measured": {"status": "completed"},
        "accepted": payload.get("accepted") or [],
    })
    report = morph_report(plan)
    report["capability"] = "motion.shape_morph"
    report["frames"] = _round_frames(generated["frames"])
    report["source"] = _round_frames([generated["source"]])[0]
    report["target"] = _round_frames([generated["target"]])[0]
    return report


HANDLERS = {"motion.shape_morph": _morph_handler}
INFO = {
    "motion.shape_morph": (
        "حوّل مضلّعًا إلى آخر (قمر→نجمة) بإعادة عيّنات ومحاذاة "
        "واستيفاء، واحكم على الهبوط والتقاطع والمساحة والسفر",
        "from, to, points?, frames?, name?, film? "
        "| film, morph, frames[], measured, accepted?"),
}
