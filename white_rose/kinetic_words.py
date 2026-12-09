"""كلمات غنائية حركية: كل كلمة تعمل ما تقوله، على شبكة نبضات.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نماذج
مفتوحة المصدر (لا نسخ حرفي ولا استيراد):

* Kinetic Film — scenario-labs/skills، MIT: شبكة نبضات واحدة
  ``B(k)`` لكل شيء، قاموس أنواع مشاهد، وبوابات نهاية رقمية
  (إطارات ثابتة ≤40٪، لا ثبات أطول من 0.6 ثانية قبل بطاقة
  النهاية، متوسط الحركة ≥2.5 بكسل/إطار).
* Motion Graphics Skills — Mort1d/motion-graphics-skills، MIT:
  ملف توقيت واحد مشترك للصورة والصوت، والمراجعة الذاتية
  فحصًا إطارًا بإطار قبل التصدير.
* Motion Showreel — ConardLi/garden-skills، MIT: الإطار
  دالة حتمية في الزمن ``render(t)``، وقائمة قبول تقني
  منفصلة عن الذوق (أبعاد، مدة، فريمات سوداء، حتمية).
* نموذج الكلمات الحركية نفسه كما دُرِس في القلم الحي
  (دراسة graphicVideos، نموذج فقط): الكلمة تأخذ الحركة
  التي يطلبها معناها — يسقط تقع، يدور تلف، يكبر تنمو،
  يتوقف يجمّد الصورة ثانية كاملة.

المكتبة القياسية فقط. التحويلات بوحدات em (حجم الخط
الاسمي ``font_px`` يحوّلها إلى بكسل عند قياس بوابات
النهاية)، فالخطة حتمية ولا تعتمد على محرك عرض.
"""

import math

MOTIONS = ("hold", "fall", "rise", "spin", "grow", "shrink",
           "shake", "repeat", "stretch", "squash", "fly",
           "sink", "glow", "drift", "freeze")

FREEZE_HOLD_S = 1.0   # "يتوقف" يجمّد الصورة ثانية كاملة
MIN_READ_S = 0.25     # الكلمة المتحركة تحتاج 0.25 ثانية لتُقرأ
MIN_REPEAT_S = 0.6    # التكرار يحتاج مكانًا لنبضتين
BEAT_TOLERANCE_S = 0.06  # بدء الكلمة على النبضة، بتسامح 60 مللي ثانية
FINISH_MIN_COVERAGE = 0.40  # تغطية الحركة ≥40٪ (مكيّفة من Kinetic Film)
FINISH_MAX_STILL_S = 1.5    # لا ثبات أطول من 1.5 ثانية (يسع تجميدًا كاملًا)
FINISH_MIN_MOTION_PX = 2.5  # متوسط الحركة ≥2.5 بكسل/إطار

# الجذر -> الحركة. الجذور العربية أولًا (الكلمات عربية أولًا)،
# ثم الإنجليزية. الجذر بيانات لغوية من النموذج المدروس، لا كود.
MEANINGS = {
    "سقط": "fall", "يسقط": "fall", "يقع": "fall",
    "يهوي": "fall", "هوى": "fall", "ينزل": "fall", "نزل": "fall",
    "علا": "rise", "يعلو": "rise", "ارتفع": "rise", "يرتفع": "rise",
    "صعد": "rise", "يصعد": "rise", "سما": "rise", "يسمو": "rise",
    "يدور": "spin", "يلف": "spin", "دار": "spin",
    "كبر": "grow", "يكبر": "grow", "نما": "grow", "ينمو": "grow",
    "ازدهر": "grow", "يزدهر": "grow",
    "صغر": "shrink", "يصغر": "shrink", "تقلص": "shrink",
    "يتقلص": "shrink",
    "اهتز": "shake", "يهتز": "shake", "ارتجف": "shake",
    "يرتجف": "shake", "ارتعش": "shake", "يرتعش": "shake",
    "تكرر": "repeat", "يتكرر": "repeat", "أعاد": "repeat",
    "يعيد": "repeat", "ردد": "repeat", "يردد": "repeat",
    "امتد": "stretch", "يمتد": "stretch", "طال": "stretch",
    "يطول": "stretch",
    "انكمش": "squash", "ينكمش": "squash", "انضغط": "squash",
    "ينضغط": "squash",
    "طار": "fly", "يطير": "fly", "حلق": "fly", "يحلق": "fly",
    "غرق": "sink", "يغرق": "sink", "هبط": "sink", "يهبط": "sink",
    "أضاء": "glow", "يضيء": "glow", "لمع": "glow", "يلمع": "glow",
    "شع": "glow", "يشع": "glow", "أشرق": "glow", "يشرق": "glow",
    "يمشي": "drift", "يسير": "drift", "يعوم": "drift",
    "يسبح": "drift",
    "قف": "freeze", "توقف": "freeze", "يتوقف": "freeze",
    "وقف": "freeze", "يقف": "freeze", "سكن": "freeze",
    "يسكن": "freeze",
    "fall": "fall", "falls": "fall", "falling": "fall", "fell": "fall",
    "rise": "rise", "rises": "rise", "rising": "rise", "rose": "rise",
    "spin": "spin", "spins": "spin", "spinning": "spin",
    "grow": "grow", "grows": "grow", "growing": "grow", "grew": "grow",
    "shrink": "shrink", "shrinks": "shrink", "shrinking": "shrink",
    "shake": "shake", "shakes": "shake", "shaking": "shake",
    "repeat": "repeat", "repeats": "repeat", "repeating": "repeat",
    "stretch": "stretch", "stretches": "stretch",
    "stretching": "stretch", "squash": "squash",
    "fly": "fly", "flies": "fly", "flying": "fly", "flew": "fly",
    "sink": "sink", "sinks": "sink", "sinking": "sink", "sank": "sink",
    "glow": "glow", "glows": "glow", "glowing": "glow",
    "shine": "glow", "shines": "glow", "shining": "glow",
    "drift": "drift", "drifts": "drift", "drifting": "drift",
    "walk": "drift", "walks": "drift", "walking": "drift",
    "stop": "freeze", "stops": "freeze", "stopping": "freeze",
    "freeze": "freeze", "freezes": "freeze", "freezing": "freeze",
}

EASINGS = {"hold": "none", "fall": "bounce", "rise": "quad-out",
           "spin": "quad-out", "grow": "elastic", "shrink": "quad-out",
           "shake": "decay-sine", "repeat": "pulse",
           "stretch": "elastic", "squash": "back-out", "fly": "linear",
           "sink": "linear", "glow": "sine", "drift": "linear",
           "freeze": "fade-in"}

_IDENTITY = {"scale_x": 1.0, "scale_y": 1.0, "rotation_deg": 0.0,
             "offset_x": 0.0, "offset_y": 0.0, "opacity": 1.0}

_FINDING_KINDS = ("freeze-hold-short", "motion-too-fast",
                  "repeat-too-short", "static-line", "off-beat")


def _stem(word):
    """جرّد الكلمة إلى جذرها للبحث في جدول المعاني."""
    text = str(word or "").strip()
    text = text.strip(" .,!؟،؛:\"'()[]«»")
    text = "".join(ch for ch in text
                   if not ("\u064b" <= ch <= "\u0652" or ch == "\u0640"))
    if not text:
        return ""
    if text.isascii():
        return text.lower()
    for prefix in ("وال", "ال", "و", "ف", "ب"):
        if text.startswith(prefix) and len(text) > len(prefix):
            stem = text[len(prefix):]
            if stem in MEANINGS:
                return stem
    return text


def _clamp01(x):
    return min(1.0, max(0.0, float(x)))


def _ease_quad_out(x):
    x = _clamp01(x)
    return 1.0 - (1.0 - x) * (1.0 - x)


def _ease_back_out(x):
    x = _clamp01(x)
    c1, c3 = 1.70158, 2.70158
    return 1.0 + c3 * (x - 1.0) ** 3 + c1 * (x - 1.0) ** 2


def _ease_bounce_out(x):
    x = _clamp01(x)
    n1, d1 = 7.5625, 2.75
    if x < 1.0 / d1:
        return n1 * x * x
    if x < 2.0 / d1:
        x -= 1.5 / d1
        return n1 * x * x + 0.75
    if x < 2.5 / d1:
        x -= 2.25 / d1
        return n1 * x * x + 0.9375
    x -= 2.625 / d1
    return n1 * x * x + 0.984375


def _ease_elastic_out(x):
    x = _clamp01(x)
    if x == 0.0:
        return 0.0
    if x == 1.0:
        return 1.0
    c4 = (2.0 * math.pi) / 3.0
    return 2.0 ** (-10.0 * x) * math.sin((x * 10.0 - 0.75) * c4) + 1.0


def _ease_sine(x):
    return 0.5 - 0.5 * math.cos(math.pi * _clamp01(x))


_EASE_FNS = {"none": lambda x: 1.0, "linear": lambda x: _clamp01(x),
             "quad-out": _ease_quad_out, "back-out": _ease_back_out,
             "bounce": _ease_bounce_out, "elastic": _ease_elastic_out,
             "sine": _ease_sine,
             "decay-sine": lambda x: _clamp01(x) * math.sin(9.0 * x),
             "pulse": lambda x: 0.5 + 0.5 * math.sin(2.0 * math.pi * x),
             "fade-in": _ease_quad_out}


def kinetic_words_plan(lines, fps=30, bpm=None, font_px=64):
    """خطط الكلمات الحركية من كلمات موقّتة.

    ``lines`` قائمة ``{"line", "words"}`` وكلماتها
    ``{"w", "start", "end"}`` بالترتيب المنطوق (شكل مُخرجات
    أي محاذاة كلمات). كل كلمة تأخذ الحركة التي يطلبها
    معناها، أو ``"motion"`` صريحًا من :data:`MOTIONS`؛
    وكلمة لا يعرفها الجدول تثبت. كلمة التجميد تحجز
    ``hold_s`` ثوانٍ بعد نهايتها (الافتراضي ثانية كاملة)
    ولا تبدأ الكلمة التالية داخل الحجز، فالتجميد زمن
    حقيقي على الخط الزمني لا وسم. مع ``bpm`` تُحسب
    النبضة التي تبدأ عندها كل كلمة على شبكة النبضات.
    الأخطاء ترفع ``ValueError`` وتسمّي البديل؛ مشاكل
    الجودة نتائج في :func:`kinetic_words_check`.
    """
    if not isinstance(lines, list) or not lines:
        raise ValueError("kinetic_words: at least one lyric line is required")
    if int(fps) <= 0:
        raise ValueError("kinetic_words: fps must be positive")
    if bpm is not None and float(bpm) <= 0:
        raise ValueError("kinetic_words: bpm must be positive")
    if float(font_px) <= 0:
        raise ValueError("kinetic_words: font_px must be positive")
    beat_s = 60.0 / float(bpm) if bpm else None
    plan_lines, flat, cursor = [], [], 0.0
    for li, line in enumerate(lines):
        if not isinstance(line, dict) or not line.get("words"):
            raise ValueError(f"kinetic_words: line {li} needs word timings")
        words = line["words"]
        line_text = str(line.get("line") or "").strip()
        rows = []
        for wi, word in enumerate(words):
            if not isinstance(word, dict):
                raise ValueError(f"kinetic_words: line {li} word {wi} "
                                 "must be a dict")
            text = str(word.get("w", "")).strip()
            if not text:
                raise ValueError(f"kinetic_words: line {li} word {wi} "
                                 "needs text")
            try:
                start = float(word.get("start", -1))
                end = float(word.get("end", -1))
            except (TypeError, ValueError):
                raise ValueError(f"kinetic_words: word {text!r} needs "
                                 "numeric start/end")
            if start < cursor - 0.001 or end <= start:
                raise ValueError(
                    f"kinetic_words: word {text!r} must sit in time "
                    f"order after {cursor:.3f} s")
            motion = str(word.get("motion") or "").strip().lower()
            if motion:
                if motion not in MOTIONS:
                    raise ValueError(
                        f"kinetic_words: word {text!r} motion {motion!r} "
                        f"-- write one of {list(MOTIONS)}")
            else:
                motion = MEANINGS.get(_stem(text), "hold")
            hold_s = 0.0
            if motion == "freeze":
                try:
                    hold_s = float(word.get("hold_s", FREEZE_HOLD_S))
                except (TypeError, ValueError):
                    raise ValueError(
                        f"kinetic_words: word {text!r} hold_s must be "
                        "a number of seconds")
                if hold_s <= 0:
                    raise ValueError(
                        f"kinetic_words: word {text!r} hold_s must be "
                        "positive")
            beat = None
            if beat_s is not None:
                beat = round(start / beat_s, 3)
            row = {"w": text, "line": li, "start": round(start, 3),
                   "end": round(end, 3),
                   "duration_s": round(end - start, 3),
                   "motion": motion, "hold_s": round(hold_s, 3),
                   "easing": EASINGS[motion], "beat": beat}
            rows.append(row)
            flat.append(row)
            cursor = end + hold_s
        if not line_text:
            line_text = " ".join(r["w"] for r in rows)
        plan_lines.append({"line": line_text, "start": rows[0]["start"],
                           "end": round(cursor, 3), "words": rows})
    return {"fps": int(fps), "bpm": float(bpm) if bpm else None,
            "font_px": float(font_px), "lines": plan_lines,
            "words": flat, "duration_s": round(cursor, 3)}


def kinetic_words_check(plan):
    """افحص خطة كلمات حركية؛ الأخطاء تمنع التسليم."""
    findings = []
    for row in plan["words"]:
        if row["motion"] == "freeze" and row["hold_s"] < FREEZE_HOLD_S:
            findings.append({"code": "freeze-hold-short", "severity": "error",
                             "word": row["w"],
                             "message": "التجميد يحجز %.2f ثانية فقط؛ "
                                        "المطلوب %.1f" % (row["hold_s"],
                                                          FREEZE_HOLD_S)})
        if row["motion"] != "hold" and row["duration_s"] < MIN_READ_S:
            findings.append({"code": "motion-too-fast", "severity": "error",
                             "word": row["w"],
                             "message": "الحركة في %.2f ثانية لا تُقرأ؛ "
                                        "المطلوب %.2f" % (row["duration_s"],
                                                          MIN_READ_S)})
        if row["motion"] == "repeat" and row["duration_s"] < MIN_REPEAT_S:
            findings.append({"code": "repeat-too-short", "severity": "error",
                             "word": row["w"],
                             "message": "التكرار في %.2f ثانية لا يتسع "
                                        "لنبضتين" % row["duration_s"]})
        if plan["bpm"] and row["beat"] is not None:
            nearest = round(row["beat"])
            off = abs(row["start"] - nearest * 60.0 / plan["bpm"])
            if off > BEAT_TOLERANCE_S:
                findings.append({"code": "off-beat", "severity": "warning",
                                 "word": row["w"],
                                 "message": "الكلمة تبدأ بعد النبضة "
                                            "بـ%.3f ثانية" % off})
    for line in plan["lines"]:
        if all(w["motion"] == "hold" for w in line["words"]):
            findings.append({"code": "static-line", "severity": "warning",
                             "word": line["line"],
                             "message": "السطر كله ثابت؛ لا كلمة فيه "
                                        "تعمل ما تقوله"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings,
            "motions": len({w["motion"] for w in plan["words"]
                            if w["motion"] != "hold"}),
            "words": len(plan["words"])}


def _word_transform(row, t):
    """تحويل كلمة واحدة في اللحظة t — دالة حتمية خالصة."""
    out = dict(_IDENTITY)
    start, end = row["start"], row["end"]
    if t < start:
        out["opacity"] = 0.0
        return out
    if t > end + row["hold_s"]:
        return out
    if row["motion"] == "freeze" and t >= end:
        out["frozen"] = True
        return out
    span = max(end - start, 1e-6)
    p = _clamp01((t - start) / span)
    eased = _EASE_FNS[row["easing"]](p)
    motion = row["motion"]
    # كل كلمة تدخل بتلاشٍ قصير (0.15 ث) فلا تظهر فجأة؛
    # حركات التوهج والتجميد ترفع الشفافية بنفسها أصلًا.
    if t < start + 0.15:
        out["opacity"] = _ease_quad_out((t - start) / 0.15)
    if motion == "fall":
        out["offset_y"] = -1.2 * (1.0 - eased)
        out["scale_y"] = 1.0 + 0.25 * (1.0 - eased)
    elif motion == "rise":
        out["offset_y"] = 1.0 * (1.0 - eased)
    elif motion == "spin":
        out["rotation_deg"] = 360.0 * eased
    elif motion == "grow":
        s = 0.5 + 0.6 * eased
        out["scale_x"] = s
        out["scale_y"] = s
    elif motion == "shrink":
        s = 1.0 - 0.4 * eased
        out["scale_x"] = s
        out["scale_y"] = s
    elif motion == "shake":
        out["offset_x"] = 0.08 * math.sin(9.0 * p * math.pi) * (1.0 - p)
    elif motion == "repeat":
        pulse = 0.5 + 0.5 * math.sin(2.0 * math.pi * p * 2.0)
        out["scale_x"] = 1.0 + 0.2 * pulse
        out["scale_y"] = 1.0 + 0.2 * pulse
    elif motion == "stretch":
        out["scale_x"] = 1.0 + 0.8 * eased
    elif motion == "squash":
        out["scale_y"] = 1.0 - 0.5 * eased
        out["scale_x"] = 1.0 + 0.3 * eased
    elif motion == "fly":
        out["offset_y"] = 1.5 * eased
        out["offset_x"] = 0.8 * eased
    elif motion == "sink":
        out["offset_y"] = -0.9 * eased
    elif motion == "glow":
        out["opacity"] = 0.4 + 0.6 * eased
    elif motion == "drift":
        out["offset_x"] = 1.2 * eased
    elif motion == "freeze":
        out["opacity"] = eased
    return {k: (round(v, 4) if isinstance(v, float) else v)
            for k, v in out.items()}


def kinetic_words_frame(plan, t):
    """حوّل الخطة كلها إلى تحويلات في اللحظة t (حتمي)."""
    t = float(t)
    return {"t": round(t, 3),
            "words": [{"w": row["w"], "motion": row["motion"],
                       "transform": _word_transform(row, t)}
                      for row in plan["words"]]}


def kinetic_words_finish(plan):
    """بوابات نهاية رقمية على الخطة، مكيّفة من Kinetic Film.

    أرقام Kinetic Film الأصلية (ثبات ≤40٪، لا ثبات أطول
    من 0.6 ثانية) صُممت لفيلم إطلاق تتحرك فيه الصورة
    دائمًا؛ في كلمات غنائية الكلمة الثابتة والتجميد
    المتعمد (ثانية كاملة) جزء من التصميم، فالبوابات
    هنا تقيس ما يناسبها:

    * تغطية الحركة: نسبة الإطارات التي تتحرك فيها
      كلمة واحدة على الأقل — لا تقل عن 40٪.
    * أطول ثبات متواصل — لا يتجاوز 1.5 ثانية (يسع
      تجميدًا كاملًا وفجوة قصيرة).
    * متوسط الحركة بالبكسل/إطار في الإطارات المتحركة
      فقط — لا يقل عن 2.5 (رقم Kinetic Film نفسه).

    تُقاس من التحويلات نفسها بعينة كل إطار، عند حجم
    الخط الاسمي. لا رندر ولا محرك عرض.
    """
    fps = plan["fps"]
    font_px = plan["font_px"]
    total = max(int(round(plan["duration_s"] * fps)), 1)
    prev = None
    moving_frames = 0
    longest_still = 0.0
    still_run = 0.0
    motion_sum = 0.0
    for i in range(total):
        t = i / fps
        frame = kinetic_words_frame(plan, t)
        moving = False
        delta = 0.0
        for idx, item in enumerate(frame["words"]):
            tr = item["transform"]
            if tr.get("frozen"):
                continue
            moved = (abs(tr["offset_x"]) + abs(tr["offset_y"])
                     + abs(tr["scale_x"] - 1.0)
                     + abs(tr["scale_y"] - 1.0)
                     + abs(tr["rotation_deg"]) / 90.0
                     + abs(tr.get("opacity", 1.0) - 1.0))
            if tr.get("opacity", 1.0) == 0.0:
                continue
            if moved > 0.01:
                moving = True
            if prev is not None:
                p = prev[idx]
                delta += ((abs(tr["offset_x"] - p["offset_x"])
                           + abs(tr["offset_y"] - p["offset_y"]))
                          * font_px
                          + (abs(tr["scale_x"] - p["scale_x"])
                             + abs(tr["scale_y"] - p["scale_y"]))
                          * font_px * 0.5
                          + abs(tr["rotation_deg"] - p["rotation_deg"])
                          / 360.0 * font_px
                          + abs(tr["opacity"] - p["opacity"])
                          * font_px * 0.25)
        if moving:
            moving_frames += 1
            motion_sum += delta
            still_run = 0.0
        else:
            still_run += 1.0 / fps
            longest_still = max(longest_still, still_run)
        prev = {idx: item["transform"]
                for idx, item in enumerate(frame["words"])}
    coverage = moving_frames / total
    mean_motion = motion_sum / max(moving_frames, 1)
    gates = {"motion_coverage_ok": coverage >= 0.40,
             "longest_still_ok": longest_still <= 1.5,
             "mean_motion_ok": mean_motion >= FINISH_MIN_MOTION_PX}
    return {"frames": total, "motion_coverage": round(coverage, 3),
            "longest_still_s": round(longest_still, 3),
            "mean_motion_px": round(mean_motion, 3),
            "gates": gates, "ok": all(gates.values())}


def kinetic_words_report(plan):
    """تقرير كامل: فحص + بوابات نهاية + نص."""
    check = kinetic_words_check(plan)
    finish = kinetic_words_finish(plan)
    result = {"capability": "text.kinetic_words",
              "duration_s": plan["duration_s"],
              "words": check["words"], "motions": check["motions"],
              "errors": check["errors"], "warnings": check["warnings"],
              "findings": check["findings"], "finish": finish,
              "ok": check["ok"] and finish["ok"]}
    result["text"] = kinetic_words_text(plan)
    return result


def kinetic_words_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    check = kinetic_words_check(plan)
    finish = kinetic_words_finish(plan)
    lines = ["كلمات حركية: %d كلمة / %d حركة، %d خطأ — %s"
             % (check["words"], check["motions"], check["errors"],
                "تُسلَّم" if check["ok"] and finish["ok"]
                else "ممنوعة التسليم")]
    for f in check["findings"]:
        lines.append("[%s] %s: %s" % (f["code"], f["word"], f["message"]))
    lines.append("بوابات النهاية: تغطية الحركة %.0f%%، أطول ثبات %.2f ث، "
                 "متوسط الحركة %.1f بكسل/إطار — %s"
                 % (finish["motion_coverage"] * 100,
                    finish["longest_still_s"], finish["mean_motion_px"],
                    "تمر" if finish["ok"] else "لا تمر"))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _kinetic_handler(payload):
    if not isinstance(payload, dict) or "lines" not in payload:
        raise ValueError("kinetic_words needs {'lines': [...]}")
    if not isinstance(payload["lines"], list):
        raise ValueError("lines must be a list")
    return kinetic_words_report(kinetic_words_plan(
        payload["lines"], payload.get("fps", 30),
        payload.get("bpm"), payload.get("font_px", 64)))


HANDLERS = {"text.kinetic_words": _kinetic_handler}
INFO = {
    "text.kinetic_words": ("كل كلمة تعمل ما تقوله — حركة الكلمات الغنائية "
                           "على شبكة نبضات", "lines[], fps?, bpm?, font_px?"),
}
