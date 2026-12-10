"""بوابة وحي التشكيل (film.shapeoracle).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``shaping-oracle`` في القلم الحي (هبطت على main بعد
``50a4f67`` حتى ``6744dca``): ``film.font_qa`` تثبت أن
الخط يملك الرسوم والميزات، لكن لا شيء كان يثبت النتيجة
المشكولة نفسها — العناقيد (قاعدة + علاماتها)، مقاطع
الربط (كسور بعد الحروف يمينية الربط)، فرص ربط
لام-ألف، العرض والحبر المقاسان على خط حقيقي وخطية
التحجيم، ولا مقارنة مشكِّل ثانٍ بالمرجع مع مطالبة
بسبب لكل فرق. هنا تُعاد اشتقاق البنية من الصفر
(أصناف الربط وقواعد العناقيد)، ويُقاس الخط المعلن
فعليًا بـ Pillow/RAQM إن توفر، بميزانيات مدخلات
عدائية (سقف حالات/نقاط ترميز يرفض ولا يقتطع أبدًا)،
وتُفرَّق مدخلات مرشح ثانٍ ضد المرجع. الفكرة والعتبات
مدروسة من مرجع القلم (فكرة OneFont عنده نموذج فقط
بلا كود منسوخ واعتمادها على .NET/Go مستبعد)؛ الكود
هنا من الصفر، والقياس الوحيد المستعار هو مسبار
``font_qa`` المحلي لعائلة الخط والرسوم المفقودة.

الفرق عن القدرات القريبة: ``text.arabic_shaping``
تطابق أشكال العرض بمسابير كلمات، و``film.font_qa``
تحكم على حضور الرسوم/الميزات، و``film.fontstack``
تحل بدائل الخطوط عنقودًا عنقودًا. هذه تثبت النتيجة
المشكولة المقاسة على خط حقيقي وتحكم على المشحون.

- :func:`shaping_structure` بنية نص واحد بترتيبه
  المنطقي: عناقيد ومقاطع ربط وفرص لام-ألف وأشكال
  عرض مدرجة واتجاه — تحليل نصي صرف، لا يعدّل النص.
- :func:`shaping_oracle_measure` القياس المرجعي لكل
  حالة: بنية + مفقود + عرض/حبر RAQM عند الحجم
  وضعفه (نسبة تحجيم ~2.0) وهاش ``sha256`` يثبّت
  الحالات والحجم وكل رقم مقاس.
- :func:`shaping_oracle_diff` فروق مرشح ثانٍ ضد
  المرجع: انجراف عرض فوق التسامح، تغيّر عدّ بنيوي،
  حالة مفقودة/زائدة — تُعرض ولا تُقبل صامتًا.
- البوابة ``shapeoracle_plan/check/report/text/
  coverage`` تحكم على الحزمة {film, source, font,
  cases, measured, candidate?, diff_reasons?, status,
  accepted} بست ضمانات: إعلان، بنية معاد اشتقاقها،
  تغطية (لا مفقود ولا أشكال عرض)، قياس سليم، فروق
  مفسَّرة أو محجوبة، ومخرج معاد اشتقاقه بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛
  التحذير وحده يسحب ``shapeoracle_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

حد صريح: رسم النوع والحكم على الفروق المفسَّرة يبقى
عملًا بشريًا؛ وبلا RAQM يُعلَّم المحرك ``pillow-basic``
بتحذير لأن الربط العربي قد يكون غير مشكول.
"""

import hashlib
import json
import unicodedata

from . import font_qa

CAPABILITY = "film.shapeoracle"

SHAPEORACLE_GUARANTEES = (
    ("declared", "الفيلم والمصدر والخط والحالات معلنة"),
    ("structure", "العناقيد والربط والروابط معاد اشتقاقها"),
    ("coverage", "لا رسوم مفقودة ولا أشكال عرض مخزنة"),
    ("measure", "العرض والحبر سليمان والتحجيم خطي بـ RAQM"),
    ("diff", "فروق المرشح مفسَّرة أو محجوبة"),
    ("output", "المخرج معاد اشتقاقه والهاش مثبّت ومنتهٍ"),
)
SHAPEORACLE_STATUSES = ("completed", "failed")
SHAPEORACLE_MAX_CASES = 64
SHAPEORACLE_MAX_CODEPOINTS = 512
SHAPEORACLE_MIN_CASES = 3
SHAPEORACLE_DIFF_TOL_PX = 1.0

# حروف عربية يمينية الربط: تربط بما قبلها ولا تربط
# بما بعدها، فيتبعها كسر مقطع. نطاقات نقاط ترميز
# (بيانات ربط يونيكود واقعية، لا كود منسوخ).
_RIGHT_JOINING_RANGES = (
    (0x0621, 0x0625), (0x0627, 0x0627), (0x0629, 0x0629),
    (0x062F, 0x0632), (0x0648, 0x0649), (0x066D, 0x066D),
    (0x0670, 0x0671),
    (0x0674, 0x0675), (0x0677, 0x06D4), (0x06D6, 0x06E0),
)
_ALEF_FORMS = frozenset("اأإآٱ")
_LAM = "ل"


def _right_joining(ch):
    cp = ord(ch)
    return any(lo <= cp <= hi
               for lo, hi in _RIGHT_JOINING_RANGES)


def _is_mark(ch):
    return unicodedata.category(ch) in ("Mn", "Me") \
        or 0x064B <= ord(ch) <= 0x065F \
        or ord(ch) == 0x0670


def shaping_structure(text):
    """حقائق تشكيل بنيوية لنص واحد بترتيبه المنطقي.

    العناقيد قاعدة + علاماتها التابعة؛ مقاطع الربط
    تنكسر بعد الحروف يمينية الربط والهمزة والمسافات
    (العلامات تبقى مع قاعدتها)؛ أزواج لام+ألف فرص
    ربط؛ نقاط أشكال العرض مدرجة (لا تُخزن أبدًا).
    تحليل نصي صرف — لا خط ولا رسم ولا تعديل للنص."""
    text = str(text or "")
    clusters, segments, ligatures = [], [], []
    current, pending_break = "", False
    bases = [ch for ch in text if not _is_mark(ch)]
    for ch in text:
        if _is_mark(ch) and clusters:
            clusters[-1] += ch
        else:
            clusters.append(ch)
        if pending_break and not _is_mark(ch):
            if current.strip():
                segments.append(current.strip())
            current, pending_break = "", False
        current += ch
        if _right_joining(ch) or ch == "ء" or ch.isspace():
            pending_break = True
    if current.strip():
        segments.append(current.strip())
    for a, b in zip(bases, bases[1:]):
        if a == _LAM and b in _ALEF_FORMS:
            ligatures.append(a + b)
    return {
        "codepoints": len(text),
        "clusters": clusters,
        "cluster_count": len(clusters),
        "mark_count": sum(1 for c in text if _is_mark(c)),
        "segments": segments,
        "segment_count": len(segments),
        "ligature_opportunities": ligatures,
        "presentation_forms": [
            "U+%04X" % ord(c) for c in text
            if 0xFB50 <= ord(c) <= 0xFDFF
            or 0xFE70 <= ord(c) <= 0xFEFF],
        "direction": "rtl" if any(
            0x0600 <= ord(c) <= 0x06FF for c in text)
        else "ltr",
    }


def _parse_cases(cases):
    cases = list(cases or [])
    if len(cases) > SHAPEORACLE_MAX_CASES:
        raise ValueError(
            "budget: %d cases over cap %d; refused, "
            "never truncated" % (len(cases),
                                 SHAPEORACLE_MAX_CASES))
    out, seen = [], set()
    for i, case in enumerate(cases):
        if isinstance(case, dict):
            case_id, text = case.get("id"), case.get("text")
        else:
            case_id, text = None, case
        if case_id is None:
            case_id = "case-%04d" % (i + 1)
        case_id = str(case_id)
        if case_id in seen:
            raise ValueError(
                "duplicate case id %r" % case_id)
        seen.add(case_id)
        text = str(text or "")
        if not text.strip():
            raise ValueError(
                "case %r has no text" % case_id)
        if len(text) > SHAPEORACLE_MAX_CODEPOINTS:
            raise ValueError(
                "budget: case %r %d codepoints over cap "
                "%d; refused" % (case_id, len(text),
                                 SHAPEORACLE_MAX_CODEPOINTS))
        out.append({"id": case_id, "text": text})
    return out


def _pin_sha(parsed, size, entries):
    canon = {"cases": parsed, "size": size,
             "entries": [[e["id"], e["advance_px"],
                          e["ink_bbox"],
                          e["structure"]["clusters"],
                          e["structure"]["segments"]]
                         for e in entries]}
    return hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()


def shaping_oracle_measure(font_path, cases, size=64):
    """قِس حالات عربية مشكولة على ملف خط حقيقي.

    لكل حالة: حقائق بنيوية (:func:`shaping_structure`)،
    نقاط مفقودة (مسبار cmap المحلي)، عرض وحبر RAQM
    عند ``size`` وعرض عند ``2*size`` (نسبة ~2.0 تثبت
    تحجيمًا خطيًا بلا هاوية تلميح). الميزانيات ترفض
    المدخلات العدائية. يرجع قاموس قياس + هاش يثبّت
    الحالات والحجم وكل رقم مقاس."""
    size = int(size)
    if not 8 <= size <= 256:
        raise ValueError("size must be in [8, 256]")
    parsed = _parse_cases(cases)
    if not parsed:
        raise ValueError("cases must not be empty")
    from PIL import ImageFont, features
    raqm = bool(features.check("raqm"))
    font = ImageFont.truetype(str(font_path), size)
    font2 = ImageFont.truetype(str(font_path), size * 2)
    probe = font_qa.font_qa_probe(
        str(font_path), [c["text"] for c in parsed])
    missing_all = set(probe["missing"])
    entries = []
    for case in parsed:
        text = case["text"]
        advance = float(font.getlength(text))
        advance2 = float(font2.getlength(text))
        bbox = font.getbbox(text)
        entries.append({
            "id": case["id"], "text": text,
            "structure": shaping_structure(text),
            "missing": ["U+%04X" % ord(c) for c in text
                        if ord(c) in missing_all],
            "advance_px": round(advance, 4),
            "advance_2x_px": round(advance2, 4),
            "scale_ratio": round(
                advance2 / advance, 6) if advance else 0.0,
            "ink_bbox": [int(v) for v in bbox],
            "ink_width_px": int(bbox[2] - bbox[0]),
        })
    measured = {
        "status": "completed",
        "engine": "pillow-raqm" if raqm else "pillow-basic",
        "size": size,
        "family": probe["family"],
        "case_count": len(entries),
        "total_clusters": sum(
            e["structure"]["cluster_count"]
            for e in entries),
        "total_segments": sum(
            e["structure"]["segment_count"]
            for e in entries),
        "total_ligatures": sum(len(
            e["structure"]["ligature_opportunities"])
            for e in entries),
        "missing_count": sum(len(e["missing"])
                             for e in entries),
        "entries": entries,
    }
    measured["sha256"] = _pin_sha(parsed, size, entries)
    return measured


def shaping_oracle_diff(reference, candidate,
                        tolerance_px=SHAPEORACLE_DIFF_TOL_PX):
    """فرّق مدخلات مشكِّل مرشح ضد المرجع.

    المرشح قاموس قياس أو قائمة مدخلات بـ id +
    advance_px (+ cluster_count / segment_count
    اختياريين). كل انجراف عرض فوق التسامح وتغيّر عدّ
    بنيوي وحالة مفقودة أو زائدة فرق — يُعرض ولا يُقبل
    صامتًا أبدًا."""
    ref = {e["id"]: e for e in
           (reference or {}).get("entries", [])}
    cand_entries = candidate.get("entries", []) \
        if isinstance(candidate, dict) else (candidate or [])
    cand = {str(e.get("id")): e for e in cand_entries
            if isinstance(e, dict)}
    diffs = []
    for case_id in sorted(set(ref) | set(cand)):
        if case_id not in cand:
            diffs.append({"id": case_id, "field": "case",
                          "reference": "present",
                          "candidate": "missing"})
            continue
        if case_id not in ref:
            diffs.append({"id": case_id, "field": "case",
                          "reference": "absent",
                          "candidate": "extra"})
            continue
        r, c = ref[case_id], cand[case_id]
        try:
            delta = float(c.get("advance_px")) \
                - float(r["advance_px"])
        except (TypeError, ValueError):
            delta = None
        if delta is None or abs(delta) > tolerance_px:
            diffs.append({"id": case_id,
                          "field": "advance_px",
                          "reference": r["advance_px"],
                          "candidate": c.get("advance_px"),
                          "delta": None if delta is None
                          else round(delta, 4)})
        for field, ref_val in (
                ("cluster_count",
                 r["structure"]["cluster_count"]),
                ("segment_count",
                 r["structure"]["segment_count"])):
            if c.get(field) is not None \
                    and int(c[field]) != ref_val:
                diffs.append({"id": case_id,
                              "field": field,
                              "reference": ref_val,
                              "candidate": c[field]})
    return {"diff_count": len(diffs), "diffs": diffs,
            "tolerance_px": float(tolerance_px)}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = d.get("source") if isinstance(d, dict) else None
    font = d.get("font") if isinstance(d, dict) else {}
    font = font if isinstance(font, dict) else {}
    cases = d.get("cases") if isinstance(d, dict) else None
    measured = d.get("measured") if isinstance(d, dict) \
        else {}
    measured = measured if isinstance(measured, dict) \
        else {}
    candidate = d.get("candidate") \
        if isinstance(d, dict) else None
    reasons = d.get("diff_reasons") \
        if isinstance(d, dict) else {}
    reasons = reasons if isinstance(reasons, dict) else {}
    complete = True
    parsed = None
    if cases:
        try:
            parsed = _parse_cases(cases)
        except (ValueError, TypeError):
            parsed = None
    entries = measured.get("entries") \
        if isinstance(measured.get("entries"), list) else []
    by_id = {e.get("id"): e for e in entries
             if isinstance(e, dict)}
    diff = shaping_oracle_diff(measured, candidate) \
        if candidate else {"diff_count": 0, "diffs": []}
    facts = {
        "case_count": len(parsed) if parsed else 0,
        "total_clusters": measured.get("total_clusters"),
        "total_segments": measured.get("total_segments"),
        "total_ligatures": measured.get("total_ligatures"),
        "missing_count": measured.get("missing_count"),
        "engine": measured.get("engine"),
        "family": measured.get("family"),
        "diff_count": diff["diff_count"],
        "sha256": measured.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("shapeoracle-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    label = source.get("label") or source.get("name") \
        if isinstance(source, dict) else source
    if not str(label or "").strip():
        add("shapeoracle-source-undeclared", "error",
            "case source not declared",
            "declare source (corpus + date)", "declared")
        complete = False
    if not str(font.get("family", "") or "").strip() \
            or not str(font.get("path", "") or "").strip():
        add("shapeoracle-font-undeclared", "error",
            "font family/path not declared",
            "declare font.family and font.path",
            "declared")
        complete = False
    if not cases:
        add("shapeoracle-cases-undeclared", "error",
            "no shaping cases declared",
            "declare cases [{id, text}]", "declared")
        complete = False
    elif parsed is None:
        add("shapeoracle-invalid-input", "error",
            "cases invalid or over budget (duplicate id, "
            "empty, >%d cases / >%d codepoints)"
            % (SHAPEORACLE_MAX_CASES,
               SHAPEORACLE_MAX_CODEPOINTS),
            "unique ids, real text, inside budgets",
            "structure")
        complete = False
    if parsed is not None:
        if len(parsed) < SHAPEORACLE_MIN_CASES:
            add("shapeoracle-too-few-cases", "error",
                "only %d case(s); shaping cannot be judged"
                % len(parsed),
                "declare at least %d cases"
                % SHAPEORACLE_MIN_CASES, "structure")
        structural_bad = []
        for case in parsed:
            entry = by_id.get(case["id"])
            if entry is None or entry.get("text") \
                    != case["text"] or entry.get(
                        "structure") != shaping_structure(
                            case["text"]):
                structural_bad.append(case["id"])
        if structural_bad or len(entries) != len(parsed):
            add("shapeoracle-measured-mismatch", "error",
                "shipped structure is not the re-derived "
                "clusters/joining of the declared cases: %s"
                % ", ".join(structural_bad[:6]),
                "ship shaping_oracle_measure(...) verbatim",
                "structure")
        missing = [e["id"] for e in entries
                   if e.get("missing")]
        if missing:
            add("shapeoracle-missing-glyphs", "error",
                "missing glyphs in case(s): %s"
                % ", ".join(missing[:6]),
                "pick a font covering the words",
                "coverage")
        pres = [e["id"] for e in entries
                if (e.get("structure") or {}).get(
                    "presentation_forms")]
        if pres:
            add("shapeoracle-presentation-forms", "error",
                "presentation-form codepoints stored in: %s"
                % ", ".join(pres[:6]),
                "store logical-order Arabic", "coverage")
        insane = []
        for e in entries:
            try:
                adv = float(e.get("advance_px"))
                ratio = float(e.get("scale_ratio"))
                ink = float(e.get("ink_width_px"))
            except (TypeError, ValueError):
                insane.append(str(e.get("id")))
                continue
            if adv <= 0 or ink <= 0 \
                    or ink > adv * 1.25 + 8 \
                    or not 1.85 <= ratio <= 2.15:
                insane.append(str(e.get("id")))
        if insane:
            add("shapeoracle-measure-insane", "error",
                "advance/ink/scale insane in: %s"
                % ", ".join(insane[:6]),
                "measure the real font with RAQM",
                "measure")
        if measured.get("engine") != "pillow-raqm":
            add("shapeoracle-engine-not-raqm", "warning",
                "engine %r is not RAQM; Arabic joins may "
                "be unshaped" % measured.get("engine"),
                "measure with Pillow+RAQM", "measure")
        if candidate:
            unexplained = [x for x in diff["diffs"]
                           if not str(reasons.get(
                               x["id"], "") or "").strip()]
            explained = [x for x in diff["diffs"]
                         if x not in unexplained]
            if unexplained:
                add("shapeoracle-diff-unexplained", "error",
                    "%d candidate diff(s) with no reason: %s"
                    % (len(unexplained), ", ".join(
                        "%s.%s" % (x["id"], x["field"])
                        for x in unexplained[:6])),
                    "explain every shaper diff or fix it",
                    "diff")
            if explained:
                add("shapeoracle-diff-explained", "warning",
                    "%d candidate diff(s) explained: %s"
                    % (len(explained), ", ".join(
                        "%s.%s" % (x["id"], x["field"])
                        for x in explained[:6])),
                    "keep the reason with the bundle",
                    "diff")
        try:
            expect = _pin_sha(parsed,
                              measured.get("size"),
                              entries)
        except (KeyError, TypeError):
            expect = None
        if measured.get("sha256") != expect:
            add("shapeoracle-sha-mismatch", "error",
                "sha256 does not pin cases+measurements",
                "pin the exact shipped bundle", "output")
            complete = False
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, measured.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in SHAPEORACLE_STATUSES:
            add("shapeoracle-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("shapeoracle-output-failed", "error",
                "the shaping-oracle job failed",
                "fix the job before shipping", "output")
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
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
                "code": "shapeoracle-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "shapeoracle-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("shapeoracle bundle must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) \
        else {}
    font = d.get("font") if isinstance(d.get("font"), dict) \
        else {}
    measured = dict(d.get("measured") or {})
    accepted = []
    for a in d.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": d.get("source"),
            "font": {"family": font.get("family"),
                     "path": font.get("path")},
            "cases": d.get("cases"),
            "measured": measured,
            "candidate": d.get("candidate"),
            "diff_reasons": d.get("diff_reasons") or {},
            "status": d.get("status",
                            measured.get("status")),
            "accepted": accepted}


def shapeoracle_plan(d):
    """خطّط بوابة وحي التشكيل. ``d`` هي {"film": {"name"},
    "source": <label>, "font": {"family", "path"},
    "cases": [{"id", "text"}], "measured": <مخرج
    shaping_oracle_measure>, "candidate": <مدخلات مشكِّل
    ثانٍ اختيارية>, "diff_reasons": {case_id: reason},
    "status", "accepted": [...]}. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا (بنية وتغطية وقياس وفروق
    وهاش كلها معاد اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "shapeoracle", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "shapeoracle_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "shapeoracle_verified": verified,
        "facts": facts})
    return normalised


def shapeoracle_check(plan):
    """تحقق من قاموس :func:`shapeoracle_plan`؛ النتائج
    معاد اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "shapeoracle":
        raise ValueError("not a shapeoracle_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "shapeoracle_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "shapeoracle_verified": verified,
            "facts": facts,
            "coverage": shapeoracle_coverage()}


def shapeoracle_report(plan):
    """نتيجة البوابة + عدّ لكل كود لمهمة واحدة."""
    result = shapeoracle_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = shapeoracle_text(plan)
    return result


def shapeoracle_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة."""
    result = shapeoracle_check(plan)
    lines = ["shapeoracle: %d error(s), %d warning(s), "
             "shapeoracle_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["shapeoracle_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def shapeoracle_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج
    صريحة: shaping_oracle_measure تبني وتقيس الخط
    الحقيقي؛ رسم النوع والحكم على الفروق المفسَّرة
    يبقى عملًا بشريًا."""
    pipeline = [
        ("declared", "covered",
         "film, source, font, cases"),
        ("structure", "covered",
         "clusters/joining re-derived"),
        ("coverage", "covered",
         "cmap missing + presentation"),
        ("measure", "covered",
         "RAQM advance/ink/scale"),
        ("diff", "covered",
         "candidate diffs need reasons"),
        ("output", "covered",
         "output re-derived, sha"),
    ]
    return {"total": len(SHAPEORACLE_GUARANTEES),
            "enforced": len(SHAPEORACLE_GUARANTEES),
            "guarantees": [g[0]
                           for g in SHAPEORACLE_GUARANTEES],
            "pipeline": [{"stage": stage,
                          "status": status,
                          "note": note}
                         for stage, status, note
                         in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {font_path, cases, size?, film,
    source, font?} فيُقاس هنا (mode: "measure")؛ بلا
    قياس وبلا خط/حالات تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("shapeoracle needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        font_path = bundle.get("font_path") or (
            bundle.get("font") or {}).get("path") \
            if isinstance(bundle.get("font"), dict) \
            else bundle.get("font_path")
        cases = bundle.get("cases")
        if not font_path or not cases:
            raise ValueError(
                "shapeoracle needs measured, or "
                "font_path+cases")
        bundle["measured"] = shaping_oracle_measure(
            font_path, cases, bundle.get("size", 64))
        bundle.setdefault("status",
                          bundle["measured"]["status"])
        if not isinstance(bundle.get("font"), dict) \
                or not bundle["font"].get("family"):
            bundle["font"] = {
                "family": bundle["measured"]["family"],
                "path": str(font_path)}
        mode = "measure"
    report = shapeoracle_report(shapeoracle_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["measured"] = bundle["measured"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة وحي التشكيل: أعد اشتقاق عناقيد الحالات "
        "العربية ومقاطع ربطها وفرص لام-ألف، وقِس العرض "
        "والحبر والتحجيم الخطي على خط حقيقي بـ RAQM، "
        "وفرّق مشكِّلًا مرشحًا ضد المرجع بسبب لكل فرق "
        "بهاش مثبّت — بخلاف film.font_qa التي تثبت حضور "
        "الرسوم والميزات، هذه تثبت النتيجة المشكولة "
        "نفسها قبل الشحن",
        "film{name}, source, font{family,path}, "
        "cases[{id,text}], measured? | font_path + "
        "cases[] + size?, candidate?, diff_reasons?, "
        "accepted?"),
}
