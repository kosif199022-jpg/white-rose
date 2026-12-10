"""بوابتا الإشارات الصوتية ولقطة السينما.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة فكرتي
``cue_mark_audit`` و``cinema_shot_plan``/``cinema_house_check``
في القلم الحي. الفكرة والعتبات مدروسة؛ الكود هنا من الصفر
بمكتبة قياسية فقط، بلا استيراد من القلم وبلا نسخ حرفي.

قدرتان:

- ``film.cue_mark_audit``: كل إشارة صوتية (cue) يجب أن تقع
  ضمن إطار واحد (``1/fps``) من مرساة: علامة مسماة أو حدّ
  beat (بداية/نهاية)، وإلا فهي يتيمة (orphan). وكل بداية
  beat يجب أن ترافقها إشارة ضمن إطار، وإلا فهي قطع صامت
  (silent cut) ما لم تُعلن في ``allowed_silent``.
- ``film.cinema_shot``: بريف لقطة سينمائية يُكتب قبل الرندر
  (اسم، مدة، تصميم، حركات فيها حركة كاميرا إلزامية من أنواع
  معروفة، إضاءة، تشطيب، عناوين، نوع بمدته) ثم فحص قواعد
  بيت: كاميرا تتحرك ببطء، orbit بين 10 و40 درجة، grain لا
  يتجاوز 0.05، bloom غير مسطح، ضوء رئيسي، haze، ومدة ضمن
  نطاق النوع.

كلا البوابتين على نمط الوردة: plan/check/report/text/coverage
بضمانات مسماة، وإعفاءات ``accepted`` بكود دقيق وسبب مكتوب.
التحذير لا يُسقط ``ok``؛ الخطأ وحده يفعل. الإعفاء يرفع
الملاحظة من الحكم لكنه لا يمحو الحقيقة المقاسة (قوائم
orphans/silent و``*_verified`` تبقى كما هي).
"""

import math

# ------------------------------------------------------------ ثوابت مشتركة

_EPS = 1e-9


def _is_num(value):
    return (not isinstance(value, bool)
            and isinstance(value, (int, float))
            and math.isfinite(float(value)))


def _finding(code, severity, message, hint, guarantee):
    return {"code": code, "severity": severity, "message": message,
            "hint": hint, "guarantee": guarantee}


def _apply_accepted(findings, accepted, prefix):
    """إعفاء صريح: كود مطابق لملاحظة مرفوعة + سبب، وإلا خطأ إضافي.

    يعيد (الملاحظات النهائية، الأكواد المعفاة). الإعفاء يرفع كل
    ملاحظات الكود الواحد من الحكم.
    """
    raw_codes = {f["code"] for f in findings}
    waived, extra = [], []
    entries = accepted if isinstance(accepted, list) else []
    for entry in entries:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append(_finding(
                prefix + "-accept-no-reason", "error",
                "قُبلت ملاحظة %r بلا سبب" % (code,),
                "اقبل بكودها الدقيق وسبب مكتوب", "accepted"))
        elif code not in raw_codes:
            extra.append(_finding(
                prefix + "-accept-unknown-code", "error",
                "الكود المقبول %r لا يطابق ملاحظة هنا" % (code,),
                "اقبل فقط ملاحظة رفعتها البوابة فعلًا", "accepted"))
        elif code not in waived:
            waived.append(code)
    final = [f for f in findings if f["code"] not in waived] + extra
    return final, waived


def _accepted_of(d):
    out = []
    raw = d.get("accepted") if isinstance(d, dict) else None
    for entry in raw or []:
        entry = entry if isinstance(entry, dict) else {}
        out.append({"code": entry.get("code"),
                    "reason": entry.get("reason")})
    return out


def _by_code(findings):
    counts = {}
    for f in findings:
        counts[f["code"]] = counts.get(f["code"], 0) + 1
    return counts


# ============================================================ تدقيق الإشارات

CUE_GUARANTEES = (
    ("anchors", "العلامات وحدود الـbeats مراسٍ صالحة غير سالبة"),
    ("orphans", "لا إشارة أبعد من إطار عن كل مرساة"),
    ("silent", "لا بداية beat بلا إشارة إلا بإعلان allowed_silent"),
    ("tolerance", "التسامح إطار واحد بالضبط: 1/fps وشامل للحد"),
)


def _time_of(entry):
    """وقت من رقم أو dict فيه t/time/start → float أو None."""
    if _is_num(entry):
        return float(entry)
    if isinstance(entry, dict):
        for key in ("t", "time", "start"):
            if _is_num(entry.get(key)):
                return float(entry[key])
    return None


def _parse_cue_inputs(d):
    """فكّ المدخلات المرنة إلى أوقات صالحة + عدّ الفاسد منها.

    marks: dict اسم→وقت، أو list أوقات/‏{name,t}. beats: list
    ‏{start,end} أو أزواج. cues: أرقام أو {t}. allowed_silent:
    أوقات. كل وقت سالب أو غير رقمي يُعدّ فاسدًا ولا يدخل الحساب.
    """
    bad = {"marks": 0, "beats": 0, "cues": 0, "allowed_silent": 0}

    marks_raw = d.get("marks")
    if isinstance(marks_raw, dict):
        mark_entries = list(marks_raw.values())
    elif isinstance(marks_raw, (list, tuple)):
        mark_entries = list(marks_raw)
    elif marks_raw is None:
        mark_entries = []
    else:
        mark_entries, bad["marks"] = [], 1
    mark_times = []
    for entry in mark_entries:
        t = _time_of(entry)
        if t is None or t < 0:
            bad["marks"] += 1
        else:
            mark_times.append(t)

    beats = []
    beats_raw = d.get("beats")
    if beats_raw is None:
        beats_raw = []
    if not isinstance(beats_raw, (list, tuple)):
        beats_raw, bad["beats"] = [], 1
    for entry in beats_raw:
        start = end = None
        if isinstance(entry, dict):
            if _is_num(entry.get("start")):
                start = float(entry["start"])
            if _is_num(entry.get("end")):
                end = float(entry["end"])
        elif isinstance(entry, (list, tuple)) and len(entry) == 2:
            if _is_num(entry[0]) and _is_num(entry[1]):
                start, end = float(entry[0]), float(entry[1])
        if start is None or end is None or start < 0 or end < start:
            bad["beats"] += 1
        else:
            beats.append((start, end))

    def _times(key):
        raw = d.get(key)
        if raw is None:
            raw = []
        if not isinstance(raw, (list, tuple)):
            bad[key] += 1
            return []
        out = []
        for entry in raw:
            t = _time_of(entry)
            if t is None or t < 0:
                bad[key] += 1
            else:
                out.append(t)
        return out

    return mark_times, beats, _times("cues"), _times("allowed_silent"), bad


def _evaluate_cue(d):
    findings = []
    fps = d.get("fps", 30)
    fps_ok = _is_num(fps) and float(fps) > 0
    if not fps_ok:
        findings.append(_finding(
            "cue-bad-fps", "error",
            "fps %r ليس رقمًا موجبًا" % (fps,),
            "أعلن معدل إطارات موجبًا؛ التسامح إطار واحد = 1/fps",
            "tolerance"))
    tol = 1.0 / float(fps) if fps_ok else None

    mark_times, beats, cue_times, allowed, bad = _parse_cue_inputs(d)
    for key, label in (("marks", "علامة"), ("beats", "beat"),
                       ("cues", "إشارة"),
                       ("allowed_silent", "وقت صامت معلن")):
        if bad[key]:
            findings.append(_finding(
                "cue-bad-" + key.replace("_", "-"), "error",
                "%d %s فاسد (غير رقمي أو سالب أو نهاية قبل بداية)"
                % (bad[key], label),
                "أصلح الأوقات: أرقام >= 0 ونهاية beat >= بدايته",
                "anchors"))

    anchors = mark_times + [t for s, e in beats for t in (s, e)]
    orphans, silent = [], []
    if tol is not None:
        for t in cue_times:
            if not anchors or min(abs(t - a) for a in anchors) > tol + _EPS:
                orphans.append(t)
                nearest = (min(abs(t - a) for a in anchors)
                           if anchors else None)
                findings.append(_finding(
                    "cue-orphan", "error",
                    "إشارة عند %.3fs يتيمة: أبعد من إطار (%.4fs) عن "
                    "كل مرساة%s" % (t, tol,
                                     "" if nearest is None else
                                     " (الأقرب %.3fs)" % nearest),
                    "حرّك الإشارة إلى علامة/حدّ beat أو ازرع لها "
                    "علامة مسماة", "orphans"))
        for start, _end in beats:
            if any(abs(c - start) <= tol + _EPS for c in cue_times):
                continue
            if any(abs(a - start) <= tol + _EPS for a in allowed):
                continue
            silent.append(start)
            findings.append(_finding(
                "cue-silent-cut", "error",
                "بداية beat عند %.3fs بلا إشارة ضمن إطار" % start,
                "أضف إشارة عند القطع أو أعلنه في allowed_silent "
                "إن كان الصمت مقصودًا", "silent"))

    counts = {
        "marks": len(mark_times), "beats": len(beats),
        "cues": len(cue_times), "anchors": len(anchors),
        "orphans": len(orphans), "silent": len(silent),
        "allowed_silent": len(allowed),
        "bad_inputs": sum(bad.values()),
    }
    facts = {"fps": float(fps) if fps_ok else None,
             "tolerance_s": round(tol, 6) if tol is not None else None,
             "counts": counts}
    verified = bool(fps_ok and not any(bad.values())
                    and not orphans and not silent)
    final, waived = _apply_accepted(findings, _accepted_of(d), "cue")
    return final, waived, orphans, silent, facts, verified


def cue_audit_plan(d):
    """خطة تدقيق إشارات واحدة وحكمها.

    ``d``: ``{"marks": {name: t} | [t|{name,t}], "beats":
    [{"start","end"}], "cues": [t|{"t"}], "fps"?, "allowed_silent"?,
    "accepted"?}``. ``ok`` = صفر أخطاء بعد الإعفاءات؛
    ``cue_verified`` = الحقيقة المقاسة بلا يتيم ولا صامت ولا
    مدخل فاسد (الإعفاء لا يصنعه).
    """
    if not isinstance(d, dict):
        raise ValueError("gates_cue_cinema: cue audit plan must be a dict")
    plan = {"kind": "cue_mark_audit",
            "marks": d.get("marks") or {},
            "beats": d.get("beats") or [],
            "cues": d.get("cues") or [],
            "fps": d.get("fps", 30),
            "allowed_silent": d.get("allowed_silent") or [],
            "accepted": _accepted_of(d)}
    findings, waived, orphans, silent, facts, verified = \
        _evaluate_cue(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    plan.update({"findings": findings, "errors": errors,
                 "warnings": len(findings) - errors,
                 "ok": errors == 0, "waived": waived,
                 "orphans": orphans, "silent": silent,
                 "counts": facts["counts"], "facts": facts,
                 "cue_verified": verified})
    return plan


def cue_audit_check(plan):
    """أعد اشتقاق الحكم من خطة؛ لا تثق بملاحظاتها المخزنة."""
    if not isinstance(plan, dict) or plan.get("kind") != "cue_mark_audit":
        raise ValueError("gates_cue_cinema: not a cue_audit_plan dict")
    findings, waived, orphans, silent, facts, verified = \
        _evaluate_cue(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "waived": waived, "orphans": orphans, "silent": silent,
            "counts": facts["counts"], "facts": facts,
            "cue_verified": verified, "coverage": cue_coverage()}


def cue_audit_report(plan):
    """حكم التدقيق + عدّ لكل كود + نص ملخص."""
    result = cue_audit_check(plan)
    result["by_code"] = _by_code(result["findings"])
    result["text"] = cue_audit_text(plan)
    return result


def cue_audit_text(plan):
    result = cue_audit_check(plan)
    c = result["counts"]
    lines = ["تدقيق الإشارات: %d إشارة، %d يتيمة، %d قطع صامت، "
             "%d خطأ — %s" % (c["cues"], c["orphans"], c["silent"],
                               result["errors"],
                               "سليم" if result["ok"] else "يحتاج إصلاحًا")]
    lines += ["[%s] %s" % (f["code"], f["message"])
              for f in result["findings"]]
    return "\n".join(lines)


def cue_coverage():
    """الضمانات الأربع منفذة كلها + تغطية خط الإنتاج بصدق."""
    stages = [
        ("anchors", "covered", "العلامات وحدود الـbeats تُفكّ وتُحكم"),
        ("orphans", "covered", "كل إشارة تُقاس لأقرب مرساة"),
        ("silent", "covered", "كل بداية beat تُفحص مقابل الإشارات"),
        ("tolerance", "covered", "إطار واحد 1/fps شامل للحد"),
        ("audio", "new", "تشغيل الصوت/مزامنته مهمة العارض"),
    ]
    return {"total": len(CUE_GUARANTEES), "enforced": len(CUE_GUARANTEES),
            "guarantees": [g[0] for g in CUE_GUARANTEES],
            "pipeline": [{"stage": s, "status": st, "note": note}
                         for s, st, note in stages]}


# ============================================================ لقطة السينما

CINEMA_GUARANTEES = (
    ("brief", "بريف مكتوب قبل الرندر: اسم وتصميم ونوع ومدة"),
    ("camera", "حركة كاميرا إلزامية بطيئة من نوع معروف، orbit 10-40°"),
    ("duration", "المدة ضمن نطاق نوع اللقطة"),
    ("lighting", "ضوء رئيسي وhaze يشكّلان اللقطة"),
    ("finish", "grain ≤ 0.05 وbloom غير مسطح"),
    ("labels", "العناوين داخل الإطار طوال حركة الكاميرا"),
)
CAMERA_KINDS = ("push-in", "drift", "orbit", "pan", "tilt",
                "zoom", "dolly", "tracking")
ORBIT_MIN_DEG = 10.0
ORBIT_MAX_DEG = 40.0
GRAIN_MAX = 0.05
BLOOM_FLAT_MODES = ("flat", "uniform")
BLOOM_KNOWN_MODES = ("edge", "thin", "flat", "uniform", "off")
# مدد الأنواع بالثواني: widget ‏3، سينمائية 4-6، كشف بطيء 8،
# بهامش نصف ثانية حول القيم المفردة. خارج النطاق تحذير لا خطأ.
DURATION_RANGES = {
    "widget": (2.5, 3.5),
    "cinematic": (4.0, 6.0),
    "slow_reveal": (7.0, 9.0),
}
REVEAL_ACTIONS = ("reveal", "appear", "pop-in", "fade-in",
                  "slide-in", "rise", "unfold", "draw-on")
# «الكاميرا تتحرك ببطء» قاعدة كيفية في المصدر؛ هنا تُقاس:
# حركة أقصر من ثانية قفزة، وorbit أسرع من 10°/ثانية دوران حاد.
CAMERA_MIN_SPAN_S = 1.0
ORBIT_MAX_DEG_PER_S = 10.0


def _canon_action(action):
    return str(action or "").strip().lower().replace("_", "-")


def _normalise_cinema(d):
    """بريف خام → خطة موحّدة الشكل (قيم فاسدة تبقى لتُحكم)."""
    if not isinstance(d, dict):
        raise ValueError("gates_cue_cinema: cinema brief must be a dict")
    duration = d.get("duration_s", d.get("duration"))
    kind = str(d.get("kind") or "cinematic").strip().lower()
    fps = d.get("fps", 30)
    width = d.get("width", 1080)
    height = d.get("height", 1920)

    moves = []
    raw_moves = d.get("moves")
    for move in raw_moves if isinstance(raw_moves, (list, tuple)) else []:
        if not isinstance(move, dict):
            moves.append({"element": None, "action": None,
                          "start_s": None, "end_s": None})
            continue
        entry = {"element": move.get("element"),
                 "action": _canon_action(move.get("action")),
                 "start_s": move.get("start_s", 0.0),
                 "end_s": move.get("end_s", duration)}
        for key in ("angle_deg", "parallax_depths"):
            if key in move:
                entry[key] = move[key]
        moves.append(entry)

    lighting = d.get("lighting")
    lighting = dict(lighting) if isinstance(lighting, dict) else {}
    finish_in = d.get("finish")
    finish_in = dict(finish_in) if isinstance(finish_in, dict) else {}
    finish = {"grain": finish_in.get("grain", 0.0),
              "bloom": str(finish_in.get("bloom", "edge")).strip().lower(),
              "vignette": finish_in.get("vignette", 0.35),
              "grade": str(finish_in.get("grade", "") or "")}

    labels = []
    raw_labels = d.get("labels")
    for i, label in enumerate(
            raw_labels if isinstance(raw_labels, (list, tuple)) else []):
        if not isinstance(label, dict):
            labels.append({"x": None, "y": None, "w": None, "h": None,
                           "text": "", "role": "label",
                           "face_camera": True,
                           "layer_id": "label-%d" % i})
            continue
        box = {key: label.get(key) for key in ("x", "y", "w", "h")}
        for key in ("x_end", "y_end"):
            if key in label:
                box[key] = label[key]
        box.update({"text": str(label.get("text", "") or ""),
                    "role": str(label.get("role", "label") or "label"),
                    "face_camera": bool(label.get("face_camera", True)),
                    "layer_id": str(label.get("layer_id")
                                    or "label-%d" % i)})
        labels.append(box)

    frames = None
    if _is_num(duration) and _is_num(fps) and float(fps) > 0:
        frames = int(round(float(duration) * float(fps)))
    return {
        "plan_kind": "cinema_shot",
        "name": str(d.get("name") or "").strip(),
        "kind": kind,
        "duration_s": duration,
        "fps": fps, "frames": frames,
        "width": width, "height": height,
        "design": str(d.get("design") or "").strip(),
        "moves": moves, "lighting": lighting, "finish": finish,
        "labels": labels,
        "assets": [str(a) for a in d.get("assets") or []],
        "output": str(d.get("output") or ""),
        "accepted": _accepted_of(d),
    }


def _evaluate_cinema(plan):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append(_finding(code, severity, message, hint, guarantee))

    name, kind = plan.get("name", ""), plan.get("kind", "")
    duration = plan.get("duration_s")
    duration_ok = _is_num(duration) and float(duration) > 0
    duration_f = float(duration) if duration_ok else 0.0
    width, height = plan.get("width"), plan.get("height")
    frame_ok = (_is_num(width) and _is_num(height)
                and float(width) > 0 and float(height) > 0)

    # ---- البريف نفسه
    if not name:
        add("cinema-no-name", "error", "لا اسم للقطة",
            "سمِّ اللقطة في البريف قبل أي رندر", "brief")
    if not plan.get("design"):
        add("cinema-no-design", "error",
            "لا تصميم مكتوب: ما في الإطار وأين والنص الظاهر",
            "اكتب التصميم قبل الرندر؛ البريف أرخص مكان للتصحيح",
            "brief")
    if kind not in DURATION_RANGES:
        add("cinema-bad-kind", "error",
            "نوع لقطة %r غير معروف (المعروف: %s)"
            % (kind, ", ".join(sorted(DURATION_RANGES))),
            "اختر widget أو cinematic أو slow_reveal", "brief")
    if not duration_ok:
        add("cinema-bad-duration", "error",
            "مدة %r ليست رقمًا موجبًا" % (duration,),
            "أعلن مدة موجبة بالثواني", "brief")
    fps = plan.get("fps")
    if not (_is_num(fps) and float(fps) > 0
            and float(fps) == int(float(fps))):
        add("cinema-bad-fps", "error",
            "fps %r ليس عددًا صحيحًا موجبًا" % (fps,),
            "أعلن معدل إطارات صحيحًا موجبًا", "brief")
    if not frame_ok:
        add("cinema-bad-frame", "error",
            "أبعاد إطار %rx%r غير صالحة" % (width, height),
            "أعلن عرضًا وارتفاعًا موجبين (1080x1920 مثلًا)", "brief")

    # ---- المدة ضمن نطاق النوع (تحذير)
    if kind in DURATION_RANGES and duration_ok:
        lo, hi = DURATION_RANGES[kind]
        if duration_f < lo - _EPS or duration_f > hi + _EPS:
            add("cinema-duration-range", "warning",
                "لقطة %s مدتها %.1fs خارج نطاق %.1f-%.1fs"
                % (kind, duration_f, lo, hi),
                "قصّ اللقطة أو طوّلها لنطاق نوعها أو أعد تسمية النوع",
                "duration")

    # ---- الحركات والكاميرا
    moves = plan.get("moves") or []
    if not moves:
        add("cinema-no-moves", "error", "لا حركات معلنة في البريف",
            "أعلن حركات العناصر وحركة الكاميرا بأزمنتها", "camera")
    camera_moves = []
    for i, move in enumerate(moves):
        element = str(move.get("element") or "").strip()
        action = _canon_action(move.get("action"))
        start, end = move.get("start_s"), move.get("end_s")
        if not element or not action:
            add("cinema-bad-move", "error",
                "حركة %d بلا عنصر أو فعل" % i,
                "كل حركة: element وaction وstart_s وend_s", "camera")
            continue
        times_ok = (_is_num(start) and _is_num(end)
                    and float(start) >= 0 and float(end) > float(start)
                    and (not duration_ok
                         or float(end) <= duration_f + _EPS))
        if not times_ok:
            add("cinema-move-times", "error",
                "حركة %d (%s:%s) أزمنتها %r-%r خارج اللقطة"
                % (i, element, action, start, end),
                "يلزم 0 <= start < end <= مدة اللقطة", "camera")
        if element != "camera":
            continue
        camera_moves.append(move)
        if action not in CAMERA_KINDS:
            add("cinema-camera-kind", "error",
                "نوع حركة كاميرا %r غير معروف (المعروف: %s)"
                % (action, ", ".join(CAMERA_KINDS)),
                "اختر حركة كاميرا معروفة بطيئة", "camera")
        if times_ok:
            span = float(end) - float(start)
            if span < CAMERA_MIN_SPAN_S - _EPS:
                add("cinema-camera-fast", "warning",
                    "حركة الكاميرا %.2fs فقط: قفزة لا انسياب" % span,
                    "الكاميرا تتحرك ببطء؛ مدّ الحركة ثانية فأكثر",
                    "camera")
            if action == "orbit":
                angle = move.get("angle_deg")
                if not _is_num(angle):
                    add("cinema-orbit-angle-missing", "warning",
                        "orbit بلا angle_deg معلنة",
                        "أعلن زاوية الدوران؛ النطاق 10-40 درجة",
                        "camera")
                else:
                    angle_f = float(angle)
                    if angle_f <= 0 or angle_f > 180:
                        add("cinema-orbit-angle", "error",
                            "زاوية orbit %.0f° خارج (0, 180]" % angle_f,
                            "أعلن زاوية دوران حقيقية", "camera")
                    elif (angle_f < ORBIT_MIN_DEG - _EPS
                          or angle_f > ORBIT_MAX_DEG + _EPS):
                        add("cinema-orbit-range", "warning",
                            "orbit يدور %.0f° خارج نطاق 10-40°"
                            % angle_f,
                            "ضيّق الدوران إلى 10-40°: بارالاكس كافٍ "
                            "دون أن تهرب العناوين", "camera")
                    if span > 0 and angle_f / span > \
                            ORBIT_MAX_DEG_PER_S + _EPS:
                        add("cinema-camera-fast", "warning",
                            "orbit بسرعة %.1f°/s: دوران حاد"
                            % (angle_f / span),
                            "أبطئ الدوران إلى 10°/s فأقل", "camera")
    if moves and not camera_moves:
        add("cinema-no-camera", "error",
            "لا حركة كاميرا: كاميرا ثابتة تُقرأ عرض شرائح",
            "أضف push-in أو drift أو orbit بطيئًا", "camera")

    # بارالاكس: طبقتا عمق مختلفتان على الأقل وإلا لا شيء ينفصل.
    depths = []
    for move in camera_moves:
        raw = move.get("parallax_depths") or []
        if isinstance(raw, (list, tuple)):
            depths += [float(x) for x in raw if _is_num(x)]
    if camera_moves and len(set(depths)) < 2:
        add("cinema-parallax", "warning",
            "أقل من طبقتَي عمق: لا بارالاكس لحركة الكاميرا",
            "أعطِ المقدمة والخلفية عمقين مختلفين في "
            "parallax_depths (0.3 و1.0 مثلًا)", "camera")

    # فكرة واحدة: العناصر تُكشف تباعًا لا دفعة واحدة.
    reveals = [m for m in moves
               if str(m.get("element") or "").strip() != "camera"
               and _canon_action(m.get("action")) in REVEAL_ACTIONS
               and _is_num(m.get("start_s"))]
    if len(reveals) >= 2:
        starts = [float(m["start_s"]) for m in reveals]
        if len(set(starts)) == 1 or sum(1 for s in starts if s == 0) > 1:
            add("cinema-one-idea", "warning",
                "%d عناصر تُكشف في اللحظة نفسها" % len(reveals),
                "اكشف العناصر واحدًا بعد آخر بفارق زمني", "brief")

    # ---- الإضاءة
    light = plan.get("lighting") or {}
    if not str(light.get("key") or "").strip():
        add("cinema-no-key-light", "error",
            "لا ضوء رئيسي: لا اتجاه إضاءة واضح للقطة",
            "سمِّ الضوء الرئيسي واتجاهه في البريف", "lighting")
    elif not (str(light.get("rim") or "").strip()
              or str(light.get("fill") or "").strip()):
        add("cinema-key-only", "warning",
            "ضوء رئيسي وحده: لا rim ولا fill يشكّل الموضوع",
            "أضف rim أو fill خفيفًا حتى لا يتسطح الموضوع", "lighting")
    haze = light.get("haze")
    if haze is not None and not (_is_num(haze)
                                 and 0 <= float(haze) <= 1):
        add("cinema-bad-haze", "error",
            "haze %r خارج [0, 1]" % (haze,),
            "أعلن haze بين 0 و1", "lighting")
    elif haze is None or float(haze) <= 0:
        add("cinema-no-haze", "warning",
            "لا haze: الموضوع يطفو على لا شيء",
            "أضف haze خفيفًا (0.1-0.3) لتقرأ حزم الضوء", "lighting")

    # ---- التشطيب
    finish = plan.get("finish") or {}
    grain = finish.get("grain", 0.0)
    if not (_is_num(grain) and 0 <= float(grain) <= 1):
        add("cinema-bad-grain", "error",
            "grain %r خارج [0, 1]" % (grain,),
            "أعلن grain بين 0 و1", "finish")
    elif float(grain) > GRAIN_MAX + _EPS:
        add("cinema-grain", "warning",
            "grain %.2f فوق حد %.2f" % (float(grain), GRAIN_MAX),
            "أبقِ الحبيبات خفيفة جدًا ودع المزيل يعمل", "finish")
    vignette = finish.get("vignette", 0.35)
    if not (_is_num(vignette) and 0 <= float(vignette) <= 1):
        add("cinema-bad-vignette", "error",
            "vignette %r خارج [0, 1]" % (vignette,),
            "أعلن vignette بين 0 و1", "finish")
    bloom = str(finish.get("bloom", "edge")).strip().lower()
    if bloom in BLOOM_FLAT_MODES:
        add("cinema-bloom-flat", "warning",
            "bloom %r توهج مسطح موحّد" % bloom,
            "استخدم حافة رفيعة مضيئة مع haze متدرج", "finish")
    elif bloom not in BLOOM_KNOWN_MODES:
        add("cinema-bloom-unknown", "warning",
            "وضع bloom %r غير معروف (المعروف: %s)"
            % (bloom, ", ".join(BLOOM_KNOWN_MODES)),
            "اختر وضع bloom معروفًا غير مسطح", "finish")

    # ---- العناوين داخل الإطار طوال الحركة (بداية/وسط/نهاية)
    for label in plan.get("labels") or []:
        box = {key: label.get(key) for key in ("x", "y", "w", "h")}
        if not all(_is_num(v) for v in box.values()) \
                or float(box["w"]) <= 0 or float(box["h"]) <= 0:
            add("cinema-bad-label", "error",
                "عنوان %r بلا صندوق x/y/w/h صالح"
                % (label.get("layer_id"),),
                "أعلن صندوق عنوان بأبعاد موجبة", "labels")
            continue
        if frame_ok and duration_ok:
            x0, y0 = float(box["x"]), float(box["y"])
            x1 = float(label["x_end"]) if _is_num(label.get("x_end")) else x0
            y1 = float(label["y_end"]) if _is_num(label.get("y_end")) else y0
            for probe in (0.0, duration_f / 2.0, duration_f):
                frac = min(1.0, max(0.0, probe / duration_f))
                bx = x0 + (x1 - x0) * frac
                by = y0 + (y1 - y0) * frac
                if (bx < -_EPS or by < -_EPS
                        or bx + float(box["w"]) > float(width) + _EPS
                        or by + float(box["h"]) > float(height) + _EPS):
                    add("cinema-label-out-of-frame", "error",
                        "عنوان %r يخرج من الإطار عند t=%.1fs"
                        % (label.get("layer_id"), probe),
                        "أبقِ النص كاملًا داخل الإطار طوال حركة "
                        "الكاميرا", "labels")
                    break
        if label.get("role") == "callout" \
                and label.get("face_camera") is False:
            add("cinema-label-square", "warning",
                "عنوان callout %r لا يواجه الكاميرا"
                % (label.get("layer_id"),),
                "أبقِ عناوين النداء مربعة للكاميرا أثناء orbit",
                "labels")

    facts = {
        "kind": kind,
        "duration_s": duration_f if duration_ok else None,
        "duration_range": (list(DURATION_RANGES[kind])
                           if kind in DURATION_RANGES else None),
        "frames": plan.get("frames"),
        "camera_moves": len(camera_moves),
        "moves": len(moves),
        "labels": len(plan.get("labels") or []),
        "parallax_depths": sorted(set(depths)),
    }
    final, waived = _apply_accepted(findings, _accepted_of(plan),
                                    "cinema")
    return final, waived, facts


def cinema_shot_plan(brief):
    """خطة لقطة سينمائية من بريف مكتوب قبل الرندر + حكمها.

    ``brief``: ``{"name", "duration"|"duration_s", "design",
    "moves": [{"element","action","start_s","end_s","angle_deg"?,
    "parallax_depths"?}], "lighting": {"key","rim","fill","haze"},
    "finish": {"grain","bloom","vignette","grade"}, "labels":
    [{"x","y","w","h","x_end"?,"y_end"?,"text","role",
    "face_camera"}], "kind": widget|cinematic|slow_reveal,
    "fps"?, "width"?, "height"?, "assets"?, "output"?,
    "accepted"?}``. حركة كاميرا واحدة على الأقل إلزامية.
    ``ok`` = صفر أخطاء بعد الإعفاءات (التحذيرات تبقى ظاهرة).
    """
    plan = _normalise_cinema(brief)
    findings, waived, facts = _evaluate_cinema(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    plan.update({"findings": findings, "errors": errors,
                 "warnings": len(findings) - errors,
                 "ok": errors == 0, "waived": waived, "facts": facts})
    return plan


def cinema_house_check(plan):
    """أعد اشتقاق حكم قواعد البيت من خطة؛ لا تثق بالمخزن."""
    if not isinstance(plan, dict) or (
            plan.get("plan_kind") != "cinema_shot"
            and plan.get("kind") not in DURATION_RANGES):
        raise ValueError("gates_cue_cinema: not a cinema_shot_plan dict")
    normalised = _normalise_cinema(plan)
    findings, waived, facts = _evaluate_cinema(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "waived": waived, "facts": facts,
            "coverage": cinema_coverage()}


def cinema_report(plan):
    """حكم قواعد البيت + عدّ لكل كود + نص البريف والحكم."""
    result = cinema_house_check(plan)
    result["by_code"] = _by_code(result["findings"])
    result["text"] = cinema_text(plan)
    return result


def cinema_brief_text(plan):
    """البريف في سطور: لقطة/تصميم/حركات/إضاءة/تشطيب/مخرج."""
    p = _normalise_cinema(plan)
    lines = ["اللقطة: %s (%s) %.1fs، %s إطار، %sx%s @%s fps"
             % (p["name"] or "—", p["kind"],
                float(p["duration_s"]) if _is_num(p["duration_s"]) else 0.0,
                p["frames"], p["width"], p["height"], p["fps"]),
             "التصميم: %s" % (p["design"] or "—"),
             "الحركات:"]
    for m in p["moves"]:
        lines.append("- %s: %s (%s-%ss)"
                     % (m.get("element"), m.get("action"),
                        m.get("start_s"), m.get("end_s")))
    light = p["lighting"]
    bits = ["%s %s" % (k, light[k]) for k in
            ("key", "rim", "fill", "practicals") if light.get(k)]
    if light.get("haze") is not None:
        bits.append("haze %s" % light["haze"])
    lines.append("الإضاءة: " + ("، ".join(bits) or "—"))
    fin = p["finish"]
    lines.append("التشطيب: grade %s، bloom %s، grain %s، vignette %s"
                 % (fin["grade"] or "—", fin["bloom"], fin["grain"],
                    fin["vignette"]))
    lines.append("الأصول: " + ("، ".join(p["assets"]) or "—"))
    lines.append("المخرج: " + (p["output"] or "—"))
    return "\n".join(lines)


def cinema_text(plan):
    result = cinema_house_check(plan)
    lines = [cinema_brief_text(plan),
             "قواعد البيت: %d خطأ، %d تحذير — %s"
             % (result["errors"], result["warnings"],
                "جاهزة لإطار اختبار" if result["ok"]
                else "أصلح البريف قبل الرندر")]
    lines += ["[%s] %s" % (f["code"], f["message"])
              for f in result["findings"]]
    return "\n".join(lines)


def cinema_coverage():
    """الضمانات الست منفذة كلها + تغطية خط الإنتاج بصدق."""
    stages = [
        ("brief", "covered", "البريف يُكتب ويُحكم قبل الرندر"),
        ("camera", "covered", "حركة كاميرا معروفة بطيئة وorbit مقاس"),
        ("duration", "covered", "مدة النوع تُحكم بتحذير"),
        ("lighting", "covered", "ضوء رئيسي وhaze يُحكمان"),
        ("finish", "covered", "grain وbloom يُحكمان"),
        ("labels", "covered", "العناوين تُفحص بداية/وسط/نهاية"),
        ("render", "new", "رندر اللقطة مهمة العارض لا البوابة"),
    ]
    return {"total": len(CINEMA_GUARANTEES),
            "enforced": len(CINEMA_GUARANTEES),
            "guarantees": [g[0] for g in CINEMA_GUARANTEES],
            "pipeline": [{"stage": s, "status": st, "note": note}
                         for s, st, note in stages]}


# ---------------------------------------------------------- ربط السجل

def _cue_handler(payload):
    """``{"marks","beats","cues","fps"?,"allowed_silent"?,
    "accepted"?}`` (أو ``{"plan": {...}}``). يعيد dict قابلًا
    لـJSON فيه orphans/silent/ok وعدّات وfindings دائمًا."""
    if not isinstance(payload, dict):
        raise ValueError("gates_cue_cinema needs a dict payload")
    source = payload.get("plan") if isinstance(
        payload.get("plan"), dict) else payload
    plan = cue_audit_plan(source)
    report = cue_audit_report(plan)
    report.update({"capability": "film.cue_mark_audit",
                   "orphans": plan["orphans"], "silent": plan["silent"],
                   "orphan_cues": plan["orphans"],
                   "silent_cuts": plan["silent"],
                   "counts": plan["counts"],
                   "cue_verified": plan["cue_verified"],
                   "plan": {k: plan[k] for k in
                            ("kind", "marks", "beats", "cues", "fps",
                             "allowed_silent", "accepted")}})
    return report


def _cinema_handler(payload):
    """بريف لقطة مباشرة أو ``{"brief": {...}}``. يعيد plan +
    findings + ok (وعدّات ونص وتغطية)."""
    if not isinstance(payload, dict):
        raise ValueError("gates_cue_cinema needs a dict payload")
    brief = payload.get("brief") if isinstance(
        payload.get("brief"), dict) else payload
    plan = cinema_shot_plan(brief)
    report = cinema_report(plan)
    report.update({"capability": "film.cinema_shot", "plan": plan})
    return report


HANDLERS = {
    "film.cue_mark_audit": _cue_handler,
    "film.cinema_shot": _cinema_handler,
}
INFO = {
    "film.cue_mark_audit": (
        "دقّق الإشارات الصوتية مقابل علامات مسماة وحدود beats: "
        "إشارة أبعد من إطار عن كل مرساة يتيمة، وبداية beat بلا "
        "إشارة قطع صامت إلا بإعلان allowed_silent",
        "marks, beats[{start,end}], cues[t|{t}], fps?, "
        "allowed_silent?, accepted?"),
    "film.cinema_shot": (
        "بريف لقطة سينمائية قبل الرندر وفحص قواعد بيت: كاميرا "
        "بطيئة إلزامية، orbit 10-40°، grain ≤0.05، bloom غير "
        "مسطح، ضوء رئيسي وhaze، مدة ضمن نطاق النوع",
        "brief{name, duration, design, moves[], lighting, finish, "
        "labels[], kind} | brief fields directly, accepted?"),
}
