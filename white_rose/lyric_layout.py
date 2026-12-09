"""تخطيط الكلمات الغنائية: تطويل وقوس/حلقة وكاريوكي وفجوات.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج القلم الحي
(الالتزام c6f7f6d: ‏engine/film_typography.py‏ للتطويل والكاريوكي
وتمرير الكلمات، و‏engine/motion_tracks.py‏ للنص القوسي والحلقي) —
نموذج وأرقام فقط، لا نسخ حرفي ولا استيراد منه.

ما تفعله القدرة ``text.lyric_layout``:

* ضبط سطر عربي بعرض هدف بالتطويل (كشيدة) عند الوصلات التي
  تسمح بها، موزعة بالتناوب على كل الوصلات وبحد أقصى 6 تطويلات
  في الوصلة الواحدة، بلا تقسيم كلمة وبلا توسيع مسافات.
* نص قوسي مفتوح (قوس) ونص حلقي مغلق (حلقة): كل حرف في موضعه
  على القوس بزاويته ودورانه المماسي، من عروض الحروف نفسها.
* كاريوكي ASS بالكلمة: كل كلمة بتوقيتها الحقيقي من النسخة،
  لا تقسيم متساوٍ مختلق؛ صفحات حتى 4 كلمات، وصفحة جديدة عند
  فجوة 0.5 ثانية أو أكثر.
* فجوات الغناء: الفجوة الطويلة (>= 0.5 ثانية) صمت — لا كلمة
  لها، ولا ``\\k`` يغطيها، وتكسر الصفحة؛ الفجوة القصيرة
  فاصل عادي بين كلمتين.
* تمرير الكلمات الحي: حالة كل كلمة في أي لحظة (قادمة/نشطة/
  منتهية) مع تلاشي دخول 0.45 ← 1.0 خلال 0.22 ثانية، وعلامة
  صمت عندما تقع اللحظة داخل فجوة طويلة.

المكتبة القياسية فقط. العروض نموذج تخطيط (عربي 0.62 em،
لاتيني 0.55 em، مسافة 0.30 em، تطويل 0.185 em) وليست مقاييس
خط حقيقي.

حد معروف: المطابقة الكاملة مع HarfBuzz غير قابلة للنقل
بالمكتبة القياسية — لا تشكيل OpenType ولا جداول GPOS/GSUB
هنا؛ العرض الحقيقي ملك للعارض المشكَّل (RAQM)، والتطويل
يحتاج عارضًا مشكَّلًا لأن النقاط تتحرك مع الصورة المدمجة
(إزاحة النقاط 0.5). الخطة حتمية وقابلة للفحص بلا عارض.
"""
import math
import unicodedata

TATWEEL = "\u0640"

# نموذج العرض (em) — أرقام التخطيط المدروسة، لا مقاييس خط.
ARABIC_ADVANCE_EM = 0.62
LATIN_ADVANCE_EM = 0.55
SPACE_ADVANCE_EM = 0.30
KASHIDA_ADVANCE_EM = 0.185
KASHIDA_MAX_PER_JOIN = 6     # حد التطويلات في الوصلة الواحدة
KASHIDA_CONTRAST = 0.8       # أطول مدّ <= (1 + التباين) * متوسط المدّ
KASHIDA_DOT_SHIFT = 0.5      # إزاحة نقاط الصورة المدمجة؛ تحتاج عارضًا مشكَّلًا

# النص القوسي/الحلقي (أرقام النموذج المدروس).
ARC_SPAN_MIN_RAD = 1.8
ARC_SPAN_MAX_RAD = 2.6
ARC_CHORD_TOLERANCE_PX = 1.5
RING_GAP_EM = 0.45
RING_MAX_REPEATS = 8
RING_MIN_RADIUS_EM = 1.7

# الكاريوكي والفجوات.
KARAOKE_MAX_WORDS_PER_PAGE = 4
PAGE_GAP_S = 0.5             # فجوة >= 0.5 ثانية: صمت وصفحة جديدة
ASS_MAX_DRIFT_MS = 5         # حد انحراف حدّ السنت-ثانية الواحد
ASS_STYLE_FONT = "Amiri"
ASS_STYLE_FONT_PX = 64
WORD_FADE_FROM = 0.45        # الكلمة تدخل عند 45% ثم تسطع
WORD_FADE_S = 0.22           # زمن السطوع بعد بداية الكلمة

# حروف لا تصل الحرف التالي أبدًا (تربط السابق فقط): لا تطويل بعدها.
_NON_JOINING_LEFT = frozenset("اأإآٱدذرزوؤءةى")


def _is_letter(ch):
    return "\u0620" <= ch <= "\u064a" or "\u066e" <= ch <= "\u06d3"


def _is_mark(ch):
    return unicodedata.category(ch) == "Mn"


def _advance_em(ch):
    """عرض حرف واحد بوحدات em في نموذج التخطيط."""
    if ch == TATWEEL:
        return KASHIDA_ADVANCE_EM
    if ch == " ":
        return SPACE_ADVANCE_EM
    if _is_mark(ch):
        return 0.0
    cp = ord(ch)
    if 0x0600 <= cp <= 0x06FF or 0x0750 <= cp <= 0x077F \
            or 0xFB50 <= cp <= 0xFEFF:
        return ARABIC_ADVANCE_EM
    return LATIN_ADVANCE_EM


def measure_width(text, font_px):
    """عرض سطر بالبكسل عند ``font_px`` حسب نموذج التخطيط."""
    em = float(font_px)
    if em <= 0:
        raise ValueError("font_px must be positive")
    return sum(_advance_em(ch) for ch in str(text)) * em


def kashida_slots(word):
    """مواضع إدخال التطويل في كلمة: بعد حرف موصول (مع حركاته)
    يليه حرف. تعيد فهارس الإدخال داخل الكلمة."""
    slots = []
    i = 0
    while i < len(word):
        ch = word[i]
        j = i + 1
        while j < len(word) and _is_mark(word[j]):
            j += 1  # التشكيل يبقى مع حرفه
        if _is_letter(ch) and ch not in _NON_JOINING_LEFT \
                and j < len(word) and _is_letter(word[j]):
            slots.append(j)
        i = j
    return slots


# ---------------------------------------------------------- ضبط السطر

def justify_line(line, target_width_px, font_px=64):
    """اضبط سطرًا عربيًا بعرض هدف بالتطويل.

    التطويلات الموجودة تُحذف أولًا (الضبط آخر خطوة بعد اللفّ).
    العجز يوزَّع بالتناوب على كل الوصلات الصالحة، بحد أقصى
    ‏KASHIDA_MAX_PER_JOIN‏ في الوصلة. يعيد خطة: النص المضبوط
    والعروض وعدد التطويلات لكل كلمة ووصلة، و``justified``
    (خطأ مع ``reason`` عندما يكون السطر عريضًا أصلًا، أو بلا
    وصلات صالحة، أو يبلغ الحد قبل بلوغ الهدف).
    """
    if not isinstance(line, str) or not line.strip():
        raise ValueError("line must be a non-empty string")
    target = float(target_width_px)
    em = float(font_px)
    if target <= 0 or em <= 0:
        raise ValueError("target_width_px and font_px must be positive")
    base = line.replace(TATWEEL, "")
    natural = measure_width(base, em)
    words = base.split(" ")
    slots_per_word = [kashida_slots(w) for w in words]
    plan = {"kind": "lyric_justify", "line": base, "text": base,
            "target_width_px": target, "font_px": em,
            "natural_width_px": round(natural, 3),
            "width_px": round(natural, 3), "kashida_count": 0,
            "per_word": [{"index": i, "word": w, "kashidas": 0,
                          "slots": len(slots_per_word[i])}
                         for i, w in enumerate(words)],
            "slot_counts": [[0] * len(s) for s in slots_per_word],
            "justified": False, "reason": None,
            "dot_shift": KASHIDA_DOT_SHIFT,
            "requires_shaped_render": True}
    if natural >= target:
        plan["reason"] = "already wide enough"
        return plan
    total_slots = sum(len(s) for s in slots_per_word)
    if total_slots == 0:
        plan["reason"] = "no kashida slots"
        return plan
    deficit = target - natural
    needed = math.ceil(deficit / (KASHIDA_ADVANCE_EM * em))
    place = min(needed, total_slots * KASHIDA_MAX_PER_JOIN)
    counts = [[0] * len(s) for s in slots_per_word]
    placed = 0
    while placed < place:
        progressed = False
        for wi, slots in enumerate(slots_per_word):
            for si in range(len(slots)):
                if placed >= place:
                    break
                if counts[wi][si] < KASHIDA_MAX_PER_JOIN:
                    counts[wi][si] += 1
                    placed += 1
                    progressed = True
            if placed >= place:
                break
        if not progressed:
            break
    out_words, per_word = [], []
    for wi, word in enumerate(words):
        w = word
        for si in range(len(slots_per_word[wi]) - 1, -1, -1):
            c = counts[wi][si]
            if c:
                j = slots_per_word[wi][si]
                w = w[:j] + TATWEEL * c + w[j:]
        out_words.append(w)
        per_word.append({"index": wi, "word": word,
                         "kashidas": sum(counts[wi]),
                         "slots": len(slots_per_word[wi])})
    text = " ".join(out_words)
    width = measure_width(text, em)
    plan.update({"text": text, "width_px": round(width, 3),
                 "kashida_count": placed, "per_word": per_word,
                 "slot_counts": counts,
                 "justified": width >= target - 1e-9})
    if not plan["justified"]:
        plan["reason"] = "per-join cap reached"
    return plan


def justify_check(plan):
    """افحص خطة ضبط سطر؛ يعيد نتيجة البوابة."""
    findings = []

    def add(code, message):
        findings.append({"code": code, "severity": "error",
                         "message": message})

    if not isinstance(plan, dict) or plan.get("kind") != "lyric_justify":
        raise ValueError("not a lyric_justify plan dict")
    line = str(plan.get("line", ""))
    text = str(plan.get("text", ""))
    target = float(plan.get("target_width_px", 0) or 0)
    em = float(plan.get("font_px", 0) or 0)
    if em <= 0 or target <= 0:
        return {"ok": False, "errors": 1, "warnings": 0,
                "findings": [{"code": "bad-plan", "severity": "error",
                              "message": "plan needs a positive "
                              "target_width_px and font_px"}]}
    if text.replace(TATWEEL, "") != line.replace(TATWEEL, ""):
        add("words-changed", "النص المضبوط يغيّر الكلمات نفسها")
    words = line.replace(TATWEEL, "").split(" ")
    slots_per_word = [kashida_slots(w) for w in words]
    counts = plan.get("slot_counts", [])
    if len(counts) != len(words) or any(
            len(counts[i]) != len(slots_per_word[i])
            for i in range(len(words))):
        add("slot-counts-mismatch",
            "عدد التطويلات لكل وصلة لا يطابق وصلات السطر الصالحة")
        return {"ok": False, "errors": len(findings), "warnings": 0,
                "findings": findings}
    rebuilt = []
    for wi, word in enumerate(words):
        w = word
        for si in range(len(slots_per_word[wi]) - 1, -1, -1):
            c = counts[wi][si]
            if c:
                j = slots_per_word[wi][si]
                w = w[:j] + TATWEEL * c + w[j:]
        rebuilt.append(w)
    if " ".join(rebuilt) != text:
        add("text-counts-mismatch",
            "النص لا يطابق عدد التطويلات المسجل لكل وصلة")
    flat = [c for row in counts for c in row]
    total = sum(flat)
    if total != plan.get("kashida_count"):
        add("kashida-count-mismatch",
            "عدد التطويلات لا يطابق مجموع الوصلات")
    if total != text.count(TATWEEL):
        add("kashida-count-mismatch",
            "عدد التطويلات لا يطابق التطويلات في النص")
    if flat and max(flat) > KASHIDA_MAX_PER_JOIN:
        add("join-over-cap",
            "وصلة تحمل %d تطويلات فوق الحد %d"
            % (max(flat), KASHIDA_MAX_PER_JOIN))
    runs = [c for c in flat if c > 0]
    if runs:
        mean_run = sum(runs) / len(runs)
        if max(runs) > (1.0 + KASHIDA_CONTRAST) * mean_run:
            add("uneven-stretch",
                "المدّ غير متساوٍ: أطول مدّ %d فوق %.1f ضعف المتوسط %.2f"
                % (max(runs), 1.0 + KASHIDA_CONTRAST, mean_run))
    width = measure_width(text, em)
    if abs(width - float(plan.get("width_px", width))) > 1.0:
        add("width-mismatch", "العرض المسجل لا يطابق النص")
    if plan.get("dot_shift") != KASHIDA_DOT_SHIFT:
        add("dot-shift", "إزاحة النقاط ليست قيمة الصورة المدمجة")
    if plan.get("justified") and width < target - 1e-9:
        add("target-missed", "الخطة مضبوطة لكن العرض دون الهدف")
    if not plan.get("justified") and not plan.get("reason"):
        add("unjustified-no-reason",
            "السطر غير مضبوط بلا سبب مسجل")
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors, "warnings": 0,
            "findings": findings}


# ---------------------------------------------------------- قوس وحلقة

def _chord_sagitta(advance_px, radius_px):
    """انحراف الوتر عن القوس لخلية حرف واحدة (بكسل)."""
    half = advance_px / 2.0
    if half >= radius_px:
        return radius_px
    return radius_px - math.sqrt(radius_px * radius_px - half * half)


def _place_glyphs(text, radius_px, em_px, center, start_angle_rad,
                  direction, span_rad):
    """ضع كل حرف من النص على قوس بزاوية ``span_rad``.

    الحروف توضع حرفًا حرفًا من عروضها؛ وعندما تختلف الزاوية
    المطلوبة عن الزاوية الطبيعية (مجموع العروض / نصف القطر)
    تُقاس العروض كلها بنفس النسبة (تتبّع موحد) فيملأ النص
    الزاوية تمامًا.
    """
    advances = [_advance_em(ch) * em_px for ch in text]
    total = sum(advances)
    natural_span = total / radius_px if radius_px > 0 else 0.0
    scale = span_rad / natural_span if natural_span > 0 else 1.0
    glyphs = []
    travelled = 0.0
    for ch, adv in zip(text, advances):
        scaled = adv * scale
        mid = travelled + scaled / 2.0
        angle = start_angle_rad + direction * mid / radius_px
        x = center[0] + radius_px * math.cos(angle)
        y = center[1] + radius_px * math.sin(angle)
        glyphs.append({"char": ch, "angle_rad": round(angle, 6),
                       "x": round(x, 3), "y": round(y, 3),
                       "rotation_deg": round(
                           math.degrees(angle) + 90.0 * direction, 3),
                       "advance_px": round(scaled, 3),
                       "chord_sagitta_px": round(
                           _chord_sagitta(scaled, radius_px), 3)})
        travelled += scaled
    return glyphs, round(scale, 6), round(total, 3)


def arc_plan(text, radius_px, em_px=64.0, center=(0.0, 0.0),
             start_angle_rad=-math.pi / 2, direction=1, span_rad=None):
    """ضع نصًا على قوس مفتوح.

    الزاوية الطبيعية تُقيَّد إلى [1.8, 2.6] راديان؛ كل حرف
    يدور مماسيًا للقوس (الدوران = الزاوية + 90 درجة).
    ``direction`` ‏1 عكس عقارب الساعة من زاوية البداية،
    و-1 معها. ``span_clamped`` تقول إن كانت الزاوية المطلوبة
    خارج القيد.
    """
    if not isinstance(text, str) or not text:
        raise ValueError("text must be a non-empty string")
    if float(radius_px) <= 0:
        raise ValueError("radius_px must be > 0")
    if float(em_px) <= 0:
        raise ValueError("em_px must be > 0")
    if direction not in (1, -1):
        raise ValueError("direction must be 1 or -1")
    radius = float(radius_px)
    em = float(em_px)
    natural_span = sum(_advance_em(ch) * em for ch in text) / radius
    requested = float(span_rad) if span_rad is not None else natural_span
    span = max(ARC_SPAN_MIN_RAD, min(ARC_SPAN_MAX_RAD, requested))
    glyphs, scale, total = _place_glyphs(
        text, radius, em, center, float(start_angle_rad), direction, span)
    return {"kind": "arc", "text": text, "radius_px": radius,
            "em_px": em, "center": [float(center[0]), float(center[1])],
            "direction": direction,
            "start_angle_rad": float(start_angle_rad),
            "span_rad": round(span, 6),
            "span_requested_rad": round(requested, 6),
            "span_clamped": span != requested,
            "tracking_scale": scale,
            "advance_total_px": total, "glyphs": glyphs}


def ring_plan(text, em_px=64.0, start_radius_px=None,
              center=(0.0, 0.0), direction=1):
    """كرر نصًا حول حلقات متحدة المركز.

    الحلقات تبدأ من ``start_radius_px`` (الافتراضي em واحد)
    وتنمو 0.45 em في كل تكرار حتى يبلغ نصف القطر 1.7 em،
    بحد أقصى 8 حلقات. كل حلقة تكرر النص حول الدائرة كاملة
    بعدد المرات التي تسعها (تقريب المحيط / العرض) فيبقى
    الحرف قريبًا من عرضه الطبيعي بدل أن يتمدد ليملأ
    الحلقة وحده.
    """
    if not isinstance(text, str) or not text:
        raise ValueError("text must be a non-empty string")
    if float(em_px) <= 0:
        raise ValueError("em_px must be > 0")
    if direction not in (1, -1):
        raise ValueError("direction must be 1 or -1")
    em = float(em_px)
    radius = float(start_radius_px) if start_radius_px is not None else em
    if radius <= 0:
        raise ValueError("start_radius_px must be > 0")
    gap = RING_GAP_EM * em
    min_radius = RING_MIN_RADIUS_EM * em
    advance_total = sum(_advance_em(ch) * em for ch in text)
    rings = []
    while len(rings) < RING_MAX_REPEATS:
        circumference = 2.0 * math.pi * radius
        reps = max(1, round(circumference / advance_total))
        glyphs, scale, _total = _place_glyphs(
            text * reps, radius, em, center, -math.pi / 2, direction,
            2.0 * math.pi)
        rings.append({"radius_px": round(radius, 3),
                      "circumference_px": round(circumference, 3),
                      "repetitions": reps,
                      "tracking_scale": scale,
                      "advance_total_px": round(advance_total, 3),
                      "glyphs": glyphs})
        if radius >= min_radius:
            break
        radius += gap
    return {"kind": "ring", "text": text, "em_px": em,
            "center": [float(center[0]), float(center[1])],
            "direction": direction, "gap_px": round(gap, 3),
            "min_radius_px": round(min_radius, 3),
            "repeat_count": len(rings),
            "final_radius_px": rings[-1]["radius_px"],
            "rings": rings}


def arc_check(plan):
    """افحص خطة قوس أو حلقة؛ يعيد نتيجة البوابة.

    القوس: الزاوية داخل [1.8, 2.6] راديان، حرف لكل محرف،
    الزوايا رتيبة تمامًا في اتجاه الخطة، كل انحراف وتر
    <= 1.5 بكسل، والدوران مماسي للقوس. الحلقة: التكرارات
    <= 8، الفجوة 0.45 em بالضبط، نصف القطر الأخير >= 1.7 em،
    وكل حلقة تغطي دائرة كاملة.
    """
    findings = []

    def add(message):
        findings.append({"code": "arc-shape", "severity": "error",
                         "message": message})

    if not isinstance(plan, dict) or plan.get("kind") not in ("arc", "ring"):
        raise ValueError("not an arc or ring plan dict")
    kind = plan["kind"]
    if kind == "arc":
        span = plan.get("span_rad")
        if span is None or not ARC_SPAN_MIN_RAD - 1e-9 <= span \
                <= ARC_SPAN_MAX_RAD + 1e-9:
            add("زاوية القوس %.3f راديان خارج [%.1f, %.1f]"
                % (span if span is not None else float("nan"),
                   ARC_SPAN_MIN_RAD, ARC_SPAN_MAX_RAD))
        glyphs = plan.get("glyphs") or []
        if len(glyphs) != len(plan.get("text") or ""):
            add("عدد الحروف %d لا يساوي طول النص %d"
                % (len(glyphs), len(plan.get("text") or "")))
        direction = plan.get("direction", 1)
        angles = [g["angle_rad"] for g in glyphs]
        for a, b in zip(angles, angles[1:]):
            if direction == 1 and not b > a:
                add("الزوايا ليست متزايدة تمامًا")
                break
            if direction == -1 and not b < a:
                add("الزوايا ليست متناقصة تمامًا")
                break
        for i, g in enumerate(glyphs):
            if g["chord_sagitta_px"] > ARC_CHORD_TOLERANCE_PX + 1e-9:
                add("انحراف وتر الحرف %d هو %.2f بكسل فوق %.1f"
                    % (i, g["chord_sagitta_px"], ARC_CHORD_TOLERANCE_PX))
            want_rot = math.degrees(g["angle_rad"]) + 90.0 * direction
            if abs(g["rotation_deg"] - want_rot) > 1e-3:
                add("دوران الحرف %d ليس مماسيًا للقوس" % i)
    else:
        if plan.get("repeat_count", 0) > RING_MAX_REPEATS:
            add("تكرارات الحلقة %d فوق %d"
                % (plan["repeat_count"], RING_MAX_REPEATS))
        em = plan.get("em_px") or 0
        if abs(plan.get("gap_px", -1) - RING_GAP_EM * em) > 1e-6:
            add("فجوة الحلقة %.2f بكسل لا تساوي 0.45 em (%.2f بكسل)"
                % (plan.get("gap_px", -1), RING_GAP_EM * em))
        if plan.get("final_radius_px", 0) < RING_MIN_RADIUS_EM * em - 1e-9:
            add("نصف القطر الأخير %.2f بكسل دون 1.7 em (%.2f بكسل)"
                % (plan.get("final_radius_px", 0),
                   RING_MIN_RADIUS_EM * em))
        for ri, ring in enumerate(plan.get("rings") or []):
            glyphs = ring.get("glyphs") or []
            if not glyphs:
                add("الحلقة %d بلا حروف" % ri)
                continue
            extent = abs(glyphs[-1]["angle_rad"]
                         - glyphs[0]["angle_rad"]) \
                + (glyphs[-1]["advance_px"] / 2.0
                   + glyphs[0]["advance_px"] / 2.0) / ring["radius_px"]
            if abs(extent - 2.0 * math.pi) > 1e-3:
                add("الحلقة %d تغطي %.3f راديان لا دائرة كاملة"
                    % (ri, extent))
    errors = len(findings)
    return {"ok": errors == 0, "errors": errors, "warnings": 0,
            "findings": findings}


# ---------------------------------------------------------- فجوات وكاريوكي

def _norm_words(words):
    """طبّع كلمات موقّتة إلى قوائم (كلمة، بداية، نهاية) بالثواني.

    يقبل قواميس ‏{"w", "start", "end"}‏ أو ثلاثيات. يرفع
    ‏ValueError‏ على الترتيب المختل أو المدة الصفرية أو السالبة
    أو التداخل — توقيت الكلمة يأتي من النسخة لا من تقسيم.
    """
    if not isinstance(words, list) or not words:
        raise ValueError("lyric_layout needs at least one timed word")
    out = []
    prev_end = None
    for i, raw in enumerate(words):
        if isinstance(raw, dict):
            text = str(raw.get("w", "")).strip()
            try:
                start = float(raw["start"])
                end = float(raw["end"])
            except (KeyError, TypeError, ValueError):
                raise ValueError(
                    "word %d needs numeric 'start' and 'end'" % i)
        elif isinstance(raw, (list, tuple)) and len(raw) == 3:
            text = str(raw[0]).strip()
            try:
                start, end = float(raw[1]), float(raw[2])
            except (TypeError, ValueError):
                raise ValueError(
                    "word %d needs numeric start and end" % i)
        else:
            raise ValueError("word %d must be a dict or a triple" % i)
        if not text:
            raise ValueError("word %d needs text" % i)
        if end <= start:
            raise ValueError(
                "word %r has zero/negative duration" % text)
        if prev_end is not None and start < prev_end - 1e-9:
            raise ValueError(
                "word %r starts at %.3f s before the previous word "
                "ends at %.3f s" % (text, start, prev_end))
        out.append((text, start, end))
        prev_end = end
    return out


def classify_gaps(words):
    """صنّف الفجوات بين الكلمات الموقّتة.

    فجوة < 0.5 ثانية فاصل قصير بين كلمتين؛ فجوة >= 0.5 ثانية
    صمت — لا كلمة لها ولا تغطية كاريوكي. تعيد قائمة
    ‏{after_word, before_word, gap_s, kind}‏ حيث kind
    ‏"short"‏ أو ‏"silence"‏.
    """
    timed = _norm_words(words)
    gaps = []
    for (w0, _s0, e0), (w1, s1, _e1) in zip(timed, timed[1:]):
        gap = s1 - e0
        gaps.append({"after_word": w0, "before_word": w1,
                     "gap_s": round(gap, 3),
                     "kind": "silence" if gap >= PAGE_GAP_S - 1e-9
                             else "short"})
    return gaps


def karaoke_plan(words, max_words_per_page=KARAOKE_MAX_WORDS_PER_PAGE,
                 page_gap_s=PAGE_GAP_S):
    """خطط كاريوكي بالكلمة من كلمات موقّتة.

    كل كلمة ثلاثية (قيمة، مصدر، قفل) بتوقيت صحيح بالمللي
    ثانية يحوَّل مرة واحدة عند الدخول؛ المفتاح محتوى
    (‏"كلمة@بداية_ms"‏) لا موضع. الصفحات حتى 4 كلمات،
    وصفحة جديدة عند فجوة >= ‏page_gap_s‏ — فالفجوة الطويلة
    صمت يكسر الصفحة ولا تُصنع له كلمة.
    """
    if int(max_words_per_page) <= 0:
        raise ValueError("max_words_per_page must be positive")
    if float(page_gap_s) <= 0:
        raise ValueError("page_gap_s must be positive")
    timed = _norm_words(words)
    triples = []
    for text, start, end in timed:
        start_ms = int(round(start * 1000))
        end_ms = int(round(end * 1000))
        if end_ms <= start_ms:
            raise ValueError(
                "word %r has zero/negative duration "
                "(%d..%d ms)" % (text, start_ms, end_ms))
        triples.append({"word": text, "start_ms": start_ms,
                        "end_ms": end_ms, "source": "auto",
                        "locked": False,
                        "key": "%s@%d" % (text, start_ms)})
    pages = []
    cur = []
    prev_end = None
    for triple in triples:
        start_s = triple["start_ms"] / 1000.0
        if cur and (len(cur) >= int(max_words_per_page)
                    or (prev_end is not None
                        and start_s - prev_end >= float(page_gap_s))):
            pages.append(cur)
            cur = []
        cur.append(triple)
        prev_end = triple["end_ms"] / 1000.0
    if cur:
        pages.append(cur)
    gaps = classify_gaps(words)
    return {"kind": "lyric_karaoke", "words": triples,
            "word_count": len(triples),
            "pages": [[t["key"] for t in page] for page in pages],
            "page_count": len(pages),
            "gaps": gaps,
            "silences": [g for g in gaps if g["kind"] == "silence"],
            "duration_s": round(triples[-1]["end_ms"] / 1000.0, 3)}


def karaoke_check(plan):
    """افحص خطة كاريوكي: تقسيم متساوٍ مختلق خطأ، والصمت
    يجب ألا يظهر كلمة، وحدود الصفحات يجب أن تحترم الفجوات."""
    findings = []

    def add(code, message):
        findings.append({"code": code, "severity": "error",
                         "message": message})

    if not isinstance(plan, dict) or plan.get("kind") != "lyric_karaoke":
        raise ValueError("not a lyric_karaoke plan dict")
    triples = plan.get("words", [])
    if not triples:
        add("no-words", "خطة الكاريوكي بلا كلمات")
        return {"ok": False, "errors": 1, "warnings": 0,
                "findings": findings}
    durations = [t["end_ms"] - t["start_ms"] for t in triples]
    texts = [t["word"] for t in triples]
    if len(triples) >= 2 and len(set(texts)) >= 2 \
            and all(abs(d - durations[0]) <= 1 for d in durations):
        add("even-split",
            "كل الكلمات لها المدة نفسها — أعد النسخ بتوقيت حقيقي "
            "ولا تختلق تقسيمًا متساويًا")
    for a, b in zip(triples, triples[1:]):
        if b["start_ms"] < a["end_ms"]:
            add("word-overlap",
                "%r تبدأ قبل نهاية %r" % (b["word"], a["word"]))
    for t in triples:
        if t["end_ms"] <= t["start_ms"]:
            add("word-zero-duration",
                "%r بلا مدة" % t["word"])
    for page in plan.get("pages", []):
        if len(page) > KARAOKE_MAX_WORDS_PER_PAGE:
            add("page-too-long",
                "صفحة فيها %d كلمات فوق الحد %d"
                % (len(page), KARAOKE_MAX_WORDS_PER_PAGE))
    by_key = {t["key"]: t for t in triples}
    for page in plan.get("pages", []):
        for i in range(1, len(page)):
            prev = by_key[page[i - 1]]
            cur = by_key[page[i]]
            if cur["start_ms"] - prev["end_ms"] \
                    >= int(PAGE_GAP_S * 1000):
                add("silence-inside-page",
                    "صمت %.2f ثانية داخل صفحة بين %r و%r"
                    % ((cur["start_ms"] - prev["end_ms"]) / 1000.0,
                       prev["word"], cur["word"]))
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors, "warnings": 0,
            "findings": findings}


def ass_time_cs(ms):
    """نسّق مللي ثوانٍ صحيحة كطابع ASS ‏H:MM:SS.cc‏.

    تقريب تراكمي (نصف لأعلى) للطابع نفسه لا للمدة: طول
    ``\\k`` للكلمة فرق حدّين تراكميين فلا يتراكم الخطأ
    عبر السطر.
    """
    cs = (int(ms) + 5) // 10
    hours, rem = divmod(cs, 3600 * 100)
    minutes, rem = divmod(rem, 60 * 100)
    seconds, centis = divmod(rem, 100)
    return "%d:%02d:%02d.%02d" % (hours, minutes, seconds, centis)


def _cs(ms):
    """مللي ثوانٍ صحيحة ← سنت-ثوانٍ تراكمية (نصف لأعلى)."""
    return (int(ms) + 5) // 10


def ass_karaoke_line(triples, style="Default"):
    """سطر حوار ASS واحد لصفحة كاريوكي.

    يبدأ بأول كلمة وينتهي بآخرها؛ الفجوات بين الكلمات
    تبقى فجوات (لا ``\\k`` يغطي صمتًا — المسح يعمل فقط
    أثناء الغناء). كل ``\\k`` فرق حدّيه التراكميين،
    فيساوي مجموعها طول السطر بالسنت-ثوانٍ عند غياب الفجوة.
    """
    if not triples:
        raise ValueError("ass_karaoke_line needs at least one triple")
    parts = []
    for triple in triples:
        k = _cs(triple["end_ms"]) - _cs(triple["start_ms"])
        parts.append("{\\k%d}%s" % (k, triple["word"]))
    return ("Dialogue: 0,%s,%s,%s,,0,0,0,,%s"
            % (ass_time_cs(triples[0]["start_ms"]),
               ass_time_cs(triples[-1]["end_ms"]),
               style, " ".join(parts)))


def ass_export(karaoke, title="White Rose karaoke",
               style_name="Default", font=ASS_STYLE_FONT,
               font_px=ASS_STYLE_FONT_PX):
    """صدّر خطة كاريوكي كملف .ass كامل (اتجاه واحد).

    الثلاثيات مصدر الحقيقة الوحيد: النص يُكتب جديدًا في
    كل تصدير ولا يُقرأ أبدًا للتعديل. الصفحات من خطة
    الكاريوكي نفسها. يعيد ‏{ass_text, dialogue_count,
    word_count, max_drift_ms, pages}‏؛ أقصى انحراف هو
    أسوأ |cs*10 - ms| على كل حدود الكلمات، بحد 5 مللي ثوانٍ.
    """
    if not isinstance(karaoke, dict) \
            or karaoke.get("kind") != "lyric_karaoke":
        raise ValueError("ass_export needs a lyric_karaoke plan dict")
    triples = karaoke.get("words", [])
    if not triples:
        raise ValueError("ass_export needs at least one triple")
    by_key = {t["key"]: t for t in triples}
    lines = []
    for page in karaoke.get("pages", []):
        page_triples = [by_key[key] for key in page]
        lines.append(ass_karaoke_line(page_triples, style=style_name))
    max_drift = 0
    for triple in triples:
        for ms in (triple["start_ms"], triple["end_ms"]):
            max_drift = max(max_drift, abs(_cs(ms) * 10 - ms))
    header = (
        "[Script Info]\n"
        "; Generated one-way by the White Rose from karaoke triples.\n"
        "; Never parsed back: the triples are the source of truth.\n"
        "Title: %s\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "WrapStyle: 0\n"
        "ScaledBorderAndShadow: yes\n"
        "\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, "
        "SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
        "MarginV, Encoding\n"
        "Style: %s,%s,%d,&H00FFFFFF,&H00FFE45E,&H00101010,&H60101010,"
        "-1,0,0,0,100,100,0,0,1,3,1,2,92,92,250,1\n"
        "\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, "
        "MarginV, Effect, Text\n"
        % (title, style_name, font, int(font_px)))
    return {"ass_text": header + "\n".join(lines) + "\n",
            "dialogue_count": len(lines),
            "word_count": len(triples),
            "max_drift_ms": max_drift,
            "pages": karaoke.get("page_count", len(lines))}


# ---------------------------------------------------------- تمرير الكلمات

def word_pass(words, t):
    """حالة الكلمات الغنائية في اللحظة ``t`` (ثوانٍ).

    كل كلمة: ‏{w, state, opacity}‏ حيث state ‏"upcoming"‏
    قبل بدايتها (شفافية 0)، و‏"active"‏ أثناء نطقها
    (تدخل عند 45% وتسطع إلى 100% خلال 0.22 ثانية)،
    و‏"done"‏ بعد نهايتها (شفافية 1). ``active`` فهرس
    الكلمة النشطة أو None، و‏``silence`` صحيح عندما تقع
    اللحظة داخل فجوة >= 0.5 ثانية — فلا كلمة نشطة هناك.
    """
    timed = _norm_words(words)
    t = float(t)
    rows = []
    active = None
    silence = False
    for i, (text, start, end) in enumerate(timed):
        if t < start:
            state, opacity = "upcoming", 0.0
        elif t < end:
            state = "active"
            active = i
            frac = (t - start) / WORD_FADE_S
            opacity = WORD_FADE_FROM + (1.0 - WORD_FADE_FROM) \
                * min(1.0, max(0.0, frac))
        else:
            state, opacity = "done", 1.0
        rows.append({"w": text, "state": state,
                     "opacity": round(opacity, 4)})
    for (w0, _s0, e0), (_w1, s1, _e1) in zip(timed, timed[1:]):
        if e0 <= t < s1 and s1 - e0 >= PAGE_GAP_S - 1e-9:
            silence = True
    if silence:
        active = None
    return {"t": round(t, 3), "active": active,
            "silence": silence, "words": rows}


# ---------------------------------------------------------- الخطة الكاملة

def lyric_layout_plan(words, width_px=None, font_px=64, shape=None,
                      shape_params=None):
    """خطط تخطيطًا غنائيًا كاملًا من كلمات موقّتة.

    ``words`` قائمة ‏{"w", "start", "end"}‏ بالترتيب المنطوق.
    ``width_px`` عرض هدف يضبط به السطر الكامل بالتطويل؛
    ``shape`` ‏"arc"‏ أو ‏"ring"‏ أو None مع ‏shape_params‏
    (‏radius_px‏/‏start_radius_px‏، ‏em_px‏، ‏center‏، ‏direction‏).
    تعيد ‏{kind, line, justify, shape_plan, karaoke, ass,
    gaps, duration_s}‏.
    """
    timed = _norm_words(words)
    line = " ".join(text for text, _s, _e in timed)
    em = float(font_px)
    if em <= 0:
        raise ValueError("font_px must be positive")
    justify = None
    if width_px is not None:
        justify = justify_line(line, float(width_px), em)
    shape_plan = None
    if shape is not None:
        params = dict(shape_params or {})
        params.setdefault("em_px", em)
        if shape == "arc":
            shape_plan = arc_plan(line, **params)
        elif shape == "ring":
            params.pop("radius_px", None)
            shape_plan = ring_plan(line, **params)
        else:
            raise ValueError(
                "shape must be 'arc', 'ring' or None, not %r" % shape)
    karaoke = karaoke_plan(words)
    ass = ass_export(karaoke)
    return {"kind": "lyric_layout", "line": line,
            "font_px": em, "width_px": width_px,
            "justify": justify, "shape_plan": shape_plan,
            "karaoke": karaoke, "ass": ass,
            "gaps": karaoke["gaps"],
            "duration_s": karaoke["duration_s"]}


def lyric_layout_check(plan):
    """افحص خطة تخطيط غنائي كاملة؛ يعيد نتيجة البوابة."""
    if not isinstance(plan, dict) or plan.get("kind") != "lyric_layout":
        raise ValueError("not a lyric_layout plan dict")
    findings = []
    if plan.get("justify") is not None:
        findings.extend(justify_check(plan["justify"])["findings"])
    if plan.get("karaoke") is not None:
        findings.extend(karaoke_check(plan["karaoke"])["findings"])
    if plan.get("shape_plan") is not None:
        findings.extend(arc_check(plan["shape_plan"])["findings"])
    if plan.get("ass") is not None \
            and plan["ass"].get("max_drift_ms", 0) > ASS_MAX_DRIFT_MS:
        findings.append(
            {"code": "ass-drift", "severity": "error",
             "message": "انحراف تصدير ASS %d مللي ثانية فوق الحد %d"
             % (plan["ass"]["max_drift_ms"], ASS_MAX_DRIFT_MS)})
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors, "warnings": 0,
            "findings": findings}


def lyric_layout_report(plan):
    """تقرير كامل: فحص + أرقام + نص."""
    check = lyric_layout_check(plan)
    karaoke = plan.get("karaoke") or {}
    justify = plan.get("justify")
    result = {"capability": "text.lyric_layout",
              "duration_s": plan.get("duration_s"),
              "words": karaoke.get("word_count", 0),
              "pages": karaoke.get("page_count", 0),
              "silences": len(karaoke.get("silences", [])),
              "kashidas": justify.get("kashida_count", 0)
                         if justify else 0,
              "justified": justify.get("justified") if justify else None,
              "shape": (plan.get("shape_plan") or {}).get("kind"),
              "ass_dialogues": (plan.get("ass") or {}).get(
                  "dialogue_count", 0),
              "ass_max_drift_ms": (plan.get("ass") or {}).get(
                  "max_drift_ms", 0),
              "errors": check["errors"], "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"]}
    result["text"] = lyric_layout_text(plan)
    return result


def lyric_layout_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    check = lyric_layout_check(plan)
    karaoke = plan.get("karaoke") or {}
    justify = plan.get("justify")
    shape = (plan.get("shape_plan") or {}).get("kind")
    bits = ["تخطيط غنائي: %d كلمة / %d صفحة"
            % (karaoke.get("word_count", 0),
               karaoke.get("page_count", 0))]
    if karaoke.get("silences"):
        bits.append("%d صمت" % len(karaoke["silences"]))
    if justify is not None:
        bits.append("%d تطويلة — %s"
                    % (justify["kashida_count"],
                       "مضبوط" if justify["justified"]
                       else "بلا ضبط (%s)" % justify["reason"]))
    if shape:
        bits.append("شكل %s" % ("قوس" if shape == "arc" else "حلقة"))
    lines = [", ".join(bits) + "، %d خطأ — %s"
             % (check["errors"],
                "تُسلَّم" if check["ok"] else "ممنوعة التسليم")]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    lines.append("حد معروف: المطابقة الكاملة مع HarfBuzz غير قابلة "
                 "للنقل بالمكتبة القياسية؛ العروض نموذج تخطيط "
                 "والعرض الحقيقي ملك للعارض المشكَّل.")
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _lyric_handler(payload):
    if not isinstance(payload, dict) or "words" not in payload:
        raise ValueError("lyric_layout needs {'words': [...]}")
    if not isinstance(payload["words"], list):
        raise ValueError("words must be a list")
    return lyric_layout_report(lyric_layout_plan(
        payload["words"], payload.get("width_px"),
        payload.get("font_px", 64), payload.get("shape"),
        payload.get("shape_params")))


HANDLERS = {"text.lyric_layout": _lyric_handler}
INFO = {
    "text.lyric_layout": ("نسّق الكلمات الغنائية: تطويل وقوس وكاريوكي وفجوات",
                          "words[], width?, shape?"),
}
