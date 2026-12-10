"""بوابات الحركة والأداء: ثماني بوابات فحص قبل التسليم.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة عائلات
``film_check.py`` في القلم الحي عند نقطة التثبيت 3a9a48c:
seek_t_contract وcartoon_timing وlip_sync وexpression_sheet
وviseme_track وavatar_package وtwo_view_agreement
وstyle_kit_review. الفكرة المشتركة: كل بوابة تفحص أدلة
معلنة (قياسات/سجلات) بعتبات صريحة، والخطأ يمنع التسليم،
والتحذير لا يمنعه، والتنازل عن ملاحظة لا يكون إلا بكودها
الدقيق مع سبب — ولا يلغي شرط الجاهزية الأساسي أبدًا
(اعتماد بشري، برهان نقاء، اكتمال مجموعة...).

التنفيذ هنا من الصفر بمكتبة قياسية فقط: لا استيراد من
القلم الحي، لا نسخ حرفي (الرسائل عربية من صياغة الوردة؛
أكواد الملاحظات والعتبات عقود فحص مدروسة أبقيت كما هي
لأنها واجهة التنازل والتقارير)، لا أسرار ولا وسائط ولا
نصوص كتب، ولا كود copyleft — النماذج الأصلية التي درستها
العائلات (video2rig وغيره) عقود فقط.

انحراف واحد معلن: بوابة style_kit في المصدر تتحقق من
الطقم عبر كتالوج ``film_pipeline.style_kit_plan`` غير
الموجود في الوردة البيضاء؛ هنا يعلن الطقم لوحته مباشرة
(``kit.palette`` أو paper/inks/accent) ووزن خطه ونطاقه
الاختياري، وتفحص الألوان المقاسة ضد اللوحة المعلنة
بعتبة 12 وحدة RGB نفسها.

كل معالج يقبل dict الأدلة كما هو موثق في INFO ويرجع
dict قابلًا لـJSON فيه ``ok`` (لا أخطاء بعد التنازلات)
و``ready`` (ok + شرط الجاهزية الأساسي) و``findings``.
"""

import math

# ------------------------------------------------------------ عتبات مدروسة
SEEK_POP_TOL = 0.30        # قفزة فرق إطار فوقها خطأ
SEEK_POP_WARN = 0.15       # وفوقها تحذير
SEEK_SEAM_VEL_TOL = 0.10   # اختلاف سرعة درزة الحلقة النسبي
SEEK_FORBIDDEN = ("Date", "Math.random", "setTimeout",
                  "setInterval", "requestAnimationFrame",
                  "performance.now")

CARTOON_GRIDS = ("ones", "twos", "threes", "mixed")
CARTOON_STEPS = {"ones": 1, "twos": 2, "threes": 3}
CARTOON_EASES = ("linear", "ease-in", "ease-out",
                 "ease-in-out", "snap")
CARTOON_ANTICIPATION_DIST = 0.4    # من عرض الإطار
CARTOON_STILL_HOLD_WARN_S = 2.0

LIP_VISEMES = ("closed", "open", "wide", "round", "teeth")
LIP_VOWEL_VISEME = {"a": "open", "e": "wide", "i": "wide",
                    "o": "round", "u": "round"}
ARABIC_VOWEL = {"َ": "a", "ِ": "i", "ُ": "u", "ا": "a",
                "ى": "i", "ي": "i", "و": "u", "ؤ": "u",
                "إ": "i", "أ": "a", "آ": "a"}
LIP_BOUNDARY_TOL_S = 0.05
LIP_HOLD_WARN_S = 0.6
LIP_MAX_HOLD_S = 0.8
LIP_BLINK_MIN_S = 0.08
LIP_BLINK_MAX_S = 0.5
LIP_BLINK_GAP_S = 0.3

EXPR_NAMES = ("eyes_closed", "mouth_closed", "mouth_a",
              "mouth_i", "mouth_u", "mouth_e", "mouth_o")
# صندوق كل حرف متحرك: (فتح أدنى، فتح أعلى، عرض أدنى، عرض أعلى)
EXPR_VOWEL_BOXES = {"a": (0.70, 1.00, 0.50, 0.90),
                    "e": (0.40, 0.70, 0.60, 1.00),
                    "i": (0.20, 0.50, 0.70, 1.00),
                    "o": (0.40, 0.80, 0.30, 0.60),
                    "u": (0.05, 0.35, 0.30, 0.60)}
EXPR_ALIGN_TOL = 0.02
EXPR_ALIGN_WARN = 0.01
EXPR_DISTINCT_TOL = 0.15
EXPR_EDGE_WARN = 0.05
EXPR_EYE_CLOSED_MAX = 0.10
EXPR_EYE_OPEN_MIN = 0.70
EXPR_MOUTH_CLOSED_MAX = 0.10

VISEME15 = ("sil", "PP", "FF", "TH", "DD", "kk", "CH", "SS",
            "nn", "RR", "aa", "E", "I", "O", "U")
VISEME_MAX_SLOPE = 15.0     # /ثانية؛ 0→1 في 4 إطارات عند 60fps
VISEME_SLOPE_WARN = 12.0
VISEME_RDP_TOL = 0.02
VISEME_RDP_WARN = 0.05
VISEME_SPAN_TOL_S = 0.05
VISEME_UNUSED_MAX = 0.05

AVATAR_EXPRESSIONS = ("eyes-open-mouth-closed",
                      "eyes-open-mouth-half",
                      "eyes-open-mouth-open",
                      "eyes-closed-mouth-closed",
                      "eyes-closed-mouth-half",
                      "eyes-closed-mouth-open")
AVATAR_FORMAT = "purupuru"
AVATAR_VERSIONS = ("1",)
AVATAR_LANDMARKS = ("face_centre", "eye_left", "eye_right",
                    "nose", "mouth", "chin", "neck_pivot")

TWO_VIEW_WARN_DEG = 5.0
TWO_VIEW_MAX_DEG = 10.0
TWO_VIEW_RMS_MAX_DEG = 3.0

STYLE_COLOUR_TOL = 12.0     # وحدة RGB إقليدية
STYLE_RULES = ("kit", "palette", "type", "motion",
               "critique", "learning")


# ------------------------------------------------------------ أدوات مشتركة
def _num(value):
    if isinstance(value, bool):
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def _int(value):
    out = _num(value)
    if out is None or out != int(out):
        return None
    return int(out)


def _dict(value):
    return value if isinstance(value, dict) else {}


def _list(value):
    return value if isinstance(value, list) else []


def _named(value):
    return bool(str(value or "").strip())


class _Gate:
    """جامع ملاحظات بوابة واحدة."""

    def __init__(self):
        self.findings = []

    def add(self, code, severity, message, hint, guarantee):
        self.findings.append({"code": code,
                              "severity": severity,
                              "message": message, "hint": hint,
                              "guarantee": guarantee})

    def err(self, code, message, hint, guarantee):
        self.add(code, "error", message, hint, guarantee)

    def warn(self, code, message, hint, guarantee):
        self.add(code, "warning", message, hint, guarantee)


def _waive(raw, accepted, prefix):
    """تنازل بكود دقيق + سبب فقط؛ التنازل الفاسد خطأ بذاته."""
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in _list(accepted):
        entry = _dict(entry)
        code, reason = entry.get("code"), entry.get("reason")
        if not _named(reason):
            extra.append({
                "code": prefix + "-accept-no-reason",
                "severity": "error",
                "message": "تنازل عن %r بلا سبب" % (code,),
                "hint": "التنازل بكود الملاحظة الدقيق مع سبب",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": prefix + "-accept-unknown-code",
                "severity": "error",
                "message": "كود متنازل عنه %r لا يطابق ملاحظة"
                           % (code,),
                "hint": "تنازل فقط عما رفعته البوابة فعلًا",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _finish(capability, gate, payload, prefix, core_ready,
            metrics=None):
    findings, waived = _waive(gate.findings,
                               payload.get("accepted"), prefix)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    result = {"capability": capability, "ok": errors == 0,
              "ready": errors == 0 and bool(core_ready),
              "errors": errors,
              "warnings": len(findings) - errors,
              "findings": findings, "waived": waived}
    if metrics:
        result.update(metrics)
    result["text"] = "%s: %d خطأ، %d تحذير — %s" % (
        capability, errors, result["warnings"],
        "جاهزة للتسليم" if result["ready"] else "ممنوعة التسليم")
    return result


def _payload(payload, capability):
    if not isinstance(payload, dict):
        raise ValueError("%s needs a dict of gate evidence"
                         % capability)
    return payload


def _scene_clock(gate, prefix, scene, guarantee):
    """fps + مدة + عدد إطارات = مدة×fps. يرجع (fps, duration)."""
    fps = _num(scene.get("fps"))
    if fps is None or fps <= 0:
        gate.err(prefix + "-no-fps", "لا fps معلن",
                 "أعلن معدل الإطارات", guarantee)
        fps = None
    duration = _num(scene.get("duration"))
    if duration is None or duration <= 0:
        gate.err(prefix + "-no-duration", "لا مدة مشهد معلنة",
                 "أعلن مدة المشهد بالثواني", guarantee)
        duration = None
    frames = _int(scene.get("frame_count"))
    if frames is None:
        gate.err(prefix + "-no-frame-count",
                 "لا عدد إطارات معلن",
                 "عدد الإطارات = المدة × fps", guarantee)
    elif fps is not None and duration is not None \
            and frames != round(duration * fps):
        gate.err(prefix + "-frame-count",
                 "عدد الإطارات %d لا %d (%.2f ث × %.2f fps)"
                 % (frames, round(duration * fps), duration, fps),
                 "أعلن العدد الذي تعطيه المدة × fps", guarantee)
    return fps, duration


def _outside(t, duration):
    return duration is not None and (t < 0 or t > duration)


def _vowel_key(vowel):
    if not isinstance(vowel, str):
        return None
    v = vowel.strip().casefold()
    if v in ARABIC_VOWEL:
        return ARABIC_VOWEL[v]
    return v if len(v) == 1 and v in LIP_VOWEL_VISEME else None


# ------------------------------------------------------------ seek(t)
def seek_t(payload):
    """عقد seek(t): الإطار دالة نقية في زمنه."""
    d = _payload(payload, "motion.seek_t")
    g, p = _Gate(), "seek-t"
    if not _named(_dict(d.get("film")).get("name")):
        g.err(p + "-no-film", "لا اسم فيلم معلن",
              "سمِّ الفيلم الذي يفحصه هذا العقد", "pure")
    scene = _dict(d.get("scene"))
    if scene.get("seed") is None:
        g.err(p + "-no-seed", "لا بذرة عشوائية معلنة",
              "كل سحب عشوائي من بذرة معلنة", "seeded")
    for source in _list(scene.get("forbidden_sources")):
        g.err(p + "-forbidden-source",
              "المصدر يستخدم %s" % source,
              "أزله — لا ساعة جدارية ولا مؤقتات ولا حالة محمولة",
              "seeded")
    ready = bool(scene.get("ready"))
    if not ready:
        g.err(p + "-not-ready", "المشهد غير جاهز",
              "حمّل الخطوط والأصول ثم اضبط ready قبل أول إطار",
              "ready")
    if not scene.get("fonts_loaded"):
        g.warn(p + "-fonts-not-loaded", "الخطوط غير محملة",
               "خط غير محمل يسقط لبديل فتختلف الإطارات",
               "ready")
    fps, duration = _scene_clock(g, p, scene, "frames")
    cuts = [c for c in (_num(c) for c in _list(scene.get("cuts")))
            if c is not None]
    for c in cuts:
        if _outside(c, duration):
            g.err(p + "-cut-outside",
                  "قطع معلن عند %.2f ث خارج المشهد" % c,
                  "القطوع داخل المشهد فقط", "frames")
    pure = _dict(d.get("pure"))
    identical = pure.get("identical")
    identical = identical if isinstance(identical, bool) else None
    if identical is None:
        g.err(p + "-pure-unproven",
              "لا برهان seek(a, b, a) معلن",
              "اذهب إلى a ثم b ثم a وسجل تطابق إطاري a", "pure")
    elif not identical:
        g.err(p + "-not-pure",
              "seek(a, b, a) يعيد بكسلات مختلفة لإطاري a",
              "اجعل المشهد دالة نقية في t", "pure")
    tol_cut = 0.5 / fps if fps else 0.02
    for pop in _list(d.get("pops")):
        pop = _dict(pop)
        t, diff = _num(pop.get("t")), _num(pop.get("diff"))
        if t is None or diff is None:
            continue
        if _outside(t, duration):
            g.err(p + "-time-outside",
                  "قفزة عند %.2f ث خارج المشهد" % t,
                  "سجل القفزات داخل المشهد فقط", "frames")
        elif any(abs(t - c) <= tol_cut for c in cuts):
            continue
        elif diff > SEEK_POP_TOL:
            g.err(p + "-pop",
                  "قفزة فرق إطار %.2f عند %.2f ث%s"
                  % (diff, t, " (على الإيقاع)"
                     if pop.get("on_beat") else " (خارج الإيقاع)"),
                  "نعّم الحركة هناك أو أعلن قطعًا", "pops")
        elif diff > SEEK_POP_WARN:
            g.warn(p + "-pop-warn",
                   "خطوة إطار مرئية %.2f عند %.2f ث" % (diff, t),
                   "خطوة بهذا الحجم تُقرأ قفزة", "pops")
    for flash in _list(d.get("flashes")):
        t = _num(_dict(flash).get("t"))
        if t is None:
            continue
        if _outside(t, duration):
            g.err(p + "-time-outside",
                  "وميض عند %.2f ث خارج المشهد" % t,
                  "سجل الومضات داخل المشهد فقط", "frames")
        else:
            g.err(p + "-flash", "وميض إطار واحد عند %.2f ث" % t,
                  "ابحث عما يومض إطارًا واحدًا وثبّته", "pops")
    if scene.get("loop"):
        seam = _dict(d.get("loop_seam"))
        if not seam:
            g.err(p + "-no-loop-seam",
                  "المشهد يلفّ ولا قياس درزة معلن",
                  "قس موضع الدرزة وسرعتها عند نقطة اللف", "loop")
        else:
            pos = _num(seam.get("pos_diff"))
            if pos is None:
                g.err(p + "-loop-pos-missing",
                      "الدرزة بلا فرق موضع معلن",
                      "قس فرق الموضع عبر الدرزة", "loop")
            elif pos > SEEK_POP_TOL:
                g.err(p + "-loop-pos",
                      "درزة الحلقة تقفز %.2f في الموضع" % pos,
                      "أغلق الدرزة: آخر إطار يلاقي الأول", "loop")
            vin, vout = _num(seam.get("vel_in")), \
                _num(seam.get("vel_out"))
            if vin is None or vout is None:
                g.err(p + "-loop-vel-missing",
                      "الدرزة بلا سرعة في أحد طرفيها",
                      "قس السرعة داخلة وخارجة", "loop")
            elif abs(vin - vout) / max(abs(vin), abs(vout),
                                       1e-9) > SEEK_SEAM_VEL_TOL:
                g.err(p + "-loop-vel",
                      "سرعة الدرزة تقفز من %.2f إلى %.2f"
                      % (vin, vout),
                      "طابق السرعة عبر الدرزة — الموضع وحده يقفز",
                      "loop")
    return _finish("motion.seek_t", g, d, p,
                   identical is True and ready,
                   {"pure_verified": identical is True,
                    "scene_ready": ready})


# ------------------------------------------------------------ توقيت كرتوني
def _on_step(t, step, tol):
    if t is None or not step or step <= 0:
        return True
    return abs(t / step - round(t / step)) * step <= tol


def cartoon_timing(payload):
    """شبكة ones/twos/threes: مفاتيح وثباتات وسمير وترقب."""
    d = _payload(payload, "motion.cartoon_timing")
    g, p = _Gate(), "cartoon-timing"
    if not _named(_dict(d.get("film")).get("name")):
        g.err(p + "-no-film", "لا اسم فيلم معلن",
              "سمِّ الفيلم", "grid")
    scene = _dict(d.get("scene"))
    grid = scene.get("grid")
    if grid not in CARTOON_GRIDS:
        g.err(p + "-no-grid",
              "لا شبكة توقيت معلنة (ones/twos/threes/mixed)",
              "أعلن الشبكة التي وُقّتت عليها المفاتيح", "grid")
    fps, duration = _scene_clock(g, p, scene, "grid")
    step_s = CARTOON_STEPS[grid] / fps \
        if grid in CARTOON_STEPS and fps else None
    tol = 0.25 / fps if fps else 0.02
    keys = [{"t": _num(_dict(k).get("t")),
             "step_frames": _int(_dict(k).get("step_frames"))}
            for k in _list(d.get("keys"))]
    key_times = [k["t"] for k in keys if k["t"] is not None]
    if not keys:
        g.err(p + "-no-keys", "لا وضعيات مفتاحية معلنة",
              "أعلن المفاتيح بأزمنتها", "keys")
    for k in keys:
        t = k["t"]
        if t is None:
            continue
        if _outside(t, duration):
            g.err(p + "-time-outside",
                  "مفتاح عند %.2f ث خارج المشهد" % t,
                  "المفاتيح داخل المشهد فقط", "grid")
            continue
        if grid == "mixed":
            if k["step_frames"] not in (1, 2, 3):
                g.err(p + "-no-key-step",
                      "مفتاح %.2f ث بلا خطوة (mixed يحتاج "
                      "step_frames 1 أو 2 أو 3)" % t,
                      "أعلن step_frames على كل مفتاح", "keys")
                continue
            step = k["step_frames"] / fps if fps else None
        else:
            step = step_s
        if step and not _on_step(t, step, tol):
            g.err(p + "-key-off-grid",
                  "مفتاح %.2f ث ليس على شبكة %s (خطوة %.3f ث)"
                  % (t, grid, step),
                  "انقل المفتاح إلى خطوة شبكة", "keys")
    for h in _list(d.get("holds")):
        h = _dict(h)
        start, dur = _num(h.get("start")), _num(h.get("duration"))
        if start is None or dur is None:
            continue
        if _outside(start, duration):
            g.err(p + "-time-outside",
                  "ثبات عند %.2f ث خارج المشهد" % start,
                  "الثباتات داخل المشهد فقط", "grid")
            continue
        if step_s and not _on_step(start, step_s, tol):
            g.err(p + "-hold-off-grid",
                  "ثبات %.2f ث يبدأ خارج الشبكة" % start,
                  "ابدأ الثبات على خطوة شبكة", "holds")
        if step_s is None:
            continue
        if dur < step_s - tol:
            g.err(p + "-hold-short",
                  "ثبات %.2f ث يدوم %.3f ث — أقصر من خطوة "
                  "واحدة (%.3f ث)" % (start, dur, step_s),
                  "الثبات خطوة كاملة على الأقل", "holds")
        elif not _on_step(dur, step_s, tol):
            g.err(p + "-hold-not-whole",
                  "ثبات %.2f ث يدوم %.3f ث — ليس عددًا صحيحًا "
                  "من الخطوات" % (start, dur),
                  "اثبت عددًا صحيحًا من الخطوات", "holds")
        if not h.get("moving") and dur > CARTOON_STILL_HOLD_WARN_S:
            g.warn(p + "-still-hold",
                   "ثبات %.2f ث ساكن %.1f ث — ثبات متحرك "
                   "(تنفس، غليان خط) يبقيه حيًا" % (start, dur),
                   "حرّك الثبات الطويل أو قصّره", "holds")
    for s in _list(d.get("smears")):
        s = _dict(s)
        t, dur = _num(s.get("t")), _num(s.get("duration"))
        if t is None:
            continue
        if _outside(t, duration):
            g.err(p + "-time-outside",
                  "سمير عند %.2f ث خارج المشهد" % t,
                  "السمير داخل المشهد فقط", "grid")
            continue
        if dur is None:
            dur = step_s
        if step_s and dur is not None \
                and abs(dur - step_s) > tol:
            g.err(p + "-smear-length",
                  "سمير %.2f ث يدوم %.3f ث — السمير خطوة "
                  "واحدة بالضبط (%.3f ث)" % (t, dur, step_s),
                  "السمير يحل محل بينيّ واحد: خطوة واحدة",
                  "smears")
        if step_s and not _on_step(t, step_s, tol):
            g.err(p + "-smear-off-grid",
                  "سمير %.2f ث ليس على خطوة شبكة" % t,
                  "ضع السمير على خطوة بين مفتاحين", "smears")
        if key_times and not any(key_times[i] < t
                                 < key_times[i + 1]
                                 for i in range(len(key_times) - 1)):
            g.err(p + "-smear-unplaced",
                  "سمير %.2f ث لا يجلس على بينيّ — السمير بين "
                  "مفتاحين بصرامة" % t,
                  "ضع السمير بين مفتاحين متتاليين", "smears")
    spacings = [_dict(s) for s in _list(d.get("spacings"))]
    for i in range(len(key_times) - 1):
        a, b = key_times[i], key_times[i + 1]
        match = next((s for s in spacings
                      if _num(s.get("from")) is not None
                      and _num(s.get("to")) is not None
                      and abs(_num(s.get("from")) - a) <= tol
                      and abs(_num(s.get("to")) - b) <= tol), None)
        if match is None:
            g.err(p + "-no-spacing",
                  "لا تباعد معلن بين مفتاحي %.2f و%.2f ث" % (a, b),
                  "أعلن التباعد وتخفيفه لكل زوج مفاتيح",
                  "spacing")
        elif match.get("ease") not in CARTOON_EASES:
            g.err(p + "-bad-ease",
                  "تباعد %.2f→%.2f ث بتخفيف %r — الصالح: %s"
                  % (a, b, match.get("ease"),
                     ", ".join(CARTOON_EASES)),
                  "أعلن تخفيفًا صالحًا", "spacing")
    for m in _list(d.get("moves")):
        m = _dict(m)
        dist = _num(m.get("distance"))
        if dist is None:
            continue
        frm, to = _num(m.get("from")) or 0.0, _num(m.get("to")) or 0.0
        if dist >= CARTOON_ANTICIPATION_DIST \
                and not m.get("anticipation"):
            g.err(p + "-no-anticipation",
                  "حركة %.2f→%.2f ث تسافر %.2f من الإطار بلا "
                  "نبضة ترقب" % (frm, to, dist),
                  "أعلن ترقبًا قبل حركة بهذا الحجم أو قصّرها",
                  "anticipation")
        elif m.get("anticipation") \
                and m.get("anticipation_t") is None:
            g.warn(p + "-anticipation-no-time",
                   "حركة %.2f→%.2f ث تعلن ترقبًا بلا زمن"
                   % (frm, to),
                   "سجل متى تهبط نبضة الترقب", "anticipation")
    return _finish("motion.cartoon_timing", g, d, p, bool(keys),
                   {"keys": len(keys), "grid": grid,
                    "step_s": round(step_s, 4) if step_s else None})


# ------------------------------------------------------------ مزامنة شفاه
def _letter_bounds(words):
    """حدود الحروف: حروف الكلمة تتقاسم مداها بالتساوي."""
    bounds = []
    for w in _list(words):
        w = _dict(w)
        start, end = _num(w.get("start")), _num(w.get("end"))
        word = w.get("word")
        if start is None or end is None or end <= start \
                or not isinstance(word, str):
            continue
        letters = [c for c in word if c.isalpha()]
        if not letters:
            continue
        step = (end - start) / len(letters)
        bounds.extend(start + k * step for k in range(len(letters)))
        bounds.append(end)
    return sorted(bounds)


def lip_sync(payload):
    """فم يتبع المتحرك: تغطية وحدود صوتية وصمت ووميض عين."""
    d = _payload(payload, "motion.lip_sync")
    g, p = _Gate(), "lip-sync"
    if not _named(_dict(d.get("film")).get("name")):
        g.err(p + "-no-film", "لا اسم فيلم معلن", "سمِّ الفيلم",
              "visemes")
    character = _dict(d.get("character"))
    if not _named(character.get("name")):
        g.err(p + "-no-character", "لا اسم شخصية معلن",
              "سمِّ الشخصية التي يفحص فمها", "visemes")
    declared = [v for v in _list(character.get("visemes"))
                if isinstance(v, str)]
    if not declared:
        g.err(p + "-no-visemes",
              "لا مجموعة أشكال فم معلنة للشخصية",
              "أعلنها: closed/open/wide/round/teeth", "visemes")
    for v in declared:
        if v not in LIP_VISEMES:
            g.err(p + "-bad-viseme-set",
                  "المجموعة المعلنة تسمي %r وهو ليس شكل فم" % v,
                  "أعلن الأشكال الخمسة فقط", "visemes")
    _, duration = _scene_clock(g, p, _dict(d.get("scene")),
                               "visemes")
    tol = LIP_BOUNDARY_TOL_S
    mouth = [{"start": _num(_dict(m).get("start")),
              "end": _num(_dict(m).get("end")),
              "viseme": _dict(m).get("viseme")}
             for m in _list(d.get("mouth"))]
    if not mouth:
        g.err(p + "-no-mouth", "لا مسار فم معلن",
              "أعلن مقاطع الفم بأشكالها", "visemes")
    mouth.sort(key=lambda s: (s["start"] is None,
                              s["start"] or 0.0))
    for m in mouth:
        if m["start"] is None or m["end"] is None \
                or m["end"] <= m["start"]:
            g.err(p + "-bad-segment",
                  "مقطع فم بلا بداية/نهاية صالحة (%r، %r)"
                  % (m["start"], m["end"]),
                  "كل مقطع ببداية < نهاية", "visemes")
            continue
        if _outside(m["start"], duration) \
                or _outside(m["end"], duration):
            g.err(p + "-time-outside",
                  "مقطع فم عند %.2f ث خارج المشهد" % m["start"],
                  "المقاطع داخل المشهد فقط", "visemes")
        if m["viseme"] not in declared:
            g.err(p + "-bad-viseme",
                  "مقطع %.2f ث يستخدم %r غير المعلن للشخصية"
                  % (m["start"], m["viseme"]),
                  "استخدم أشكال الشخصية المعلنة فقط", "visemes")
    spans = [m for m in mouth if m["start"] is not None
             and m["end"] is not None and m["end"] > m["start"]]
    if spans and duration is not None:
        if abs(spans[0]["start"]) > tol:
            g.err(p + "-mouth-gap",
                  "مسار الفم يبدأ عند %.2f ث لا 0.00"
                  % spans[0]["start"],
                  "غطِّ المشهد من 0.00 ث", "visemes")
        for prev, cur in zip(spans, spans[1:]):
            gap = cur["start"] - prev["end"]
            if gap > tol:
                g.err(p + "-mouth-gap",
                      "فجوة %.2f ث في مسار الفم بعد %.2f ث"
                      % (gap, prev["end"]),
                      "غطِّ المشهد بلا فجوات", "visemes")
            elif gap < -tol:
                g.err(p + "-mouth-overlap",
                      "مقاطع الفم تتداخل %.2f ث عند %.2f ث"
                      % (-gap, cur["start"]),
                      "المقاطع تتتابع بلا تداخل", "visemes")
        if abs(spans[-1]["end"] - duration) > tol:
            g.err(p + "-mouth-gap",
                  "مسار الفم ينتهي عند %.2f ث لا %.2f"
                  % (spans[-1]["end"], duration),
                  "غطِّ المشهد حتى نهايته", "visemes")
    vowels = [{"start": _num(_dict(v).get("start")),
               "end": _num(_dict(v).get("end")),
               "vowel": _dict(v).get("vowel"),
               "key": _vowel_key(_dict(v).get("vowel"))}
              for v in _list(d.get("vowels"))]
    if not vowels:
        g.err(p + "-no-vowels", "لا حروف متحركة معلنة",
              "أعلن المتحركات المنطوقة بأزمنتها", "vowel_match")
    vowels.sort(key=lambda v: (v["start"] is None,
                               v["start"] or 0.0))
    prev_end = None
    for v in vowels:
        if v["start"] is None or v["end"] is None \
                or v["end"] <= v["start"]:
            g.err(p + "-vowel-span",
                  "متحرك بلا بداية/نهاية صالحة (%r، %r)"
                  % (v["start"], v["end"]),
                  "كل متحرك ببداية < نهاية", "vowel_match")
            continue
        if _outside(v["start"], duration) \
                or _outside(v["end"], duration):
            g.err(p + "-vowel-outside",
                  "متحرك عند %.2f ث خارج المشهد" % v["start"],
                  "المتحركات داخل المشهد فقط", "vowel_match")
        if prev_end is not None and v["start"] < prev_end - 1e-9:
            g.err(p + "-vowel-overlap",
                  "متحرك %.2f ث يتداخل السابق (ينتهي %.2f)"
                  % (v["start"], prev_end),
                  "المتحركات تتتابع بلا تداخل", "vowel_match")
        prev_end = v["end"] if prev_end is None \
            else max(prev_end, v["end"])
        if v["key"] is None:
            g.err(p + "-unknown-vowel",
                  "متحرك %.2f ث هو %r — لا يسمي متحركًا "
                  "(a/e/i/o/u أو ا/ي/و وحركة)" % (v["start"],
                                                   v["vowel"]),
                  "أعلنه a/e/i/o/u", "vowel_match")
    silence = [{"start": _num(_dict(s).get("start")),
                "end": _num(_dict(s).get("end"))}
               for s in _list(d.get("silence"))]
    good_v = [v for v in vowels if v["start"] is not None
              and v["end"] is not None and v["end"] > v["start"]]
    for v in good_v:
        for s in silence:
            if s["start"] is not None and s["end"] is not None \
                    and v["start"] < s["end"] \
                    and v["end"] > s["start"]:
                g.err(p + "-vowel-in-silence",
                      "متحرك %.2f ث يتداخل صمتًا (%.2f–%.2f ث)"
                      % (v["start"], s["start"], s["end"]),
                      "المتحركات للكلام لا للصمت", "silence")
                break
    for v in good_v:
        if v["key"] is None or not spans:
            continue
        mid = (v["start"] + v["end"]) / 2.0
        held = next((m["viseme"] for m in spans
                     if m["start"] <= mid < m["end"]),
                    spans[-1]["viseme"])
        expected = LIP_VOWEL_VISEME[v["key"]]
        if held != expected:
            g.err(p + "-vowel-mismatch",
                  "المتحرك %r عند %.2f ث يُنطق فمه %r لا %r"
                  % (v["key"], mid, held, expected),
                  "a مفتوح، e/i واسع، o/u مستدير", "vowel_match")
    bounds = _letter_bounds(d.get("words"))
    for seg in vowels + silence:
        bounds += [e for e in (seg["start"], seg["end"])
                   if e is not None]
    for prev, cur in zip(spans, spans[1:]):
        if cur["viseme"] == prev["viseme"]:
            continue
        t = cur["start"]
        if not bounds or min(abs(t - b) for b in bounds) > tol:
            g.err(p + "-change-off-boundary",
                  "الفم يتغير عند %.2f ث — ليس حدًا صوتيًا "
                  "(حرف أو طرف متحرك أو طرف صمت)" % t,
                  "غيّر شكل الفم حين يتغير الصوت فقط",
                  "boundaries")
    for s in silence:
        if s["start"] is None or s["end"] is None \
                or s["end"] <= s["start"]:
            continue
        if any(m["start"] < s["end"] and m["end"] > s["start"]
               and m["viseme"] != "closed" for m in spans):
            g.err(p + "-open-in-silence",
                  "الفم مفتوح أثناء صمت (%.2f–%.2f ث)"
                  % (s["start"], s["end"]),
                  "أغلق الفم حين لا أحد يتكلم", "silence")
    for m in spans:
        held = m["end"] - m["start"]
        if held > LIP_MAX_HOLD_S:
            g.err(p + "-frozen-mouth",
                  "الفم يثبت %r لمدة %.2f ث — فوق حد التجمد "
                  "%.2f ث" % (m["viseme"], held, LIP_MAX_HOLD_S),
                  "حرّك الفم كل %.2f ث على الأقل"
                  % LIP_MAX_HOLD_S, "hold")
        elif held > LIP_HOLD_WARN_S:
            g.warn(p + "-long-hold",
                   "الفم يثبت %r لمدة %.2f ث — فوق خط التحذير "
                   "%.2f ث" % (m["viseme"], held, LIP_HOLD_WARN_S),
                   "أبقِ الشكل الواحد تحت %.2f ث"
                   % LIP_HOLD_WARN_S, "hold")
    blinks = sorted(
        ({"start": _num(_dict(b).get("start")),
          "end": _num(_dict(b).get("end"))}
         for b in _list(d.get("blinks"))),
        key=lambda b: (b["start"] is None, b["start"] or 0.0))
    prev_end = None
    for b in blinks:
        if b["start"] is None or b["end"] is None \
                or b["end"] <= b["start"]:
            g.err(p + "-blink-span",
                  "رفة عين بلا بداية/نهاية صالحة (%r، %r)"
                  % (b["start"], b["end"]),
                  "كل رفة ببداية < نهاية", "blink")
            continue
        if _outside(b["start"], duration) \
                or _outside(b["end"], duration):
            g.err(p + "-blink-outside",
                  "رفة عند %.2f ث خارج المشهد" % b["start"],
                  "الرفات داخل المشهد فقط", "blink")
        held = b["end"] - b["start"]
        if held < LIP_BLINK_MIN_S or held > LIP_BLINK_MAX_S:
            g.err(p + "-blink-duration",
                  "رفة %.2f ث تدوم %.2f ث — الرفات %.2f–%.2f ث"
                  % (b["start"], held, LIP_BLINK_MIN_S,
                     LIP_BLINK_MAX_S),
                  "أبقِ الرفة داخل النطاق", "blink")
        if prev_end is not None \
                and b["start"] - prev_end < LIP_BLINK_GAP_S:
            g.warn(p + "-blink-flutter",
                   "رفتان بفاصل %.2f ث — تحت فجوة %.2f ث"
                   % (b["start"] - prev_end, LIP_BLINK_GAP_S),
                   "باعد الرفات %.2f ث على الأقل"
                   % LIP_BLINK_GAP_S, "blink")
        prev_end = b["end"] if prev_end is None \
            else max(prev_end, b["end"])
    return _finish("motion.lip_sync", g, d, p,
                   bool(vowels) and bool(mouth),
                   {"vowels": len(vowels),
                    "mouth_segments": len(mouth)})


# ------------------------------------------------------------ ورقة تعبيرات
def expression_sheet(payload):
    """سبع ورقات: عينان مغلقتان وفم مغلق وفم لكل متحرك."""
    d = _payload(payload, "motion.expression_sheet")
    g, p = _Gate(), "expression-sheet"
    if not _named(_dict(d.get("film")).get("name")):
        g.err(p + "-no-film", "لا اسم فيلم معلن", "سمِّ الفيلم",
              "complete")
    if not _named(_dict(d.get("character")).get("name")):
        g.err(p + "-no-character", "لا اسم شخصية معلن",
              "سمِّ صاحب الورقات", "complete")
    fields = ("eye_open", "mouth_open", "mouth_width",
              "eye_x", "eye_y", "mouth_x", "mouth_y")
    sheets = []
    for s in _list(d.get("sheets")):
        s = _dict(s)
        row = {"name": s.get("name")}
        row.update({f: _num(s.get(f)) for f in fields})
        sheets.append(row)
    by_name = {}
    for s in sheets:
        by_name.setdefault(s["name"], []).append(s)
    missing = [n for n in EXPR_NAMES if n not in by_name]
    for n in missing:
        g.err(p + "-missing", "ورقة %s مفقودة" % n,
              "ارسم السبع: عينان مغلقتان وفم مغلق وفم لكل "
              "متحرك", "complete")
    for s in sheets:
        if s["name"] not in EXPR_NAMES:
            g.err(p + "-unknown",
                  "ورقة %r ليست من السبع" % (s["name"],),
                  "الأسماء: " + ", ".join(EXPR_NAMES), "complete")
    duplicates = [n for n, grp in by_name.items() if len(grp) > 1]
    for n in duplicates:
        g.err(p + "-duplicate",
              "ورقة %s معلنة %d مرات" % (n, len(by_name[n])),
              "أعلن كل ورقة مرة", "complete")
    complete = not missing and not duplicates

    def usable(sheet, *names):
        return all(sheet[f] is not None
                   and 0.0 <= sheet[f] <= 1.0 for f in names)

    guarantee_of = {"eye_open": "blink",
                    "mouth_open": "vowel_shape",
                    "mouth_width": "vowel_shape"}
    for s in sheets:
        for f in fields:
            if not usable(s, f):
                g.err(p + "-bad-number",
                      "ورقة %s بلا %s صالح (%r)"
                      % (s["name"], f, s[f]),
                      "قس كل قيمة في 0..1",
                      guarantee_of.get(f, "aligned"))
    first = {n: by_name[n][0] for n in EXPR_NAMES
             if n in by_name}
    anchors = ("eye_x", "eye_y", "mouth_x", "mouth_y")
    reference = first.get("eyes_closed") \
        or next(iter(first.values()), None)
    if reference is not None and usable(reference, *anchors):
        for n, s in first.items():
            if s is reference or not usable(s, *anchors):
                continue
            drift = max(abs(s[f] - reference[f]) for f in anchors)
            if drift > EXPR_ALIGN_TOL:
                g.err(p + "-anchor-drift",
                      "مراسي ورقة %s تنجرف %.3f عن ورقة العينين "
                      "المغلقتين — فوق حد %.2f"
                      % (n, drift, EXPR_ALIGN_TOL),
                      "ارسم كل ورقة على المراسي نفسها", "aligned")
            elif drift > EXPR_ALIGN_WARN:
                g.warn(p + "-anchor-near",
                       "مراسي ورقة %s تنجرف %.3f — قرب حد %.2f"
                       % (n, drift, EXPR_ALIGN_TOL),
                       "أبقِ الورقات على المراسي نفسها", "aligned")
    mouths = [(n, s["mouth_open"], s["mouth_width"])
              for n, s in first.items()
              if n.startswith("mouth_")
              and usable(s, "mouth_open", "mouth_width")]
    for i, (n1, o1, w1) in enumerate(mouths):
        for n2, o2, w2 in mouths[i + 1:]:
            dist = math.hypot(o1 - o2, w1 - w2)
            if dist < EXPR_DISTINCT_TOL:
                g.err(p + "-not-distinct",
                      "فما %s و%s على بعد %.2f في (فتح، عرض) — "
                      "تحت حد %.2f" % (n1, n2, dist,
                                       EXPR_DISTINCT_TOL),
                      "كل فم متحرك مختلف بوضوح عن المغلق وعن "
                      "غيره", "distinct")
    for n, s in first.items():
        vowel = n[len("mouth_"):] if n.startswith("mouth_") \
            else None
        if vowel not in EXPR_VOWEL_BOXES \
                or not usable(s, "mouth_open", "mouth_width"):
            continue
        lo_o, hi_o, lo_w, hi_w = EXPR_VOWEL_BOXES[vowel]
        o, w = s["mouth_open"], s["mouth_width"]
        if not (lo_o <= o <= hi_o and lo_w <= w <= hi_w):
            g.err(p + "-vowel-shape",
                  "فم %s (فتح %.2f، عرض %.2f) خارج صندوق %s "
                  "(فتح %.2f–%.2f، عرض %.2f–%.2f)"
                  % (n, o, w, vowel, lo_o, hi_o, lo_w, hi_w),
                  "ارسم فم %s داخل صندوقه" % vowel,
                  "vowel_shape")
        elif min(o - lo_o, hi_o - o, w - lo_w, hi_w - w) \
                < EXPR_EDGE_WARN - 1e-9:
            g.warn(p + "-vowel-edge",
                   "فم %s ضمن %.2f من حافة صندوقه"
                   % (n, EXPR_EDGE_WARN),
                   "أبعد أفواه المتحركات عن حواف صناديقها",
                   "vowel_shape")
    closed = first.get("mouth_closed")
    if closed is not None and usable(closed, "mouth_open") \
            and closed["mouth_open"] > EXPR_MOUTH_CLOSED_MAX:
        g.err(p + "-mouth-not-closed",
              "فم ورقة الفم المغلق مفتوح %.2f — فوق حد %.2f"
              % (closed["mouth_open"], EXPR_MOUTH_CLOSED_MAX),
              "أغلق الفم في ورقته", "vowel_shape")
    eyes = first.get("eyes_closed")
    if eyes is not None and usable(eyes, "eye_open") \
            and eyes["eye_open"] > EXPR_EYE_CLOSED_MAX:
        g.err(p + "-eyes-not-closed",
              "عينا ورقة العينين المغلقتين مفتوحتان %.2f — فوق "
              "حد %.2f" % (eyes["eye_open"], EXPR_EYE_CLOSED_MAX),
              "أغلق العينين في ورقتهما", "blink")
    for n, s in first.items():
        if n != "eyes_closed" and usable(s, "eye_open") \
                and s["eye_open"] < EXPR_EYE_OPEN_MIN:
            g.err(p + "-eyes-not-open",
                  "عينا ورقة %s مفتوحتان %.2f — تحت حد %.2f"
                  % (n, s["eye_open"], EXPR_EYE_OPEN_MIN),
                  "العينان مفتوحتان في كل ورقة إلا المغلقة",
                  "blink")
    for v in _list(d.get("vowels")):
        vowel = _dict(v).get("vowel")
        key = _vowel_key(vowel)
        if key is None:
            g.err(p + "-unknown-vowel",
                  "المسار يحتاج متحركًا %r وهو ليس متحركًا"
                  % (vowel,),
                  "أعلن المتحركات الخمسة فقط", "coverage")
        elif "mouth_%s" % key not in first:
            g.err(p + "-vowel-uncovered",
                  "المسار يحتاج %s وورقة mouth_%s مفقودة"
                  % (key, key),
                  "ارسم ورقة mouth_%s" % key, "coverage")
    used = [u for u in _list(d.get("used"))
            if isinstance(u, str)]
    for u in used:
        if u not in EXPR_NAMES:
            g.err(p + "-used-unknown",
                  "المسار يستخدم ورقة %r ليست من السبع" % u,
                  "استخدم السبع فقط", "coverage")
    used_present = any(u in EXPR_NAMES for u in used)
    for n in EXPR_NAMES:
        if n in first and n not in used:
            g.warn(p + "-unused",
                   "ورقة %s لا يستخدمها المسار أبدًا" % n,
                   "استخدم كل ورقة أو احذفها", "coverage")
    return _finish("motion.expression_sheet", g, d, p,
                   complete and used_present,
                   {"sheets": len(sheets), "complete": complete})


# ------------------------------------------------------------ مسار فيزيمات 15
def viseme_track(payload):
    """قنوات [زمن، وزن] متناثرة: ميل متماسك ولا مفاتيح زائدة."""
    d = _payload(payload, "motion.viseme_track")
    g, p = _Gate(), "viseme-track"
    film_ok = _named(_dict(d.get("film")).get("name"))
    if not film_ok:
        g.err(p + "-no-film", "لا اسم فيلم معلن", "سمِّ الفيلم",
              "coverage")
    char_ok = _named(_dict(d.get("character")).get("name"))
    if not char_ok:
        g.err(p + "-no-character", "لا اسم شخصية معلن",
              "سمِّ صاحب المسار", "coverage")
    duration = _num(d.get("duration"))
    if duration is None or duration <= 0:
        g.err(p + "-no-duration",
              "لا مدة مشهد صالحة معلنة (%r)"
              % (d.get("duration"),),
              "أعلن مدة المشهد بالثواني", "coverage")
        duration = None
    channels = []
    for c in _list(d.get("channels")):
        c = _dict(c)
        keys = []
        for k in _list(c.get("keyframes")):
            if isinstance(k, (list, tuple)) and len(k) == 2:
                keys.append([_num(k[0]), _num(k[1])])
            else:
                keys.append([None, None])
        channels.append({"viseme": c.get("viseme"),
                         "keyframes": keys})
    if not channels:
        g.err(p + "-no-channels", "لا قناة فيزيم معلنة",
              "أعلن قناة واحدة على الأقل من الخمسة عشر",
              "coverage")
    first = {}
    for c in channels:
        v = c["viseme"]
        if v not in VISEME15:
            g.err(p + "-unknown-viseme",
                  "قناة %r ليست من الفيزيمات الخمسة عشر" % (v,),
                  "الأسماء: " + ", ".join(VISEME15), "vocabulary")
        elif v in first:
            g.err(p + "-duplicate",
                  "قناة %s معلنة مرتين" % v,
                  "أعلن كل قناة مرة", "vocabulary")
        else:
            first[v] = c
    complete = bool(film_ok and char_ok and duration is not None
                    and channels)
    used_present = False
    for v, c in first.items():
        keys = c["keyframes"]
        if not keys:
            g.err(p + "-no-keyframes",
                  "قناة %s بلا مفاتيح" % v,
                  "كل قناة بمفتاح على الأقل", "coverage")
            complete = False
            continue
        for t, w in keys:
            if t is None or w is None:
                g.err(p + "-bad-keyframe",
                      "قناة %s فيها مفتاح ليس زوج [زمن، وزن]" % v,
                      "كل مفتاح [زمن، وزن] رقمي", "range")
            elif not 0.0 <= w <= 1.0:
                g.err(p + "-bad-weight",
                      "قناة %s وزنها %.2f — خارج 0..1" % (v, w),
                      "الأوزان في 0..1", "range")
            elif duration is not None \
                    and not 0.0 <= t <= duration:
                g.err(p + "-bad-time",
                      "قناة %s مفتاحها عند %.2f ث — خارج مشهد "
                      "%.2f ث" % (v, t, duration),
                      "المفاتيح داخل المشهد", "range")
        times_ok = all(t is not None for t, _ in keys)
        weights_ok = all(w is not None for _, w in keys)
        ordered = times_ok and all(keys[i][0] < keys[i + 1][0]
                                   for i in range(len(keys) - 1))
        if times_ok and not ordered:
            g.err(p + "-unordered",
                  "مفاتيح قناة %s لا تصعد زمنيًا بصرامة" % v,
                  "رتّب مفاتيح كل قناة بالزمن", "ordered")
        if duration is not None and times_ok:
            if keys[0][0] > VISEME_SPAN_TOL_S \
                    or keys[-1][0] < duration - VISEME_SPAN_TOL_S:
                g.err(p + "-not-spanning",
                      "قناة %s تمتد %.2f–%.2f ث والمشهد %.2f ث "
                      "— لا تغطيه"
                      % (v, keys[0][0], keys[-1][0], duration),
                      "ابدأ كل قناة ببداية المشهد واختمها بنهايته",
                      "coverage")
                complete = False
        if weights_ok and any(w > VISEME_UNUSED_MAX
                              for _, w in keys):
            used_present = True
        if ordered and weights_ok:
            for (t0, w0), (t1, w1) in zip(keys, keys[1:]):
                slope = abs(w1 - w0) / (t1 - t0)
                if slope > VISEME_MAX_SLOPE:
                    g.err(p + "-hard-cut",
                          "قناة %s تقفز %.2f في %.2f ث (%.1f/ث) "
                          "— فوق حد التماسك %.1f/ث"
                          % (v, abs(w1 - w0), t1 - t0, slope,
                             VISEME_MAX_SLOPE),
                          "دع الأشكال تتدفق: منحدر 4 إطارات "
                          "على الأقل", "coarticulation")
                elif slope > VISEME_SLOPE_WARN:
                    g.warn(p + "-steep",
                           "قناة %s تقفز %.2f في %.2f ث "
                           "(%.1f/ث) — قرب حد %.1f/ث"
                           % (v, abs(w1 - w0), t1 - t0, slope,
                              VISEME_MAX_SLOPE),
                           "أبعد المنحدرات عن حد الميل",
                           "coarticulation")
            for i in range(1, len(keys) - 1):
                t0, w0 = keys[i - 1]
                t1, w1 = keys[i]
                t2, w2 = keys[i + 1]
                line = w0 + (w2 - w0) * (t1 - t0) / (t2 - t0)
                dev = abs(w1 - line)
                if dev <= VISEME_RDP_TOL + 1e-9:
                    g.err(p + "-redundant",
                          "مفتاح %s عند %.2f ث على بعد %.3f من "
                          "خط جاريه — تخفيف RDP كان سيحذفه"
                          % (v, t1, dev),
                          "احذف مفاتيح لا تضيف للمنحنى", "sparse")
                elif dev <= VISEME_RDP_WARN + 1e-9:
                    g.warn(p + "-near-redundant",
                           "مفتاح %s عند %.2f ث على بعد %.3f من "
                           "خط جاريه — شبه زائد" % (v, t1, dev),
                           "أبعد المفاتيح عن خط جيرانها",
                           "sparse")
        if weights_ok and max(w for _, w in keys) \
                <= VISEME_UNUSED_MAX:
            g.warn(p + "-unused",
                   "قناة %s لا تتجاوز %.2f أبدًا — لا تحرك الفم"
                   % (v, VISEME_UNUSED_MAX),
                   "احذف قنوات لا تتحرك أو حرّكها", "coverage")
    return _finish("motion.viseme_track", g, d, p,
                   complete and used_present,
                   {"channels": len(channels),
                    "complete": complete})


# ------------------------------------------------------------ حزمة أفاتار
def _point(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        return None
    x, y = _num(value[0]), _num(value[1])
    return (x, y) if x is not None and y is not None else None


def avatar_package(payload):
    """ستة تعبيرات + شعر + معالم وجه، حزمة مكتفية بذاتها."""
    d = _payload(payload, "motion.avatar_package")
    g, p = _Gate(), "avatar-package"
    if not _named(_dict(d.get("film")).get("name")):
        g.err(p + "-no-film", "لا اسم فيلم معلن", "سمِّ الفيلم",
              "manifest")
    package = _dict(d.get("package"))
    if not _named(package.get("name")):
        g.err(p + "-no-name", "لا اسم حزمة معلن",
              "سمِّ حزمة الأفاتار", "manifest")
    if package.get("format") != AVATAR_FORMAT:
        g.err(p + "-bad-format",
              "صيغة الحزمة %r لا %r"
              % (package.get("format"), AVATAR_FORMAT),
              "صدّر بصيغة purupuru", "manifest")
    if str(package.get("version") or "") not in AVATAR_VERSIONS:
        g.err(p + "-bad-version",
              "إصدار الحزمة %r ليس من %s"
              % (package.get("version"),
                 ", ".join(AVATAR_VERSIONS)),
              "أعلن إصدارًا مدعومًا", "manifest")
    if not _named(_dict(d.get("character")).get("name")):
        g.err(p + "-no-character", "لا اسم شخصية معلن",
              "سمِّ من ترسمه الحزمة", "manifest")
    canvas = _dict(d.get("canvas"))
    cw, ch = _num(canvas.get("width")), _num(canvas.get("height"))
    if cw is None or ch is None or cw <= 0 or ch <= 0:
        g.err(p + "-no-canvas", "لا مقاس لوحة صالح معلن",
              "أعلن عرض اللوحة وارتفاعها بالبكسل", "canvas")
        cw = ch = None
    exprs = [{"name": _dict(e).get("name"),
              "file": _dict(e).get("file"),
              "width": _num(_dict(e).get("width")),
              "height": _num(_dict(e).get("height"))}
             for e in _list(d.get("expressions"))]
    by_name = {}
    for e in exprs:
        by_name.setdefault(e["name"], []).append(e)
    missing = [n for n in AVATAR_EXPRESSIONS if n not in by_name]
    for n in missing:
        g.err(p + "-missing", "تعبير %s مفقود" % n,
              "ارسم الستة: عينان مفتوحتان/مغلقتان × فم "
              "مغلق/نصف/مفتوح", "expressions")
    for e in exprs:
        if e["name"] not in AVATAR_EXPRESSIONS:
            g.err(p + "-unknown",
                  "تعبير %r ليس من الستة" % (e["name"],),
                  "الأسماء eyes-open/closed-mouth-"
                  "closed/half/open", "expressions")
    duplicates = [n for n, grp in by_name.items() if len(grp) > 1]
    for n in duplicates:
        g.err(p + "-duplicate",
              "تعبير %s معلن %d مرات" % (n, len(by_name[n])),
              "أعلن كل تعبير مرة", "expressions")
    complete = not missing and not duplicates
    for e in exprs:
        if not _named(e["file"]):
            g.err(p + "-no-file",
                  "تعبير %s بلا ملف معلن" % (e["name"],),
                  "كل تعبير بملف", "expressions")
    hair = _dict(d.get("hair"))
    hair_pngs = {}
    for side in ("front", "back"):
        h = hair.get(side)
        h = h if isinstance(h, dict) and h else None
        if h is None:
            hair_pngs[side] = None
            g.err("%s-no-%s-hair" % (p, side),
                  "شعر %s مفقود" % side,
                  "ارسم شعرًا أماميًا وخلفيًا", "hair")
            continue
        hair_pngs[side] = {"file": h.get("file"),
                           "width": _num(h.get("width")),
                           "height": _num(h.get("height"))}
        if not _named(h.get("file")):
            g.err(p + "-no-file",
                  "شعر %s بلا ملف معلن" % side,
                  "كل شعر بملف", "hair")

    def check_size(owner, width, height):
        if width is None or height is None:
            g.err(p + "-no-size", "%s بلا مقاس صالح معلن" % owner,
                  "أعلن عرض كل صورة وارتفاعها", "canvas")
        elif cw is not None and (width != cw or height != ch):
            g.err(p + "-canvas-mismatch",
                  "%s مقاسه %g×%g لا لوحة %g×%g"
                  % (owner, width, height, cw, ch),
                  "ارسم كل صورة على اللوحة نفسها", "canvas")

    for e in exprs:
        check_size("تعبير %s" % (e["name"],),
                   e["width"], e["height"])
    for side, png in hair_pngs.items():
        if png is not None:
            check_size("شعر %s" % side,
                       png["width"], png["height"])
    settings = _dict(d.get("settings"))
    points = {}
    for name in AVATAR_LANDMARKS:
        points[name] = _point(settings.get(name))
        if points[name] is None:
            g.err(p + "-no-landmark",
                  "معلم %s غير معلن" % name,
                  "أعلن كل معالم الوجه في الإعدادات", "settings")
    for name, pt in points.items():
        if pt is not None and not (0.0 <= pt[0] <= 1.0
                                   and 0.0 <= pt[1] <= 1.0):
            g.err(p + "-landmark-range",
                  "معلم %s عند (%.2f، %.2f) — خارج لوحة 0..1"
                  % (name, pt[0], pt[1]),
                  "أبقِ المعالم داخل اللوحة", "settings")

    def usable(*names):
        return all(points[n] is not None for n in names)

    if usable("eye_left", "eye_right") \
            and points["eye_left"][0] >= points["eye_right"][0]:
        g.err(p + "-eye-order",
              "العين اليسرى (x %.2f) عند اليمنى (x %.2f) أو بعدها"
              % (points["eye_left"][0], points["eye_right"][0]),
              "اليسرى يسار اليمنى", "settings")
    if usable("nose", "mouth", "chin") and not (
            points["nose"][1] < points["mouth"][1]
            < points["chin"][1]):
        g.err(p + "-mouth-order",
              "الفم (y %.2f) ليس بين الأنف (y %.2f) والذقن "
              "(y %.2f)" % (points["mouth"][1],
                            points["nose"][1], points["chin"][1]),
              "رتّب الوجه: أنف، فم، ذقن من فوق لتحت", "settings")
    if usable("chin", "neck_pivot") \
            and points["neck_pivot"][1] <= points["chin"][1]:
        g.err(p + "-neck-order",
              "محور الرقبة (y %.2f) ليس أسفل الذقن (y %.2f)"
              % (points["neck_pivot"][1], points["chin"][1]),
              "محور الرقبة أسفل الذقن", "settings")
    for it in _list(d.get("items")):
        it = _dict(it)
        if not _named(it.get("file")):
            g.warn(p + "-item-no-file",
                   "عنصر %s بلا ملف — سيُتخطى"
                   % (it.get("name") or "بلا اسم"),
                   "كل عنصر بملف أو احذفه", "coverage")
    used = [u for u in _list(d.get("used"))
            if isinstance(u, str)]
    for u in used:
        if u not in AVATAR_EXPRESSIONS:
            g.err(p + "-used-unknown",
                  "الفيلم يستخدم تعبيرًا %r ليس من الستة" % u,
                  "استخدم الستة فقط", "coverage")
    used_present = any(u in AVATAR_EXPRESSIONS for u in used)
    for n in AVATAR_EXPRESSIONS:
        if n in by_name and n not in used:
            g.warn(p + "-unused",
                   "تعبير %s لا يستخدمه الفيلم أبدًا" % n,
                   "استخدم كل تعبير أو احذفه", "coverage")
    for e in _list(d.get("external")):
        if isinstance(e, str):
            g.err(p + "-external",
                  "الحزمة تشير إلى %r خارجها" % e,
                  "كل ما تحتاجه الحزمة داخلها", "coverage")
    return _finish("motion.avatar_package", g, d, p,
                   complete and used_present,
                   {"expressions": len(exprs),
                    "complete": complete})


# ------------------------------------------------------------ اتفاق نظرتين
def two_view(payload):
    """زوايا مفاصل أمامية وجانبية تتفق، وفيلم مراجعة معتمد."""
    d = _payload(payload, "motion.two_view")
    g, p = _Gate(), "two-view"
    take = _dict(d.get("motion"))
    if not _named(take.get("name")):
        g.err(p + "-no-motion", "لا اسم حركة معلن",
              "سمِّ الحركة التي يفحصها هذا الاتفاق", "views")
    views = _dict(take.get("views"))
    sides = {}
    for name in ("front", "side"):
        view = views.get(name)
        view = view if isinstance(view, dict) else None
        if view is not None and view.get("frames") is None \
                and not view.get("bones"):
            view = None
        sides[name] = view
        if view is None:
            g.err(p + "-missing-view",
                  "قراءة النظرة %s مفقودة" % name,
                  "اقرأ الحركة من الكاميرتين", "views")
    worst_bone = worst_deg = rms_deg = frames = None
    front, side = sides["front"], sides["side"]
    if front is not None and side is not None:
        f_frames, s_frames = _num(front.get("frames")), \
            _num(side.get("frames"))
        frames = f_frames
        if f_frames is None or s_frames is None:
            g.err(p + "-frame-mismatch",
                  "نظرة لا تعلن عدد إطاراتها",
                  "سجل عدد إطارات كل قراءة", "views")
        elif f_frames != s_frames:
            g.err(p + "-frame-mismatch",
                  "الأمامية %d إطارًا والجانبية %d"
                  % (int(f_frames), int(s_frames)),
                  "اقرأ النظرتين على الإطارات نفسها", "views")
        f_bones = _dict(front.get("bones"))
        s_bones = _dict(side.get("bones"))
        only = sorted(set(f_bones) ^ set(s_bones))
        if only:
            g.err(p + "-bone-mismatch",
                  "عظام %s ليست في النظرتين" % ", ".join(only),
                  "اقرأ مجموعة العظام نفسها من الكاميرتين",
                  "views")
        common = sorted(set(f_bones) & set(s_bones))
        if not common:
            g.err(p + "-no-bones",
                  "لا عظمة مقروءة في النظرتين",
                  "اقرأ عظمة واحدة على الأقل من الكاميرتين",
                  "views")
        squared, count = [], 0
        for bone in common:
            series = []
            for bones in (f_bones, s_bones):
                raw = bones.get(bone)
                nums = [_num(v) for v in raw] \
                    if isinstance(raw, list) else None
                if nums is not None and any(v is None
                                            for v in nums):
                    nums = None
                series.append(nums)
            if series[0] is None or series[1] is None \
                    or not min(len(series[0]), len(series[1])):
                g.err(p + "-bone-unreadable",
                      "عظمة %r بلا سلسلة زوايا رقمية في نظرة"
                      % (bone,),
                      "سجل زاوية لكل إطار لكل عظمة", "views")
                continue
            n = min(len(series[0]), len(series[1]))
            diffs = [abs(series[0][i] - series[1][i])
                     for i in range(n)]
            worst = max(diffs)
            squared.extend(x * x for x in diffs)
            count += len(diffs)
            if worst_deg is None or worst > worst_deg:
                worst_deg, worst_bone = worst, bone
            if worst > TWO_VIEW_MAX_DEG:
                g.err(p + "-bone-disagreement",
                      "عظمة %r تختلف %.1f درجة بين النظرتين "
                      "(الحد %.1f)" % (bone, worst,
                                       TWO_VIEW_MAX_DEG),
                      "أعد رسم الحركة بزوايا واحدة في النظرتين",
                      "agreement")
            elif worst > TWO_VIEW_WARN_DEG:
                g.warn(p + "-bone-warning",
                       "عظمة %r تختلف %.1f درجة — فوق تحذير %.1f"
                       % (bone, worst, TWO_VIEW_WARN_DEG),
                       "راقبها، قرب حد الاتفاق", "agreement")
        if count:
            rms_deg = math.sqrt(sum(squared) / count)
            if rms_deg > TWO_VIEW_RMS_MAX_DEG:
                g.err(p + "-rms-high",
                      "اختلاف RMS للقطة كلها %.1f درجة (الحد %.1f)"
                      % (rms_deg, TWO_VIEW_RMS_MAX_DEG),
                      "أعد رسم الحركة — النظرتان لا تناسبان "
                      "هيكلًا واحدًا", "fit")
    review = _dict(d.get("review"))
    approved = False
    if not _named(review.get("film")):
        g.err(p + "-no-review-film",
              "لا فيلم مراجعة معلن (فيديو بجوار الملاءمة + "
              "نظرة ثلاثة أرباع)",
              "اعرض فيلم المراجعة قبل قبول الحركة", "review")
    elif review.get("status") != "approved":
        g.err(p + "-review-not-approved",
              "فيلم المراجعة غير معتمد بشريًا (الحالة %r)"
              % (review.get("status"),),
              "إنسان يشاهد فيلم المراجعة ويعتمده", "review")
    else:
        approved = True
        if not _named(review.get("reviewer")):
            g.warn(p + "-review-no-reviewer",
                   "المراجعة معتمدة ولا مراجع مسمى",
                   "سجل من اعتمد", "review")
    previous = _dict(d.get("previous"))
    if previous.get("decision") == "fail" \
            and not previous.get("regenerated"):
        g.err(p + "-fail-not-regenerated",
              "الحركة فشلت في فحص النظرتين ولم تُعد توليدها",
              "ولّد اللقطة من جديد — الفاشلة لا تُسلَّم كما هي",
              "regenerate")
    return _finish("motion.two_view", g, d, p, approved,
                   {"worst_bone": worst_bone,
                    "worst_deg": round(worst_deg, 3)
                    if worst_deg is not None else None,
                    "rms_deg": round(rms_deg, 3)
                    if rms_deg is not None else None,
                    "frames": frames,
                    "review_approved": approved})


# ------------------------------------------------------------ مراجعة طقم أسلوب
def _rgb(value):
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        return None
    out = []
    for c in value:
        if isinstance(c, bool) or not isinstance(c, (int, float)) \
                or not 0 <= c <= 255:
            return None
        out.append(int(c))
    return tuple(out)


def _palette(declared):
    """لوحة الطقم المعلنة: palette أو paper+inks+accent."""
    raw = declared.get("palette")
    if not isinstance(raw, list) or not raw:
        raw = []
        if declared.get("paper") is not None:
            raw.append(declared["paper"])
        raw += _list(declared.get("inks"))
        if declared.get("accent") is not None:
            raw.append(declared["accent"])
    palette = [_rgb(c) for c in raw]
    if not palette or any(c is None for c in palette):
        return None
    return palette


def style_kit_review(payload):
    """طقم معلن ضد مقاس: لوحة وخط وحركة ونقد وتعلم."""
    d = _payload(payload, "look.style_kit_review")
    g, p = _Gate(), "style-kit"
    if not _named(_dict(d.get("film")).get("name")):
        g.err(p + "-no-film", "لا اسم فيلم معلن", "سمِّ الفيلم",
              "kit")
    declared = _dict(d.get("kit"))
    style = declared.get("style")
    palette, kit_ok = None, False
    if not declared:
        g.err(p + "-no-kit", "لا طقم أسلوب معلن",
              "أعلن الطقم الذي عُرض به الفيلم", "kit")
    else:
        palette = _palette(declared)
        weight = _num(declared.get("line_weight"))
        rng = declared.get("line_weight_range")
        lo = _num(rng[0]) if isinstance(rng, (list, tuple)) \
            and len(rng) == 2 else None
        hi = _num(rng[1]) if isinstance(rng, (list, tuple)) \
            and len(rng) == 2 else None
        problems = []
        if not _named(style):
            problems.append("لا اسم أسلوب")
        if palette is None:
            problems.append("لوحة غير معلنة أو فاسدة")
        if weight is None or weight <= 0:
            problems.append("وزن خط غير صالح")
        elif lo is not None and hi is not None \
                and not lo <= weight <= hi:
            problems.append("وزن الخط خارج نطاقه المعلن")
        if problems:
            g.err(p + "-invalid",
                  "طقم الأسلوب المعلن فاسد: %s"
                  % "؛ ".join(problems),
                  "أعلن أسلوبًا ولوحة RGB ووزن خط في نطاقه",
                  "kit")
        else:
            kit_ok = True
    typography = _dict(declared.get("typography"))
    if declared and not typography:
        g.err(p + "-no-typography",
              "الطقم لا يعلن طباعة",
              "سمِّ خط كل دور نصي", "kit")
    motion_rules = _dict(declared.get("motion"))
    if declared and not motion_rules:
        g.err(p + "-no-motion-rules",
              "الطقم لا يعلن قواعد حركة",
              "أعلن التخفيف وأقصى سرعة ووزن الخط", "kit")
    measured = _dict(d.get("measured"))
    unknown = measured_count = 0
    if kit_ok:
        colours = _list(measured.get("colours"))
        if not colours:
            g.err(p + "-no-measured-colours",
                  "لا ألوان مقاسة من العرض",
                  "قس ألوان الإطارات المعروضة", "palette")
        for entry in colours:
            rgb = _rgb(_dict(entry).get("rgb"))
            if rgb is None:
                g.err(p + "-bad-colour",
                      "لون مقاس ليس ثلاثية RGB",
                      "قس الألوان ثلاثيات RGB", "palette")
                continue
            measured_count += 1
            nearest = min(math.dist(rgb, c) for c in palette)
            if nearest > STYLE_COLOUR_TOL:
                unknown += 1
                g.err(p + "-unknown-colour",
                      "لون مقاس %s على بعد %.1f وحدة RGB من "
                      "أقرب لون طقم (الحد %.1f)"
                      % (rgb, nearest, STYLE_COLOUR_TOL),
                      "أعد العرض بلوحة الطقم أو أضف اللون إليه",
                      "palette")
        fonts = _dict(measured.get("fonts"))
        for role in sorted(typography):
            if role not in fonts:
                g.err(p + "-font-unmeasured",
                      "دور نصي %r بلا خط مقاس" % (role,),
                      "قس خط كل دور", "type")
            elif str(fonts[role]) != str(typography[role]):
                g.err(p + "-wrong-font",
                      "دور %r معروض بـ%r والطقم يقول %r"
                      % (role, fonts[role], typography[role]),
                      "اعرض الدور بخط الطقم", "type")
        for role in sorted(fonts):
            if role not in typography:
                g.err(p + "-undeclared-role",
                      "دور مقاس %r ليس في الطقم" % (role,),
                      "أعلن الدور أو احذفه من العرض", "type")
        motion = _dict(measured.get("motion"))
        if not motion and measured.get("line_weight") is None:
            g.err(p + "-motion-unmeasured",
                  "لا حركة مقاسة من العرض",
                  "قس التخفيف وأقصى سرعة ووزن الخط", "motion")
        else:
            easing = motion_rules.get("easing")
            if easing is not None \
                    and motion.get("easing") is not None \
                    and str(motion["easing"]) != str(easing):
                g.err(p + "-wrong-easing",
                      "التخفيف المقاس %r والطقم يقول %r"
                      % (motion["easing"], easing),
                      "اعرض بتخفيف الطقم", "motion")
            max_speed = _num(motion_rules.get("max_speed"))
            speed = _num(motion.get("max_speed"))
            if max_speed is not None and speed is not None \
                    and speed > max_speed:
                g.err(p + "-too-fast",
                      "أقصى سرعة مقاسة %.2f فوق حد الطقم %.2f"
                      % (speed, max_speed),
                      "أبطئ الحركة إلى حد الطقم", "motion")
            if measured.get("line_weight") is not None \
                    and measured["line_weight"] \
                    != declared.get("line_weight"):
                g.err(p + "-wrong-line-weight",
                      "وزن الخط المقاس %r ليس وزن الطقم %r"
                      % (measured["line_weight"],
                         declared.get("line_weight")),
                      "ارسم بوزن خط الطقم", "motion")
    learning = _dict(d.get("learning"))
    retried = _list(learning.get("retried"))
    critique = _dict(d.get("critique"))
    approved = False
    if not critique:
        g.err(p + "-no-critique",
              "لا نقد مراجعة لهذا الطقم",
              "اكتب النقد: ما يتغير لكل قاعدة", "critique")
    else:
        if critique.get("status") != "approved":
            g.err(p + "-critique-not-approved",
                  "نقد المراجعة غير معتمد بشريًا (الحالة %r)"
                  % (critique.get("status"),),
                  "إنسان يقرأ النقد ويعتمده", "critique")
        else:
            approved = True
            if not _named(critique.get("reviewer")):
                g.warn(p + "-critique-no-reviewer",
                       "النقد معتمد ولا مراجع مسمى",
                       "سجل من اعتمد", "critique")
        for note in _list(critique.get("notes")):
            note = _dict(note)
            rule = note.get("rule")
            if rule not in STYLE_RULES:
                g.err(p + "-critique-unknown-rule",
                      "ملاحظة نقد تسمي قاعدة مجهولة %r" % (rule,),
                      "سمِّ قاعدة تفرضها هذه البوابة", "critique")
            elif not note.get("fixed") and rule not in retried:
                g.err(p + "-critique-unfixed",
                      "ملاحظة على %r غير مصلحة وغير معاد "
                      "محاولتها" % (rule,),
                      "أصلحها أو أعد محاولة القاعدة وسجلها",
                      "critique")
    if not learning:
        g.err(p + "-no-learning",
              "لا سجل حلقة تعلم لهذا الطقم",
              "سجل ما تغير منذ الطقم السابق", "learning")
    else:
        changed = learning.get("changed")
        if not isinstance(changed, list):
            g.err(p + "-no-changes",
                  "حلقة التعلم لا تسمي تغييرات",
                  "اذكر ما تغير منذ الطقم السابق", "learning")
        elif not changed and not learning.get("first"):
            g.warn(p + "-no-changes-noted",
                   "حلقة التعلم بلا تغييرات منذ الطقم السابق",
                   "سجل ما تغير أو علّمه أول طقم", "learning")
    previous = _dict(d.get("previous"))
    if previous.get("decision") == "fail" \
            and not previous.get("regenerated"):
        g.err(p + "-fail-not-regenerated",
              "الطقم فشل في المراجعة ولم يُعد توليده",
              "اعرض الطقم من جديد — الفاشل لا يُسلَّم كما هو",
              "learning")
    return _finish("look.style_kit_review", g, d, p, approved,
                   {"style": style,
                    "unknown_colours": unknown,
                    "measured_colours": measured_count,
                    "critique_approved": approved})


# ------------------------------------------------------------ ربط السجل
HANDLERS = {
    "motion.seek_t": seek_t,
    "motion.cartoon_timing": cartoon_timing,
    "motion.lip_sync": lip_sync,
    "motion.expression_sheet": expression_sheet,
    "motion.viseme_track": viseme_track,
    "motion.avatar_package": avatar_package,
    "motion.two_view": two_view,
    "look.style_kit_review": style_kit_review,
}
INFO = {
    "motion.seek_t": (
        "عقد seek(t): نقاء وبذرة وقفزات ووميض ودرزة حلقة",
        "film{name}, scene{seed,fps,duration,frame_count,ready,"
        "fonts_loaded,forbidden_sources[],loop,cuts[]}, "
        "pure{a,b,identical}, pops[{t,diff,on_beat}], "
        "flashes[{t}], loop_seam{pos_diff,vel_in,vel_out}, "
        "accepted[{code,reason}]?"),
    "motion.cartoon_timing": (
        "توقيت كرتوني: شبكة ones/twos/threes ومفاتيح وثباتات "
        "وسمير وتباعد وترقب",
        "film{name}, scene{grid,fps,duration,frame_count}, "
        "keys[{t,pose,step_frames?}], holds[{start,duration,"
        "moving}], smears[{t,duration}], spacings[{from,to,ease}], "
        "moves[{from,to,distance,anticipation,anticipation_t}], "
        "accepted?"),
    "motion.lip_sync": (
        "مزامنة شفاه بالمتحرك: تغطية وحدود صوتية وصمت ورفات",
        "film{name}, character{name,visemes[]}, scene{fps,"
        "duration,frame_count}, words[{word,start,end}], "
        "vowels[{start,end,vowel}], mouth[{start,end,viseme}], "
        "silence[{start,end}], blinks[{start,end}], accepted?"),
    "motion.expression_sheet": (
        "ورقة تعبيرات سباعية: اكتمال ومراسٍ وتميّز وصناديق متحرك",
        "film{name}, character{name}, sheets[{name,eye_open,"
        "mouth_open,mouth_width,eye_x,eye_y,mouth_x,mouth_y}], "
        "vowels[{vowel}], used[], accepted?"),
    "motion.viseme_track": (
        "مسار فيزيمات 15: قنوات [زمن،وزن] وميل تماسك وتخفيف RDP",
        "film{name}, character{name}, duration, "
        "channels[{viseme,keyframes[[t,w]]}], accepted?"),
    "motion.avatar_package": (
        "حزمة أفاتار: ستة تعبيرات وشعر ولوحة ومعالم وجه مكتفية",
        "film{name}, package{name,version,format}, "
        "character{name}, canvas{width,height}, "
        "expressions[{name,file,width,height}], hair{front,back}, "
        "items[{name,file}], settings{face_centre,eye_left,"
        "eye_right,nose,mouth,chin,neck_pivot}, used[], "
        "external[], accepted?"),
    "motion.two_view": (
        "اتفاق نظرتين: زوايا عظام أمامية/جانبية وRMS ومراجعة معتمدة",
        "motion{name,views{front{frames,bones{bone:[deg]}},"
        "side{...}}}, review{film,status,reviewer}, "
        "previous{decision,regenerated}, accepted?"),
    "look.style_kit_review": (
        "مراجعة طقم أسلوب: لوحة معلنة ضد ألوان/خط/حركة مقاسة "
        "ونقد معتمد وحلقة تعلم",
        "film{name}, kit{style,line_weight,line_weight_range?,"
        "palette[[r,g,b]]|paper/inks/accent,typography{role:font},"
        "motion{easing,max_speed}}, measured{colours[{rgb,share}],"
        "fonts{role:font},motion{easing,max_speed},line_weight}, "
        "critique{notes[{rule,change,fixed}],status,reviewer}, "
        "learning{changed[],retried[],first}, "
        "previous{decision,regenerated}, accepted?"),
}
