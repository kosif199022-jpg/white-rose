"""بوابة جودة الخط العربي قبل الشحن (film.font_qa).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``font_qa_*`` في القلم الحي (هبطت على main حتى ``b228ccc``):
الخط الذي سيُضبط به نص الدعاء/الكلمات يُقاس فعلًا من ملفه،
ثم تُحكم القياسات ضد النصوص الدقيقة قبل الرندر. الفكرة
والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة قياسية فقط، بلا
استيراد من القلم وبلا نسخ حرفي. ما يضيفه عن
``text.font_metrics`` (قياس عرض واختيار بالاسم) و
``text.font_match`` (مطابقة مرجع مرسوم): حكم شحن على خط
مُعلن ضد نصوص الفيلم نفسها — تغطية كل نقطة ترميز مطلوبة،
وجود ميزات التشكيل init/medi/fina وmark/mkmk عند وجود
تشكيل، رفض نقاط أشكال العرض في المصدر، سلامة المقاييس،
وتطابق العائلة المقاسة مع المعلنة.

- :func:`font_qa_probe` يقرأ ملف الخط الحقيقي (sfnt: دليل
  الجداول، cmap بصيغتي 4 و12، head/maxp/hhea، name، وسوم
  ميزات GSUB/GPOS) ويقيس تغطيته للنصوص.
- البوابة ``font_qa_plan/check/report/text/coverage`` تحكم
  على الحزمة {film, font, texts, measured, accepted} بست
  ضمانات وإعفاءات ``accepted`` بكود دقيق + سبب مكتوب.
  التحذير وحده يسحب ``font_qa_verified`` وبالتالي الجاهزية،
  حتى لو أُعفي منه؛ الإعفاء يزيل الملاحظة من الحكم لا من
  القياس.
"""

import struct

CAPABILITY = "film.font_qa"

FONT_QA_GUARANTEES = (
    ("declared", "الفيلم والخط مُعلنان بالاسم والعائلة والمسار"),
    ("coverage", "كل نقطة ترميز تحتاجها النصوص لها رسم في الخط"),
    ("shaping", "ميزات التشكيل init/medi/fina موجودة ولا أشكال عرض في المصدر"),
    ("marks", "mark/mkmk موجودتان حين يحمل النص تشكيلًا"),
    ("metrics", "وحدات em وعدد الرسوم وحجم cmap سليمة"),
    ("output", "العائلة المقاسة تطابق المعلنة والمهمة مكتملة"),
)
FONT_QA_STATUSES = ("completed", "failed")
SHAPING_FEATURES = ("init", "medi", "fina")
MARK_FEATURES = ("mark", "mkmk")
COMMON_UPEM = (1000, 2048)

_SFNT_MAGICS = (b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1")
# تفضيل جداول cmap: Unicode الكامل أولًا ثم BMP.
_CMAP_RANK = {(3, 10): 0, (0, 6): 1, (0, 4): 2, (3, 1): 3,
              (0, 3): 4, (0, 1): 5, (1, 0): 6}


def _u16(data, off):
    return struct.unpack_from(">H", data, off)[0]


def _i16(data, off):
    return struct.unpack_from(">h", data, off)[0]


def _u32(data, off):
    return struct.unpack_from(">I", data, off)[0]


def _table_directory(data):
    """دليل جداول sfnt: {tag: (offset, length)} أو ValueError."""
    if len(data) < 12:
        raise ValueError("font file too short")
    base = 0
    if data[:4] == b"ttcf":
        if len(data) < 16:
            raise ValueError("font file too short")
        base = _u32(data, 12)
    elif data[:4] not in _SFNT_MAGICS:
        raise ValueError("not an sfnt font")
    if base + 12 > len(data):
        raise ValueError("font file too short")
    tables = {}
    for i in range(_u16(data, base + 4)):
        rec = base + 12 + i * 16
        if rec + 16 > len(data):
            raise ValueError("font table directory truncated")
        tag = data[rec:rec + 4].decode("latin-1")
        tables[tag] = (_u32(data, rec + 8), _u32(data, rec + 12))
    return tables


def _cmap_codepoints(data, tables):
    """نقاط الترميز التي لها رسم غير صفري، من أفضل cmap 4/12."""
    if "cmap" not in tables:
        raise ValueError("font has no cmap table")
    off = tables["cmap"][0]
    subtables = []
    for i in range(_u16(data, off + 2)):
        rec = off + 4 + i * 8
        subtables.append((_u16(data, rec), _u16(data, rec + 2),
                          off + _u32(data, rec + 4)))
    subtables.sort(key=lambda s: _CMAP_RANK.get((s[0], s[1]), 9))
    for _platform, _encoding, sub in subtables:
        fmt = _u16(data, sub)
        if fmt == 12:
            found = set()
            for g in range(_u32(data, sub + 12)):
                rec = sub + 16 + g * 12
                start, end, glyph = (_u32(data, rec),
                                     _u32(data, rec + 4),
                                     _u32(data, rec + 8))
                for cp in range(start, end + 1):
                    if glyph + (cp - start):
                        found.add(cp)
            return found
        if fmt == 4:
            seg2 = _u16(data, sub + 6)
            ends = sub + 14
            starts = ends + seg2 + 2
            deltas = starts + seg2
            ranges = deltas + seg2
            found = set()
            for i in range(seg2 // 2):
                end = _u16(data, ends + i * 2)
                start = _u16(data, starts + i * 2)
                delta = _i16(data, deltas + i * 2)
                roff = _u16(data, ranges + i * 2)
                for cp in range(start, end + 1):
                    if cp == 0xFFFF:
                        continue
                    if roff == 0:
                        glyph = (cp + delta) % 65536
                    else:
                        at = ranges + i * 2 + roff + (cp - start) * 2
                        glyph = _u16(data, at)
                        if glyph:
                            glyph = (glyph + delta) % 65536
                    if glyph:
                        found.add(cp)
            return found
    raise ValueError("no format 4/12 cmap subtable")


def _feature_tags(data, tables, tag):
    """وسوم ميزات GSUB/GPOS مرتبة بلا تكرار (غياب الجدول = [])."""
    if tag not in tables:
        return []
    off = tables[tag][0]
    feature_list = off + _u16(data, off + 6)
    tags = set()
    for i in range(_u16(data, feature_list)):
        rec = feature_list + 2 + i * 6
        tags.add(data[rec:rec + 4].decode("latin-1"))
    return sorted(tags)


def _family_name(data, tables):
    """اسم العائلة (name ID 1): Unicode أولًا ثم Mac Roman."""
    if "name" not in tables:
        return ""
    off = tables["name"][0]
    storage = off + _u16(data, off + 4)
    fallback = ""
    for i in range(_u16(data, off + 2)):
        rec = off + 6 + i * 12
        platform, encoding = _u16(data, rec), _u16(data, rec + 2)
        if _u16(data, rec + 6) != 1:
            continue
        start = storage + _u16(data, rec + 10)
        raw = data[start:start + _u16(data, rec + 8)]
        if platform == 3 or (platform == 0 and encoding in (3, 4, 6)):
            return raw.decode("utf-16-be", "replace").strip()
        if platform == 1 and not fallback:
            fallback = raw.decode("mac-roman", "replace").strip()
    return fallback


def font_qa_required(texts):
    """نقاط الترميز التي تحتاجها النصوص (بلا محارف تحكم)."""
    required = set()
    for text in texts or []:
        for ch in str(text or ""):
            if ord(ch) >= 0x20:
                required.add(ord(ch))
    return sorted(required)


def font_qa_probe(path, texts):
    """قِس ملف خط حقيقي ضد نصوص حقيقية بمكتبة قياسية فقط.

    يعيد قاموس القياس الذي تحكم عليه البوابة: العائلة،
    units_per_em، عدد الرسوم، الصاعد/النازل، الجداول، وسوم
    ميزات GSUB/GPOS، حجم cmap، ونقاط الترميز الحاضرة/المفقودة
    من النصوص. الملفات الفاسدة ترفع ValueError.
    """
    with open(path, "rb") as fh:
        data = fh.read()
    tables = _table_directory(data)
    cmap = _cmap_codepoints(data, tables)
    required = font_qa_required(texts)
    head = tables.get("head", (0, 0))[0]
    maxp = tables.get("maxp", (0, 0))[0]
    hhea = tables.get("hhea", (0, 0))[0]
    return {
        "status": "completed",
        "family": _family_name(data, tables),
        "units_per_em": _u16(data, head + 18) if head else 0,
        "num_glyphs": _u16(data, maxp + 4) if maxp else 0,
        "ascender": _i16(data, hhea + 4) if hhea else 0,
        "descender": _i16(data, hhea + 6) if hhea else 0,
        "tables": sorted(tables),
        "features": sorted(set(_feature_tags(data, tables, "GSUB")
                               + _feature_tags(data, tables, "GPOS"))),
        "cmap_count": len(cmap),
        "present": [cp for cp in required if cp in cmap],
        "missing": [cp for cp in required if cp not in cmap],
    }


def _is_mark(cp):
    return (0x064B <= cp <= 0x065F or cp == 0x0670
            or 0x06D6 <= cp <= 0x06ED)


def _is_presentation_form(cp):
    return 0xFB50 <= cp <= 0xFDFF or 0xFE70 <= cp <= 0xFEFF


def _is_arabic(cp):
    return (0x0600 <= cp <= 0x06FF or 0x0750 <= cp <= 0x077F
            or 0x08A0 <= cp <= 0x08FF)


def _finding(code, severity, message, hint, guarantee):
    return {"code": code, "severity": severity, "message": message,
            "hint": hint, "guarantee": guarantee}


def _raw_findings(d):
    """ملاحظات البوابة الخام + الاكتمال والتحقق والحقائق."""
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append(_finding(code, severity, message, hint,
                                 guarantee))

    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    font = d.get("font") if isinstance(d.get("font"), dict) else {}
    texts = d.get("texts") if isinstance(d.get("texts"), list) else []
    measured = d.get("measured") \
        if isinstance(d.get("measured"), dict) else {}
    required = font_qa_required(texts)
    present_raw = measured.get("present") \
        if isinstance(measured.get("present"), list) else []
    present = {cp for cp in present_raw
               if isinstance(cp, int) and not isinstance(cp, bool)}
    missing = [cp for cp in required if cp not in present]
    features = {str(f) for f in measured.get("features") or []
                if isinstance(measured.get("features"), list)}
    joined = "".join(str(t or "") for t in texts)
    marks = sorted({ord(c) for c in joined if _is_mark(ord(c))})
    pres_forms = sorted({ord(c) for c in joined
                         if _is_presentation_form(ord(c))})
    arabic = [cp for cp in required if _is_arabic(cp)]
    facts = {
        "required": len(required),
        "present": len(required) - len(missing),
        "missing": ["U+%04X" % cp for cp in missing],
        "coverage": round((len(required) - len(missing))
                          / len(required), 6) if required else 0.0,
        "features": sorted(features),
        "marks_in_text": len(marks),
        "presentation_forms": ["U+%04X" % cp for cp in pres_forms],
        "family": measured.get("family"),
        "units_per_em": measured.get("units_per_em"),
        "num_glyphs": measured.get("num_glyphs"),
        "cmap_count": measured.get("cmap_count"),
    }
    complete = True

    if not str(film.get("name") or "").strip():
        add("font-qa-film-unnamed", "error", "الفيلم غير مُسمّى",
            "أعلن film.name", "declared")
        complete = False
    declared_family = str(font.get("family") or "").strip()
    if not declared_family or not str(font.get("path") or "").strip():
        add("font-qa-font-undeclared", "error",
            "عائلة الخط أو مساره غير مُعلنين",
            "أعلن font.family وfont.path", "declared")
        complete = False
    if not texts or not required:
        add("font-qa-no-texts", "error", "لا نصوص مُعلنة للضبط",
            "أعلن نصوص الدعاء/الكلمات الدقيقة", "coverage")
        complete = False
    elif not arabic:
        add("font-qa-no-arabic-text", "error",
            "النصوص بلا نقاط ترميز عربية",
            "هذه البوابة تحكم على ضبط عربي", "coverage")
        complete = False
    if missing:
        add("font-qa-missing-glyphs", "error",
            "%d نقطة ترميز مطلوبة بلا رسم: %s"
            % (len(missing),
               "، ".join("U+%04X" % cp for cp in missing[:8])),
            "اختر خطًا يغطي الكلمات أو صحّح الكلمات", "coverage")
    if pres_forms:
        add("font-qa-presentation-forms", "error",
            "نص المصدر يستعمل نقاط أشكال عرض: %s"
            % "، ".join("U+%04X" % cp for cp in pres_forms[:8]),
            "احفظ العربية بترتيب منطقي ودع التشكيل يشكّلها",
            "shaping")
    shaping_missing = [f for f in SHAPING_FEATURES
                       if f not in features]
    if arabic and shaping_missing:
        add("font-qa-shaping-features-missing", "error",
            "ميزات تشكيل مفقودة: %s — ستنكسر الوصلات"
            % "، ".join(shaping_missing),
            "استعمل خطًا عربيًا مشكَّلًا كما يجب", "shaping")
    if arabic and "liga" not in features:
        add("font-qa-no-ligatures", "warning",
            "لا ميزة liga: لام-ألف لن تترابط",
            "فضّل خطًا فيه liga لخط الدعاء", "shaping")
    mark_missing = [f for f in MARK_FEATURES if f not in features]
    if marks and mark_missing:
        add("font-qa-mark-features-missing", "error",
            "النص يحمل %d علامة تشكيل لكن الميزات مفقودة: %s"
            % (len(marks), "، ".join(mark_missing)),
            "التشكيل يحتاج موضعة mark/mkmk", "marks")
    upem = measured.get("units_per_em")
    glyphs = measured.get("num_glyphs")
    cmap_count = measured.get("cmap_count")
    problems = []
    if not isinstance(upem, int) or isinstance(upem, bool) \
            or upem <= 0 or upem > 10000:
        problems.append("units_per_em %r" % (upem,))
    if not isinstance(glyphs, int) or isinstance(glyphs, bool) \
            or glyphs <= 0:
        problems.append("num_glyphs %r" % (glyphs,))
    if not isinstance(cmap_count, int) \
            or isinstance(cmap_count, bool) \
            or cmap_count < len(present):
        problems.append("cmap_count %r" % (cmap_count,))
    if problems:
        add("font-qa-metrics-insane", "error",
            "مقاييس الخط غير سليمة: %s" % "؛ ".join(problems),
            "قِس ملف الخط الحقيقي", "metrics")
        complete = False
    elif upem not in COMMON_UPEM:
        add("font-qa-upem-unusual", "warning",
            "units_per_em %s غير معتاد (المتوقع 1000/2048)" % upem,
            "راجع افتراضات التحجيم", "metrics")
    tables = measured.get("tables") \
        if isinstance(measured.get("tables"), list) else []
    if tables and "GDEF" not in tables:
        add("font-qa-no-gdef", "warning",
            "لا جدول GDEF: أصناف العلامات تخمين",
            "فضّل خطًا يأتي بـ GDEF", "marks")
    measured_family = str(measured.get("family") or "").strip()
    if declared_family and measured_family \
            and declared_family != measured_family:
        add("font-qa-family-mismatch", "warning",
            "العائلة المعلنة %r والمقاسة %r"
            % (declared_family, measured_family),
            "أعلن الخط الذي قِيس فعلًا", "output")
    status = measured.get("status")
    if status not in FONT_QA_STATUSES:
        add("font-qa-status-unknown", "error",
            "حالة المهمة %r ليست completed/failed" % (status,),
            "أبلغ حالة المهمة بصدق", "output")
        complete = False
    elif status == "failed":
        add("font-qa-output-failed", "error",
            "مهمة جودة الخط فشلت",
            "أصلح القياس قبل الشحن", "output")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    """إعفاءات بكود مطابق وسبب؛ غير ذلك خطأ إضافي بذاته."""
    known = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted if isinstance(accepted, list) else []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        if not str(entry.get("reason") or "").strip():
            extra.append(_finding(
                "font-qa-accept-no-reason", "error",
                "قُبلت ملاحظة %r بلا سبب" % (code,),
                "اقبل بكودها الدقيق وسبب مكتوب", "accepted"))
        elif code not in known:
            extra.append(_finding(
                "font-qa-accept-unknown-code", "error",
                "الكود المقبول %r لا يطابق ملاحظة هنا" % (code,),
                "اقبل فقط ملاحظة رفعتها البوابة فعلًا", "accepted"))
        elif code not in waived:
            waived.append(code)
    kept = [f for f in raw if f["code"] not in waived]
    return kept + extra, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted") \
        if isinstance(d.get("accepted"), list) else []
    findings, waived = _apply_accepted(raw, accepted)
    return findings, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("font QA bundle must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) else {}
    font = d.get("font") if isinstance(d.get("font"), dict) else {}
    accepted = []
    for entry in d.get("accepted") or []:
        entry = entry if isinstance(entry, dict) else {}
        accepted.append({"code": entry.get("code"),
                         "reason": entry.get("reason")})
    return {"film": {"name": film.get("name")},
            "font": {"family": font.get("family"),
                     "path": font.get("path")},
            "texts": d.get("texts") or [],
            "measured": d.get("measured") or {},
            "accepted": accepted}


def _verdict(findings, waived, complete, verified, facts):
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors,
            "findings": findings, "waived": waived,
            "font_qa_ready": errors == 0 and complete and verified,
            "complete": complete, "font_qa_verified": verified,
            "facts": facts}


def font_qa_plan(d):
    """خطّط بوابة جودة الخط العربي لخط واحد ونصوص فيلم.

    ``d`` هي {"film": {"name"}, "font": {"family", "path"},
    "texts": [...], "measured": <مخرجات font_qa_probe>,
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا (تغطية كاملة، ميزات تشكيل وعلامات، مقاييس سليمة،
    عائلة مطابقة) — التحذير وحده يمنعها.
    """
    plan = _normalise(d)
    plan.update(_verdict(*_evaluate(plan)))
    plan["kind"] = "font_qa"
    return plan


def font_qa_check(plan):
    """تحقق من قاموس :func:`font_qa_plan`؛ الملاحظات تُشتق
    من جديد ولا تُصدَّق من الخطة."""
    if not isinstance(plan, dict) or plan.get("kind") != "font_qa":
        raise ValueError("not a font_qa_plan dict")
    result = _verdict(*_evaluate(plan))
    result["coverage"] = font_qa_coverage()
    return result


def font_qa_report(plan):
    """نتيجة البوابة + عدّ لكل كود + النص الملخص."""
    result = font_qa_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = font_qa_text(plan)
    return result


def font_qa_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    result = font_qa_check(plan)
    lines = ["font_qa: %d error(s), %d warning(s), "
             "font_qa_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["font_qa_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    lines += ["[%s] %s" % (f["code"], f["message"])
              for f in result["findings"]]
    return "\n".join(lines)


def font_qa_coverage():
    """الضمانات الست كلها مُنفَّذة، مع تغطية خط إنتاج صادقة:
    القياس يقرأ الخط الحقيقي والبوابة تحكم ضد النصوص الدقيقة،
    وضبط الحروف نفسه شغل العارض المشكَّل."""
    pipeline = [
        ("declared", "covered", "الفيلم والخط مُعلنان"),
        ("coverage", "covered", "نقاط الترميز المطلوبة مقاسة"),
        ("shaping", "covered", "init/medi/fina وliga محكوم عليها"),
        ("marks", "covered", "mark/mkmk مقابل تشكيل النص"),
        ("metrics", "covered", "سلامة upem والرسوم وcmap"),
        ("output", "covered", "تطابق العائلة واكتمال المهمة"),
        ("probe", "covered", "font_qa_probe يقرأ sfnt/cmap"),
        ("render", "new", "ضبط الحروف شغل العارض المشكَّل"),
    ]
    return {"total": len(FONT_QA_GUARANTEES),
            "enforced": len(FONT_QA_GUARANTEES),
            "guarantees": [g[0] for g in FONT_QA_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {font:{family,path}, texts, film?} فيُقاس
    ملف الخط الحقيقي هنا (mode: "probe")؛ بلا قياس وبلا ملف
    قابل للقراءة تُحكم الحزمة كما هي وتُعلن mode: "declared"."""
    if not isinstance(payload, dict):
        raise ValueError("font_qa needs a dict payload")
    if not isinstance(payload.get("texts"), list) \
            or not payload["texts"]:
        raise ValueError("font_qa needs {'texts': [...]}")
    bundle = dict(payload)
    font = bundle.get("font") \
        if isinstance(bundle.get("font"), dict) else {}
    if not str(font.get("path") or "").strip() \
            and bundle.get("font_path"):
        font = dict(font, path=bundle["font_path"])
        bundle["font"] = font
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        path = str(font.get("path") or "").strip()
        if path:
            bundle["measured"] = font_qa_probe(path, bundle["texts"])
            if not str(font.get("family") or "").strip():
                bundle["font"] = dict(
                    font, family=bundle["measured"]["family"])
            mode = "probe"
    if not isinstance(bundle.get("film"), dict) \
            or not str(bundle["film"].get("name") or "").strip():
        bundle["film"] = {"name": bundle.get("film_name")
                          or "white-rose"}
    report = font_qa_report(font_qa_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة جودة الخط العربي: قِس ملف الخط الحقيقي (cmap وميزات "
        "GSUB/GPOS) واحكم على تغطية نصوص الفيلم والتشكيل init/medi/fina "
        "وmark/mkmk والمقاييس وتطابق العائلة قبل الشحن",
        "texts[], font{family,path} | font_path, film?, measured?, "
        "accepted?"),
}
