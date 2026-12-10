"""بوابة تخطيط النص على مسار (film.text_on_path).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``text_on_path_layout`` و``text_path_*`` في القلم الحي (هبطت
على main بعد ``d4160c6`` حتى ``13f6ec7``): عناوين الدعاء
والكلمات الغنائية كثيرًا ما تركب قوسًا أو منحنى ضربة قلم،
ووضع الحروف حرفًا حرفًا يكسر ربط العربية وتشكيلها. فتُوضع
الكلمات كاملة (تشكيلها سليم) بطول القوس على خط متعدد
النقاط: في RTL تجلس الكلمة الأولى عند أكبر موضع قوسي فتُقرأ
من اليمين لليسار على مسار مرسوم من اليسار لليمين، وكل كلمة
تحمل زاوية مماسّها مُطبَّعة إلى (-90, 90] حتى لا تنقلب،
وتُقاس التجاوزات وحدّة الزاوية وحدّة الانعطاف بين الكلمات
قياسًا لا تخمينًا بالعين. الفكرة والعتبات مدروسة من القلم؛
الكود هنا من الصفر بمكتبة قياسية فقط، بلا استيراد من القلم
وبلا نسخ حرفي.

الفرق عن القائم: ``text.lyric_layout`` ينسّق كلمات غنائية
على سطر (تطويل وقوس كاريوكي وفجوات) و``text.word_track``
يتتبع مواضع كلمات فوق لقطة عبر الزمن؛ هذه الوحدة تضع
كلمات كاملة على مسار هندسي معلن وتحكم على ملاءمتها له قبل
الرسم، فتغذّي راسم sprites كلمات مدوّرة لاحقًا.

- :func:`text_on_path_layout` توزيع الكلمات بطول القوس +
  حقائق مقاسة (طول المسار وعرض النص والتجاوز والتغطية
  وأقصى زاوية وانعطاف) ومواضع {word, index, x, y,
  angle_deg, s_start, s_end, width_px} بترتيب الكلمات
  الأصلي مثبّتة بهاش sha256. العرض يُقاس خارجًا ويُمرَّر
  ``widths_px``، أو يُقدَّر من ``font_px`` عند غيابه.
- البوابة ``text_on_path_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source{words, path}, measured,
  accepted} بست ضمانات: إعلان، ملاءمة بلا تجاوز، تباعد
  بلا تداخل وتغطية معقولة، زوايا وانعطافات مقروءة، حرفية
  الكلمات الموضوعة، ومخرج مكتمل بهاش. الإعفاءات
  ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير وحده يسحب
  ``text_on_path_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: الوحدة تخطط وتحكم؛ رسم الكلمات المدوّرة نفسها
(تشكيل وخط وsprite) خطوة لاحقة خارجها، والعرض المقدَّر من
حجم الخط تقريب يجب استبداله بعرض مقاس من الخط الحقيقي
قبل الشحن.
"""

import hashlib
import json
import math

CAPABILITY = "film.text_on_path"

TEXT_ON_PATH_GUARANTEES = (
    ("declared", "الفيلم والكلمات ومصدر المسار مُعلنة"),
    ("fit", "الكلمات تلائم المسار بلا تجاوز"),
    ("spacing", "لا تداخل بين الكلمات والتغطية معقولة"),
    ("angle", "زوايا المماس والانعطافات مقروءة"),
    ("verbatim", "الكلمات الموضوعة هي المعلنة حرفيًا"),
    ("output", "التخطيط اكتمل وهاش المواضع مثبّت"),
)
TEXT_ON_PATH_STATUSES = ("completed", "failed")
COVERAGE_WARN = 0.90
ANGLE_WARN_DEG = 35.0
ANGLE_MAX_DEG = 60.0
TURN_WARN_DEG = 25.0
TURN_MAX_DEG = 45.0
DIRECTIONS = ("rtl", "ltr")
ALIGNS = ("center", "start")


def _num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool) \
        and math.isfinite(value)


def _placements_hash(placements):
    canonical = json.dumps(placements, sort_keys=True,
                           separators=(",", ":"),
                           ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _parse_path(path_points):
    points = []
    for point in path_points or []:
        if isinstance(point, dict):
            x, y = point.get("x"), point.get("y")
        else:
            try:
                seq = list(point)
                x, y = seq[0], seq[1]
            except (TypeError, IndexError):
                raise ValueError(
                    "path_points entries need (x, y) pairs")
        if not _num(x) or not _num(y):
            raise ValueError(
                "path_points coordinates must be finite numbers")
        points.append((float(x), float(y)))
    return points


def _point_at(points, cumulative, s):
    """نقطة وزاوية مماس عند طول قوس s على الخط المتعدد."""
    if s <= 0:
        (x1, y1), (x2, y2) = points[0], points[1]
        return x1, y1, math.degrees(math.atan2(y2 - y1, x2 - x1))
    for i in range(1, len(points)):
        if s <= cumulative[i] or i == len(points) - 1:
            segment = cumulative[i] - cumulative[i - 1] or 1.0
            t = min(1.0, max(0.0, (s - cumulative[i - 1]) / segment))
            (x1, y1), (x2, y2) = points[i - 1], points[i]
            return (x1 + t * (x2 - x1), y1 + t * (y2 - y1),
                    math.degrees(math.atan2(y2 - y1, x2 - x1)))
    x, y = points[-1]
    return x, y, 0.0


def _estimate_width(word, font_px):
    """تقدير عرض كلمة: حروف بلا تشكيل × 0.55 × حجم الخط."""
    letters = sum(1 for ch in word if not ("ً" <= ch <= "ٟ"))
    return max(1, letters) * 0.55 * font_px


def text_on_path_layout(words, path_points, widths_px=None,
                        font_px=48.0, gap_px=None,
                        direction="rtl", align="center"):
    """ضع كلمات كاملة على خط متعدد النقاط بطول القوس.

    ``words`` قائمة كلمات أو نص واحد؛ ``path_points`` قائمة
    (x, y) أو {x, y}؛ ``widths_px`` عروض مقاسة من الخط
    الحقيقي (تُقدَّر من ``font_px`` عند غيابها)؛ ``gap_px``
    فجوة بين الكلمات (افتراضيًا 0.35 × حجم الخط). في RTL
    تجلس الكلمة الأولى عند أكبر موضع قوسي. يعيد مواضع
    بترتيب الكلمات الأصلي + حقائق ملاءمة وزاوية مقاسة
    مثبّتة بهاش sha256. بلا كلمات أو بأقل من نقطتين أو
    بمسار صفري الطول: status=failed ومواضع فارغة.
    """
    if direction not in DIRECTIONS:
        raise ValueError("direction must be rtl or ltr")
    if align not in ALIGNS:
        raise ValueError("align must be center or start")
    if not _num(font_px) or font_px <= 0:
        raise ValueError("font_px must be a positive number")
    if gap_px is not None and (not _num(gap_px) or gap_px < 0):
        raise ValueError("gap_px must be a non-negative number")
    if isinstance(words, str):
        word_list = words.split()
    else:
        word_list = [str(w) for w in (words or [])]
    points = _parse_path(path_points)
    failed = {"status": "failed", "word_count": len(word_list),
              "path_length_px": 0.0, "text_width_px": 0.0,
              "overflow_px": 0.0, "coverage": 0.0,
              "max_angle_deg": 0.0, "max_turn_deg": 0.0,
              "direction": direction, "placements": [],
              "sha256": _placements_hash([])}
    if not word_list or len(points) < 2:
        return failed
    if widths_px is None:
        widths = [_estimate_width(w, float(font_px))
                  for w in word_list]
    else:
        widths = list(widths_px)
        if len(widths) != len(word_list) or any(
                not _num(w) or w <= 0 for w in widths):
            raise ValueError(
                "widths_px must give one positive width per word")
        widths = [float(w) for w in widths]
    gap = float(gap_px) if gap_px is not None \
        else 0.35 * float(font_px)
    cumulative = [0.0]
    for i in range(1, len(points)):
        cumulative.append(cumulative[-1] + math.hypot(
            points[i][0] - points[i - 1][0],
            points[i][1] - points[i - 1][1]))
    path_len = cumulative[-1]
    if path_len <= 0:
        return failed
    text_w = sum(widths) + gap * max(0, len(word_list) - 1)
    start = (path_len - text_w) / 2.0 if align == "center" else 0.0
    # خانات بترتيب المسار؛ RTL يعكس ترتيب الكلمات عليه
    order = list(reversed(range(len(word_list)))) \
        if direction == "rtl" else list(range(len(word_list)))
    placements = [None] * len(word_list)
    cursor = start
    for idx in order:
        s0, s1 = cursor, cursor + widths[idx]
        x, y, angle = _point_at(points, cumulative, (s0 + s1) / 2.0)
        # تطبيع الزاوية إلى (-90, 90] فلا تنقلب الكلمة أبدًا
        while angle > 90.0:
            angle -= 180.0
        while angle <= -90.0:
            angle += 180.0
        placements[idx] = {
            "word": word_list[idx], "index": idx,
            "x": round(x, 2), "y": round(y, 2),
            "angle_deg": round(angle, 2),
            "s_start": round(s0, 2), "s_end": round(s1, 2),
            "width_px": round(widths[idx], 2)}
        cursor = s1 + gap
    angles = [abs(p["angle_deg"]) for p in placements]
    by_path = sorted(placements, key=lambda p: p["s_start"])
    turns = [abs(by_path[i + 1]["angle_deg"]
                 - by_path[i]["angle_deg"])
             for i in range(len(by_path) - 1)]
    return {"status": "completed", "word_count": len(word_list),
            "path_length_px": round(path_len, 2),
            "text_width_px": round(text_w, 2),
            "overflow_px": round(max(0.0, text_w - path_len), 2),
            "coverage": round(text_w / path_len, 4),
            "max_angle_deg": round(max(angles), 2) if angles else 0.0,
            "max_turn_deg": round(max(turns), 2) if turns else 0.0,
            "direction": direction, "placements": placements,
            "sha256": _placements_hash(placements)}


def _findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    facts = {key: measured.get(key) for key in (
        "word_count", "path_length_px", "text_width_px",
        "overflow_px", "coverage", "max_angle_deg",
        "max_turn_deg", "direction", "sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("text-path-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("path", "") or "").strip():
        add("text-path-path-undeclared", "error",
            "path source not declared", "declare source.path",
            "declared")
        complete = False
    declared = source.get("words")
    declared = declared if isinstance(declared, list) else []
    if not declared:
        add("text-path-words-undeclared", "error",
            "declared words missing", "declare source.words",
            "declared")
        complete = False
    overflow = measured.get("overflow_px")
    if not _num(overflow) or overflow > 0:
        add("text-path-overflow", "error",
            "text overflows the path by %r px" % (overflow,),
            "shorten text, shrink font, or lengthen path", "fit")
        complete = False
    coverage = measured.get("coverage")
    if _num(coverage) and coverage > COVERAGE_WARN \
            and not (_num(overflow) and overflow > 0):
        add("text-path-coverage-tight", "warning",
            "text covers %.0f%% of the path" % (100 * coverage),
            "leave breathing room at both ends", "spacing")
    placements = measured.get("placements")
    placements = placements if isinstance(placements, list) else []
    by_path = sorted([p for p in placements
                      if isinstance(p, dict)],
                     key=lambda p: p.get("s_start", 0))
    overlap = any(
        _num(by_path[i + 1].get("s_start"))
        and _num(by_path[i].get("s_end"))
        and by_path[i + 1]["s_start"] < by_path[i]["s_end"] - 0.01
        for i in range(len(by_path) - 1))
    if overlap:
        add("text-path-overlap", "error",
            "placed words overlap along the path",
            "increase the gap or shrink the font", "spacing")
    angle = measured.get("max_angle_deg")
    if not _num(angle) or angle > ANGLE_MAX_DEG:
        add("text-path-angle-steep", "error",
            "max tangent angle %r deg is unreadable" % (angle,),
            "flatten the path where words sit", "angle")
    elif angle > ANGLE_WARN_DEG:
        add("text-path-angle", "warning",
            "max tangent angle %.1f deg" % angle,
            "check readability at the steep word", "angle")
    turn = measured.get("max_turn_deg")
    if _num(turn) and turn > TURN_MAX_DEG:
        add("text-path-turn-sharp", "error",
            "angle jumps %.1f deg between words" % turn,
            "smooth the path curve", "angle")
    elif _num(turn) and turn > TURN_WARN_DEG:
        add("text-path-turn", "warning",
            "angle jumps %.1f deg between words" % turn,
            "smooth the path curve", "angle")
    if declared and [p.get("word") for p in placements
                     if isinstance(p, dict)] != list(declared):
        add("text-path-verbatim-mismatch", "error",
            "placed words are not the declared words exactly",
            "ship the owner's words verbatim", "verbatim")
        complete = False
    if _placements_hash(placements) != str(
            measured.get("sha256", "") or ""):
        add("text-path-sha-mismatch", "error",
            "sha256 does not pin the placements",
            "pin the exact layout shipped", "output")
        complete = False
    status = measured.get("status")
    if status not in TEXT_ON_PATH_STATUSES:
        add("text-path-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("text-path-output-failed", "error",
            "the text-on-path layout failed",
            "fix the layout before shipping", "output")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "text-path-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "text-path-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("text_on_path bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for entry in bundle.get("accepted", []) or []:
        entry = entry if isinstance(entry, dict) else {}
        accepted.append({"code": entry.get("code"),
                         "reason": entry.get("reason")})
    measured = dict(bundle.get("measured") or {})
    return {"film": {"name": film.get("name")},
            "source": {"words": source.get("words"),
                       "path": source.get("path")},
            "measured": measured, "accepted": accepted}


def text_on_path_plan(bundle):
    """خطط لبوابة النص على مسار.

    ``bundle`` هو {film{name}, source{words[], path},
    measured: ناتج text_on_path_layout, accepted[]}.
    ``text_on_path_ready`` يحتاج صفر أخطاء واكتمالًا وتحققًا
    (إعلان وملاءمة وكلمات حرفية وهاش مثبّت).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "text_on_path", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "text_on_path_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "text_on_path_verified": verified,
        "facts": facts})
    return normalised


def text_on_path_check(plan):
    """تحقق من قاموس text_on_path_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "text_on_path":
        raise ValueError("not a text_on_path_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "text_on_path_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "text_on_path_verified": verified,
            "facts": facts,
            "coverage": text_on_path_coverage()}


def text_on_path_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل تخطيط واحد."""
    result = text_on_path_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = text_on_path_text(plan)
    return result


def text_on_path_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = text_on_path_check(plan)
    lines = ["text_on_path: %d error(s), %d warning(s), "
             "text_on_path_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["text_on_path_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"], finding["message"]))
    return "\n".join(lines)


def text_on_path_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم والكلمات والمسار مُعلنة"),
        ("fit", "covered", "ملاءمة بطول القوس والتجاوز مقاس"),
        ("spacing", "covered", "لا تداخل وحدّ للتغطية"),
        ("angle", "covered", "حدود زاوية المماس والانعطاف"),
        ("verbatim", "covered", "كلمات كاملة تشكيلها سليم"),
        ("output", "covered", "هاش المواضع مثبّت"),
        ("render", "new", "sprites كلمات مدوّرة لاحقًا"),
    ]
    return {"total": len(TEXT_ON_PATH_GUARANTEES),
            "enforced": len(TEXT_ON_PATH_GUARANTEES),
            "guarantees": [g[0] for g in TEXT_ON_PATH_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words, path_points[], widths_px?,
    font_px?, gap_px?, direction?, align?, film, source}
    فتُوضع الكلمات على المسار هنا فعلًا (mode: "layout")؛
    بلا قياس وبلا مسار تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("text_on_path needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        source = bundle.get("source") \
            if isinstance(bundle.get("source"), dict) else {}
        words = bundle.get("words") or source.get("words")
        points = bundle.get("path_points") or bundle.get("path")
        if not words or not isinstance(points, list) \
                or len(points) < 2:
            raise ValueError(
                "text_on_path needs measured, or words "
                "+ path_points")
        bundle["measured"] = text_on_path_layout(
            words, points,
            widths_px=bundle.get("widths_px"),
            font_px=bundle.get("font_px", 48.0),
            gap_px=bundle.get("gap_px"),
            direction=bundle.get("direction", "rtl"),
            align=bundle.get("align", "center"))
        if not source.get("words"):
            bundle["source"] = dict(
                source,
                words=words.split()
                if isinstance(words, str) else list(words))
        mode = "layout"
    report = text_on_path_report(text_on_path_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "layout":
        report["placements"] = bundle["measured"]["placements"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تخطيط النص على مسار: ضع كلمات الدعاء/العنوان "
        "كاملة (تشكيلها سليم) بطول القوس على قوس أو منحنى، "
        "RTL من اليمين، بزاوية مماس لكل كلمة وهاش مثبّت "
        "للمواضع، واحكم على الإعلان والملاءمة والتباعد "
        "والزاوية والحرفية والمخرج — بخلاف lyric_layout التي "
        "تنسّق على سطر، هذه تضع الكلمات على مسار هندسي معلن "
        "وتقيس تجاوزه وانعطافه قبل الرسم",
        "film{name}, source{words[], path}, measured? | "
        "words + path_points[] + widths_px? + font_px? + "
        "gap_px? + direction? + align?, accepted?"),
}
